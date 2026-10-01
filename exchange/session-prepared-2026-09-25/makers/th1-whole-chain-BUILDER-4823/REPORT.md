*Saved by the orchestrator from maker 4823's own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 1 of 1 in that transcript.*

# MAKER 4823 — TH-1-B, the BUILDER of the whole-campus proof (returned as text; the harness refuses report files)

**A BOUND FILE CHANGED: `verifier/verify_libration_export.py`** (one of the fourteen in `tools/stranger_sources.json`). The refusal was recorded first, at 07:58:44 IST. The commit came at 08:00:29 IST and quotes the refusal in its body. I did not edit `tools/stranger_sources.json`. A second door, charged only with ruling 123's question, is owed on this.

## Summary
- **Branch and worktree.** Branch `claude/th1-whole-chain-build-4823` in worktree `~/Work/.libration-platform-worktrees/th1-whole-chain-build-4823`, built on maker 4809's `a653b705ee4bf473d11cfef5eea72fb7252918c8`. **Not pushed** (local branch in W2's object store, as briefed).
- **Commits, oldest first:**
  1. `ba7649b4d4d09c90fec0c5a26c765956d3425c72` feat: a stamp over the campus chain's head covers the record with no card, and the in-tree verifier reads it (TH-1)
  2. `e97bb771ce45b0c16ea3bdd9847a56a7f2298a93` verifiers: the published CLI reads a stamp over the campus chain's head, in the in-tree verifier's words (TH-1; a bound file, ruling 123)
  3. `513fa3c771f7c4750f5188fa1f763b17d77602d3` docs: the export format and the verifier's README say what a stamp over the chain's head covers and what it does not prove (TH-1)
  4. `9d638b725a03fa8496fb0337793ee47b2554cc38` test: the migration census's two anchors move with the chain's head — ALWAYS 106 → 107, ENABLE RLS 64 → 65 (TH-1; an instrument change, ruling 64 with 89)
  5. `afe2da628176a1cebcf4ce0504bd7b94221a8e3f` test: the tenancy census moves with the chain's head — governed edges 53 → 54, internal RI triggers 456 → 464 (…)
  6. `6bac9601ddd88ba816b5f13890ff550d97588551` test: the access matrix's surface count moves with the chain's head — 85 → 86 (…)
  7. `f336af94ed9abf8a34361a951edf135ff3edaac1` test: the immutable-at-rest class names the chain's head — INSERT_ONLY_TABLES gains spine.chain_checkpoints, 23 → 24 (…)
  8. `91c272b56a27529349a9ccd8c0c052d238949691` chore: ARCHITECTURE_MAP.md regenerated
  9. `8db17903fcee66f1b37e7ba0b710ea7d09a39242` docs: the chain step's condition names its second measured ceiling — the stamps are read by a sequential scan (TH-1). This one is words only.
- **Tip:** `8db17903fcee66f1b37e7ba0b710ea7d09a39242`, tree `1fe6370dba76d7b6f50f180c637d0a2dcbc0892e`.
- **What it now does:**
  - When a folded record with no card lies above every stamp, the worker's chain organ stamps the campus chain's head into the new `spine.chain_checkpoints`.
  - The route export carries those stamps as `chain_checkpoints[]`.
  - Both verifiers cover a card-free event at or below the highest stamp that verifies. Maker 4809's 16 witnesses are green.

## Basis
- **Base and worktree.**
  - The worktree was made with `git -C "<W2>" worktree add -b claude/th1-whole-chain-build-4823 … a653b705…`; output: `HEAD is now at a653b705e chore: ARCHITECTURE_MAP.md regenerated`.
  - `shasum -a 256`: the CLI is `c612822961be3a03…` and the witness file `03164beb606076d8…`, both as briefed.
  - The base is `main` `e1273607`, plus the held fix `47d88b78` (cherry-pick of `1496ba3c`), plus the witnesses `4bdac91d`, plus the map `a653b705`.
- **Every run is rooted in my worktree.** Each log prints `root: …/th1-whole-chain-build-4823/packages/spine/__init__.py 3.14.3`.
- **Read whole:** both briefs; the plan (C `…/investigations/th1-whole-campus-proof-PLAN-INV-4753/PLAN.md`); door 4760's report; maker 4809's brief and report; the witness module; THE_HANDOFF §8 with its index; TESTING_DOCTRINE; rulings 123, 139, 158, 162 and 191 in C; the verifiers, `export.py`, `anchor.py`, and `worker.py` `_seal`/`_terminal`/`beat`.
- **Read in part only:** the held-fix doors' reports 4755 and 4773. I read the held commit's own message and hunks instead. I did not open `<S>/4809/proto/` or `<S>/4760/`.
- **Facts in the briefs or the plan that the bytes contradict:**
  1. **Brief A7, "the terminal counts only rows whose head_hash equals…".** Door 4760's A7 puts that count in the producer's condition, which a stray row silences. I built it there, in `_uncovered_card_free`'s join. The terminal's half is "holds carry chain lines", also built.
  2. **Plan §8 item 4 (the expected refusal names the CLI).** At this base, `check_source()` names `packages/spine/tests/test_third_party_verifier.py` first. The contract is already stale there for the held fix's own move (contract `823143676d9b6059`, file `4898fc2db945da74`), and `check_source` stops at the first mismatch. The CLI is named only under the contract as the held fix's landing would re-bind it, which I built in scratch (see Instruments).
  3. **Brief, "door 4760's A8 measured 0.03/0.29/1.50/5.97 s for the first option".** Those are verifier wall times at 1/10/50/200 chain rows, not EXPLAINs of `_uncovered_card_free`. I measured both (see Runs).
  4. **Standing brief vs unit brief on trailers.** The standing brief asks for two `Co-Authored-By` lines; the unit brief gives one. The unit brief governs.
  5. **Plan §1, "TH-1 takes no locks".** Inexact, as A13 says. Corrected in `_seal`'s header and in `checkpoint_chain`'s docstring.
  6. **Plan §4's held-unit table is wrong** (A11). The table from the bytes of `47d88b78`:

     | File | Held-fix hunks | TH-1's regions |
     |---|---|---|
     | `export.py` | `@@ -149,2 +149,4` (read_export "Raises" sentence) | header "NOT DONE", SERIALIZATION/ORDER, export_card tail, the read_export P-1b sentence and body tail |
     | `verify.py` | `@@ -423,2 +423,6` (head comments), `@@ -479 +483,3` (card sort) | module docstring, VerifyResult, new helpers, parse after the card rows, the walk, COVERAGE |
     | CLI | `@@ -477,2 +477,6`, `@@ -533 +537,3` | docstring, helpers, parse block, walk, COVERAGE |
     | `EXPORT_FORMAT.md` | `@@ -529,0 +530,19` — a mid-file insertion, not an append | opening, "## The file", COVERAGE amendment, end-of-file append |
     | the two test files | the held fix's | none |

  7. **Plan estimate of 45–75 s for the witness module.** Measured 26–43 s.

## What was built
Every file changed (`a653b705..8db17903`): lines added/removed, sha256 prefix at the tip, total lines.

| File | +/− | sha256 | lines | Plan section |
|---|---|---|---|---|
| `db/migrations/0129_the_chain_has_a_head.sql` (new) | 61/0 | `0d5f2cfd9ade82d1` | 61 | §1 store |
| `packages/spine/store/anchor.py` | 63/0 | `d691bf54f4a4141e` | 277 | §1 producer |
| `packages/spine/worker.py` | 114/10 | `bac0ee8f9fa1209e` | 2571 | §1 when; A7, A9, A12, A13 |
| `packages/spine/proof/export.py` | 44/8 | `399fa48122d05108` | 218 | §1 export; A6 |
| `packages/spine/proof/verify.py` | 160/9 | `55942ba50072182c` | 713 | §1 verifiers; A6, A8, A12 |
| `verifier/verify_libration_export.py` (BOUND) | 152/8 | `c472060cff050f11` | 810 | §1 verifiers; A1, A6, A8, A12 |
| `verifier/EXPORT_FORMAT.md` | 136/1 | `6e03da6fdb87ed32` | 740 | §3; A10 (i)–(v) |
| `verifier/README.md` | 22/0 | `c1ebfcc2bb16be5c` | 185 | §3 |
| `packages/spine/tests/test_governed_handoff.py` | 10/0 | `7be0eaaeda2132cc` | 3908 | §4 dated words |
| `packages/spine/tests/test_migrations.py` | 17/2 | `8daed705e3f781a6` | 1983 | §4 anchors |
| `packages/spine/tests/test_tenant_coherence.py` | 16/4 | `c40f95b83df9da3d` | 556 | §4 |
| `packages/spine/tests/test_access_matrix.py` | 8/2 | `3bbe8c1f82ea63e1` | 497 | §4 |
| `packages/spine/tests/test_schema_immutability.py` | 4/0 | `edabf3755daa9d3f` | 516 | §4 |
| `ARCHITECTURE_MAP.md` | 8/5 | `f154b6f735621a5c` | 1621 | map |

**Byte-unchanged since the base** (`git diff --quiet a653b705 HEAD` exit 0): `test_whole_chain_proof.py` (`03164beb606076d8`), `test_third_party_verifier.py` (`4898fc2db945da74`), `test_living_loop.py`, `test_proof_verify.py`, and `tools/stranger_sources.json`.

**The design, briefly:**
- **The migration.** As the plan's SQL, no GRANT, no index. Its header names lane S and the other units' 0129s.
- **The producer (`anchor.py`).** `CHAIN_TAG`, `chain_digest` (uses `uuid.UUID(t).bytes`) and `checkpoint_chain`: head read once before the sign, sign outside any transaction, one INSERT. It seals no event.
- **The worker.**
  - `_uncovered_card_free` counts only stored rows whose head is the chain's own (A7 join).
  - The chain step sits in `_seal` after the card loop, in its own `try`. `chain_head` appears in the report only when a row was written; a refusal reads `chain_head <sentence>`.
  - `_seal`'s header carries the failure table (including "card loop refused → no chain step this beat"), the FOR KEY SHARE sentence, and the stamp budget per worker process at the default `--interval`. No number for the ceiling; no ceiling is enforced in code.
  - `_terminal`: holds carry the campus's chain lines; its stale sentence is struck and dated; its ponytail gets a dated note; a comment says `card.proof_finalized.checkpoint_id` names a `spine.checkpoints` row (for AN-1).
- **The export.** `chain_checkpoints` with `seq_to <= the head read`, only when rows exist. `read_export` reads the key only when it is a list.
- **Both verifiers, the same rule restated, no shared code, no new CLI import:**
  - strict defect words, in W-11's exact order;
  - a non-array is `UNUSABLE: the bundle cannot be read (chain_checkpoints is not an array)`; the library parses it after the seq sort's try;
  - after the per-card loop, a walk from the highest head down that stops at the first verifying row (D-4's second option);
  - COVERAGE by index;
  - the floor fires only when neither a card nor the chain verified (D-2).

## The witnesses
- **Red first, re-shown at `a653b705`** (dirty 0): `Ran 16 tests in 24.558s` / `FAILED (failures=15)`, 0 ERROR, W-13 ok. The first assertions:
  - W-1: `AssertionError: 1 != 0 : RED [coverage]: event seq 1 rides under no verified checkpoint`
  - W-2: `AssertionError: {'resolved': 0, 'returned': 0, 'held': [{'card_id': '1[294 chars])'}]} != {'resolved': 1, 'returned': 0, 'held': []}`
  - W-3 … W-12, each: `AssertionError: Lists differ: ['card_merkle', 'checkpoints', 'events'] != ['card_merkle', 'chain_checkpoints', 'checkpoints', 'events']`
  - W-14: `AssertionError: None != 1`
  - W-15: `AssertionError: None != 'chain_head ValueError: the fictional stamp was lost after signing'`
  - W-16: `AssertionError: None != 2`
- **Green:**
  - at `91c272b5`: `Ran 16 tests in 41.322s` / `OK`;
  - at the tip `8db17903`: `Ran 16 tests in 26.181s` / `OK`.
  - The stamp counts per beat that the witnesses assert hold: F's beats report `chain_head` `[1, 3]`; W-13's authority signs `[1, 0]`; W-14's `[1, 0, 1]`.
- **σ, each applied uncommitted to my bytes at `91c272b5`** (driver `<S>/4823/sigma.py`; diffs in `<S>/4823/sigma/`). After each, every file was restored and asserted byte-equal to `git show HEAD:path`, and `git status --porcelain` was empty. Run 08:30:55–08:39:34 IST, `sigma.py exit: 0`. "Both" means one hunk in each verifier.

  | σ | Result |
  |---|---|
  | S01a: drop the export key | W-1 FAIL `1 != 0 : RED [coverage]: event seq 1 …` |
  | S01b: drop the chain step | W-1 FAIL, same |
  | S01c: CLI drops `i < covered_to` | W-1 FAIL `Tuples differ: (True, None) != (False, 'coverage')` |
  | S02: library drops it | W-2 FAIL, the terminal dict held |
  | S03: a missing key covers all (both) | W-3 FAIL `(0, 'GREEN…') != (1, 'RED [coverage]: event seq 1…')` |
  | S04: no `[chain]` line (both) | W-4 FAIL ×2 (middle and final legs) |
  | S05: no head-hash compare (both) | W-5 FAIL ×2 |
  | S06a: no tenant compare (both) | W-6 FAIL, `[chain]` not found |
  | S06b/S07a: chain token always passes (both) | W-6 and W-7 FAIL |
  | S07b: a failed card skipped (both) | W-7 FAIL `RED [coverage]: event seq 2…` ≠ `RED [timestamp]: card…` |
  | S08: CLI uses the first CA only | W-8 FAIL ×1 (order pinned-first, agreement) |
  | S09: any verified row covers all (both) | W-9 FAIL |
  | S10a: no length check (both) | W-10 FAIL at the huge leg only, `the library raised MemoryError: where the CLI said ''`; the gap leg stays green, doubly guarded (A2) |
  | S10b: no seq-list check (both) | W-10 FAIL at the duplicate leg |
  | S11a: no version check (both) | W-11 FAIL ×2 |
  | S11b: no non-array check (both) | W-11 FAIL ×3 |
  | S11c: no tenant_id UUID check (both; the plan's "any one defect check") | W-11 FAIL |
  | S11d: no 32-byte head check (both) | W-11 FAIL |
  | S12: the floor stays `if not verified` | W-12 FAIL |
  | S13a: exporter always emits the key | W-13 FAIL, `Lists differ` |
  | S13b: stamp whenever the head moves | W-13 FAIL, the chain dict gains `chain_head` |
  | S14: `>` → `>=` | W-14 FAIL `[1, 1, 2] != [1, None, 2]` |
  | S15: refusal swallowed | W-15 FAIL `None != 'chain_head ValueError: …'` |
  | S16: head read again after signing | W-16 FAIL `3 != 2` |

  - **24 σ in all:** the witness maker's 22 plus two of the plan's "any one defect check" (S11c, S11d).
  - **Where my results differ from 4809's:** S08 reddens W-8 once, where 4809 measured twice. Under the walk that stops, the foreign-first order verifies K3 and never examines K1.
- **Measured unwitnessed (they survive; disclosed, not hidden):**
  - U1, the A7 join's head-hash condition dropped: the witness module `Ran 16 tests in 25.874s` / `OK`.
  - U2, holds no longer carry chain lines: `Ran 16 tests in 26.237s` / `OK`.
  - No witness constructs a stray stored row or a coverage hold with a stamp. A witness for them is another agent's to write.
- **Extra parity check, no database** (`<S>/4823/defect_parity.py`): the CLI's `chain_row_defect` against the library's `_chain_defect` after `read_export`, over generated rows: `rows 255, mismatches 0`.

## Runs
Every module at `91c272b5`, one process each, HEAD `91c272b56a27…`, dirty 0 in all 31 logs, root as above. Summary line, then wall time:
- test_whole_chain_proof: `Ran 16 tests in 41.322s` OK, 43 s
- test_proof_verify: `Ran 20 tests in 28.072s` OK, 28 s
- test_third_party_verifier: `Ran 27 tests in 43.594s` OK, 44 s
- test_proof_export: `Ran 2 tests in 23.703s` OK, 24 s
- test_terminal_organ: `Ran 28 tests in 33.251s` OK, 34 s
- test_worker_seams: `Ran 19 tests in 118.277s` OK, 119 s
- test_living_loop: `Ran 20 tests in 42.731s` OK, 43 s
- test_governed_handoff: `Ran 91 tests in 663.652s` OK, 664 s
- test_journey_5_verifier_establishes: `Ran 1 test in 21.137s` OK, 22 s
- test_migrations: `Ran 10 tests in 0.445s` OK, 1 s
- test_tenant_coherence: `Ran 6 tests in 17.124s` OK, 17 s
- test_access_matrix: `Ran 6 tests in 17.930s` OK, 18 s
- test_schema_immutability: `Ran 5 tests in 18.428s` OK, 18 s
- test_rls_probe: `Ran 5 tests in 18.709s` OK, 19 s
- test_suite_integrity: `Ran 6 tests in 39.430s` OK, 40 s
- test_overlay_release: `Ran 11 tests in 37.985s` OK, 39 s
- journeys 1–4: `Ran 1 test in 23.844s` / `23.119s` / `30.496s` / `28.230s`, each OK
- test_process_export: `Ran 1 test in 20.195s` OK
- test_walk_join: `Ran 1 test in 18.258s` OK
- test_console_ledger: `Ran 9 tests in 18.876s` OK
- test_full_loop_rehearsal: `Ran 1 test in 19.276s` OK
- test_walked_reach: `Ran 7 tests in 21.118s` OK
- test_capability_ledger: `Ran 3 tests in 0.662s` OK
- **test_stranger: `Ran 34 tests in 1.609s` / `FAILED (errors=44)`, exit 1.** All 44 errors are `stranger_capture.Refused: source differs from reviewed contract: packages/spine/tests/test_third_party_verifier.py`. It is identical at the base: an export of `a653b705` gives `Ran 34 tests in 1.841s` / `FAILED (errors=44)` with the same refusal. Expected red until the re-bindings.
- test_fictional_register: `Ran 13 tests in 12.153s` OK
- test_pii: `Ran 14 tests in 17.052s` OK
- test_tenancy_guard: `Ran 11 tests in 17.984s` OK
- test_archmap: `Ran 13 tests in 5.500s` OK

**At the tip `8db17903` (one docstring paragraph since `91c272b5`):**
- test_whole_chain_proof: `Ran 16 tests in 26.181s` OK.
- test_tenancy_guard + test_archmap + test_terminal_organ: `Ran 52 tests in 44.323s` OK.
- `archmap --check` before the map commit: exit 1, `differs from regeneration at line 15` (495 vs 497 symbols). After: `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, exit 0, at `91c272b5` and at `8db17903`.
- **Partition** (`statespec_shards.discover`/`partition`/`check_complete` imported; `main()` never run): `154 modules`; `test_whole_chain_proof -> shard 2`; `moved vs without it: [('test_worker_seams', 2, 3), ('test_writer_order', 3, 4)]`; `check_complete: []`.
- **`check_landing --base e1273607 --head HEAD`:** exit 0, `check_landing: ✓ all five checks clean`. Sealed set ✓, append-only ✓, trailers ✓ on 12 commits, digests ✓ (0 claims), person-data ✓ over 1707 added lines in 17 files.

**Measurements** (scratch module `<S>/4823/measure/measure_th1.py`, `Ran 2 tests in 49.442s` OK):
- **EXPLAIN ANALYZE of `_uncovered_card_free`'s own SQL** (taken from its code constants):
  - At 1/10/50/200 ratifications, giving 1/19/99/399 card-free events: no stamp, Execution Time 0.034/0.045/0.040/0.054 ms; stamped at the head, 0.045/0.063/0.137/0.055 ms.
  - The plan is a Bitmap Index Scan on `events_tenant_id_seq_key` with `Filter: (card_id IS NULL)`, plus a **Seq Scan on chain_checkpoints**. That led to commit 9's ponytail.
  - A campus whose every event has a card reached only 1/2/20/20 events (the intake let no more fold), at 0.023–0.039 ms. Its full-scan case was not measured at scale.
- **Verifier wall time with N chain rows** (library / CLI):
  - All rows valid: about 0.05 s / 0.11–0.14 s at every N; the walk stops at the first row.
  - N−1 refused tokens above one valid row (the worst case): N=10 0.14/0.19 s; N=50 0.46/0.48 s; N=200 1.77/1.63 s.
  - Door 4760's figures for the first option (0.03/0.29/1.50/5.97 s) are its own measure on its own shape; they are not directly comparable.

## Instruments
**Each anchor move is its own commit.** The control: the unchanged test over the tip's tree, at `513fa3c7`, dirty 0: `Ran 27 tests in 78.721s` / `FAILED (failures=5)`, exactly these lines:

| Instrument | Old → new | Control red |
|---|---|---|
| test_migrations ALWAYS | 106 → 107 | line 1729, `AssertionError: 107 != 106 : the ENABLE ALWAYS TRIGGER anchor moved.` |
| test_migrations ENABLE RLS | 64 → 65 | line 1735, `AssertionError: 65 != 64 : …` (shown with only the ALWAYS anchor moved) |
| test_tenant_coherence governed FKs | 53 → 54 | line 284, `54 != 53` |
| test_tenant_coherence RI triggers | 456 → 464 | line 386, `464 != 456` |
| test_access_matrix surfaces | 85 → 86 | line 253, `86 != 85` |
| test_schema_immutability `INSERT_ONLY_TABLES` | 23 → 24 | line 301, `Lists differ: ['spine.chain_checkpoints'] != []` |

- **Base values:** the four census modules on an export of `a653b705`: `Ran 27 tests in 77.225s` / `OK`, so the pinned values hold there.
- **By the test's own rule:** without 0129, `base 128 106 64`; with it, `129 107 65`. Importing the new set gives `24 True`.
- **After the moves** (same bytes): `Ran 27 tests in 78.084s` / `OK`. All matched the plan's predictions.

**Draft register entry A (rulings 64 and 89):**
- **Title:** "TH-1 — the migration corpus's ALWAYS anchor 106 → 107 and RLS 64 → 65, the tenant-coherence census's governed foreign keys 53 → 54 and internal RI triggers 456 → 464, the access matrix 85 → 86, and INSERT_ONLY_TABLES 23 → 24, to spine.chain_checkpoints. Both verifiers' COVERAGE admits a card-free event at or below a verified chain stamp."
- **What changed:** commits 4–7 above (+17−2, +16−4, +8−2, +4−0) with dated prose, over migration 0129 (renumbered at integration).
- **Why:** one table, one ALWAYS trigger, one RLS table, two FKs (one governed, composite), one INSERT-only class member. The controls are above.
- **Commits:** carried from this branch.
- **Doors:** ordinary and bypass (to be named by the landing).
- **Disclosed ceilings:** an anchor counts statements, not their bodies. The A7 join and the holds' chain lines are unwitnessed (U1, U2 survive). The producer's three ponytails.
- **Revert:** the range newest first; never the instrument commits alone, because 0129 keeps the census red.
- **Digest:** the next digest after the landing.

**Draft register entry B (rulings 64, 89 and 123):** "the named replay's source contract re-binds the published CLI to TH-1's bytes."
- **What changed:** one digest, `verifier/verify_libration_export.py` → `c472060cff050f1116cc1c9623fbb370846d40ecb79da8f311773566ce05c2a6`. That is from `c612822961be…` once the held fix's re-binding lands, or from `main`'s `8efda8b7…`. The other 13 digests, `reviewed_base` and `required_ids` are unchanged.
- **Ruling 123's five conditions:**
  1. An ordinary door signs `e97bb771`'s bytes.
  2. A second door answers NO in writing.
  3. One digest moves.
  4. The refusal was recorded first:
     - `<S>/4823/logs/refusal-at-build.log` (07:58:44 IST): `check_source: Refused: source differs from reviewed contract: packages/spine/tests/test_third_party_verifier.py`. Its table shows `DIFFERS … test_third_party_verifier.py contract 823143676d9b6059 file 4898fc2db945da74` and `DIFFERS verifier/verify_libration_export.py contract 8efda8b728381e06 file c472060cff050f11`; the other twelve are EQUAL.
     - `refusal-rebound-build.log` (07:59:07 IST), under the held fix's re-binding built in scratch: `Refused: source differs from reviewed contract: verifier/verify_libration_export.py`. Over the base's CLI bytes the same scratch contract `PASSED`.
     - Commit `e97bb771` came at 08:00:29 IST and quotes these. Both were re-recorded at the tip, with the same lines.
  5. This entry, the revert and the digest.
- **Revert:** `git revert` of the re-binding first, then this range.

## Words and screens
- No operator, member, reporter or recipient sentence. No screen and no mark.
- The stranger's verdict lines are the plan's §3 grammar, which the witnesses fix: `anchored: chain seq 1..H of campus T at GENTIME (chain checkpoint K)`, `unverified: chain checkpoint K [chain|timestamp]`, `malformed: chain checkpoint row #I (checkpoint K) [field] defect`, and the UNUSABLE line.
- The `EXPORT_FORMAT.md` and `README.md` texts are mine, dated and appended; none is the founder's. No ruling is cited by number in landed text, only by date.

## Departures
- **The walk stops at the first verifying row** (D-4's second option, as adjudicated). Readable rows below it get no line; `EXPORT_FORMAT.md` says so.
- **The floor stays one line, with no chain lines.** When neither a card nor the chain verifies, the incumbent floor prints no chain lines, so a failing stamp on an all-card-free bundle reads only "no checkpoint verified". This keeps the incumbent words; named here.
- **`--explain` logs a chain line only when chain rows exist.**
- **Commit 9 follows the map commit.** Its measurement came after the map; the map is unchanged by it (`archmap --check` exit 0). History was not rewritten.
- **One line of `EXPORT_FORMAT.md` changed.** The opening line "…printed.) A" lost its trailing "A", which moved to the end of the inserted sentence; no word was dropped.
- **No index added**, neither the partial index on events nor one on `(tenant_id, seq_to)`: the plan's migration has none.
- **The ponytails I added**, each with its ceiling:
  1. a stored row whose head is the chain's but whose token does not verify silences the stamp; the upgrade verifies the stored maximum against the pin (it needs the pin in `_seal`);
  2. the per-beat scan of events above the head (a whole chain on a campus with no card-free record); the upgrade is a partial index `(tenant_id, seq) WHERE card_id IS NULL`;
  3. the sequential scan of `spine.chain_checkpoints`; the upgrade is an index on `(tenant_id, seq_to)`.

## For the ledger
- These are claims for the landing, not moves. Per plan §8 item 8, no ledger row changes state and AC-13 does not move on a prerequisite.
- After landing, W-1 and W-2 are candidates for E\* admission under ruling 159, by a dated append that a door checks.

## Could not verify
- Python 3.12 (CI's interpreter) and Linux OpenSSL: only 3.14.3 and OpenSSL 3.6.3 were run.
- The ESS-fallback path on chain tokens.
- The full oracle and `db/apply_harness.py` with 0129 (the never-line).
- The named replay (`tools/stranger.py`): not run.
- Two workers and a lost COMMIT acknowledgement: by reading only.
- The legacy-campus scan at scale (measured only to 20 events).
- `page.sent` and other page-lane card-free records: not driven by me.
- The cost in tokens of this unit: not measured by me. I spawned no agents.

## Closure
- **Worktree.** Clean at `8db17903`: `git status --porcelain` printed nothing. I also removed the ignored `__pycache__` directories my runs created; `--ignored` count is 0. Not pushed.
- **Container.** `spine-intake-test-pg-4823` is gone (`docker ps -a --filter …` counts 0); `db_util` removes it with `-v`. Four dangling volumes exist machine-wide, created 2026-09-12 and 2026-09-15; none is mine, and I touched none. I never touched `spine-scratch-pg` or any other container.
- **Scratch.** Only under `<S>/4823/`: `run.sh`, `all.sh`, `sigma.py`, `sigma/` (26 diffs and `ALL.out`), `logs/`, `measure/`, `refusal*.py`, `defect_parity.py`, `msg1–9.txt`, `numstat1–9.txt`, `instruments/`, `ignored.txt`. The base export and the scratch contract roots are removed.
- **Two slips, disclosed:**
  1. One read-only command ended `cd /tmp 2>/dev/null; true` after a `shasum` — a `cd` in a chain, errors-ledger E-3's class. It changed nothing.
  2. A `py_compile` check wrote `__pycache__` into the worktree; I removed it at once.
- **The harness refused nothing.** No walled path was opened; no gh, no network.
- **Revert (newest first):** `git -C ~/Work/.libration-platform-worktrees/th1-whole-chain-build-4823 revert --no-edit 8db17903 91c272b5 f336af94 6bac9601 afe2da62 9d638b72 513fa3c7 e97bb771 ba7649b4`. Revert the hand's re-binding commit before it, when one exists. No revert has been run.
- **Branch sha:** `8db17903fcee66f1b37e7ba0b710ea7d09a39242` (local, not pushed).
- **Clock** (`date`, local system clock, IST): started 2026-10-01 07:36:10, ended 08:43:55.
