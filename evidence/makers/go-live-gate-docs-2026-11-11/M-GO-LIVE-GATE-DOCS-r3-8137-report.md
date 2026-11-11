*Saved verbatim from the report of maker 8137 on GO-LIVE-GATE-DOCS; nothing below this line is added or removed.*

#8137 — MAKER: go-live-gate-docs, the one cut in item 4d and the landing prep, two commits on `claude/go-live-gate-docs-8085` over the doored head 5deaa80b8

Status: COMPLETE at NEWHEAD `88aba065b` on main `d7baec247` (the last line). Root scans and pushes 45bd743be..88aba065b, copies the saves, dries on the day of landing, pins and launches a fresh signing door.

Names. W is the campaign's review folder the brief names. F is the prep folder `go-live-gate-docs-r3-8137` under the worktrees root; C = F/clone (my fresh clone, the branch's only home at NEWHEAD); S = F/s (stand-ins, MT, scratch). B = `51288eb0f6697747e0b863a98fdacf76293cf41c`; HEAD0 = `45bd743be1a565d16142ccb1b197ffb625e6c9c8`; HEAD1 = `5deaa80b80c34c0668e269e153ee6680b723df31`; M = `d7baec24739ff19233c8516f7fa805589f31a323`. Every figure below is copied from the capture named beside it, under W/8137/ev/ (and W/8137/runs/, W/8137/evidence/). Times are from `date -u`. The clock started at `2026-11-11T05:49:02.629448+00:00` (W/8137/STARTED); brief sha256 checked equal to the pin before the first write.

## 0. Main, the clone, the stack

- **Main at start** (ev/main-start.txt, 05:50:09Z): `d7baec24739ff19233c8516f7fa805589f31a323 refs/heads/main`, `45bd743be1a565d16142ccb1b197ffb625e6c9c8 refs/heads/claude/go-live-gate-docs-8085` (origin holds HEAD0, so no stop), `3a0ef8e5403b68226cac2b2a8f5e1fc6569ba84b refs/heads/claude/bae-prep-8041`; `ls-remote rc=0`.
- **Main before the module runs** (ev/main-before-runs.txt, 06:08:19Z): `d7baec24739ff19233c8516f7fa805589f31a323 refs/heads/main`, `ls-remote rc=0`. Also at 06:04:13Z (ev/base.txt), the same.
- **Main at the report's close** (ev/main-close.txt, 06:54:03Z): `d7baec24739ff19233c8516f7fa805589f31a323 refs/heads/main`, origin's branch still `45bd743be…`, `ls-remote rc=0`; C's branch at `88aba065b…`, porcelain `0`. Main before the final dries: evidence/final-dries.txt and COMPLETION.json, measured after this file's last byte.
- M is the newest main at every measure; the rulings record and gate-to-ci-1 had not landed.
- **The clone** (ev/clone.txt): `git clone -q --reference <the hand's common store> <GitHub URL> C` → `clone rc=0`; `fetch origin main claude/go-live-gate-docs-8085` → `fetch origin rc=0`, origin/main `d7baec247…`, origin's branch `45bd743be…` = HEAD0; `fetch` from maker 8115's clone `refs/heads/claude/go-live-gate-docs-8085` → `fetch 8115 rc=0`, tip `5deaa80b80c34c0668e269e153ee6680b723df31` = HEAD1; `merge-base --is-ancestor HEAD0 HEAD1` → `rc=0`; `checkout rc=0`; `porcelain 0`. The clone's alternates name the hand's common store, read only.
- **Stack check** (ev/stack.txt): `git log B..HEAD1` lists nine single-parent commits, `258996ef9` (parent B), `e8cba399f`, `2fbae2f7e`, `0e08f4b8e`, `307d369be`, `45bd743be`, `3c088677d`, `4c11865b2`, `5deaa80b8`. After `git fetch -q origin '+refs/heads/*:refs/origin-heads/*'` (`fetch all rc=0`, `origin heads: 590`), `for-each-ref --contains` gives `refs/origin-heads/claude/go-live-gate-docs-8085` for each of the six round-1 commits and nothing for the three round-2 commits (they live in 8115's clone and mine only). No other origin head stacks on them. Unlanded heads changing the unit's paths (ev/heads-touching.txt, 8121's check-12 form: per origin head, its merge base with M, then `git diff --name-only` over the unit's five non-generated paths): `heads read 590; heads touching one of the five paths 52; codex/* 20 (count only)`; by path `infra/README.md` 44, `exchange/ACTIVATION_SHEET.md` 9, the checklist 1, the module 1, the manifest 1, the last three this unit's own branch alone (`claude/go-live-gate-docs-8085`, at HEAD0). The search does not reach other makers' separate clones.

## 1. NEWHEAD and its two commits

NEWHEAD = **`88aba065b9deefafb233bb65dfb3d25c9c88946e`** on `claude/go-live-gate-docs-8085` in C. Not pushed (root pushes).

- Commit (a) `8d9664b68ef23054f4de86d254f993f1b2064a2d`, parent HEAD1, subject `gate documents: item 4d's clause on the withheld confession's task is cut to what the code opens`; changes `WIRE_GATE_CHECKLIST.md` alone, numstat `2 2` (ev/commit-a.txt).
- Commit (b) `88aba065b9deefafb233bb65dfb3d25c9c88946e`, parent (a), subject `tools/landing: GO-LIVE-GATE-DOCS's records table names its final maker and places each saved report in the lane or holds it back with its reason`; changes `tools/landing/manifests/go-live-gate-docs.toml` alone, numstat `5 1`; tree `8419cc74df753c297e6da4c4eab9cad863c15e37` (ev/commit-b.txt).
- Each message is one subject line, one empty line and the brief's two trailer lines; `git interpret-trailers --parse` prints exactly the Co-Authored-By and Claude-Session lines for each. My harness's attribution lines are the same two lines. Author and committer are the clone's configured identity, as on HEAD1's commits. `commit rc=0` and `porcelain 0` after each; no amend, rebase or reset.
- `git diff --name-only HEAD1 NEWHEAD` → `WIRE_GATE_CHECKLIST.md`, `tools/landing/manifests/go-live-gate-docs.toml`; every other path blob-equal (`git diff --quiet HEAD1 NEWHEAD -- . ':!<the two>'` → `rc=0`); `merge-base --is-ancestor` HEAD0 → NEWHEAD and HEAD1 → NEWHEAD both hold (ev/base.txt, ev/files.txt).

Files changed, HEAD1 → NEWHEAD (ev/files.txt; sha256 of the blob, 16 hex):

| file | line count | size | blob digest (16) | added, removed |
|---|---|---|---|---|
| WIRE_GATE_CHECKLIST.md | 290 → 290 | 17312 → 17294 | `944bc092dd417643` → `da9da2a65a10e790` | 2 2 |
| tools/landing/manifests/go-live-gate-docs.toml | 103 → 107 | 6713 → 7470 | `8aab93f2941bd498` → `9f8d3602159201f7` | 5 1 |

Blob-equal HEAD1 → NEWHEAD: `exchange/CHECKER_CHANGES.md` `35a91fed4d02`, `infra/README.md` `9878c52c17eb`, `exchange/ACTIVATION_SHEET.md` `f0c907d9c341`, the witness `9c6f1dab37a8`, `ARCHITECTURE_MAP.md` `ebddf9f00d2c`.

- **Revert**: nothing is pushed. In C, detach and run `git -C C branch -f claude/go-live-gate-docs-8085 5deaa80b80c34c0668e269e153ee6680b723df31`, or delete F. Once pushed, `git revert 88aba065b 8d9664b68` undoes both. After a landing, the register entry's reversal form applies.
- **Branch sha pushed:** none.

## 2. Item 1: the cut (commit a)

By program, `scripts/cut_8137.py` (ev/cut-run.txt): it asserts 290 lines, line 262 of 73 bytes ending in the 12 bytes of three words and a space before them, line 263 of 77 bytes holding the 6 bytes of one word and a space after its two-space indent; it keeps line 262's first 61 bytes and line 263's indent plus what followed; it writes through a temp file and `os.replace`. Verbatim: `cut: removed 18 bytes; line 262 73 -> 61 ; line 263 77 -> 71 ; mojibake 0`, `cut exit=0`, numstat `2 2`.

The words removed are the four door 8127's cure names, "for a named human". The clause now says that a task is opened in the withheld send's place, with its cites as HEAD1 has them (`restore_reach.py:349`, `restore_reach.py:430-432`; `test_confession.py:2544`). No cite added (door 8127's A1 not acted on, as ruled).

Witnesses (ev/item1.txt over commit (a), ev/item1-newhead.txt over NEWHEAD; the checklist blob is `d920ff81b121…` at both):
- `git diff --name-only HEAD1 NEWHEAD -- WIRE_GATE_CHECKLIST.md` → `WIRE_GATE_CHECKLIST.md`; `git diff -U0` → one hunk, `@@ -262,2 +262,2`.
- `scripts/item1_8137.py` (HEAD1's file and NEWHEAD's): `ok   lines old 290 new 290 (290 each, LF-terminated)`; `ok   every line but 262 and 263 byte-equal (differing: [])`; `ok   line 262: old 73 bytes, new 61 bytes, removed 12; one run put back at one position: [61]`; `ok   line 263: old 77 bytes, new 71 bytes, removed 6; one run put back at one position: [1]`; `ok   removed runs joined: 18 bytes, 4 words; equal to the four words of the cure: True`; `ok   bytes removed 18 (18); bytes added 0`; `ok   no doubled space inside the two new lines`; `ok   line 263 keeps its two-space indent`; `ITEM1 failures 0`, `item1 exit=0`. (Line 263's run is found at position 1, a space and the word, the same bytes as the word and a space after the indent.)
- 8121's word diff, copied (`worddiff_8137.py`): `WIRE_GATE_CHECKLIST.md hunk -262,2 +262,2: removed runs 2 words 4; added runs 0 words 0`; `word-diff + tokens 0`.
- Controls (ev/item1-control.txt), each through the same program, each `item1 exit=1`: a copy with one more byte changed elsewhere → `FAIL every line but 262 and 263 byte-equal (differing: [101])` (the plant aimed at line 100 and landed in 101, line 100 being shorter than four bytes); a copy with one byte added to line 262 → `FAIL line 262: … removed 11; one run put back at one position: []`, `FAIL removed runs joined: 6 bytes, 1 words; …: False`, `FAIL bytes removed 6 (18); bytes added 0`.
- Mojibake in both changed files at NEWHEAD: `0 0`. Items still unchecked: `grep -cE '^- \[ \] \*\*4[a-f] · '` → `6`; `[xX]` → `0`.

**The cut clause against the code** (ev/item1-code-blobs.txt; my reading at B, line by line). `send.py`, `confession.py`, `restore_reach.py`, `test_confession.py` and `console/escalation_read.py` are byte-equal B→M (blob ids equal); `worker.py` and `paging.py` differ, and I read them at M too.
- `restore_reach.py:728` defines `open_restore_reach_tasks`; its INSERT at `:832-840` writes `tenant_id, notice_id, member_ref, reason, high_need` and returns `task_id`: a task row is opened, and no column naming a person is written. Makes "a task is opened" true; says nothing of an assignee.
- The table: `0007:89-95` creates it with task, tenant, member, opened and resolved; `0091:168-177` adds notice, reason and `high_need`; `0095:89-91` adds `resolved_by` and `resolved_reason`. Later migrations naming the table at M: `0094` and `0130` replace the reason check, `0107` adds visibility checks on the two resolve columns, `0120`, `0121`, `0122` comment on `high_need`. None adds an assignee. Main's one new migration since B, `0134_a_page_reaches_the_named_seat.sql`, does not name the table.
- `worker.py:1877-1878` (the `last_inch` organ, unchanged at M) calls `_sweep`, which calls the opener at `:1965` at B (`:1972` at M, after main's seven added lines at `:1932`): the beat opens the task on the ordinary path. True of the clause.
- `restore_reach.py:349` (`_OBLIGATION_SURVIVES` holds `opted_out`) and `:430-432` (a row with such a detail survives): the reason-reading that keeps the obligation alive. They support the clause; they are not the opener (door 8127's A1, not acted on).
- `test_confession.py:2544` defines `test_the_SUPPRESSED_confession_OPENS_the_restore_reach_task`; its assertions at `:2599-2606` want one row `("endpoint_suppressed", None)`: one open task. True of the clause.
- `confession.py:181-197` builds the named audience with no high-need reason (its comment at `:186-187`), and `test_confession.py:2592-2596` asserts the confession's task has `high_need` false.
- `paging.py:179-190` at B (`:184-195` at M, after a five-line docstring note) is the only paging arm over these tasks, and it selects `r.high_need` rows only; at M, `page_delivery` delivers page rows to a fictional campus's on-call seat, and no page row exists for a confession's task. So no page fires for it.
- **After the cut, no word of 4d says who is told.** Read whole at NEWHEAD (`:251-269`): the clause on the confession says it is not sent to a STOPped number, that the send is withheld and recorded `opted_out`, and that a task is opened in its place; the gloss "the correction owed to a person our guidance harmed" names what a confession is, not who is told.
- **The two cited tests**, by id in MT on 3.12, one process (section 7's first rows, `runs/mt/`): classes found by `ast` (ev/ids.txt): `packages.spine.tests.test_confession.Confession.test_a_HARM_CORRECTION_does_NOT_transmit_through_a_STOP (def at :2479)` and `….Confession.test_the_SUPPRESSED_confession_OPENS_the_restore_reach_task (def at :2544)`; `Ran 2 tests in 104.901s` / `OK`, rc 0.

## 3. Item 2: the witness, unchanged

- Blob (ev/item2-static.txt, `scripts/item2_8137.py`): `blob 5deaa80b8 9c6f1dab37a81f34df05db7cc976991bd180f6ca; blob 8d9664b68 9c6f1dab37a81f34df05db7cc976991bd180f6ca; equal True`, and the same blob at NEWHEAD (ev/files.txt).
- By `ast`, at HEAD1 and at NEWHEAD: `assert* calls 5; def test_ 4; key/expectation strings 28; holding named or human as a word 0; equal to a cut word 0`. Its 4d keys are `2b`, `2c`, `confession.py`, `test_confession.py`, `restore_reach.py`. The module held none of the cut words, so the case that holds is the first: nothing in it followed the cut, and its counts are equal. (The two short words of the four are checked as whole keys only; as substrings they sit in every sentence.) Control: a planted copy whose 4d key list gains a string holding two of the words → `key/expectation strings 29; holding named or human as a word 1`.
- Runs, from the tree's root, `-E -s -m unittest -v` through my runner (ev/witness-runs.txt, `runs/witness/`; interpreters `Python 3.12.14` and `Python 3.14.3`, ev/controls.txt):
  - green at NEWHEAD (S/headtree): 3.12 `Ran 4 tests in 0.004s` / `OK`, `green 3.12 rc=0`; 3.14 `Ran 4 tests in 0.003s` / `OK`, `green 3.14 rc=0`;
  - red at B (S/btree, B's tree plus the module), 3.12: `Ran 4 tests in 0.008s`; result `FAILED (failures=10)`; exit 1.
- The ten removal controls of 8115's program, copied with the worker id re-pointed (`controls_8137.py S/headtree S/ctl`, ev/controls.txt): `ctl-item-4a: lines cut 13; rc=1; … FAILED (failures=1); red names ["item='4a'"]`; `4b` cut 10, `4c` 12, `4d` 19, `4e` 12, `4f` 6, each `rc=1 … FAILED (failures=1)` naming its item; `ctl-pointer-infra_README.md: lines cut 1; rc=1; … red names ["document='infra/README.md'"]`; `ctl-pointer-exchange_ACTIVATION_SHEET.md: lines cut 1; rc=1; … red names ["document='exchange/ACTIVATION_SHEET.md'"]`; (9) `ctl-confession-4d-clause: lines cut 7; rc=1; Ran 4 tests in 0.003s; FAILED (failures=1); red names ["item='4d'"]`; (10) `ctl-gatea-infra_README.md: lines cut 1; rc=1; Ran 4 tests in 0.004s; FAILED (failures=1); red names []`, its log naming `FAIL: test_the_gate_a_runway_holds_exactly_one_line_naming_4a_4c_and_4d`; `throwaway trees left: []`. **10 of 10 red.** Control (9) anchors on the clause's opening and on the `test_confession.py:2544` cite, neither a removed word; no anchor was re-pointed.
- 8121's two controls (`myctl_8137.py`): `ctl11-gatea-quoted: line 108 prefixed; rc=1; … FAILED (failures=1); failing tests ['test_the_gate_a_runway_holds_exactly_one_line_naming_4a_4c_and_4d']`; `ctl12-gatea-no-4c: line 108: '4c' occurrences 1 -> 0; rc=1; … FAILED (failures=1); failing tests [same]`. Both red.
- Tick control: `ctl-tick-all: lines ticked 6; rc=0; Ran 4 tests in 0.003s; OK; red names []`: green, as the register's ceiling discloses.

## 4. Item 3: the record (commit b)

**History** (ev/history.txt; `scripts/history_8137.py`, 8080's program with this unit's pattern, the role INVESTIGATOR, and 8082 and 8083 admitted by number because their briefs predate the unit's name; my folder excluded). The wider search: every W/<n>/BRIEF.md and REGISTRATION.json naming the unit names, besides the ten below and mine, 8084 and 8100 (another unit's landing prep, naming this branch as another unit's) and 8138 (an investigator for another ruling, naming the branch in a list); none is of this unit. The ledger W/STREAMS/L/LEDGER.md registers 8085, 8095, 8110, 8111, 8115, 8121, 8127, 8128 and 8137 for the unit; DECISIONS 2026-11-10 15:50 and 16:06 IST name 8082 and 8083. Every one launched (STARTED and FINAL.md present); none was stopped by the drain or retired; no history says one died; no registration was left unlaunched. So all ten carry a report and get a save.

| worker | role | vantage | round | head it read or built | FINAL bytes | FINAL sha256 | last line | STARTED | finding |
|---|---|---|---|---|---|---|---|---|---|
| 8082 | investigator | — | — | main at its reading | 46613 | `c0fa29cd0ecf53ac…` | (a sentence on what it changed) | 2026-11-10T09:58:17.598507+00:00 | the five blockers |
| 8083 | door | bypass | — | main, 8082's blockers | 29729 | `c32227d16d141aca…` | SAFE | 2026-11-10T10:21:02.930438+00:00 | narrowings, A3 |
| 8085 | maker | — | 1 | built `45bd743be` | 41743 | `0499896222ee7416…` | COMPLETE | 2026-11-10T11:01:43.035711+00:00 | — |
| 8095 | precheck | precheck | 1 | `45bd743be` | 43865 | `be617acf8a960560…` | SAFE | 2026-11-10T15:04:53.147181+00:00 | advisories |
| 8110 | door | ordinary | 1 | `45bd743be` | 32801 | `2e2df2d846af1f44…` | REFUSED | 2026-11-10T18:56:19.917861+00:00 | yes (its B1) |
| 8111 | door | bypass | 1 | `45bd743be` | 42127 | `1dfb8a4a06e2e100…` | SAFE | 2026-11-10T18:56:23.798302+00:00 | advisories |
| 8115 | maker | — | 2 | built `5deaa80b8` | 42342 | `4a94becbe7639854…` | COMPLETE | 2026-11-10T20:04:04.850900+00:00 | a stop on four saves |
| 8121 | precheck | precheck | 2 | `5deaa80b8` | 46391 | `72fd6776e0a02a25…` | SAFE | 2026-11-10T22:20:17.680437+00:00 | advisories |
| 8128 | door | bypass | 2 | `5deaa80b8` | 42241 | `68cdc9ee20e3ab1a…` | SAFE | 2026-11-11T00:54:13.881642+00:00 | advisories |
| 8127 | door | ordinary | 2 | `5deaa80b8` | 31187 | `1694b55785d949fd…` | REFUSED | 2026-11-11T00:54:14.293100+00:00 | yes (its B1, this round) |

The role, vantage, bytes, digest, last line and STARTED columns are the program's (`UNITS 10`); round, head and finding are read from each report's heading and its BLOCKING or status lines. Every FINAL.md's bytes and sha256 equal the brief's pins. 8128 started 0.41 s before 8127, so 8128 precedes it. Control (ev/history-control.txt): over a scratch root with a planted folder 9999 whose brief names the unit and a folder 9998 of another unit, the program prints `| 9999 | DOOR | bypass | abc1234de | 8 | … | SAFE | 2026-11-11T00:00:00+00:00 |` and `UNITS 1`.

**Names** (the manifest's own rule at its comment :6-7, and `carry.door_of` at M, which takes the agent from the name's `-NNNN` and the round from `-rN-`): the lead's names hold, and `door_of` reads each as its writer and round (the "read as" column below). No name differs between the rule and the engine. Roles in the headers as W/8115/saves give them: investigator for 8082, door for 8083.

**Saves** (ev/saves-make.txt, ev/saves-check.txt; `scripts/mksaves_8137.py`, 8080's program with this unit's names; `savecheck_8137.py` writes header + empty line + FINAL.md to a scratch file and compares with `cmp`): `SAVES 10 FAIL 0`; every first line the unit form. Control: the 8127 save with one byte changed → `cmp DIFFERS`, `SAVES 1 FAIL 1 (control)`. My program's saves of the seven reports W/8115/saves holds are byte-equal to those files: `cmp rc=0` for each of the seven.

**The lane test** (ev/lane-all.txt; `scripts/laneall_8137.sh`): 8080's lane test (`lane_8137.py`: `carry.report` and `carry.carried_bytes` of M's engine, an archive of M's `tools/landing` at S/engM; the installed screen in `--textfile` mode with B as its reference commit; `carry.guard` over a worktree of C at M), then 8117's count of leading-tilde and temporary-folder path lines over the carried form (`paths_8137.py`), then `person_terms.py --file` over the save. Every screen run exit 0; every person-terms line `person terms: NEW 0 in 1 file(s)`.

| save | bytes | sha256 | read as | screen at B | guard | tilde / temp lines | placed |
|---|---|---|---|---|---|---|---|
| INV-GO-LIVE-GATE-DOCS-8082.md | 46735 | `8a91456b376eae77c35866de5b1777e6fcf617dbf1385c19837bd84bb5f5f07d` | investigator 8082, first | `FAILING HITS: 20 \| by class: {'NEW': 4, 'PRIOR': 16}` | passes | 1 / 0 | not_carried |
| INV-GO-LIVE-GATE-DOCS-8083.md | 29843 | `1887d59842bd1fddcf0c25b8993c20c5f0f4a6be29072641d20dcb3a2d9e1984` | investigator 8083, first, last SAFE | `FAILING HITS: 14 \| by class: {'NEW': 2, 'PRIOR': 12}` | passes | 1 / 0 | not_carried |
| M-GO-LIVE-GATE-DOCS-8085-report.md | 41858 | `bd60ad4372ed07934f912d1f8dc42cbbd5e0bb0350802ebc96e2fa067b3ba8ce` | maker 8085, first | `FAILING HITS: 12 \| by class: {'PRIOR': 12}` | passes | 0 / 0 | lane |
| DOOR-GO-LIVE-GATE-DOCS-precheck-8095.md | 43979 | `f3b4031f0ba53055cf76ee3aad3e5009f73c298dd11153e5b0d0f9e13ca6b028` | door 8095, first, last SAFE | `FAILING HITS: 14 \| by class: {'NEW': 1, 'PRIOR': 13}` | passes | 0 / 0 | not_carried |
| DOOR-GO-LIVE-GATE-DOCS-ordinary-8110.md | 32915 | `444aa3175fffbc3390742ed0c6646be5c4c84fef3a8ac54ff3a4248f1603ee9d` | door 8110, first, last REFUSED | `FAILING HITS: 5 \| by class: {'PRIOR': 5}` | passes | 0 / 0 | lane |
| DOOR-GO-LIVE-GATE-DOCS-bypass-8111.md | 42241 | `1b9d6e318b478c4a3bc719a4cf1bc02db8272cf5d1183d3267806b382348035a` | door 8111, first, last SAFE | `FAILING HITS: 13 \| by class: {'NEW': 2, 'PRIOR': 11}` | passes | 0 / 0 | not_carried |
| M-GO-LIVE-GATE-DOCS-r2-8115-report.md | 42457 | `a09412094498800520a629fe9c443c60f63e5927f0dab34b72997288d1718e7a` | maker 8115, round 2 | `FAILING HITS: 10 \| by class: {'PRIOR': 10}` | passes | 2 / 0 | not_carried |
| DOOR-GO-LIVE-GATE-DOCS-precheck-r2-8121.md | 46505 | `278a714bd10719486658f2c2bd038d841f65d08a0f9202a8ce31204b14831fd7` | door 8121, round 2, last SAFE | `FAILING HITS: 19 \| by class: {'NEW': 3, 'PRIOR': 16}` | passes | 1 / 0 | not_carried |
| DOOR-GO-LIVE-GATE-DOCS-bypass-r2-8128.md | 42355 | `51d41b1e3d40f640f2d9e4e984486cb16b52909176276f2beeada3c70034629f` | door 8128, round 2, last SAFE | `FAILING HITS: 12 \| by class: {'NEW': 2, 'PRIOR': 10}` | passes | 0 / 0 | not_carried |
| DOOR-GO-LIVE-GATE-DOCS-ordinary-r2-8127.md | 31301 | `1393e9baf726bc5a3ac908cdba9b21ae9cf2ccdd18eaaf858a88b198c1f7e68b` | door 8127, round 2, last REFUSED | `FAILING HITS: 9 \| by class: {'PRIOR': 9}` | passes | 0 / 0 | lane |

The lane program's own `placed` column reads screen and guard only; 8115's save, which it would admit, is held by the third half of the test, its two leading-tilde lines (lines 6 and 171 of the carried form; each names a working folder, by folder only, ev/lane-all.txt). The tilde lines of 8082, 8083 and 8121 (one each) also name working folders. My own save, the final maker, is made after this file's last byte; its lane test is in COMPLETION.json.

**The reasons** (ev/reasons-main.txt; `scripts/reasons_8137.py` lists every `why` of main's 21 manifests by length: `manifests 21; distinct reasons 113`).
- For the four root ruled on (8082, 8083, 8095, 8111) I took the 83-character reason of main's bare-appeal-end.toml, "the ruling-text screen classes a run in its bytes as new, so the hand keeps it back", unaltered from HEAD1's rows. The eleven shorter reasons each fail one of the four or say more: the 64-character one names a temporary folder; the 65-character one is literally true of every save here, the carried ones too (PRIOR runs are shared with the rulings files as well), so it is no reason to hold any; the ones naming "one" run or stretch are false for 8082 (4 NEW); the ones naming waiting for his word or holding until he rules say more than the save's bytes; the plural-only ones ("runs", "passages", "stretches") say more than the screen's class does. For you, (4).
- 8121 and 8128 are held on the same class (NEW 3 and NEW 2) and take the same reason.
- 8115's save is held on its two leading-tilde lines only; the shortest true reason of that class is web-cure.toml's 105-character one, "it writes locations in the campaign's private working folders with a leading tilde, so it is held for now".
- Both refusals have their reports in the record, both in the lane with `last = "REFUSED"`: 8110's (as at HEAD1) and 8127's (new), each admitted by the lane test.

**`[records]`, written by program** (`scripts/records_write_8137.py`, ev/records-write.txt): `door_tag` and `globs` kept byte for byte; `final_maker` = `exchange/session-2026-10-11-claude/M-GO-LIVE-GATE-DOCS-r3-8137-report.md` with `sha256 = "at-dry"`; lane rows with each save's sha256 and, on door rows, `last` from `carry.report` of M's engine; rows in STARTED order (asserted); every byte outside the block asserted unchanged; `records block: old 12 lines, new 16 lines; lane 3, not_carried 7; mojibake 0`, `records_write exit=0`. By row:
- lane: `M-GO-LIVE-GATE-DOCS-8085-report.md` (`bd60ad43…`); `DOOR-GO-LIVE-GATE-DOCS-ordinary-8110.md` (`444aa317…`, `last = "REFUSED"`); `DOOR-GO-LIVE-GATE-DOCS-ordinary-r2-8127.md` (`1393e9ba…`, `last = "REFUSED"`).
- not_carried: 8082, 8083, 8095, 8111 (the 83-character reason, unaltered); `M-GO-LIVE-GATE-DOCS-r2-8115-report.md` (the 105-character reason); `DOOR-GO-LIVE-GATE-DOCS-precheck-r2-8121.md` and `DOOR-GO-LIVE-GATE-DOCS-bypass-r2-8128.md` (the 83-character reason).
- No `[[decisions]]` row: `check` passed without one (pre-check below); no comment line.
- Pre-check before committing (ev/precheck-records.txt, ev/precheck-records-check.txt): an unreferenced scratch commit `95203a9ae211…` of the same manifest bytes over commit (a) (tree `8419cc74df75…`, NEWHEAD's tree), a draft save of this report in the hand: `pre-i check exit=0: CHECK: every pre-merge refusal passed for GO-LIVE-GATE-DOCS on main at d7baec247; register entry 52 is next; nothing written`.

Witnesses (ev/item3.txt; `scripts/item3_8137.py`, 8117's with this unit's names, and `records_8137.py`, W/8100's records check admitting the investigator role), each with its control:
- `(1) keys differing HEAD0 -> NEWHEAD: 10; outside records: []` (the program's label; its first argument was HEAD1): `records.final_maker.path`, `records.lane[2].last`, `.path`, `.sha256`, `records.not_carried[4..6].path` and `.why`. Control, NEWHEAD's manifest with `[unit].base` changed: `keys outside records ['unit.base'] -> caught`.
- Comment lines in `git diff -U0 HEAD1 NEWHEAD` of the manifest: `0`; hunks `-71 +71`, `-74,0 +75`, `-80,0 +82,3`. Control: a copy with comment line 6 cut, against HEAD1's, by the same count → `1`.
- Records check over NEWHEAD's manifest and the stand-in hand: `(a) decisions rows 0`; `(b) files under the glob 11; opening in the unit form 11`; `(c) lane rows 3, door rows with last 2`; `(d) glob files 11 named 11 equal True unnamed [] missing []`; `RECORDS: failures 0`, exit 0. The eleventh file is the draft of my save.
- Controls, each exit 1: an unnamed save under the glob → `(d) glob files 12 named 11 equal False unnamed ['DOOR-GO-LIVE-GATE-DOCS-ordinary-r3-9999.md']`; a `[[decisions]]` row naming maker 8115 → `decisions row door 8115: NO DOOR- save`; a save with another first line → `(b) M-GO-LIVE-GATE-DOCS-8085-report.md: NOT in the unit form`; a lane pin changed by one hex digit → `(c) …M-GO-LIVE-GATE-DOCS-8085-report.md: pin or last DIFFERS`.

## 5. Item 4: the base and the merge

ev/base.txt (06:04:13Z, main `d7baec247`): merge base of M and NEWHEAD `51288eb0f…` (= B); `git diff --name-only B M` 65 paths; `B NEWHEAD` 7 paths (the unit's seven); intersection `ARCHITECTURE_MAP.md` and `exchange/CHECKER_CHANGES.md`, each with its `[[merge.file]]` row at NEWHEAD (`register-append` at manifest :28-31, `regenerate-map` at :33-36, both `clean_ok = true`). Main changed none of the three documents, the witness or the manifest since B (the name list over those five paths printed nothing). The lead's claim holds.

MT (ev/mt.txt; `scripts/mt_8137.sh`): a `--shared` clone of C at M, origin removed, `git merge --no-ff --no-edit NEWHEAD` → `CONFLICT (content)` in `ARCHITECTURE_MAP.md` and `exchange/CHECKER_CHANGES.md` only, `merge rc=1`; resolved by the rows only: `B prefix of M: True B prefix of NEWHEAD: True main appended 31481 unit appended 4084`, `register resolved bytes 698142`; the map regenerated by MT's own `tools/archmap.py`, then `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, exit 0; committed locally: `MT 4af7cd42cee38416441f052823c7a56c82eee239 parents d7baec247… 88aba065b… tree f8415e64b7ee103704680ac16475a61d451e2d8e`, `porcelain 0`; never pushed. At NEWHEAD (S/headtree): `python3 -B tools/archmap.py --check` → `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, exit 0 (ev/trees.txt).

## 6. Item 5: the dries

Stand-in hand S/hand (ev/hand-setup.txt): a byte copy of REC (`REC files 2640 hand files 2640`, `diff -rq rc=0`; REC held no GO-LIVE name: `REC GO-LIVE names 0`) plus the ten saves (`cmp` equal); `find` for `*DOSSIER*`, `.env`, `*.env` under it printed nothing. Engine: each stand-in clone's own `tools/landing` (M's), by 8115's w2 copy.

Stand-ins (ev/sii.txt, ev/scan-standin-ii.txt, ev/standin.txt): (ii)'s commit by 8115's sii copy, identity `standin-8137` at example.edu, date fixed: `SII 091f4145dde11bccbae279927a51241d68f619be tree 189287bfd2315bb524afefe6933a74abf1738b4b`; scanned before any update-ref into a stand-in: `push set d7baec247..091f4145d: 4 objects {'commit': 1, 'tree': 2, 'blob': 1}; commits 1`, `walled paths: 0`, `hits by class: none`, push_scan exit 0; `wall paths: 0 of 1 changed paths; control-character paths: 0`, exit 0; `person terms: NEW 0, INHERITED 0, over 4 new object(s) of d7baec247..091f4145d`, exit 0. Then `i main d7baec24739ff19233c8516f7fa805589f31a323 parents 91a942c5dbdc40b1add8c03ec5065c0e6563836f ls-remote d7baec24739f porcelain 0` and `ii main 091f4145dde11bccbae279927a51241d68f619be parents d7baec24739ff19233c8516f7fa805589f31a323 ls-remote 091f4145dde1 porcelain 0`.

**DRAFT dries** (ev/dries-draft.txt, ev/dries-draft-lines.txt; over a draft save of this report; local date 2026-11-11, 11:39 IST; DRAFT, not final):
- DRAFT (i): `CHECK: every pre-merge refusal passed for GO-LIVE-GATE-DOCS on main at d7baec247; register entry 52 is next; nothing written`; `PACKAGE 373b91f6ca0aa4ee`; `lands as entry 52, the next number in main's register at this base (ruling 286)`; `FINAL MAKER: exchange/session-2026-10-11-claude/M-GO-LIVE-GATE-DOCS-r3-8137-report.md at sha256 c9a7179230b7696f, pinned at this dry run (the manifest says at-dry)`; DRY-STAMP date `2026-11-11`.
- DRAFT (ii): `… on main at 091f4145d; register entry 53 is next; nothing written`; `PACKAGE 4f5b7776d6a43e5e`; `lands as entry 53, …`; the same FINAL MAKER line; date `2026-11-11`.
- Witness sentence, both: `4 `def test_` in module `packages/spine/tests/test_wire_gate_done_bar.py` (4 of the module's 4)`; `grep -cE '^\s+def test_'` over NEWHEAD's blob → `4`. Equal.
- Hand-fed (`handfed_8137.py`, 8085's unchanged): `w2-draft-i-out: hand-typed fields read 25; absent from a text []`, the same for ii; the four READMEs `byte-identical`; every other difference generated (DRY-STAMP's main, PACKAGE and digests; the entry number 52→53 and its list naming the stand-in; the base in the landing message; one number the wrapped banner spells as a word in (i) and as digits in (ii)); `handfed rc=0`; the two dries' manifests byte-equal.
- Guard over each dry's texts: with NEWHEAD's tree and engine `files guarded 10; refused 0` for each; with MT's tree (M's engine) the same; rc 0 both. Clone porcelain after: `0` each.

THE FINAL DRIES run over this report's own save, after this file's last byte; their lines are in W/8137/evidence/final-dries.txt and COMPLETION.json, which this file cannot hold.

## 7. Item 6: the tests, in MT

**The list, by my own search at NEWHEAD** (ev/modsearch.txt; walled paths excluded from each `git grep`).
- S1, a file under tests, evals or tools naming one of the unit's paths, its name or the manifests folder: `test_appeals` (:832, a comment), `test_archmap` (:113-114, reads the map), `test_door_verdict` (:834, a comment, no read), `test_landing_engine`, `test_overlay_release` (:2309, a docstring), the witness, `tools/archmap.py`, `tools/landing/*`.
- S2, walkers (`rglob`, `os.walk`, `ls-files`, `.glob(`, `glob.glob`, `iglob`, `scandir`, `listdir`, `iterdir`), by root.
- Tracked files or the repository root: `test_fictional_register`, `test_capability_ledger`, `test_corpus` :2932, `evals/check_record.py` :168 (so `test_check_record`), `stranger_capture.py` (so `test_stranger`).
- Python files of the package or its tests, read by me at NEWHEAD: `test_tenancy_guard` (:564, :616, :696); `test_pipeline` (:1950, :2749, :2821); `test_reason_visible` (:1485); `test_suite_integrity`.
- The same class, by 8121's reading, the same bytes at NEWHEAD:
  - `test_console` (:926); `test_corpus` (:3054); `test_workorder` (:975);
  - `test_notice_templates` (:1769); `test_intake_interstitial` (:135);
  - `test_human_act_actor` (:839); `test_session_tool` (:1709);
  - `test_gate_shards`, through the sharder's `discover()`.
- The manifests folder: `test_landing_engine`.
- Other roots (`web/`, `db/migrations`, fixtures, harness folders, scratch benches): `test_console_design`, `test_console_freeze`, `test_console_lexicon`, `test_console_panel_sentences`, `test_member_surface_floor`, `test_readability_floor`, `test_journey_2_operator_accepts`, `test_migration_release`, `test_migrations`, `test_schema_immutability`, `test_crucible_boot`, `test_door_verdict`, `test_stranger_ceremony`, `test_adapter_sources`, `db_util`, `corpus_harness`.
- Over HEAD1, NEWHEAD changes one `.md` and one `.toml`: their readers are the root walkers and the engine's module. Over B, the new `.py` module brings the Python walkers. 8121's check-9 list holds; my search adds no module. No SQL is added, so `test_tenancy_guard` is not owed; it ran as a walker.

**Runs** on MT (`4af7cd42c…`), `SPINE_TEST_WORKER=8137`, one module per process by `driver2_8137.sh` and `run1b_8137.py` (8115's, re-pointed; the launch cap and the DRAIN stop added; each status by `wait` on the module's PID); 3.12 = W/6406's venv (`Python 3.12.14`), 3.14 = `/opt/homebrew/bin/python3` (`Python 3.14.3`). Rows by program (`scripts/rows_8137.py runs/mt`), each from `runs/mt/driver.txt` and the module's log:

| interpreter | target | start | end | load1 at start | Ran | result | rc |
|---|---|---|---|---|---|---|---|
| py312 | `test_wire_gate_done_bar` | 2026-11-11T06:08:19Z | 2026-11-11T06:08:25Z | 33.58 | `Ran 4 tests in 0.005s` | `OK` | 0 |
| mac314 | `test_wire_gate_done_bar` | 2026-11-11T06:08:25Z | 2026-11-11T06:08:31Z | 36.81 | `Ran 4 tests in 0.003s` | `OK` | 0 |
| py312 | `test_confession.test_a_HARM_CORRECTION_does_NOT_transmit_through_a_STOP, test_confession.test_the_SUPPRESSED_confession_OPENS_the_restore_reach_task` | 2026-11-11T06:08:31Z | 2026-11-11T06:10:21Z | 37.47 | `Ran 2 tests in 104.901s` | `OK` | 0 |
| py312 | `test_pii` | 2026-11-11T06:10:21Z | 2026-11-11T06:11:55Z | 67.46 | `Ran 18 tests in 90.411s` | `OK` | 0 |
| mac314 | `test_pii` | 2026-11-11T06:11:55Z | 2026-11-11T06:12:01Z | 60.77 | `Ran 1 test in 0.006s` | `FAILED (errors=1)` | 1 |
| py312 | `test_fictional_register` | 2026-11-11T06:12:01Z | 2026-11-11T06:13:10Z | 59.99 | `Ran 13 tests in 62.808s` | `OK` | 0 |
| py312 | `test_capability_ledger` | 2026-11-11T06:13:10Z | 2026-11-11T06:13:21Z | 60.86 | `Ran 3 tests in 2.477s` | `OK` | 0 |
| py312 | `test_check_record` | 2026-11-11T06:13:21Z | 2026-11-11T06:13:27Z | 59.79 | `Ran 2 tests in 0.739s` | `OK` | 0 |
| py312 | `test_archmap` | 2026-11-11T06:13:27Z | 2026-11-11T06:13:53Z | 58.29 | `Ran 13 tests in 20.787s` | `OK` | 0 |
| py312 | `test_suite_integrity` | 2026-11-11T06:13:53Z | 2026-11-11T06:16:51Z | 58.84 | `Ran 6 tests in 175.657s` | `OK` | 0 |
| py312 | `test_stranger` | 2026-11-11T06:16:51Z | 2026-11-11T06:17:17Z | 66.12 | `Ran 34 tests in 22.828s` | `OK` | 0 |
| py312 | `test_tenancy_guard` | 2026-11-11T06:17:18Z | 2026-11-11T06:18:57Z | 67.54 | `Ran 11 tests in 95.402s` | `OK` | 0 |
| py312 | `test_session_tool.TestNothingDependsOnThisMachine` | 2026-11-11T06:18:57Z | 2026-11-11T06:19:03Z | 71.20 | `Ran 2 tests in 0.333s` | `OK` | 0 |
| py312 | `test_gate_shards.test_the_partition_is_DETERMINISTIC_and_covers_the_REAL_suite` | 2026-11-11T06:19:04Z | 2026-11-11T06:19:09Z | 70.62 | `Ran 1 test in 2.558s` | `OK` | 0 |
| py312 | `test_corpus.test_the_STALE_REFUSAL_IS_GONE_FROM_THE_WHOLE_TREE, test_corpus.test_the_STRUCTURAL_prompt_shape_can_never_become_the_LIVE_one` | 2026-11-11T06:19:09Z | 2026-11-11T06:19:15Z | 70.25 | `Ran 2 tests in 2.463s` | `OK` | 0 |
| py312 | `test_human_act_actor.test_EVERY_production_HUMAN_ACTOR_site_is_CLASSIFIED` | 2026-11-11T06:19:15Z | 2026-11-11T06:20:44Z | 69.03 | `Ran 1 test in 86.288s` | `OK` | 0 |
| py312 | `test_intake_interstitial.test_EVERY_production_breaker_construction_uses_THE_ONE_KEY` | 2026-11-11T06:20:44Z | 2026-11-11T06:22:08Z | 76.63 | `Ran 1 test in 81.111s` | `OK` | 0 |
| py312 | `test_pipeline.test_NO_SEND_PATH_MAY_CONSUME_the_drafted_question, test_pipeline.test_every_production_caller_carries_a_breaker_the_surface_reads` | 2026-11-11T06:22:08Z | 2026-11-11T06:24:23Z | 78.51 | `Ran 2 tests in 130.792s` | `OK` | 0 |
| py312 | `test_reason_visible.test_no_module_gates_emptiness_on_strip` | 2026-11-11T06:24:23Z | 2026-11-11T06:24:28Z | 68.26 | `Ran 1 test in 0.840s` | `OK` | 0 |
| py312 | `test_workorder.test_the_SHIELD_is_DERIVED_from_the_dataclass_not_ENUMERATED` | 2026-11-11T06:24:29Z | 2026-11-11T06:25:36Z | 66.72 | `Ran 1 test in 65.275s` | `OK` | 0 |
| py312 | `test_console.test_the_EXISTENCE_SCOPING_debt_has_a_tripwire` | 2026-11-11T06:25:36Z | 2026-11-11T06:26:49Z | 54.43 | `Ran 1 test in 68.320s` | `OK` | 0 |
| py312 | `test_notice_templates.OnlyReader` | 2026-11-11T06:26:49Z | 2026-11-11T06:26:55Z | 51.07 | `Ran 2 tests in 0.075s` | `OK` | 0 |
| py312 | `test_landing_engine` | 2026-11-11T06:26:55Z | 2026-11-11T06:40:08Z | 51.19 | `Ran 134 tests in 791.841s` | `OK` | 0 |
| mac314 | `test_landing_engine` | 2026-11-11T06:40:08Z | 2026-11-11T06:52:08Z | 38.21 | `Ran 134 tests in 716.027s` | `OK` | 0 |
| mac314 | `test_pii` | 2026-11-11T06:52:26Z | 2026-11-11T06:53:17Z | 18.76 | `Ran 18 tests in 46.963s` | `OK` | 0 |

- The fifth row is not a red of the code: the 3.14 child could not import its database driver under `-s` (section 11, slips). The one re-run, after the runner dropped `-s`, is the last row: `Ran 18 tests in 46.963s` / `OK`. No module was red, so no comparison at M was owed.
- Rows up to `test_suite_integrity` ran with `-E -s -B`, the rest with `-E -B` (the runner changed at 06:15:14Z, before `test_stranger` started).
- No log holds a `FAIL:` or `ERROR:` line except the fifth row's; none holds a `skipped=` count. MT's porcelain stayed `0`. Containers named for 8137 after the runs: `0`.
- Not run, and why: `test_gate_shards` whole (its other tests spawn the sharder, an oracle-shaped process on this host; its partition test, whose walk reaches the new module, ran); `test_confession` whole (the two cited ids ran); `test_corpus`, `test_human_act_actor`, `test_intake_interstitial`, `test_pipeline`, `test_reason_visible`, `test_workorder`, `test_console`, `test_notice_templates` and `test_session_tool` whole (database-heavy or long; their walking tests ran by id, A58.2 leaves full suites to CI); the modules walking other roots (section 7's list). `python3 -B tools/archmap.py --check` in MT: section 5.

## 8. Item 7: the sweep

Read at NEWHEAD and against M; nothing edited.
- **Item 4d whole** (`:251-269`): every clause true at B and M by section 2's reading and the cites; after the cut no clause says who is told or that anyone is paged. **§4's other sentences**: the opening (`:208-212`), the line naming the commit (`:214`), 4a, 4b, 4c, 4e, 4f, the closing (`:289-290`): unchanged bytes, and nothing main moved since B makes one false (4d's four content files are byte-equal B→M; main's `0134` adds a page delivery for page rows, and 4f's handoff organ still refuses at M, as 8127 measured). Each item's `*Reports:*` line names the two INV- saves, which stay in `not_carried` by root's ruling: the names are true of the record folder, and the saves do not enter main with this landing (For root, (4)).
- **The Gate A line** (`infra/README.md:108`, 200 characters), **the two pointing lines** (`infra/README.md:107`, `exchange/ACTIVATION_SHEET.md:382`): blobs unchanged; each still true.
- **The register entry** (HEAD1 = NEWHEAD `exchange/CHECKER_CHANGES.md:3335-3353`): :3340's key list is the module's; :3341-3343 describe the checklist and the lines truly; :3345 says 4d adds what a forged STOP, START or inbound text reaches: still true; the ceilings :3347-3350 true; the revert :3351 in the reviewed-reversal form. Nothing in it carried the cut words.
- **The manifest**: `[unit].title` (:14), `[basis].gloss` (:40) and the four cites' `what` lines (:48, :54, :60, :66), `[substance]` (:84-103) and the comments (:1-10, :21, :26-27): none describes the cut clause, none states main's state; the comment's save-name rule (:6-7) is the rule my saves follow.
- **The module's docstring** (:1-10): presence only, no tick: true.
- **Cites** (ev/cites.txt; 8115's program copied): at HEAD1 `cites 35; checks at B and M 70; FAIL 0`, `item 4d named-content cites found in the text: 9 of 9`; at NEWHEAD the same two lines, and `infra/README.md:108 names labels ['4a', '4c', '4d']; each an item of section 4: True`. The cut removed no cite.
- **Found false about behaviour, data or safety: none.**
- **The range screen's two PRIOR rows** that 8115 and 8121 placed at `:258` and `:263`: after the cut the range screen over B..NEWHEAD reads `WIRE_GATE_CHECKLIST.md:258` PRIOR (length 32) and `:263` PRIOR (length 27), as before; over HEAD1..NEWHEAD only `:263` (length 27, PRIOR), since line 263 is the one line the cut changed that holds a row; line 262 holds none.

## 9. Item 8: scans and screens (counts and locations only)

Root's tools run in place: push_scan.py `9e80d041a1f4b4c9…`, wall_paths.py `ec76e45ba034bf66…`, person_terms.py `2187bec73edf7ae0…`, r241_screen.py `e712834801a0dfbe…` (each re-hashed equal to the brief's full digest at my start).

- **HEAD0..NEWHEAD, the range root pushes** (ev/scans.txt, `scripts/scans_8137.sh`): `push set 45bd743be..88aba065b: 28 objects {'commit': 5, 'tree': 16, 'blob': 7}; commits 5` / `walled paths: 0` / `hits by class: {'hold-close-or-vault-name': 2, 'person-data:email': 5}`, push_scan exit 0; `wall paths: 0 of 5 changed paths; control-character paths: 0`, exit 0; `person terms: NEW 0, INHERITED 0, over 28 new object(s) of 45bd743be..88aba065b`, exit 0. Both hold-close rows at `WIRE_GATE_CHECKLIST.md:31`, in the range's two checklist blobs, each `line 31 == B line 31: True (length 69)`; the five email rows are one per commit message, each `message lines with an address 1; of them the Co-Authored-By trailer 1`.
- **B..NEWHEAD** (the merge base): `push set 51288eb0f..88aba065b: 73 objects {'commit': 11, 'tree': 41, 'blob': 21}; commits 11` / `walled paths: 0` / `hits by class: {'hold-close-or-vault-name': 5, 'person-data:email': 11}`, exit 0; `wall paths: 0 of 7 changed paths; control-character paths: 0`, exit 0; `person terms: NEW 0, INHERITED 0, over 73 new object(s) of 51288eb0f..88aba065b`, exit 0; every hold-close row at `:31` in five blobs, each equal to B's line 31; the eleven addresses each the Co-Authored-By trailer.
- **HEAD1..NEWHEAD**: `push set 5deaa80b8..88aba065b: 9 objects {'commit': 2, 'tree': 5, 'blob': 2}; commits 2`, `walled paths: 0`, `{'hold-close-or-vault-name': 1, 'person-data:email': 2}` (`:31` equal to B's; both addresses trailers); `wall paths: 0 of 2 changed paths; control-character paths: 0`; `person terms: NEW 0, INHERITED 0, over 9 new object(s)`; each exit 0.
- **Control** (ev/wall-control.txt): a throwaway commit in a scratch clone adding one fictional line under a walled folder → `wall paths: 1 of 1 changed paths; control-character paths: 0 [<the planted path>]`, `wall_paths exit=1`; `scratch clone removed: yes`.
- **u0** (ev/check-landing.txt): B..NEWHEAD `added lines 301 | added lines whose text begins with a plus sign 0 | quoted header path lines 0 | diff --git lines 7`; HEAD1..NEWHEAD `added lines 7 | … plus sign 0 | quoted header path lines 0 | diff --git lines 2`.
- **check_landing** `--base B --head NEWHEAD` (ev/check-landing.txt), under NEWHEAD's checker (S/headtree) and main's (S/mtree), each on 3.12 and 3.14: `• sealed set: ✓ none of the 12 sealed paths touched, no never-open lane touched`; `• append-only: ✓ 2 path(s) checked; 2 standing, …`; `• trailers: ✗ REFUSED 11 commit(s)` (each `no landing-basis trailer`; check 3, KNOWN-ROOT on a maker head); `• digests: ✓ 0 claim(s) added, 0 checkable against the tree`; `• person-data: ✓ clean over 301 added line(s) in 7 file(s)`; under main's checker also `• T3 trail: ✓ no governed path touched, and exchange/T3_TRAIL.md exists at neither end, so there is nothing to hold`; `check_landing: ✗ REFUSED — check(s) 3`, `exit=1`, in all four. Every other check ✓.
- **The ruling-241 screen, for root's wording ledger** (cwd W/8137/screen): `--textfile` over commit (a)'s message, screened before that commit → `FAILING HITS: 0 | by class: {} | T1 0 T2 0 | messages 0`, exit 0 (ev/r241-msg-a.txt); over commit (b)'s → the same, exit 0 (ev/r241-msg-b.txt); range B..NEWHEAD → `T1 lines 99 messages 11  T2 added non-empty lines 260`, `FAILING HITS: 5 | by class: {'PRIOR': 5} | T1 0 T2 5 | messages 11`, exit 0, rows `go-live-gate-docs.toml:42` (15), `WIRE_GATE_CHECKLIST.md:219` (31), `:220` (31), `:258` (32), `:263` (27), all PRIOR; range HEAD1..NEWHEAD → `T1 lines 12 messages 2  T2 added non-empty lines 7`, `FAILING HITS: 1 | by class: {'PRIOR': 1}`, the row `:263` (27), exit 0. No NEW row on a message I wrote.
- **person_terms.py `--file`** over my two messages (ev/person-terms-msgs.txt): `person terms: NEW 0 in 2 file(s)`, exit 0; over this file, in the final step before its save is made (evidence/final-dries.txt), and over each draft of it (ev/lane-trial-2.txt to -5.txt, each `person terms: NEW 0 in 1 file(s)`).

## 10. Self-check

- A cut that added a byte, reflowed a line or kept a doubled space: none (section 2, by program).
- A byte of the three documents, the register, the witness or the map moved: none (blob-equal HEAD1 → NEWHEAD, section 1); the checklist moved only at :262-263.
- A manifest key or comment outside `[records]` moved: none (`outside records: []`; comment lines in the diff `0`).
- A cite added: none (35 before and after).
- A save not byte-equal to its report: none (`SAVES 10 FAIL 0`; the seven of W/8115/saves `cmp` equal).
- A save header in a date form: none (every first line the unit form).
- A glob file unnamed: none (`unnamed []`).
- A row's `last` not its save's last line: none (records check (c)).
- A decisions row naming a non-door: there are no decisions rows.
- A dry over a draft save presented as final: the draft dries are labelled DRAFT; the final pair is in COMPLETION.json and evidence/final-dries.txt.
- A both-sides path with no row: none (two, each with its row).
- A hand sentence asserting main's state: none written; the commit messages and the records reasons name no state of main.
- A module list copied rather than searched: searched (section 7).
- A whole run claimed from a log without its `Ran` line: none; every row carries its `Ran` and result lines.
- A ruling's words or a failing span printed into a file: none; screen rows by position and length only.
- The person-terms pattern copied anywhere: no.
- Every item of §4 still `[ ]`: `6` and `0`.
- Member-facing words written: none.

## 11. Programs, reads, waits, slips

**Programs** (W/8137/scripts; each copy's first line names its source and the source's sha256; every change is in scripts/SOURCES.txt). Copied: `run1b`, `driver2`, `controls`, `cites`, `standin`, `sii`, `w2` (8115's), `handfed` (8085's, via 8115), `myctl`, `worddiff`, `guard` (8121's), `history`, `mksaves`, `savecheck`, `lane` (8080's), `records` and `item3` (8117's; `records` is W/8100's), `paths` (8117's), `addr`, `u0`, `incwd` (8105's). My own: `cut_8137.py`, `item1_8137.py`, `item2_8137.py`, `copy_8137.py`, `ids_8137.py`, `reasons_8137.py`, `records_write_8137.py`, `laneall_8137.sh`, `mt_8137.sh`, `scans_8137.sh`, `drylines_8137.sh`, `rows_8137.py`. Not copied: `hunks_8115.py`, `twocounts_8085.py`, `carrycheck_8085.py` (item1's program and u0 cover the cut's shape and the two counts; the lane test runs `carry.report` and `carry.guard`), `tokens4d_8121.py` and `cl_8121.py` (cites and a direct run), `waits_8121.py` (no wait), 8080's `final_dries`, `completion` (drylines and a completion step of my own). The runner's changes beyond the worker id: the launch cap and DRAIN stop, the status by `wait`, several ids in one process, and the interpreter flags (below).

**Reads.** Whole: NOTES; DECISIONS §1 entries of 2026-11-11 11:19, 11:09 (item (e) and the rest), 11:00 (A59), 04:05, 01:27 and 01:01 IST, and of 2026-11-10 16:20, 16:06, 15:50, 13:40 (A58), 13:37 (A57) and 13:35 (A56) IST; the brief; W/8127, W/8115 and W/8117 FINAL.md; W/8121 FINAL.md to its slips. In part: W/8128 FINAL.md (its BLOCKING, ledger rows and advisories); W/8110, W/8111, W/8095, W/8085, W/8083 and W/8082 by their headings, last lines and digests (the history table); W/8115/BRIEF.md and W/8117/BRIEF.md not opened beyond what 8115's and 8117's reports state of them. The DECISIONS entries between 2026-11-10 16:20 and 2026-11-11 01:01 IST other than those named were not read whole; I searched them for the unit's names. Nothing I built rests on the unread parts, but the brief asked for whole reads (slip).

**Gate waits.** STREAMS/GATE-ACTIVE was absent at every check (the runner checks it before each module and every 5 s during one; evidence/gate-waits.txt was never written: no wait). Load waits under the launch cap (runs/load-waits.txt): none; the one-minute load read 18.76 to 78.51 at the starts. Total gate wait 0; my stops are unmoved: mandatory 10:49:02Z, hard 10:59:02Z.

**Slips, disclosed.**
- One read used `$N:tools/…` unbraced; zsh's `:t` modifier ate it and git refused; re-run braced (ev/base.txt holds both).
- My first scan command fed a range variable that zsh does not split, so every tool refused for too few arguments; void, re-run by `scans_8137.sh` (ev/scans.txt holds the note).
- The first wall-check control took its status through a pipe under zsh, which printed no status; void, re-run with the status taken directly (ev/wall-control.txt).
- One command began `cd /;` before the lane test (a `cd` in a chain); it wrote nothing outside my folders.
- The brief's interpreter flags: my runner first ran children with `-E -s -B`. Under `-s` the 3.14 interpreter loses its user site-packages, where its database driver is installed, so `test_pii` on 3.14 failed at import (`ModuleNotFoundError`, `FAILED (errors=1)`, 06:11:56Z); from 06:15:14Z the runner uses `-E -B` and no `-s` (the 3.12 venv reads no user site either way). The witness rows on both interpreters ran under `-E -s` (they import no driver). `test_pii` on 3.14 was run again: section 7.
- Evidence sits in two folders, W/8137/ev (my captures) and W/8137/evidence (the runner's gate-wait file and the dries' masked outputs), because the copied runner and w2 write there.
- The item3 program prints its first range as `HEAD0 -> NEWHEAD`; its first argument was HEAD1.
- No search printed a line from a walled path. I opened no vault path, no `.env`, no founder-ruling file. I quote no line of the checklist beyond the four words door 8127 named, and no part of a ruling.

## 12. What the brief asked that I did not do, and what is not established

- No push and no pull request (root's); no copy of the saves into REC (root's); no registration.
- `test_gate_shards` whole and `test_confession` whole: not run (the one partition test and the two cited ids ran).
- Clean-up, after the final dries (COMPLETION.json records it): the worktrees S/headtree, S/btree and S/mtree removed through C, and S (stand-ins, MT, the hand, scratch) deleted; C stays, it holds NEWHEAD. No container was made under my name.
- The trial lane tests over drafts of this file found new runs in my own sentences four times (ev/lane-trial-1.txt to -4.txt); I re-worded those sentences (my words only) until the screen read `NEW` 0 (ev/lane-trial-5.txt).
- Not established: that CI's Linux 3.12 passes (macOS 3.12 venv only); the real landing commit (no `run`); whether the carried and held reports pass the CI records check; what a later main does to the base (root's dry on the day of landing is the measure).

## For root

1. **Saves for REC** (W/8137/saves → exchange/session-2026-10-11-claude/; REC held no GO-LIVE name at my reading, `REC GO-LIVE names 0`; all eleven must stand in the hand, since `check` reads each; bytes and sha256 also in COMPLETION.json):
   - `INV-GO-LIVE-GATE-DOCS-8082.md`, 46735, `8a91456b376eae77c35866de5b1777e6fcf617dbf1385c19837bd84bb5f5f07d` (not carried)
   - `INV-GO-LIVE-GATE-DOCS-8083.md`, 29843, `1887d59842bd1fddcf0c25b8993c20c5f0f4a6be29072641d20dcb3a2d9e1984` (not carried)
   - `M-GO-LIVE-GATE-DOCS-8085-report.md`, 41858, `bd60ad4372ed07934f912d1f8dc42cbbd5e0bb0350802ebc96e2fa067b3ba8ce` (lane)
   - `DOOR-GO-LIVE-GATE-DOCS-precheck-8095.md`, 43979, `f3b4031f0ba53055cf76ee3aad3e5009f73c298dd11153e5b0d0f9e13ca6b028` (not carried)
   - `DOOR-GO-LIVE-GATE-DOCS-ordinary-8110.md`, 32915, `444aa3175fffbc3390742ed0c6646be5c4c84fef3a8ac54ff3a4248f1603ee9d` (lane, REFUSED)
   - `DOOR-GO-LIVE-GATE-DOCS-bypass-8111.md`, 42241, `1b9d6e318b478c4a3bc719a4cf1bc02db8272cf5d1183d3267806b382348035a` (not carried)
   - `M-GO-LIVE-GATE-DOCS-r2-8115-report.md`, 42457, `a09412094498800520a629fe9c443c60f63e5927f0dab34b72997288d1718e7a` (not carried)
   - `DOOR-GO-LIVE-GATE-DOCS-precheck-r2-8121.md`, 46505, `278a714bd10719486658f2c2bd038d841f65d08a0f9202a8ce31204b14831fd7` (not carried)
   - `DOOR-GO-LIVE-GATE-DOCS-bypass-r2-8128.md`, 42355, `51d41b1e3d40f640f2d9e4e984486cb16b52909176276f2beeada3c70034629f` (not carried)
   - `DOOR-GO-LIVE-GATE-DOCS-ordinary-r2-8127.md`, 31301, `1393e9baf726bc5a3ac908cdba9b21ae9cf2ccdd18eaaf858a88b198c1f7e68b` (lane, REFUSED)
   - `M-GO-LIVE-GATE-DOCS-r3-8137-report.md`, this report's save (the final maker), made after this file's last byte: COMPLETION.json only.
2. **KEEP-BRANCH**: `claude/go-live-gate-docs-8085` at `88aba065b9deefafb233bb65dfb3d25c9c88946e`, in C only, a fast-forward of origin's HEAD0 and of HEAD1. The range you push is `45bd743be..88aba065b`; its three scan lines: `walled paths: 0` (push_scan, with `hits by class: {'hold-close-or-vault-name': 2, 'person-data:email': 5}`, each hold-close row on B's line 31 and each address a trailer); `wall paths: 0 of 5 changed paths; control-character paths: 0`; `person terms: NEW 0, INHERITED 0, over 28 new object(s) of 45bd743be..88aba065b`. And `claude/bae-prep-8041` (`3a0ef8e54`), kept by your ruling.
3. **Where the done bar would carry the owed safety item** (by my reading of §4 at NEWHEAD; nothing written in the tree). It is not a signature matter: a real STOP withholds a confession as a forged one does, so it is not a clause of 4d. It is a property that must hold before real use, of the same kind as 4b (a notice that ends with no human act), so it would stand as a new labelled item after 4f, `4g`. Texts that would then move: the bar's opening sentence (`:210`, `4a–4f`) and the line naming the commit (`:214`, `4a–4f`); the witness's `ITEMS` table (a `4g` key and its words), `test_the_bars_opening_sentence_names_the_six` (its `4a–4f` string and its name), the docstring's "six" (:1), and the controls (a seventh item control); the register entry (`:3335` heading's "six items", `:3340` key list, `:3341` "six unchecked items", `:3345` why, `:3347` "the six items", `:3351` revert's "the six items"); the manifest's `title` ("six items") and `what_it_is` ("six unchecked items"), `what_it_does_not_do` ("none of the six", "the six are listed"), and `checker_moves` if the witness changes. The Gate A line binds before an outside-reachable host serves fictional data; a withheld confession reaching no one harms a real member, so by my reading the item binds before real use (the pointing lines, which name every item of §4 without counting) and not at Gate A; the Gate A line would not move.
4. **Where my method chose between readings:**
   - Save names: the lead's, which the manifest's rule and `door_of` both read as writer and round; 8083's header role `door`, as W/8115/saves give it.
   - The `why` of the four you ruled on: the 83-character reason, unaltered (section 4 gives why each shorter one fails); if you read the 65-character one ("its prose shares runs with the founder's rulings under the screen") as true and shorter, the four rows change their `why` only; it is equally true of the three carried saves.
   - 8121 and 8128 take the same reason; 8115's save, held on its leading-tilde lines alone, takes web-cure's 105-character reason. 8082, 8083 and 8121 also hold one leading-tilde line each, which their reason does not name.
   - 8110's and 8127's saves are both in `lane` with `last = "REFUSED"`: the lane test admits each.
   - The two INV- saves stay held while each item's `*Reports:*` line names them: true of the record folder, not of main after the landing.
   - No control was re-pointed beyond the worker id.
   - The runner's interpreter flags (section 11).
5. **Wording-ledger list** (to list, not to act on): the range screen's five PRIOR rows over B..NEWHEAD (`go-live-gate-docs.toml:42`, 15; `WIRE_GATE_CHECKLIST.md:219`, 31; `:220`, 31; `:258`, 32; `:263`, 27); door 8127's A1 (the opener's line would be the stronger cite) and A3 / door 8128's A4 (the `confession.py` key is a substring of `test_confession.py`); 8128's A2 ("closed" undefined in the three documents), A5 (two Gate A shapes pass with no ceiling naming them), A6 (the runway's summary at `infra/README.md:114-115`, main's words); `[basis].session` names round 1's session.
6. **Stops**: none. Every witness green, every control red where it should be, the draft dries exit 0 on both stand-ins (the final pair is in COMPLETION.json), no both-sides path without a row, no false sentence found, person terms `NEW 0` on every range, save and message measured.

COMPLETE
