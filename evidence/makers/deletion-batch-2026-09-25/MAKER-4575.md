*Landed copy: 1 address-shaped token(s) the person-data guard refuses (a vendor no-reply address, or a quoted decorator the guard reads as an address; never a person) are written as [an address-shaped token the person-data guard refuses, redacted]; fictional addresses at the registered example domains stay; 3 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

# MAKER REPORT — the front share's cure after door 4566 · maker 4575

*Maker 4575 (Claude Opus 5.5). Brief: `scratchpad/briefs/batch-front-cure-MAKER-4575.md` (session `546409d0…`). I spawned no agents. I opened no walled path (no `sheets/`, `exchange/founder-lane/`, `exchange/sealed-lane/`, `*DOSSIER*`, `crucible/ANSWERS*`, `.env`, nor the vault). No product byte and no sealed path changed: every σ was applied to a product file only for a run, then reversed, with a sha256 check. Container `spine-intake-test-pg-4575` (`SPINE_TEST_WORKER=4575`) was removed before and after every run. At the end, `docker ps -a --format '{{.Names}}' | grep -c spine-intake-test-pg-4575` → `0`. My scratch is `/private/tmp/claude-501/-Users-<user>/383a960a-882e-476f-8d74-9d1f5fa3fb17/scratchpad/4575/`. It holds the drivers (`probe.py`, `sigmas.py`, `restore.py`, `fnsha.py`, `redfirst.py`, `runmods.py`, `gate_push.py`), every σ diff under `sigma/`, every run log under `runs/`, and every record under `rec/`.*

**Stopped early, on the coordinator's word.** Mid-sweep the coordinator relayed the founder's stop: finish the σ now running, start no next one, then restore, commit and push. S10 was mid-run at that moment. I let it finish, and the sweep started nothing after it. So **12 of the 23 rows were not probed in this window.** Each of them has T measured red at the base under its planned σ, but E\* has not been run. They stay deleted and belong to the next window. The table below marks each one.

## 0. The tip and the two commits
- The brief's cut: branch `claude/batch-front-4575`, created from `claude/batch-front-4555` at `2b96f66971819df98ed19029dac280671c758731`. Worktree `~/Work/.libration-platform-worktrees/batch-front-4575`. `git worktree add -b claude/batch-front-4575 … 2b96f669…` → `HEAD is now at 2b96f669 …`, rc 0. No upstream set.
- `origin/main` at my first fetch (`git fetch -q origin`, rc 0, 2026-09-25T21:09:20Z) was `e04556f53c33540b384a729d2c4e7f25e55865e0`. At my last fetch (2026-09-25T23:23:34Z) it was `23cf69b7aca77b11f783708acc23478ac482644e`. `96a6c051` is an ancestor of it (`merge-base --is-ancestor` rc 0).
- `git log --oneline -3` at HEAD:
  - `199c7e03 tests: the front share restores the tests that carried signal (door 4566 B1, B2, A2; 10 of the 23 probed)`
  - `2b96f669 tests: the deletion batch, front share (G1) — 38 tests out, 6 folded into the full loop`
  - `96a6c051 evidence: journey 2's door (4552), …`
- **Pushed: `claude/batch-front-4575` = `199c7e0376772e370de63459f1f13bdcf6c702b8`.** `git rev-parse origin/claude/batch-front-4575` after the fetch printed the same sha. `git status --porcelain` → 0 lines.
- **Revert:** `git revert 199c7e0376772e370de63459f1f13bdcf6c702b8` returns the branch to `2b96f669`'s bytes. Reverting both, newest first, returns it to `96a6c051`'s test bytes.

## 1. Files changed by `199c7e03`
Line counts are `wc -l` at HEAD; sha256 is the first 16 hex; numstat is `2b96f669..HEAD`.

| file | +/− | lines | sha256 |
|---|---|---:|---|
| packages/spine/tests/test_damper.py | +58 −0 | 2191 | c06bf034e3f1db45 |
| packages/spine/tests/test_drain_worker.py | +11 −0 | 470 | 8cbd586777e78db7 |
| packages/spine/tests/test_full_loop_rehearsal.py | +9 −0 | 1109 | dd0569a653a37509 |
| packages/spine/tests/test_intake.py | +19 −0 | 625 | 5a246e658b1fe3e6 |
| packages/spine/tests/test_pipeline.py | +130 −0 | 2978 | 1d3ee424e59f8ce2 |
| packages/spine/tests/test_triage.py | +52 −0 | 487 | d06a0b6964addea3 |
| packages/spine/tests/test_understand.py | +36 −0 | 916 | 54926dcdbd18155f |

What the non-test-body lines are:
- `test_triage.py` is byte-equal to `96a6c051`: `git diff 96a6c051 -- packages/spine/tests/test_triage.py | wc -l` → `0`. That covers its two imports (`strip_comments`, `order_mod`) and its "0014's two halves" header.
- `test_full_loop_rehearsal.py` gains 9 comment lines in the fold block (§3).
- `test_intake.py` gains a 4-line dated header note (the one-transaction test is back, §3.15) and 15 lines of restored test text. I removed one extra blank line that my restore script's alignment had produced; the function text is unaffected, and the proof below was re-run after the removal.

## 2. What was restored — 15 tests, each proved byte-equal to main by an ast extraction
`python3 …/4575/fnsha.py HEAD` extracts the text from each function's ast `lineno` to its `end_lineno`, at `96a6c051` and at `HEAD`. Output, verbatim:
```
test_pipeline.py::PipelineTest.test_U5_IS_NEVER_ASKED_and_the_ROW_SAYS_SO  96a6c051 L1655-1698 66b53de68bc4868d  WT L1630-1673 66b53de68bc4868d  equal=True
test_pipeline.py::PipelineTest.test_a_SKIPPED_U5_neither_DEGRADES_the_pass_nor_PULLS_A_HUMAN  96a6c051 L1700-1730 46877653179ca552  WT L1675-1705 46877653179ca552  equal=True
test_triage.py::TriageFloorTest.test_a_report_with_NO_TIER_is_refused_BY_NAME  96a6c051 L423-438 bc1f663838f0d286  WT L423-438 bc1f663838f0d286  equal=True
test_triage.py::TriageFloorTest.test_the_per_card_report_index_EXISTS  96a6c051 L440-450 00820f774a48d0ef  WT L440-450 00820f774a48d0ef  equal=True
test_triage.py::TriageFloorTest.test_the_sort_ASKS_for_a_deterministic_tiebreak  96a6c051 L453-471 83f59ecac90ad0a0  WT L453-471 83f59ecac90ad0a0  equal=True
test_damper.py::DamperTest.test_queue_age_read_is_indexed_at_flood_scale  96a6c051 L1237-1249 d0c67fc8c43f0cbb  WT L1194-1206 d0c67fc8c43f0cbb  equal=True
test_understand.py::ContractTest.test_an_abstention_must_say_why  96a6c051 L43-51 31440f5eb17ec36a  WT L43-51 31440f5eb17ec36a  equal=True
test_understand.py::ContractTest.test_every_claim_carries_its_reasoning_and_confidence  96a6c051 L53-59 ad7e18af4f25ddac  WT L53-59 ad7e18af4f25ddac  equal=True
test_understand.py::RunEnvelopeTest.test_U7_still_drafts_its_TEN_fields_with_the_two_left_NULL  96a6c051 L1009-1025 8495a53966b579e6  WT L896-912 8495a53966b579e6  equal=True
test_intake.py::IntakeSliceTest.test_intake_is_one_transaction  96a6c051 L85-98 cb83696363e7d27f  WT L90-103 cb83696363e7d27f  equal=True
test_damper.py::DamperTest.test_the_burst_throttle_never_drops_anything  96a6c051 L256-262 b6c837e1e8061803  WT L237-243 b6c837e1e8061803  equal=True
test_damper.py::DamperTest.test_symbol_only_bodies_are_not_all_one_key  96a6c051 L468-477 7872978bfc17a484  WT L449-458 7872978bfc17a484  equal=True
test_damper.py::DamperTest.test_drain_preserves_occurred_at_door_f5  96a6c051 L589-612 b676d7a918ef6068  WT L570-593 b676d7a918ef6068  equal=True
test_drain_worker.py::DrainWorkerTest.test_a_tick_on_an_empty_queue_is_a_noop  96a6c051 L192-201 d6f42a230fb4a174  WT L192-201 d6f42a230fb4a174  equal=True
test_pipeline.py::DegradedLandingTest.test_a_FAILED_EVENT_rolls_the_card_move_BACK_too  96a6c051 L2350-2401 bf80f7b8efa8ecc4  WT L2284-2335 bf80f7b8efa8ecc4  equal=True
ALL EQUAL 15
```
The script's column label prints `WT` for the second column. It was run with `HEAD` as its argument after the commit, and `git diff --quiet HEAD` → rc 0, so the working tree equals HEAD.

The restored set, split: B1 2 + B2 6 + A2 (the U7 control) 1 + six of the probed "nothing caught" rows = **15**. The batch now removes **38 − 15 = 23** tests from `96a6c051`. The remaining `-    def test_` lines of `git diff 96a6c051 -- packages/spine/tests` count 23: the 3 E-named deletions, the 4 folds not restored, and 16 "nothing caught" rows.

## 3. The ponytail lines, and the fold block
**There is no `ponytail:` line to correct.** `git diff 96a6c051 2b96f669 | grep -i ponytail` → rc 1, so maker 4555's commit added none. I followed the brief's intent on the fold block's own words instead:
- The block's heading says "that test is deleted". I kept that line and added three lines after it, dated 2026-09-26, citing door 4566 B1: two of the six tests are RESTORED beside their fold rather than replaced by it.
- Under the `test_U5_IS_NEVER_ASKED…` name line, three lines say what the restored test still witnesses: the seal's wording.
- Under the `test_a_SKIPPED_U5…` name line, three lines say what it still witnesses: no `cause` in a healthy pass.
- Every folded assertion stays in E.
- Door A3 is now true again as a side effect: `triage/order.py:118`'s "nineteen witnesses" matches `test_triage`, which holds 19 again.

## 4. The 23 "nothing caught" rows (maker 4555's §2 DELETE — "nothing caught" rows, minus B2's six)
**Method.**
- **σ:** one hunk of product bytes aimed at the law the test names. Where the test's own comment names a mutant, I used it; otherwise I aimed at T's most specific assertion (the doctrine §1 question is whether *some* σ reddens T with E\* green). Diffs are in `4575/sigma/Snn-*.diff`, each generated with `git diff` and asserted to be one `@@` hunk.
- **T at base:** T's module file was overlaid with its `96a6c051` bytes. Product bytes at `96a6c051` and HEAD are identical: `git diff --name-only 96a6c051 HEAD -- . ':!packages/spine/tests'` was asserted empty. The σ was applied, T was run, the σ was reversed and my module bytes were written back, with sha256 and `git status --porcelain` (plus every dirty file's hash) asserted equal before and after. T was also run at base without σ; it was `OK` for every row.
- **E\*:** all **26** E\* modules in one process on my bytes (the working tree carrying the nine plus the fold-block comments). These are the door's 25 modules plus `test_terminal_organ`, the 26th module that doctrine §8.8 admitted. "Named E\* red" counts only the **195** tests named by doctrine §3b + §8.7 + §8.8. Unsabotaged baseline on these bytes: `Ran 522 tests in 604.871s` / `OK`.

| # | row (module · test) | σ (one line) | T at base `96a6c051` | E\* on my bytes (26 modules) | act |
|---|---|---|---|---|---|
| S01 | test_intake · `test_intake_is_one_transaction` | `intake.py:145` `with conn.transaction():` → `nullcontext()` (the card commits before the report) | `Ran 1 test in 15.803s` FAILED — `test_intake.py:96` `AssertionError: 0 != 1 : a failed intake must leave NO card behind — the atomicity law (§5.7)` | `Ran 522 tests in 587.009s` `OK`, named red 0 | **RESTORED** |
| S02 | test_intake · `test_unverified_report_still_enters` | `intake.py:24` `_ALLOWED_TIERS` loses `"unverified"` | `Ran 1 test in 16.244s` FAILED (errors=1) — `:223` `ValueError: unknown verification_tier 'unverified'` | `Ran 522 tests in 566.432s` `FAILED (errors=44)`, **named red 10**: test_api `test_deflection_seal_refused_without_live_deflection`; console_quarantine `test_a_BLANK_reason_refuses_422…`, `test_a_SECOND_readmit_REFUSES_409…`, `test_a_SECOND_readmit_SEALS_NOTHING`; full loop `ONE_INCIDENT…`; intake_interstitial `test_an_open_breaker_ELEVATES_the_safety_line`; living loop `ONE_INCIDENT…`, `test_an_EXPIRED_APOLOGY_NEVER_FLIES…`, `test_the_LOOP_ENDS_AT_RESOLVED…`, `test_the_RAIL_REFUSES_A_SECOND_ARM_AT_THE_SCHEMA` | stays deleted (E\* refuses σ) |
| S03 | test_damper · `test_under_the_limit_admits_straight_through` | `damper.py:855` `landed + queued >= cap` → `>= 0` (every unverified report overflows) | `Ran 1 test in 15.905s` FAILED — `:88` `'overflowed' != 'admitted'` | `Ran 522 tests in 581.024s` `FAILED (failures=25, errors=4)`, **named red 8**: test_api `test_deflection_seal_refused_without_live_deflection`; console_quarantine `SECOND_readmit_REFUSES_409…`, `SECOND_readmit_SEALS_NOTHING`; full loop `ONE_INCIDENT…`; living loop `ONE_INCIDENT…`, `EXPIRED_APOLOGY…`, `LOOP_ENDS_AT_RESOLVED…`, `RAIL_REFUSES_A_SECOND_ARM…` | stays deleted (E\* refuses σ) |
| S04 | test_damper · `test_volume_never_raises_and_never_refuses` | `damper.py:864` after the admitted return: `if landed + queued >= cap: return {"disposition": "refused"}` | `Ran 1 test in 16.281s` FAILED — `:114` `'refused' not found in ('admitted', 'overflowed')` | `Ran 522 tests in 586.837s` `FAILED (failures=17, errors=2)`, **named red 3**: console_quarantine `test_a_BLANK_reason_refuses_422…`, `test_a_SECOND_readmit_REFUSES_409…`, `test_a_SECOND_readmit_SEALS_NOTHING` | stays deleted (E\* refuses σ) |
| S05 | test_damper · `test_the_burst_throttle_never_drops_anything` | `damper.py:864` after the admitted return: `if burst > BURST["identical_tolerance"]: return {"disposition": "collapsed"}` | `Ran 1 test in 17.054s` FAILED — `:259` `'collapsed' not found in ('admitted', 'overflowed')` | `Ran 522 tests in 575.510s` `OK`, named red 0 | **RESTORED** |
| S06 | test_damper · `test_symbol_only_bodies_are_not_all_one_key` | `damper.py:674` `(stripped or t or text)` → `(stripped)` (every all-symbol body hashes "") | `Ran 1 test in 16.805s` FAILED — `:476` `'overflowed' != 'admitted'` | `Ran 522 tests in 546.699s` `OK`, named red 0 | **RESTORED** |
| S07 | test_damper · `test_drain_preserves_occurred_at_door_f5` | `damper.py:951` `occurred_at=payload.get("occurred_at")` → `occurred_at=None` | `Ran 1 test in 16.985s` FAILED — `:611` `None != datetime.datetime(2026, 7, 31, 2, 14, …) : the reporter's own 'when' must survive the queue` | `Ran 522 tests in 565.396s` `OK`, named red 0 | **RESTORED** |
| S08 | test_damper · `test_poison_in_the_queue_never_fails_a_members_report` | `damper.py:995` `if "id" not in claimed or isinstance(exc, WORLD):` → `if True:` (poison raises, not quarantined) | `Ran 1 test in 16.024s` **OK — T green** | not run (T not red) | stays deleted: **no one-hunk σ of its law reddens T** (see below) |
| S09 | test_drain_worker · `test_a_tick_on_an_empty_queue_is_a_noop` | `worker.py:188` `…tenant_id=tenant_id)}` → `…tenant_id=tenant_id) or 0.0}` (an empty tick reports age 0.0) | `Ran 1 test in 16.253s` FAILED — `:200` `0.0 is not None` | `Ran 522 tests in 565.815s` `OK`, named red 0 | **RESTORED** |
| S10 | test_pipeline · `DegradedLandingTest.test_a_FAILED_EVENT_rolls_the_card_move_BACK_too` | `pipeline.py:2045` one hunk: `conn.transaction()` → `nullcontext()` and the triage move placed BEFORE the event INSERT (the test docstring's `G2-move-BEFORE-seal-transaction-DROPPED`) | `Ran 1 test in 16.863s` FAILED — `:2392` `'triage_review' != 'understanding'` | `Ran 522 tests in 541.373s` `OK`, named red 0 | **RESTORED** |
| S11 | test_pipeline · `DegradedLandingTest.test_a_concurrent_move_is_NOT_dragged_back_out_of_triage` | `pipeline.py:1965` CAS `AND base = 'received'` → `AND base IN ('received', 'triage_review')` | `Ran 1 test in 16.602s` FAILED — `:2877` `'understanding' != 'triage_review'` | **not probed in this window** | stays deleted pending the next window |
| S12 | test_understand · `ContractTest.test_u7_carries_all_TWELVE_of_the_committed_packet_fields` | `contracts.py:326` `policy_flags` field removed from `U7PacketDraft` | `Ran 1 test in 0.001s` FAILED — `:146` `missing: {'policy_flags'}` | **not probed in this window** | stays deleted pending |
| S13 | test_understand · `ContractTest.test_a_MODEL_may_RETURN_an_abstention_and_the_contract_ACCEPTS_it` | `runs.py:433` the declination branch `if …abstained… is True:` → `if False and (…):` | `Ran 1 test in 0.002s` FAILED (failures=8) — `:168` `'invalid_output' != 'low_confidence'` | **not probed in this window** | stays deleted pending |
| S14 | test_understand · `ContractTest.test_u6_drafts_and_cannot_send` | `contracts.py:296` `U6MissingInfo` gains `question_sent: bool = False` | `Ran 1 test in 0.001s` FAILED — `:213` `'sent' unexpectedly found in 'question_sent'` | **not probed in this window** | stays deleted pending |
| S15 | test_understand · `RunEnvelopeTest.test_a_run_and_its_proof_event_commit_together` | `runs.py:691` `"ai_run_id": str(run_id)` → `str(card_id)` | `Ran 1 test in 16.982s` FAILED — `:423` (the event's id ≠ the run's id) | **not probed in this window** | stays deleted pending |
| S16 | test_understand · `RunEnvelopeTest.test_the_run_ROLLS_BACK_when_its_proof_event_is_refused` | `runs.py:620` `with conn.transaction():` → `nullcontext()` | `Ran 1 test in 17.088s` FAILED — `:456` `1 != 0 : the run survived its own proof event's refusal…` | **not probed in this window** | stays deleted pending |
| S17 | test_understand · `RunEnvelopeTest.test_distinct_prompts_get_distinct_pins` | `runs.py:217` `return hashlib.sha256(prompt.encode("utf-8")).digest()` → `return b"\x00" * 32` (the test's own named mutant) | `Ran 1 test in 17.720s` FAILED — `:869` (32 zero bytes == 32 zero bytes) | **not probed in this window** | stays deleted pending |
| S18 | test_understand · `RunEnvelopeTest.test_the_envelope_records_the_step_and_the_model_pin` | `runs.py:677` `model_version` → `"?"` in the INSERT (the test's own named mutant) | `Ran 1 test in 18.409s` FAILED — `:888` `'?' != '20250929'` | **not probed in this window** | stays deleted pending |
| S19 | test_understand · `RunEnvelopeTest.test_U7_still_drafts_its_TEN_fields_with_the_two_left_NULL` | `contracts.py:371` `if v is not None:` → `if True:` (the struck-field refusal refuses null too) | `Ran 1 test in 18.325s` FAILED — `:1023` `Abstained(… cause='invalid_output', detail='2 field(s) off contract' …) is not an instance of …U7PacketDraft` | **not probed in this window** | **RESTORED by A2** (the hand's reading 5), whatever E\* says; its E\* run belongs to the next window |
| S20 | test_taxonomy · `test_an_unknown_release_RAISES_rather_than_abstaining_every_card` | `taxonomy.py:77` inside the unknown-release branch: `return {}` before the raise | `Ran 1 test in 19.005s` FAILED — `:175` `ValueError not raised` | **not probed in this window** | stays deleted pending |
| S21 | test_provider · `test_missing_usage_seals_NULL_not_a_fabricated_zero` | `provider.py:70` `tokens_in: int \| None = None` → `= 0` | `Ran 1 test in 0.001s` FAILED — `:235` `Tuples differ: (0, None) != (None, None)` | **not probed in this window** | stays deleted pending |
| S22 | test_provider · `test_a_non_string_text_delta_is_dropped_not_stringified` | `provider.py:89-90` `if isinstance(piece, str): text.append(piece)` → `if piece is not None: text.append(str(piece))` | `Ran 1 test in 0.000s` FAILED — `:249` `'real42' != 'real'` | **not probed in this window** | stays deleted pending |
| S23 | test_replay · `test_a_round_trip_transcript_loads` | `replay.py:87` `or not data` → `or data` (every non-empty transcript refused) | `Ran 1 test in 0.002s` FAILED (errors=1) — `:92` `ValueError: … is not a transcript` | **not probed in this window** | stays deleted pending |

**Split, 23 = 6 + 1 + 3 + 1 + 12:**
- 6 restored on measurement (S01, S05, S06, S07, S09, S10);
- 1 restored by A2 with E\* not yet run (S19);
- 3 stay deleted because named E\* reddens (S02, S03, S04);
- 1 stays deleted because no one-hunk σ reddens T (S08);
- 12 not probed in this window (S11–S18, S20–S23), each T-red at base under its planned σ. **They are the next window's.** The next window needs only the E\* half, one ~10-min run each; the σ diffs are ready in `4575/sigma/`.

**S08, why no one-hunk σ reddens T.** T inserts its poison row with `source_channel` `bogus_channel`. Since 0010, `intake_overflow.source_channel` is generated from the payload, and `_CLAIM_SQL` claims only `WHERE tenant_id = %s AND source_channel = %s`. So the arriving `member_web` report's drain never reaches the poison row.
- My one-hunk σ S08 (poison raises) leaves T `OK`.
- The claim unscoped alone, S08c (`damper.py:518` `AND source_channel = %s` → `AND %s::text IS NOT NULL`), leaves T `OK` (`Ran 1 test in 20.180s` / `OK`), because the quarantine catches the claimed poison.
- Both together, S08b (two hunks), turn T red: `Ran 1 test in 20.122s` FAILED (errors=1), `ValueError: unknown source_channel 'bogus_channel'`.

T therefore witnesses only a two-hunk failure. By the brief's letter it stays deleted. *Disclosed:* my first S08b/S08c diffs wrote `%s IS NOT NULL` with no type cast. PostgreSQL refused the untyped parameter (`IndeterminateDatatype`), which reddened T for a reason that is not the law. Those two runs are kept as `rec/VOID-*` and are not used.

## 5. Red first, then green — each restored test under its σ, on my bytes (`4575/redfirst.py`)
Every run's σ was reversed with the product sha and the tree asserted unchanged (`True True`). Output, verbatim:
```
D4566-P1-causes-keep-structural-skip | ['Ran 1 test in 15.516s'] ['FAILED (failures=1)'] | ('test_pipeline.py', '1695', 'test_a_SKIPPED_U5_neither_DEGRADES_the_pass_nor_PULLS_A_HUMAN') | AssertionError: Lists differ: ['not_dispatched'] != [] | True True
D4566-P2-U5-detail-wording | ['Ran 1 test in 16.763s'] ['FAILED (failures=1)'] | ('test_pipeline.py', '1663', 'test_U5_IS_NEVER_ASKED_and_the_ROW_SAYS_SO') | AssertionError: 'no candidate list' != 'no candidate list was available' | True True
D4566-N1-0014-intake_priority-NOT-NULL-dropped | ['Ran 1 test in 16.790s'] ['FAILED (failures=1)'] | ('test_triage.py', '432', 'test_a_report_with_NO_TIER_is_refused_BY_NAME') | AssertionError: NotNullViolation not raised | True True
D4566-N2-0014-reports_by_card-index-dropped | ['Ran 1 test in 16.273s'] ['FAILED (failures=1)'] | ('test_triage.py', '448', 'test_the_per_card_report_index_EXISTS') | AssertionError: 0 != 1 : 0014's index statement vanished | True True
D4566-N3-order-tiebreak-dropped | ['Ran 1 test in 15.757s'] ['FAILED (failures=1)'] | ('test_triage.py', '466', 'test_the_sort_ASKS_for_a_deterministic_tiebreak') | AssertionError: Regex didn't match: '(?s)ORDER BY .*created_at,\\s*card_id' not found in "\nSELECT g.card_id, … | True True
D4566-N4-0008-intake_overflow_age-index-dropped | ['Ran 1 test in 16.009s'] ['FAILED (failures=1)'] | ('test_damper.py', '1203', 'test_queue_age_read_is_indexed_at_flood_scale') | AssertionError: Regex didn't match: 'using intake_overflow_age\\b' not found in "Aggregate  (cost=63.00..63.02 rows=1 width=32)\n  ->  Seq Scan on intake_overflow … | True True
D4566-C1-Abstained-cause-opened-to-str | ['Ran 1 test in 0.002s'] ['FAILED (failures=1)'] | ('test_understand.py', '50', 'test_an_abstention_must_say_why') | AssertionError: ValidationError not raised | True True
D4566-C2-claim-rationale-confidence-defaulted | ['Ran 1 test in 0.001s'] ['FAILED (failures=3)'] | ('test_understand.py', '58', 'test_every_claim_carries_its_reasoning_and_confidence') | AssertionError: ValidationError not raised | True True
S19-u7-struck-fields-refuse-null-too | ['Ran 1 test in 16.263s'] ['FAILED (failures=1)'] | ('test_understand.py', '910', 'test_U7_still_drafts_its_TEN_fields_with_the_two_left_NULL') | AssertionError: Abstained(abstained=True, cause='invalid_output', detail='2 field(s) off contract', failure_kind=None) is not an instance of … | True True
S01-intake-transaction-dropped | ['Ran 1 test in 16.502s'] ['FAILED (failures=1)'] | ('test_intake.py', '105', 'test_intake_is_one_transaction') | AssertionError: 0 != 1 : a failed intake must leave NO card behind — the atomicity law (§5.7) | True True
S05-damper-drops-burst-duplicate | ['Ran 1 test in 16.999s'] ['FAILED (failures=1)'] | ('test_damper.py', '240', 'test_the_burst_throttle_never_drops_anything') | AssertionError: 'collapsed' not found in ('admitted', 'overflowed') | True True
S06-content-key-symbol-bodies-share-one-key | ['Ran 1 test in 16.687s'] ['FAILED (failures=1)'] | ('test_damper.py', '457', 'test_symbol_only_bodies_are_not_all_one_key') | AssertionError: 'overflowed' != 'admitted' | True True
S07-drain-drops-occurred_at | ['Ran 1 test in 17.350s'] ['FAILED (failures=1)'] | ('test_damper.py', '592', 'test_drain_preserves_occurred_at_door_f5') | AssertionError: None != datetime.datetime(2026, 7, 31, 2, 14, tzinfo=datetime.timezone.utc) : the reporter's own 'when' must survive the queue | True True
S09-empty-tick-reports-age-zero | ['Ran 1 test in 16.646s'] ['FAILED (failures=1)'] | ('test_drain_worker.py', '200', 'test_a_tick_on_an_empty_queue_is_a_noop') | AssertionError: 0.0 is not None | True True
S10-seal-moves-before-insert-no-transaction | ['Ran 1 test in 16.859s'] ['FAILED (failures=1)'] | ('test_pipeline.py', '2326', 'test_a_FAILED_EVENT_rolls_the_card_move_BACK_too') | AssertionError: 'triage_review' != 'understanding' | True True
rc=0
```
**Green:** all 15 are `ok` in the one-process run of §6 with no σ applied.

The `D4566-*` diffs are door 4566's own, copied from `383a960a…/scratchpad/4566/concern3/`. Each `git apply --check` gave rc 0 and each is one hunk (sha256 16: N1 `bb655970d5df3122`, N2 `bb828d0547d3b618`, N3 `88133531c58c3a8b`, N4 `a1922e388d80f920`, C1 `5ef51d437b62a6fc`, C2 `e21055884081c785`, P1 `2dc8e516c11ccae8`, P2 `2a9b1fb2e246773e`). The door already ran E\* under them on maker 4555's bytes; I did not re-run E\* for those eight.

## 6. The touched modules, one process
Command: `SPINE_TEST_WORKER=4575 python3 -m unittest -v` over the eleven batch modules plus `test_tenancy_guard` and `test_suite_integrity`, in the door's shard order. A test file containing SQL changed, so those two ran as well.
- **Before (`2b96f669`):** `Ran 252 tests in 292.826s` / `OK`
- **After (`199c7e03`'s tree):** `Ran 267 tests in 283.801s` / `OK`

Per module, counted from each log's `-v` lines (252 and 267 `... ok` lines respectively):

| module | 96a6c051 (ast) | 2b96f669 (run) | after (run) |
|---|---:|---:|---:|
| test_damper | 60 | 53 | 57 |
| test_drain_worker | 14 | 13 | 14 |
| test_full_loop_rehearsal | 1 | 1 | 1 |
| test_intake | 18 | 15 | 16 |
| test_pipeline | 83 | 75 | 78 |
| test_provider | 12 | 10 | 10 |
| test_replay | 11 | 10 | 10 |
| test_taxonomy | 8 | 7 | 7 |
| test_triage | 19 | 16 | 19 |
| test_understand | 42 | 32 | 35 |
| test_walk_front | 5 | 3 | 3 |
| test_tenancy_guard | — | 11 | 11 |
| test_suite_integrity | — | 6 | 6 |

(273 → 235 → 250 over the eleven batch modules; +15.) The E\* baseline on my pre-commit bytes: `Ran 522 tests in 604.871s` / `OK` (26 modules). Afterwards only test comment lines and restored non-E\* test functions changed.

## 7. The gate, the checker, the push
- `python3 tools/archmap.py --check` (subprocess, cwd = the worktree) → `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, exit 0.
- `python3 evals/check_landing.py --base 96a6c05129f70a03cc4f224ec58ea096cd113305 --head HEAD` ran as its own process in `gate_push.py`, which pushes only on its exit status. Verbatim:
  ```
  check_landing: base 96a6c05129f7  head HEAD  2 commit(s)  9 path(s)
  • sealed set: ✓ none of the 12 sealed paths touched, no never-open lane touched
  • append-only: ✓ 2 path(s) checked; 2 standing, 0 declared by this landing's landing-append-only trailer
  • trailers: ✓ 2 commit(s), parsed by `git interpret-trailers --parse`
  • digests: ✓ 0 claim(s) added, 0 checkable against the tree
  • person-data: ✓ clean over 75 added line(s) in 3 file(s) (packages/spine/pii.py; exemptions: 1 row(s) from packages/spine/tests/test_fictional_register.py)
  check_landing: ✓ all five checks clean
  check_landing exit 0
  ```
- `git push origin claude/batch-front-4575:refs/heads/claude/batch-front-4575` → ` * [new branch]        claude/batch-front-4575 -> claude/batch-front-4575`, `push exit 0`.
- The trailers, parsed (`git interpret-trailers --parse`), contiguous:
  ```
  Landing-Basis: unattended · rulings 89 99 110 · exchange/RULINGS_2026-09-25.md at 96a6c051
  Co-Authored-By: Claude Opus 5.5 (1M context) <[an address-shaped token the person-data guard refuses, redacted]>
  Claude-Session: https://claude.ai/code/session_01MFUVHVfGpZ7YgBvUT5U49C
  ```

## 8. The register entry (door 4566 A4) — a placeholder until the landing
The sha on main exists only at the landing; the hand fills `<landed sha …>` then.

> Deletion batch · front share (G1, investigator 4540) · maker 4555, cured after door 4566 by maker 4575 · branch `claude/batch-front-4575` (`2b96f669` + `199c7e03`) · **23 tests removed** (not 38): 3 E named (the full loop ×2, the living loop ×1); 4 folded into `test_full_loop_rehearsal::…ONE_INCIDENT…` step ②; 16 "nothing caught". Of those 16, 3 stay deleted because σ reddens named E\* (S02–S04); 1 because no one-hunk σ reddens it (S08); 12 are **not yet probed** on the E\* half (S11–S18, S20–S23; the next window's). 15 restored byte-equal from `96a6c051`: door 4566 B1 ×2, B2 ×6, the U7 over-refusal control (A2), and 6 "nothing caught" rows a one-hunk σ reddened with all 195 named E\* green. · revert: `git revert <landed sha of 199c7e03> <landed sha of 2b96f669>` (newest first).

## 9. What the brief asked that I did not do, or did differently, and why
- **12 of the 23 rows are not probed** (the E\* half of S11–S18 and S20–S23; S19's E\* also not run). The founder's stop, relayed by the coordinator, arrived while S10 ran. I finished S10 and started nothing after it. To stop the driver without killing a run mid-σ, I moved the next σ's diff aside (`sigma/S11…diff` → `HOLD-…`). The driver then halted on reading it, before any apply. I restored the name afterwards and the product tree was clean (`git diff --quiet -- packages/spine/understand packages/spine/intake` rc 0).
  - *Disclosed:* I first moved S07's diff by mistake, believing S06 was the run in flight. S07 had already finished (its record is complete and its diff was read at its start). I moved it back unchanged.
- **The subject line differs from the brief.** The brief's subject ends "(… the 23 probed)". That would be false, so the commit says "10 of the 23 probed".
- **check_landing base:** I used `96a6c051`, on the coordinator's word. The brief asked for origin/main at fetch (`e04556f5`, then `23cf69b7`), which is not an ancestor of HEAD (the branch is not re-cut), so the checker would refuse it.
- **E\* is 26 modules / 195 named tests**, not the brief's 25. Doctrine §8.8 (2026-09-25 19:00 IST) admitted `test_terminal_organ`'s eight tests and others, so I read the doctrine's current list. On every σ probed, `test_terminal_organ` had 0 reds (per-module red counts are in `rec/Snn.estar.json`), so the 25-module reading gives the same acts.
- **Co-Authored-By** carries `Claude Opus 5.5 (1M context)`, the harness's attribution form, instead of the brief's `Claude Opus 5.5`. The checker requires only the key. `Claude-Session` is this session's, as the coordinator instructed.
- **S10's σ is one hunk holding two edits** (transaction dropped + move placed before the seal). The test's own docstring proves no single-edit σ can redden it in either statement order. The hunk is the door mutant it names.
- **T at base** ran with T's module overlaid by its `96a6c051` bytes inside my worktree, not by moving HEAD. The product bytes are identical at both shas (asserted), and every overlay was restored and hash-checked.
- **No `ponytail:` line existed to correct** (§3).
- **Disclosed slip:** one command chain began `cd $W` (the worktree) to run `archmap --check`. That is the §3.20 shape. It touched no record; I re-ran archmap through a subprocess cwd, and that result is the one quoted.
- **Not re-derived by me:** door 4566's E\* runs under its eight σ (B1/B2) on maker 4555's bytes. I relied on its report for the E\* half of those eight and re-ran only T (red-first) on my bytes.

## 10. Cost
- **Tokens:** the session counter read 14,957,863 left at my first action and ≈ 14,633,000 at this report, so **≈ 0.32 M tokens** (the counter's granularity; not a billing figure).
- **Wall:** first command 2026-09-25T21:09:20Z; push verified 23:23:34Z (≈ 2 h 14 min).
- **Local compute, all on `spine-intake-test-pg-4575`:**
  - the before-run ≈ 5 min;
  - T at base under 23 σ plus the three S08 variants ≈ 15 min;
  - E\* baseline + 10 σ runs, 541–605 s each, ≈ 1 h 38 min;
  - red-first ×15 ≈ 4 min;
  - the after-run ≈ 5 min.
- **Tool calls:** about 110, not machine-counted.
- **Agents spawned:** none. Nothing delegated.

/private/tmp/claude-501/-Users-<user>/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad/makers/batch-front-cure-MAKER-4575.md
