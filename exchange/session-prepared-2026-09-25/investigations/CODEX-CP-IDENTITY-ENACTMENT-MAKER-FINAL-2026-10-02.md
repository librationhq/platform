# CP identity and enactment contract — maker final

## 1. Ordered artifact manifest

Both proposal files are saved. They remain unchanged following root’s two final review questions.

| Artifact | Bytes | Lines | SHA256 |
|---|---:|---:|---|
| [Contract report](/Users/deepankerseth/Work/.libration-platform-worktrees/claude-continuation-20260923/exchange/session-prepared-2026-09-25/investigations/CODEX-CP-IDENTITY-ENACTMENT-CONTRACT-2026-10-02.md) | 46,161 | 234 | `b37d6839c8f69c3ce0af398fae4f227abe1af2723e30226005e677a9b9e60da6` |
| [Closed schema](/Users/deepankerseth/Work/.libration-platform-worktrees/claude-continuation-20260923/exchange/session-prepared-2026-09-25/investigations/CODEX-CP-IDENTITY-ENACTMENT-CONTRACT-2026-10-02.schema.json) | 38,597 | 1,748 | `c5f087a4cdf2da85b98fac914267b3c9b52bc93f43fc25c84f9619d2965b5c62` |

The files supply the proposed CP-F1/CP-F4 contract. Two finite specification corrections below remain necessary before acceptance. This final records them explicitly; it does not silently change the saved bytes.

## 2. Expected-decline correction

Root’s finding is correct. Saved report line47 requires a primary-quality opportunity for every admitted allocated model case, while line59 defines ordinary E without an explicit ANSWER filter. The schema also permits `primary_quality` with `DECLINE`. Those statements leave a contradictory path for a genuinely expected-decline-only case.

**The needed replacement invariant is:**

1. An admitted allocated case keeps exactly one reviewed primary allocation/stratum, including when its expected behavior is DECLINE. Allocation membership does not itself create answer-quality credit.
2. A case whose complete reviewed primary-target contract requires ANSWER has exactly one required model opportunity with:
   - `macro_role="primary_quality"`;
   - `expected_behavior="ANSWER"`;
   - target matching the reviewed primary target;
   - the complete, predeclared assertion set for that target.
3. A genuinely expected-decline-only case has **zero** `primary_quality` opportunities. Its complete primary-target opportunity has:
   - `macro_role="decline_only"`;
   - `expected_behavior="DECLINE"`;
   - `required=true`;
   - its reviewed primary allocation/stratum retained.
4. Each required opportunity has one frozen qualification slot at `repeat_index=0`, `attempt_index=0`, `role="qualification"`, `required=true`. Extra diagnostic attempts cannot replace that slot.
5. For ordinary primary stratum \(s\), the fixed answer-required set is exactly:

   ```text
   E_answer(s) = {
     slot_uid |
     slot.required = true
     and slot.role = "qualification"
     and slot.repeat_index = 0
     and slot.attempt_index = 0
     and opportunity.required = true
     and opportunity.execution_basis = "model"
     and opportunity.macro_role = "primary_quality"
     and opportunity.expected_behavior = "ANSWER"
     and opportunity.primary_stratum = s
     and case.admission = "admitted"
     and case.allocation_kind = "allocated"
   }
   ```

6. C/W/D/M partition **that exact set**. An actual decline in an ANSWER-required opportunity is D and remains in its denominator. A DECLINE-expected opportunity is outside `E_answer(s)`, irrespective of its observed outcome.
7. Required `decline_only` slots form a separately frozen expected-decline cohort. Its correct declines, incorrect behavior, missingness, hard duties and legacy conformance are reported separately. They provide no ordinary answer-macro numerator or denominator credit and acquire no blanket new 100% floor.
8. `primary_quality + DECLINE`, `decline_only + ANSWER`, multiple primary-quality opportunities for one case, or an ANSWER-required allocated case without its required primary-quality slot are structural refusals. An expected-decline-only case without a required decline slot is incomplete/refused according to the missing versus contradictory binding.
9. Unresolved expected behavior remains explicitly unresolved. It cannot be classified as expected decline, manufactured into ANSWER, omitted from allocation, or used to claim a complete required population.

An expected-decline-only case therefore remains allocated, retains conformance and applicable hard obligations, and has a required decline qualification slot. **It neither forces an ANSWER opportunity nor contributes its D to the answer-required macro.**

This corrects saved §2/§3 and requires corresponding schema relational checks. No actual case has been classified or reassigned.

## 3. Review-subject correction

Saved report line205 already gives one computable manifest-review projection:

```text
subject_sha256 =
  SHA256(CJSON-CP1(manifest with reviews=[] and state="draft"))
```

That projection preserves substantive manifest fields while removing its own review collection and mutable review state. The complete manifest has a separate digest.

However, the saved contract does **not** completely define the subject boundary for every individual primary, semantic, family, admission and language review. “Exact subject SHA” plus an unspecified core is insufficient. Root’s second finding therefore also requires a finite correction.

### Required detached boundary

For each individual review, `review.subject_sha256` must hash the **complete canonical bytes of one separately frozen substantive subject artifact**, using CJSON-CP1. It does not hash a complete object containing that review, its digest, or a reference to its own review artifact.

The mandatory construction order is:

1. Freeze source and governing-authority references.
2. Construct the complete substantive subject artifact.
3. Canonicalize and hash that subject.
4. A different checker reviews those exact bytes.
5. Freeze the detached review artifact containing that subject digest, maker, checker, verdict and evidence references.
6. Hash the detached review artifact.
7. Populate the manifest’s applicable review/adjudication reference with that artifact’s exact path, digest and selector.
8. Build and hash the manifest core; review it separately.
9. Build and hash the complete reviewed manifest.
10. Bind any later actual enactment and run-plan record externally.

The subject boundaries must be literal and complete:

| Review kind | Frozen subject contains | Review fields excluded from that subject |
|---|---|---|
| Primary assignment | Exact source identity, allocation status, primary stratum, primary target, secondary tags and the complete assignment rationale/authority references | Its own `primary_review_ref`, review verdict, review digest |
| Semantic adjudication | Exact source identity and local assertion/target; complete truth, expected behavior, hard applicability, producer/consumer, privacy, clock, failure/recovery and human-terminal conditions | Its own `adjudication_ref`, review verdict, review digest |
| Family independence | Family identity, complete member identity set, asserted independence/correlation and complete basis/evidence references | Its own `review_ref`, review verdict, review digest |
| Language basis | Actual population identity set, language assignments, selected required language codes, counting rules and complete selection/basis references | Its own language-review reference, review verdict, review digest |
| Admission/inclusion | Exact source identity/group, admission and allocation decision, historical flags, inclusion/exclusion/hold reason and governing references | Its own admission-review reference, review verdict, review digest |
| Manifest review | The saved exact manifest projection: `reviews=[]`, `state="draft"`; all substantive fields and already detached individual-review references retained | Manifest review collection and final review state |

These are **detached subjects**, not arbitrary projections that an implementation may select after seeing a result. Their schemas/selectors must be fixed before review. Fields excluded above belong in the detached review envelope or the later manifest wrapper; they are not silently discarded from the complete evidence package.

No subject may contain a downstream review digest or reference that depends on that subject’s hash. A reference cycle is a structural refusal. Definition/family identity derivation must use the already frozen substantive definition/basis artifact, never the later review envelope or its own derived manifest row.

The saved manifest rule addresses its own review cycle. The remaining individual-subject boundaries above are the required additional identity correction, **not a claim that the saved schema already proves them**.

## 4. What the saved preparation provides

Subject to those two corrections and independent review, the proposal supplies:

- Canonical byte rules and five literal canonicalization vectors.
- Source-case, assertion-set, opportunity, slot, observation and failure identities.
- Fixed populations, explicit missingness, exact replay idempotence and conflict refusal.
- Retention of caught wrong claims, failed qualification attempts and prior hard failures.
- Separate legacy conformance, deterministic-system evidence, expected declines and ordinary answer-quality accounting.
- Exact proposed APIs and source-file allotments, preserving existing `grade` and `grade_live` behavior until an independently checked change is enacted.
- Thirty-five named future positive, negative, replay, missingness and bypass controls.
- Explicit classification of ordinary additive source work versus reserved grading, pin, floor and enforcement changes.

The 824 allocation, 86 candidates, 11 held items and original1378 register denominator are preserved as source-bound inputs. This task performed no new census or admission.

## 5. Acceptance and source limits

**CP-F2 remains unproved.** Actual per-assertion truth, primary assignment, producer/consumer, privacy, clocks, failure/recovery, human-terminal semantics and language population require their specified independent evidence. Inspected vocabulary and eleven axes are not a complete assertion inventory.

The admitted gate sources establish a generic state-spec discovery path. They do not establish an existing dedicated CP grading gate, actual CP module membership, or a grade invocation that executed. Those concrete bindings remain ordinary implementation/evidence assignments.

D11/Answer32 and PR236 govern the proposed accounting. Actual grading activation, affected source/pin amendments and any reserved safeguard/enforcement change remain unperformed. The current 2300-line constitution exceeds its stated1500-line sitting limit; no exemption is claimed. Unaccepted constitutional r2 is not an enacted dependency, and root’s separately identified materialization failure-path defect remains outside this assignment.

Structural checks performed with standard-library JSON/text processing found:

- 22 schema definitions;
- 97 resolved local references;
- 20 closed object schemas;
- zero required/property-set mismatches.

These checks establish internal structural facts only. No external schema validator, repository import, candidate consumer, test, grading run or witness execution occurred.

## 6. Closure

Requested model: GPT-6.1 Sol High. Served model/effort telemetry was unavailable; it is not asserted.

Task clock: **2026-10-02 01:15:27–01:45:06 UTC**.

Only the two authorized proposal files were created. No product, sealed or prior-version file was changed. No corpus narrative access, repeated census, provider/network/paid call, held-source access, candidate execution, container operation or new agent occurred. Displayed source output followed the redaction wall.

I am the maker. Neither these artifacts nor the two final corrections constitute independent acceptance. Work stops here for root’s review and preservation.