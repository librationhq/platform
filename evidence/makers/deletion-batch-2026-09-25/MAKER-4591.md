*Landed copy: 1 address-shaped token(s) the person-data guard refuses (a vendor no-reply address, or a quoted decorator the guard reads as an address; never a person) are written as [an address-shaped token the person-data guard refuses, redacted]; fictional addresses at the registered example domains stay; 3 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

# MAKER REPORT — the front share's last thirteen probes · maker 4591

*Maker 4591 (Claude Opus 5.5). Brief: `scratchpad/briefs/batch-front-probe-MAKER-4591.md` (session `546409d0…`). I spawned no agents and delegated nothing. I opened no walled path: not `sheets/`, `exchange/founder-lane/`, `exchange/sealed-lane/`, `*DOSSIER*`, `crucible/ANSWERS*`, `.env`, nor the vault. I touched no sealed path and never touched main; I did not amend or force-push.*

*No product byte is in my commit. Every σ was applied to a product file only for a run and then reversed. The driver asserted the product file's sha256 and the tree's porcelain and dirty-file hashes equal around every σ, and all 39 σ applications (13 base, 13 E\*, 13 red-first) printed `True True`.*

*Container `spine-intake-test-pg-4591` (`SPINE_TEST_WORKER=4591`) was removed before and after every run. At the end, `docker ps -a --format '{{.Names}}' | grep -c spine-intake-test-pg-4591` → `0`.*

*My scratch is `/private/tmp/claude-501/-Users-<user>/383a960a-882e-476f-8d74-9d1f5fa3fb17/scratchpad/4591/`: a copy of maker 4575's, with its `runs/` and `rec/` renamed `runs-4575-copy/` and `rec-4575-copy/` so that my records are fresh. The original `…/4575/` is untouched.*

## 0. The tip and the commit
- **Built on:** `claude/batch-front-4575` = `199c7e0376772e370de63459f1f13bdcf6c702b8`, as the brief pins it. `git worktree add -b claude/batch-front-4591 ~/Work/.libration-platform-worktrees/batch-front-4591 199c7e03…` → `HEAD is now at 199c7e03 …`, rc 0. `96a6c051` is an ancestor (`merge-base --is-ancestor` rc 0).
- **origin/main:**
  - `23cf69b7aca77b11f783708acc23478ac482644e` at my first fetch (2026-09-25T23:53:19Z);
  - `ce2ecb52b3f73c8b036d821fa17c5795c1004e01` at my last fetch (2026-09-26T02:35:39Z).
  - The branch is not re-cut onto either; the brief did not ask for that.
- **The commit:** `353394b006d355a9f777d8439cdb0a570e742ec7`, subject `tests: the front share restores 12 more tests - the last 13 rows probed on E*, none named E* red (the share now removes 11)`.
- `git log --oneline -4`:
  ```
  353394b0 tests: the front share restores 12 more tests - the last 13 rows probed on E*, none named E* red (the share now removes 11)
  199c7e03 tests: the front share restores the tests that carried signal (door 4566 B1, B2, A2; 10 of the 23 probed)
  2b96f669 tests: the deletion batch, front share (G1) — 38 tests out, 6 folded into the full loop
  96a6c051 evidence: journey 2's door (4552), the maker's report, the J-2 ledger rows, the log line
  ```
- **Pushed:** `claude/batch-front-4591` = `353394b006d355a9f777d8439cdb0a570e742ec7`. After a fetch, `git rev-parse origin/claude/batch-front-4591` printed the same sha. `git status --porcelain` → 0 lines.
- **Revert:** `git revert 353394b006d355a9f777d8439cdb0a570e742ec7` returns the branch to `199c7e03`'s bytes.

### Files changed by `353394b0`
Numstat is `git diff --numstat 199c7e03 HEAD`, lines are `wc -l` at HEAD, and sha256 is the first 16 hex.

| file | +/− | lines | sha256 |
|---|---|---:|---|
| packages/spine/tests/test_pipeline.py | +23 −0 | 3001 | e2154dd9ec02e0b0 |
| packages/spine/tests/test_provider.py | +21 −0 | 520 | f33a2eb70f4db4f1 |
| packages/spine/tests/test_replay.py | +6 −0 | 300 | f8f0790a83118553 |
| packages/spine/tests/test_taxonomy.py | +6 −0 | 204 | 9369717ef364fd54 |
| packages/spine/tests/test_understand.py | +113 −0 | 1029 | bea007c5c0df8514 |

- Pure additions: +169 −0.
- `test_understand`, `test_taxonomy`, `test_provider` and `test_replay` are byte-equal to `96a6c051` again: `git diff 96a6c051 -- <file> | wc -l` → `0` for each of the four.
- `test_pipeline` still differs from `96a6c051` by exactly four deletions:
  - three folds (`all_eight_steps…`, `NON_STREAMING…`, `CLEANLY_understood…`);
  - `CLEAN_run_does_not_land…`, one of the three with E named (by elimination, §7).
- `git diff --name-only -- . ':!packages/spine/tests'` before the commit → 0 lines.
- **No helper or import had been removed with these twelve.** Maker 4555's diff for those modules deleted only the test functions (read with `git diff 96a6c051 199c7e03 -- <module>`), so there was nothing further to restore.
- **No fold-block marking was needed.** None of the thirteen rows is one of the six folds in `test_full_loop_rehearsal.py`, so that file is unchanged.

## 1. The method, and one choice made on the doctrine rather than the brief
- **The σ.** Maker 4575's `sigma/<row>.diff`, copied and unchanged; the diff sha256 values are in §2. Each diff is one `@@` hunk (`grep -c '^@@'` → 1) and passed `git apply --check`, rc 0, on my tree. None touches a sealed path. The files are `understand/pipeline.py`, `contracts.py`, `runs.py`, `taxonomy.py`, `provider.py` and `replay.py`; none is `understand/prompts.py`.
- **Base red, re-driven by me** (`probe.py tbase`, unchanged from 4575):
  - T's module was overlaid with its `96a6c051` bytes. The driver asserts the product bytes at `96a6c051` and HEAD are identical.
  - The σ was applied, T was run, and the σ was reversed.
  - T was then run again with no σ, and the overlay was restored with its hash checked.
  - All 13 rows are red under σ and `OK` without it.
- **E\*** (`probe.py estar`, 4575's form kept): the 26 E\* modules run in one process. "Named E\* red" counts only the 195 ids in `estar_ids_195.json` (doctrine §3b + §8.7 + §8.8).
- **Two additions to the driver, both in my scratch copy only:**
  - **(a) Structural reds counted as E\* red.** A head that is not a test method, such as `setUpClass` or a module import failure, now counts as E\* red, and `Ran N` is compared with the baseline's N. The old parse would have filed such a head under "other red" while the named tests under it silently never ran. It fired on no row: `structural: []` and `ran==base: (True, True)` on all 13.
  - **(b) The journey rehearsals.** The four present in this tree run as a second process under the same σ application. **Why:** doctrine §8.9, appended on origin/main at 2026-09-26 04:03 IST after the brief's §8.8 reference, admits the five journey rehearsals to E\* (E\* = 200). It says "a 'nothing caught' row is measured against E\* as it stands at the batch's landing."
  - `test_journey_4_maintainer_recovers.py` is not in this tree (it landed after `96a6c051`), so the fifth journey was **not measured** (§8).
  - The acts below do not depend on the journeys: every journey run was green.
- **Sequential, one container.** I own one worker id and one container name. Two σ at once in one worktree would also contaminate each other, so I ran no two containers in parallel.
- **Unsabotaged baseline on my tree (199c7e03)** (`rec/BASELINE.estar.json`):
  ```
  BASELINE | E* (26 modules): ['Ran 522 tests in 518.997s'] ['OK'] | named E* red: 0 [] | other red: 0 [] | structural: [] | journeys (4): ['Ran 4 tests in 81.979s'] ['OK'] [] | ran==base: (True, True) | None
  ```

## 2. The thirteen rows
- **T** is under `packages.spine.tests.`. The σ is maker 4575's `sigma/<row>.diff` (sha256 16 hex given).
- **"Base red"** is my `tbase` run, as printed in `rec/<row>.tbase.json` (`ran`, `result`, the failing frame, and the first exception line). **"E\*"** is my `estar` run (`rec/<row>.estar.json`).
- Generated by `python3 …/4591/summarize.py <rows>`; the figures are copied from its output.

| row | T | σ (file:line — the hunk) · diff sha | base red (mine) | E\* (26 modules, one process) · journeys (4) | act and why |
|---|---|---|---|---|---|
| S11 | test_pipeline · DegradedLandingTest · `test_a_concurrent_move_is_NOT_dragged_back_out_of_triage` | `understand/pipeline.py:1965` `"AND base = 'received'"` → `"AND base IN ('received', 'triage_review')"` · `7598f1ea2a14d732` | `Ran 1 test in 16.100s` `FAILED (failures=1)` — `test_pipeline.py:2877` `AssertionError: 'understanding' != 'triage_review'` | `Ran 522 tests in 517.388s` `OK`, named red 0 · `Ran 4 tests in 81.445s` `OK` | **KEEP → restored.** A one-hunk σ reddens T and every E\* test stays green. |
| S12 | test_understand · ContractTest · `test_u7_carries_all_TWELVE_of_the_committed_packet_fields` | `understand/contracts.py:326` `policy_flags: list[str] = Field(default_factory=list)` removed · `ad4bc9727ebf3c94` | `Ran 1 test in 0.000s` `FAILED (failures=1)` — `:146` `AssertionError: False is not true : missing: {'policy_flags'}` | `Ran 522 tests in 537.190s` `OK`, named red 0 · `Ran 4 tests in 87.741s` `OK` | **KEEP → restored** (same reason) |
| S13 | test_understand · ContractTest · `test_a_MODEL_may_RETURN_an_abstention_and_the_contract_ACCEPTS_it` | `understand/runs.py:433` `if isinstance(response, dict) and response.get("abstained") is True:` → `if False and (…):` · `decc95f9a2ce9f0b` | `Ran 1 test in 0.003s` `FAILED (failures=8)` — `:168` `AssertionError: 'invalid_output' != 'low_confidence'` | `Ran 522 tests in 542.897s` `OK`, named red 0 · `Ran 4 tests in 84.334s` `OK` | **KEEP → restored** |
| S14 | test_understand · ContractTest · `test_u6_drafts_and_cannot_send` | `understand/contracts.py:296` `U6MissingInfo` gains `question_sent: bool = False` · `29c5dbdaec5f3776` | `Ran 1 test in 0.001s` `FAILED (failures=1)` — `:213` `AssertionError: 'sent' unexpectedly found in 'question_sent'` | `Ran 522 tests in 524.078s` `OK`, named red 0 · `Ran 4 tests in 83.021s` `OK` | **KEEP → restored** |
| S15 | test_understand · RunEnvelopeTest · `test_a_run_and_its_proof_event_commit_together` | `understand/runs.py:691` `"ai_run_id": str(run_id)` → `str(card_id)` · `c5e1931916d72597` | `Ran 1 test in 16.080s` `FAILED (failures=1)` — `:423` `AssertionError: '<uuid>' != '<uuid>'` (the event's id is the card's, not the run's; generated ids elided) | `Ran 522 tests in 534.098s` `OK`, named red 0 · `Ran 4 tests in 81.812s` `OK` | **KEEP → restored** |
| S16 | test_understand · RunEnvelopeTest · `test_the_run_ROLLS_BACK_when_its_proof_event_is_refused` | `understand/runs.py:620` `with conn.transaction():` → `with __import__("contextlib").nullcontext():` · `4a357f04e0d61fd0` | `Ran 1 test in 15.729s` `FAILED (failures=1)` — `:456` `AssertionError: 1 != 0 : the run survived its own proof event's refusal — work the system did and cannot prove` | `Ran 522 tests in 537.552s` `OK`, named red 0 · `Ran 4 tests in 83.508s` `OK` | **KEEP → restored** |
| S17 | test_understand · RunEnvelopeTest · `test_distinct_prompts_get_distinct_pins` | `understand/runs.py:217` `return hashlib.sha256(prompt.encode("utf-8")).digest()` → `return b"\x00" * 32` (the test's own named mutant) · `9d147e94944754e4` | `Ran 1 test in 15.195s` `FAILED (failures=1)` — `:869` `AssertionError: b'\x00…' == b'\x00…'` | `Ran 522 tests in 516.858s` `OK`, named red 0 · `Ran 4 tests in 81.999s` `OK` | **KEEP → restored** |
| S18 | test_understand · RunEnvelopeTest · `test_the_envelope_records_the_step_and_the_model_pin` | `understand/runs.py:677` `model_version` → `"?"` in the INSERT (the test's own named mutant) · `8091a18d82424b91` | `Ran 1 test in 15.169s` `FAILED (failures=1)` — `:888` `AssertionError: '?' != '20250929'` | `Ran 522 tests in 524.085s` **`FAILED (failures=1)`**, **named red 0**. The one red is `test_living_loop.LivingLoop.test_the_ASSEMBLED_MIND_drives_a_BEAT_over_a_REAL_WIRE` (`test_living_loop.py:2110` `AssertionError: '?' != 'alias'`), which is **not** among the 195 named ids (`grep -c ASSEMBLED_MIND estar_ids_195.json` → 0) nor among §8.9's five · `Ran 4 tests in 83.343s` `OK` | **KEEP → restored, by the brief's rule** (no *named* E\* test red). **Disclosed:** a non-E\* test in an E\* module also refuses this σ. See §8. |
| S19 | test_understand · RunEnvelopeTest · `test_U7_still_drafts_its_TEN_fields_with_the_two_left_NULL` | `understand/contracts.py:371` `if v is not None:` → `if True:` · `04d90427b856c9e6` | `Ran 1 test in 14.838s` `FAILED (failures=1)` — `:1023` `AssertionError: Abstained(abstained=True, cause='invalid_output', detail='2 field(s) off contract', failure_kind=None) is not an instance of <class 'packages.spine.understand.contracts.U7PacketDraft'>` | `Ran 522 tests in 517.661s` `OK`, named red 0 · `Ran 4 tests in 81.528s` `OK` | **Stays restored** (door 4566 A2). The measurement now also gives KEEP by the table. |
| S20 | test_taxonomy · TaxonomyTest · `test_an_unknown_release_RAISES_rather_than_abstaining_every_card` | `understand/taxonomy.py:77` `return {}` inserted before the raise · `c1b88bbe2fdf046f` | `Ran 1 test in 14.988s` `FAILED (failures=1)` — `:175` `AssertionError: ValueError not raised` | `Ran 522 tests in 520.592s` `OK`, named red 0 · `Ran 4 tests in 82.440s` `OK` | **KEEP → restored** |
| S21 | test_provider · ProviderAssemblyTest · `test_missing_usage_seals_NULL_not_a_fabricated_zero` | `understand/provider.py:70` `tokens_in: int \| None = None` → `= 0` · `198be7f498ab9dc9` | `Ran 1 test in 0.000s` `FAILED (failures=1)` — `:235` `AssertionError: Tuples differ: (0, None) != (None, None)` | `Ran 522 tests in 522.184s` `OK`, named red 0 · `Ran 4 tests in 82.038s` `OK` | **KEEP → restored** |
| S22 | test_provider · ProviderAssemblyTest · `test_a_non_string_text_delta_is_dropped_not_stringified` | `understand/provider.py:89-90` `if isinstance(piece, str): text.append(piece)` → `if piece is not None: text.append(str(piece))` (one hunk, two lines) · `29e58d73db6d4b13` | `Ran 1 test in 0.000s` `FAILED (failures=1)` — `:249` `AssertionError: 'real42' != 'real'` | `Ran 522 tests in 518.810s` `OK`, named red 0 · `Ran 4 tests in 81.700s` `OK` | **KEEP → restored** |
| S23 | test_replay · ReplayTest · `test_a_round_trip_transcript_loads` | `understand/replay.py:87` `or not data` → `or data` · `e309b5b9dbe2674e` | `Ran 1 test in 0.002s` `FAILED (errors=1)` — `:92` `ValueError: <tmp>/t.json is not a transcript` | `Ran 522 tests in 520.890s` `OK`, named red 0 · `Ran 4 tests in 81.447s` `OK` | **KEEP → restored** |

**The split (13 = 12 + 1):**
- 12 of the formerly unprobed rows are KEEP and restored by this commit: S11–S18 and S20–S23.
- 1 is S19, already restored by `199c7e03` under A2. Its E\* half is now measured green.
- No row has a named E\* test red. One row (S18) has a non-named red in an E\* module. All 13 journey runs are `OK`.

These counts were re-derived from the records by script: `13` estar records, `OK count 12`, `named red total 0`, `journeys OK 13`, `ran 522 13`.

Every row's T at base without σ is `OK` (`base no-sigma: … ['OK']`). Every σ's restore reads `(True, True, sha_before, sha_sigma, sha_after)` with `sha_before == sha_after`, as `summarize.py` printed.

## 3. The ast proof (`fnsha.py WT`, over the 15 of `199c7e03` plus these 12 = 27)
Run on the working tree just before the commit. `git status --porcelain` showed only the five files, and the commit staged exactly those, so the working tree equals `353394b0`'s tree. Verbatim (`fnsha_WT.out`, exit 0):
```
test_pipeline.py::PipelineTest.test_U5_IS_NEVER_ASKED_and_the_ROW_SAYS_SO  96a6c051 L1655-1698 66b53de68bc4868d  WT L1630-1673 66b53de68bc4868d  equal=True
test_pipeline.py::PipelineTest.test_a_SKIPPED_U5_neither_DEGRADES_the_pass_nor_PULLS_A_HUMAN  96a6c051 L1700-1730 46877653179ca552  WT L1675-1705 46877653179ca552  equal=True
test_triage.py::TriageFloorTest.test_a_report_with_NO_TIER_is_refused_BY_NAME  96a6c051 L423-438 bc1f663838f0d286  WT L423-438 bc1f663838f0d286  equal=True
test_triage.py::TriageFloorTest.test_the_per_card_report_index_EXISTS  96a6c051 L440-450 00820f774a48d0ef  WT L440-450 00820f774a48d0ef  equal=True
test_triage.py::TriageFloorTest.test_the_sort_ASKS_for_a_deterministic_tiebreak  96a6c051 L453-471 83f59ecac90ad0a0  WT L453-471 83f59ecac90ad0a0  equal=True
test_damper.py::DamperTest.test_queue_age_read_is_indexed_at_flood_scale  96a6c051 L1237-1249 d0c67fc8c43f0cbb  WT L1194-1206 d0c67fc8c43f0cbb  equal=True
test_understand.py::ContractTest.test_an_abstention_must_say_why  96a6c051 L43-51 31440f5eb17ec36a  WT L43-51 31440f5eb17ec36a  equal=True
test_understand.py::ContractTest.test_every_claim_carries_its_reasoning_and_confidence  96a6c051 L53-59 ad7e18af4f25ddac  WT L53-59 ad7e18af4f25ddac  equal=True
test_understand.py::RunEnvelopeTest.test_U7_still_drafts_its_TEN_fields_with_the_two_left_NULL  96a6c051 L1009-1025 8495a53966b579e6  WT L1009-1025 8495a53966b579e6  equal=True
test_intake.py::IntakeSliceTest.test_intake_is_one_transaction  96a6c051 L85-98 cb83696363e7d27f  WT L94-107 cb83696363e7d27f  equal=True
test_damper.py::DamperTest.test_the_burst_throttle_never_drops_anything  96a6c051 L256-262 b6c837e1e8061803  WT L237-243 b6c837e1e8061803  equal=True
test_damper.py::DamperTest.test_symbol_only_bodies_are_not_all_one_key  96a6c051 L468-477 7872978bfc17a484  WT L449-458 7872978bfc17a484  equal=True
test_damper.py::DamperTest.test_drain_preserves_occurred_at_door_f5  96a6c051 L589-612 b676d7a918ef6068  WT L570-593 b676d7a918ef6068  equal=True
test_drain_worker.py::DrainWorkerTest.test_a_tick_on_an_empty_queue_is_a_noop  96a6c051 L192-201 d6f42a230fb4a174  WT L192-201 d6f42a230fb4a174  equal=True
test_pipeline.py::DegradedLandingTest.test_a_FAILED_EVENT_rolls_the_card_move_BACK_too  96a6c051 L2350-2401 bf80f7b8efa8ecc4  WT L2284-2335 bf80f7b8efa8ecc4  equal=True
test_pipeline.py::DegradedLandingTest.test_a_concurrent_move_is_NOT_dragged_back_out_of_triage  96a6c051 L2859-2880 2d8b068db24c1b3a  WT L2773-2794 2d8b068db24c1b3a  equal=True
test_understand.py::ContractTest.test_u7_carries_all_TWELVE_of_the_committed_packet_fields  96a6c051 L134-148 93d3395a10309c46  WT L134-148 93d3395a10309c46  equal=True
test_understand.py::ContractTest.test_a_MODEL_may_RETURN_an_abstention_and_the_contract_ACCEPTS_it  96a6c051 L150-170 92438b309f271bca  WT L150-170 92438b309f271bca  equal=True
test_understand.py::ContractTest.test_u6_drafts_and_cannot_send  96a6c051 L210-213 d49917eb37b56883  WT L210-213 d49917eb37b56883  equal=True
test_understand.py::RunEnvelopeTest.test_a_run_and_its_proof_event_commit_together  96a6c051 L408-423 578e1231e4549b1f  WT L408-423 578e1231e4549b1f  equal=True
test_understand.py::RunEnvelopeTest.test_the_run_ROLLS_BACK_when_its_proof_event_is_refused  96a6c051 L439-463 2375f1caeb2949da  WT L439-463 2375f1caeb2949da  equal=True
test_understand.py::RunEnvelopeTest.test_distinct_prompts_get_distinct_pins  96a6c051 L865-870 fb956107bc3e18a8  WT L865-870 fb956107bc3e18a8  equal=True
test_understand.py::RunEnvelopeTest.test_the_envelope_records_the_step_and_the_model_pin  96a6c051 L872-890 5a5c3994a897193c  WT L872-890 5a5c3994a897193c  equal=True
test_taxonomy.py::TaxonomyTest.test_an_unknown_release_RAISES_rather_than_abstaining_every_card  96a6c051 L172-176 0db4f9328e23ad46  WT L172-176 0db4f9328e23ad46  equal=True
test_provider.py::ProviderAssemblyTest.test_missing_usage_seals_NULL_not_a_fabricated_zero  96a6c051 L230-235 119fb2c4b052d4d0  WT L230-235 119fb2c4b052d4d0  equal=True
test_provider.py::ProviderAssemblyTest.test_a_non_string_text_delta_is_dropped_not_stringified  96a6c051 L237-249 ba3b10235e5e8398  WT L237-249 ba3b10235e5e8398  equal=True
test_replay.py::ReplayTest.test_a_round_trip_transcript_loads  96a6c051 L88-92 d4fb0a6745cbcd9f  WT L88-92 d4fb0a6745cbcd9f  equal=True
ALL EQUAL 27
```
The restores were made by maker 4575's `restore.py`, one call per file, each rc 0; every call printed its restored set equal to the names asked. Afterwards, `git diff 96a6c051 -- packages/spine/tests | grep -c '^-    def test_'` → `11` and `… '^+    def test_'` → `0`.

## 4. Red first, then green — each restored test (and S19) under its σ, on my bytes
The red runs came from `…/4591/redfirst4591.py`, which uses `probe.with_sigma`: apply, run T, reverse, then sha and tree asserted. Output verbatim (`redfirst4591.out`, rc 0):
```
S11-enter-understanding-drags-triage-back | ['Ran 1 test in 15.873s'] ['FAILED (failures=1)'] | ('test_pipeline.py', '2791', 'test_a_concurrent_move_is_NOT_dragged_back_out_of_triage') | AssertionError: 'understanding' != 'triage_review' | True True
S12-u7-loses-policy_flags | ['Ran 1 test in 0.000s'] ['FAILED (failures=1)'] | ('test_understand.py', '146', 'test_u7_carries_all_TWELVE_of_the_committed_packet_fields') | AssertionError: False is not true : missing: {'policy_flags'} | True True
S13-model-abstention-never-read | ['Ran 1 test in 0.003s'] ['FAILED (failures=8)'] | ('test_understand.py', '168', 'test_a_MODEL_may_RETURN_an_abstention_and_the_contract_ACCEPTS_it') | AssertionError: 'invalid_output' != 'low_confidence' | True True
S14-u6-gains-a-sent-field | ['Ran 1 test in 0.000s'] ['FAILED (failures=1)'] | ('test_understand.py', '213', 'test_u6_drafts_and_cannot_send') | AssertionError: 'sent' unexpectedly found in 'question_sent' | True True
S15-step-event-names-the-card-not-the-run | ['Ran 1 test in 15.485s'] ['FAILED (failures=1)'] | ('test_understand.py', '423', 'test_a_run_and_its_proof_event_commit_together') | AssertionError: '<uuid>' != '<uuid>' | True True
S16-record-step-transaction-dropped | ['Ran 1 test in 15.677s'] ['FAILED (failures=1)'] | ('test_understand.py', '456', 'test_the_run_ROLLS_BACK_when_its_proof_event_is_refused') | AssertionError: 1 != 0 : the run survived its own proof event's refusal — work the system did and cannot prove | True True
S17-prompt-hash-constant | ['Ran 1 test in 15.587s'] ['FAILED (failures=1)'] | ('test_understand.py', '869', 'test_distinct_prompts_get_distinct_pins') | AssertionError: b'\x00…' == b'\x00… | True True
S18-envelope-pin-replaced | ['Ran 1 test in 15.711s'] ['FAILED (failures=1)'] | ('test_understand.py', '888', 'test_the_envelope_records_the_step_and_the_model_pin') | AssertionError: '?' != '20250929' | True True
S19-u7-struck-fields-refuse-null-too | ['Ran 1 test in 15.691s'] ['FAILED (failures=1)'] | ('test_understand.py', '1023', 'test_U7_still_drafts_its_TEN_fields_with_the_two_left_NULL') | AssertionError: Abstained(abstained=True, cause='invalid_output', detail='2 field(s) off contract', failure_kind=None) is not an instance of <class 'packages.spine.unders | True True
S20-unknown-release-returns-empty | ['Ran 1 test in 15.864s'] ['FAILED (failures=1)'] | ('test_taxonomy.py', '175', 'test_an_unknown_release_RAISES_rather_than_abstaining_every_card') | AssertionError: ValueError not raised | True True
S21-missing-usage-fabricates-zero | ['Ran 1 test in 0.000s'] ['FAILED (failures=1)'] | ('test_provider.py', '235', 'test_missing_usage_seals_NULL_not_a_fabricated_zero') | AssertionError: Tuples differ: (0, None) != (None, None) | True True
S22-non-string-delta-stringified | ['Ran 1 test in 0.000s'] ['FAILED (failures=1)'] | ('test_provider.py', '249', 'test_a_non_string_text_delta_is_dropped_not_stringified') | AssertionError: 'real42' != 'real' | True True
S23-transcript-guard-inverted | ['Ran 1 test in 0.002s'] ['FAILED (errors=1)'] | ('test_replay.py', '92', 'test_a_round_trip_transcript_loads') | ValueError: <tmp>/t.json is not a transcript | True True
redfirst rc=0
```
Three things in that output were elided by me in this report only; the logs under `runs/` hold them whole:
- two generated uuids in S15;
- the tail of the 32 zero bytes in S17;
- a macOS temporary path in S23.

**Green:** all 13 tests print `... ok` in the one-process after-run of §5, with no σ applied (`Ran 279 tests … OK`, 0 FAIL/ERROR heads).

## 5. The touched modules in one process, before → after
The command was `runmods.py <tag> <13 modules>`, which runs `python3 -m unittest -v` with `SPINE_TEST_WORKER=4591` and removes the container before and after. The modules were the eleven batch modules plus `test_tenancy_guard` and `test_suite_integrity`, the set maker 4575 ran. The restored tests carry SQL statements (S11's UPDATE; S15, S16 and S18's reads), so those two guards were run as well.
- **Before (`199c7e03`, clean tree):** `Ran 267 tests in 270.422s` / `OK` (rc 0, 0 heads)
- **After (`353394b0`'s tree):** `Ran 279 tests in 274.017s` / `OK` (rc 0, 0 heads)

Per module, counted from each log's `-v` id lines with `grep -oE "\(packages\.spine\.tests\.test_…\.[A-Za-z_0-9]+\.test…\)" | sed … | sort | uniq -c`:

| module | before (199c7e03) | after (353394b0) |
|---|---:|---:|
| test_damper | 57 | 57 |
| test_drain_worker | 14 | 14 |
| test_full_loop_rehearsal | 1 | 1 |
| test_intake | 16 | 16 |
| test_pipeline | 78 | 79 |
| test_provider | 10 | 12 |
| test_replay | 10 | 11 |
| test_taxonomy | 7 | 8 |
| test_triage | 19 | 19 |
| test_understand | 35 | 42 |
| test_walk_front | 3 | 3 |
| test_tenancy_guard | 11 | 11 |
| test_suite_integrity | 6 | 6 |

The totals are 267 → 279 (+12 = 1 + 2 + 1 + 1 + 7). Against the eleven batch modules alone that is 250 → 262. For comparison, `96a6c051` held 273 (maker 4575's ast count), so 273 − 262 = 11 removed.

## 6. archmap and check_landing (pasted)
- `python3 tools/archmap.py --check` ran as a subprocess with cwd set to the worktree, after the restores and before the commit. The tree was the committed bytes. Output:
  ```
  archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration
  archmap exit 0
  ```
- `python3 evals/check_landing.py --base 96a6c051 --head HEAD` also ran as a subprocess with cwd set to the worktree (`check_landing2.out`). This is the run quoted. I read its exit status first; only then did I run the push as its own command.
  ```
  check_landing: base 96a6c051  head HEAD  3 commit(s)  5 path(s)
  • sealed set: ✓ none of the 12 sealed paths touched, no never-open lane touched
  • append-only: ✓ 2 path(s) checked; 2 standing, 0 declared by this landing's landing-append-only trailer
    · fix_plan.md untouched
    · session/HANDOFF_LOG.md untouched
  • trailers: ✓ 3 commit(s), parsed by `git interpret-trailers --parse`
    · 353394b declares: unattended · rulings 89 99 110 · exchange/RULINGS_2026-09-25.md at 96a
    · 199c7e0 declares: unattended · rulings 89 99 110 · exchange/RULINGS_2026-09-25.md at 96a
    · 2b96f66 declares: unattended · rulings 89 99 110 · exchange/RULINGS_2026-09-25.md at 96a
  • digests: ✓ 0 claim(s) added, 0 checkable against the tree
  • person-data: ✓ clean over 75 added line(s) in 3 file(s) (packages/spine/pii.py; exemptions: 1 row(s) from packages/spine/tests/test_fictional_register.py)

  check_landing: ✓ all five checks clean
  check_landing exit 0
  ```
- The push: `git -C …/batch-front-4591 push origin claude/batch-front-4591:refs/heads/claude/batch-front-4591` → ` * [new branch]        claude/batch-front-4591 -> claude/batch-front-4591`, `push exit 0`.
- The trailers as `git interpret-trailers --parse` reads them from `353394b0` (contiguous, last paragraph):
  ```
  Landing-Basis: unattended · rulings 89 99 110 · exchange/RULINGS_2026-09-25.md at 96a6c051
  Co-Authored-By: Claude Opus 5.5 (1M context) <[an address-shaped token the person-data guard refuses, redacted]>
  Claude-Session: https://claude.ai/code/session_01PuS3uYbJxNCrCLeJoAQQBE
  ```

## 7. The register entry (door 4566 A4) — rewritten for the share after `353394b0`
The sha on main exists only at the landing, so `<landed sha …>` stays a placeholder for the hand to fill.

> Deletion batch · front share (G1, investigator 4540) · maker 4555, cured after door 4566 by maker 4575, probed to completion by maker 4591 · branch `claude/batch-front-4591` (`2b96f669` + `199c7e03` + `353394b0`) · **11 tests removed** (not 38): 3 with E named (the full loop ×2, the living loop ×1); 4 folded into `test_full_loop_rehearsal::…ONE_INCIDENT…` step ②; 4 "nothing caught" rows that stay deleted: 3 because σ reddens a named E\* test (S02–S04), and 1 because no one-hunk σ reddens it (S08). **All 23 "nothing caught" rows are now probed on both halves:** 10 by maker 4575 (S01–S10, with E\* run on the 9 whose T went red; S08's T never did) and 13 by maker 4591 (S11–S23, S19 included), E\* = the 195 named tests of doctrine §8.8, with the four journey rehearsals of §8.9 present at `96a6c051` also run and green under every σ of maker 4591's 13. **27 restored**, byte-equal to `96a6c051`: door 4566 B1 ×2, B2 ×6, the U7 over-refusal control (A2; S19, whose E\* run is green), and 18 "nothing caught" rows that a one-hunk σ reddened with all 195 named E\* tests green (6 by maker 4575: S01, S05, S06, S07, S09, S10; 12 by maker 4591: S11–S18, S20–S23). E\*-red rows: 3 (S02, S03, S04). · revert: `git revert <landed sha of 353394b0> <landed sha of 199c7e03> <landed sha of 2b96f669>` (newest first).

Arithmetic, one line each:
- rows: 23 = 3 E\*-red + 1 no σ reddens + 1 A2 + 6 + 12;
- restored: 27 = 2 + 6 + 1 + 6 + 12;
- removed: 11 = 3 + 4 + 4;
- total: 38 = 27 + 11.

*One label is mine by elimination, and is disclosed as such.* The 11 remaining `-    def test_` lines are `test_under_the_limit_admits_straight_through` (S03), `test_volume_never_raises_and_never_refuses` (S04), `test_poison_in_the_queue_never_fails_a_members_report` (S08), `test_unverified_report_still_enters` (S02), the four folds, `test_fold_seals_the_chain`, `test_a_CLEAN_run_does_not_land_the_card_in_triage` and `test_a_CONFIDENT_report_card_walks_UNDERSTAND_to_ROUTED`. The four folds are `test_all_eight_steps_run_and_are_sealed`, `test_a_NON_STREAMING_client_that_answers_in_time_is_HONOURED`, `test_a_CLEANLY_understood_card_reads_UNDERSTOOD_end_to_end` and `…ROUTING_SEAL…`, each named in the fold block. The last three are therefore the "3 with E named". Neither commit `2b96f669`'s body nor my reading names them, and I did not re-derive their E from maker 4555's report.

## 8. What I could not measure, and what the brief asked that I did differently
- **Journey 4 not measured.** `test_journey_4_maintainer_recovers.py` is not in this tree, having landed on main after `96a6c051`. Under doctrine §8.9 (E\* = 200) the 13 σ were therefore measured against 195 named tests + 4 of the 5 journeys = 199, not 200. Whether journey 4 refuses any of the 13 σ is **not established**.
- **E\* is measured at `199c7e03`'s product bytes (= `96a6c051`'s), not at the landing's.** origin/main has since moved (to `ce2ecb52` at my last fetch) and carries product changes. One example is `d5bc8390`, the standing worker's reconnect. §8.9 says a row is "measured against E\* as it stands at the batch's landing"; whether a re-cut onto a later main changes any act is **not established**.
- **S18: a non-named test refuses the σ.** `test_living_loop.LivingLoop.test_the_ASSEMBLED_MIND_drives_a_BEAT_over_a_REAL_WIRE` goes red (`'?' != 'alias'`). It lives in an E\* module but is not among the 195 named ids nor the five of §8.9. I applied the brief's rule ("a *named* E\* test"), so S18 is KEEP. Doctrine §1's S2 also speaks only of the end-to-end set.
  - Whether a non-E\* test that refuses the σ should count is a reading for the hand. §8.9's closing sentence ("The hand did not read the doctrine to say that kept tests outside E\* confer no signal") is the nearest text I found, and I do not read it as deciding this.
  - I decided nothing beyond the brief's rule.
- **The driver was extended, not only re-pointed.** The brief said to fix the copied driver's paths; I also added (a) the structural-red check and (b) the journey process (§1). Both live in my scratch copy only. The 26-module run and its parse are 4575's, unchanged, and the brief's assertion around each σ is kept.
- **Door 4566's eight σ (B1/B2) and maker 4575's ten probes were not re-run on E\* by me.** I relied on maker 4575's report for S01–S10 and on door 4566 for B1/B2.
- **Co-Authored-By** carries `Claude Opus 5.5 (1M context)`, as the brief specified. The harness's attribution line reads `Claude Opus 5.5` without the parenthesis. The checker requires only the key.
- **The subject line** uses an ASCII hyphen, and states the counts (12 restored, 13 probed, 0 named E\* red, 11 removed) from the records by script (§2).

## 9. Slips, disclosed
- **A `cd` in a command chain.** My first `check_landing` run was a Bash command that began `cd <worktree> || exit 9`, which is the shape §3.20 and the errors ledger warn against. It touched no record and pushed nothing; the push was a separate command. I re-ran the checker as a Python subprocess with `cwd` set, and that second run (`check_landing2.out`, identical output, exit 0) is the one quoted in §6. The first output is kept as `check_landing.out`.
- None other that I know of.

## 10. Cost
- **Tokens:** the session counter read 14,961,797 left at my first action and about 14,776,000 at this report, so **about 0.19 M tokens**. This is the counter's reading, not a billing figure.
- **Wall time:** from the first command at 2026-09-25T23:53:03Z (05:23 IST) to the push verified at 2026-09-26T02:35:39Z is about 2 h 43 min. Local compute, all on `spine-intake-test-pg-4591`:
  - base red ×13 with the no-σ control: 23:56:08Z → 23:59:55Z (≈ 4 min);
  - E\* baseline + 13 σ, each 26 modules + journeys: 23:59:55Z → 02:22:11Z (≈ 2 h 22 min; 26-module runs 516.858–542.897 s, journey runs 81.445–87.741 s);
  - the before-run 270.4 s; red-first ×13 ≈ 2 min; the after-run 274.0 s.
- **Tool uses:** about 70, not machine-counted.
- **Agents spawned:** none. Nothing was delegated.

/private/tmp/claude-501/-Users-<user>/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad/makers/batch-front-probe-MAKER-4591.md
