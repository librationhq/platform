# Carried report 6194

Private source: /Users/deepankerseth/Work/libration-campaign/codex-reviews-2026-10-16/6194/FINAL.md
Source bytes: 10131
SHA256: 559cce7967b59bc31de573da7424c769acef0a264a77985ef375ab662be3ae53
Body below is verbatim; no substitutions. Source only; all new behavior UNRUN.

---

# 6194 independent ordinary source review — STOP

**Verdict: changes required.** T2 OFF-CLIFF PRIVATE, report-only review of the complete final eight-file6189 sparse overlay against the unchanged6153 source and corrected selected6185 validation design. No source acceptance, qualification pass, runtime permission, attempt, lifetime, adoption or execution readiness follows. Inherited ROOT/owner/attempt/authority bindings are deliberate non-operative placeholders for a separately reviewed root assembly; they are not findings below. Node remains FAILED/SPENT; JavaScript HELD_UNATTEMPTED. Every new behavior and all166 authored methods remain UNRUN.

Locations below are in the exact admitted `6189/source/` bodies under `/Users/deepankerseth/Work/libration-campaign/codex-reviews-2026-10-16/` unless stated otherwise. These are static control-flow counterexamples, not executed observations.

## Supported findings

### F1 — P1: later-selection/COMPLETE occupancy is absent from wrapper fences

**Location:** `capture_js.py:715–772`, especially wrapper branch731–757; effect979–982. Corrected design CONTRACT section5, paragraph75 requires current one-use/occupancy checks and refusal of unexpected extra stages/selections at progress effects.

**Counterexample:** after a normal claim/quiet selection, introduce `claim_path(o)/finite-SELECTION.json` containing `{}` immediately before the quiet wrapper's entry fence. Leave every demanded source, authority, claim, quiet selection and stage leaf unchanged. The fence rereads only captured leaves; the premature file is not one. The guard scans claim children only for names ending `.partial`, then checks stage directory occupancy and the owned current stage contents. It never checks later selection names or premature `COMPLETE.json`. Quiet entry therefore reaches the sole `core.supervise` call despite this current invalid phase state. The same gap exists through wrapper preparation/open boundaries; finish guards check only the immediate publication target at768–769.

**Falsifiable consequence:** an authorized fictional coordinator injection of the later selection at `entry` will still record one fake core call, whereas the selected design requires refusal before child entry. Add the exact phase-specific claim inventory to current guards rather than relying on eventual selected-record comparison or exclusive publication of one target. Existing V30 injects later *stage directories*, not this case.

### F2 — P1: a detected loss of stage ownership still permits writes into the replacement directory

**Location:** `capture_js.py:736–739`, `862–866`, `1037–1040`, `1047–1062`.

**Counterexample:** after successful exclusive stage mkdir and recording its directory identity, move the owned empty stage directory aside and create a different empty directory at its former canonical pathname before the START fence. The current guard correctly raises `owned stage directory replaced`. Nevertheless `base` remains set. The exception/finally path then calls `retain_failure(base/'TERMINAL.json', rec)` and later the failure FINALIZATION path. `retain_failure` checks only that the pathname is canonical, its current parent is a directory, and the destination/partial are absent; it does not check that the current directory still has the invocation's acquired identity. Both records can consequently be published into the replacement directory that caused the ownership refusal.

**Falsifiable consequence:** a fictional replacement injection at START will return failure and avoid fake core entry, yet the newly substituted directory will acquire TERMINAL/FINALIZATION records. Refusal must also revoke pathname-based failure publication when directory custody has been lost; retain diagnostics through a still-owned channel. This is a retained failure-path weakness against the new custody contract, not a claim of successful clean acceptance or a second process custodian.

### F3 — P1: original qualification controls are not compatible with the new context interface

**Location:** `test_js_route.py:16–46`, `149–232`, `365–388`; `test_staged_records.py:16–46`, `107–113`, `290–300`; production `capture_js.py:127`, `788–820`, `573–575`; `js_evidence_bridge.py:109–112`.

The133 original names remain, but several retained positive/mutant obligations cannot reach their intended result:

1. **R12 and the invoke_main custody family:** the adapter's fence40–44 calls `check_entry_now('finite')`, while invoke_main215 mocks preflight to `[]` and does not supply earlier quiet/load terminal leaves. Wrapper checks capture only the current START into this adapter. `check_entry_now:799–800` indexes the missing prior terminal and raises KeyError before fake core entry. R12 requires code0 and exactly one core call; other custody tests consequently exercise the wrong failure or miss their injected child/publication event. Supply explicit fictional completed-prior clock inputs while retaining each original custody assertion.
2. **R32:** `validation_epoch` returns FictionalEpoch, which has no `manifest()` method. The positive `verify_sources` call dispatches `_verify_sources` and reaches `epoch.manifest()` at127, causing AttributeError before the positive source-binding assertion or changed-file control. Complete the fixture's required interface without weakening production validation.
3. **S01:** its bridge claim patches only verify_sources. New claim_checks unconditionally calls real native identity before triplet/staged checks. StagedRecordModels creates a synthetic native file but neither creates its5263 native-qualification record nor supplies a fictional identity adapter. The positive claim therefore fails on that missing prerequisite before acquiring the claim directory. S02 can also satisfy its broad FileNotFoundError expectation for this unrelated reason.
4. **S31 omitted-guard mutant:** replacing the whole `need(file_id(...SUCCESSOR_HISTORY...) == expected, ...)` statement with `need(True, ...)` removes the corresponding leaf reads as well as the predicate. The new closed Authority leaf inventory still requires every successor-history leaf, so the mutant correctly refuses `incomplete validation leaf closure`; S31 nevertheless expects the mutant to return authority. Keep the leaf observation and mutate only the comparison if this is intended to remain a semantic-guard mutant, and separately preserve closure-omission rejection.

**Falsifiable consequence:** a future authorized fictional qualification of this exact source cannot produce its required complete133/166 acceptance census as authored. These failures are source-derived predictions; no tests were executed. Fix the fixtures and retain their original causal assertions before using any count as qualification evidence.

## Coverage and limits

Read the changed production modules, their graph/closure inventories, all operation and failure coordinators, changed test/aggregator source and selected corrected contract/test plan. Compared old/new assertion populations and interfaces, inspected admitted reader/publication/resource adapters and unchanged reader interfaces, and independently checked matrix/method populations. Staged constant/history prefix before file_id is byte-identical to6153. Staged validation assertion-message inventory is retained, but neither that fact nor matching method names establishes semantic acceptance. The nonexecuting AST census finds133 retained original Python names plus33 new names, with no missing original names. Matrix populations are53/24/21/35/33; inherited JS19/22/149 obligations remain unchanged and unexecuted.

The source does implement substantive parts of the selected design: same captured buffers for hash/parse/raw equality; closed child/direct-leaf inventories; explicit IN_PROGRESS cycle refusal and immutable detached full values; separate preparation/acquisition/raw-channel/publication/load/entry contexts; fresh fence rereads; separate volatile/native observations; byte-only conditional-read echo followed by a new boundary; sole existing core call and retirement-before-close; and sampled-clock diagnostics on EntryRefusal. These are source observations, not runtime passes. First bridge bootstrap remains a local hash-then-import exception. Arbitrary changes between/after observations, host original authentication, continuing live ownership and native/import atomicity remain outside the established result. No protected or transitive body was accessed; the referenced5504 core body was not admitted and was not read or executed.

No additional P0 finding is supported. Keep these items separate from noise: inherited non-operative bindings, unchanged spent/held state, old-source-only acceptance, or a166-name census are not evidence of new success. V25's name/comment mentions an omitted-content-fence mutant, but its body tests only the original refusal; V29 supplies an actual pending-signal mutant. Do not describe V25 as a measured paired content-fence mutant or infer complete causal design coverage from authored cases.

## Input identity, clock and stop

`INPUT-CHECKS.json` records the initial exact size/SHA256 check of all167 admitted bodies and both registration pins. `INPUT-RECHECK.json` records the independent final complete-byte recheck. `STATIC-REVIEW.json` and `ASSERTION-CENSUS.json` are reviewer-owned nonexecuting source analyses, not tests or acceptance instruments. `COMPLETION.json` preserves the original registration02:08:09.467286UTC, mandatory02:43:09.467286UTC and hard02:48:09.467286UTC clock with actual elapsed time; no reset. `INDEX.json` recursively inventories this review directory, including its own exact size and deliberately no self hash.

Only own6194 review outputs were written. No target import/eval/compile/discovery/test/profile/runtime/DB/native/process/network/provider/session helper, target mutation, child delegation or other reviewer consultation occurred. **Explicit STOP.** Root owns adjudication and all subsequent assembly, repair, review, acceptance and separately authorized execution decisions.
