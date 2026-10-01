# Independent C1–C5 recheck

## Verdict

The correction substantially repairs the original plan. **C2’s accounting contract and C5’s preservation/durability contract are SAFE at specification level.** The selected Python architecture and consolidated file/interface map remain supportable.

**The complete operational plan and implementation/witness dispatch remain REFUSED pending three finite corrections:**

1. Complete byte definitions for the parent-control protocol and every typed return.
2. An explicit failure path after the absolute deadline is consumed, including lock ownership and conservative persistence.
3. A literal allocation of subcontrols, repetitions, interruptions and mutants to non-reusable run/generation slots.

Actual runtime provenance, RSS support and filesystem/process behavior remain factual prerequisites. They are not additional founder questions.

| Claim | Verdict |
|---|---|
| This independent recheck | **Complete** |
| Finite preparation and accounting/durability principles | **Qualified SAFE** |
| Complete operational specification | **REFUSED pending the three corrections above** |
| Implementation or witness dispatch | **REFUSED** |
| Implemented offline instrument or standalone acceptance | **Unavailable** |
| Numerical monetary exposure | **Unavailable** |
| Measured expected cost | **Unavailable** |
| Q22 or first paid measurement authority | **Not ready; no authority supplied** |

## 1. Basis and independence

I authored neither B’s correction nor any source/witness implementation. I previously authored the independent door whose findings this correction addresses.

This review is T0, off cliff and report-only under founder219/220. Requested configuration remains GPT-6.1 Sol High; served model and effort were not exposed.

I read the complete recheck brief, complete correction brief, complete prior door and complete 951-line correction. I read current PR230/231, R143/R209 and the complete current provisional-settings record. Prior-plan reads were confined to relevant retained contracts. No source census, retained joins or earlier allocation arithmetic was repeated.

Verified source index:

| Record | Bytes | SHA256 |
|---|---:|---|
| Recheck brief | 7,489 | `5dc5f60077c143d9b0d9b54b7a73f1bfe136ac4558ec11443e23df1cdc165083` |
| Correction brief | 8,014 | `c8687d0cbd436f23ebe1ff58d60fa58aa2e663ba8da0616593ed105880600ae6` |
| C1–C5 correction | 61,972 | `7e36d71b56406a3be2b92be217ece75de15be47b4004b9705277ebc327938e33` |
| Prior independent door | 29,402 | `cf27ffb1eee012a7c2505c6286152ae090bd8273147cc667f9207957f790e693` |
| Current `PROVISIONAL_SETTINGS.md` | 17,953 | `a7b45cd03e8d756021cdbb698bbf257c2dd3a4bf02904a9d7444bf2f64dccac3` |
| Current `PRESUMED_RULINGS.md` snapshot | 630,717 | `87ca5742aceec5e8c2b0e250d5ea3a2cc85faa9ce585a0c52352a1e449217094` |

The original preparation and execution supplement matched their preserved identities. All conclusions below are static specification judgments.

## 2. Exact remaining defects

### F1 — P1: the control protocol is not completely byte-defined

**Claim/source:** correction:125–160 asserts a 64-byte header and 512-byte typed records.

The individually sized header fields account for **59 bytes**:

```text
three one-byte enums          3
sequence and record count     8
payload length                8
digest                       32
reserved bytes                8
                             —
                             59
```

Five bytes remain for magic and version, but their individual sizes and exact values are unstated. A four-byte magic plus one-byte version would fit; that is a possible ordinary choice, not an established contract.

The typed record contract supplies field classes and maxima without defining each record type’s offsets, packing, required fields, padding or interpretation. Manifest facts, period/attempt facts, recovery receipts, transaction plans and aggregate returns therefore do not yet have a complete common definition.

**Falsifiable consequence:** source and witness implementations can disagree about a record’s length, digest coverage, amount, operation identity or terminal state while each claims compliance. A supposedly bounded parent may then accept an ambiguous receipt or allocate before validating the intended count.

**Smallest complete cure:** append one literal protocol table defining:

- exact magic/version bytes and every header offset;
- legal operation/message/flag combinations;
- sequence origin, transitions, permitted terminal states and EOF/exit requirements;
- digest coverage and total-stream/count reconciliation;
- each typed record’s exact 512-byte layout, ASCII/numeric grammar and zero padding;
- packing of records into frames and separation from opaque result/diagnostic streams;
- required records for each of the eight operations;
- aggregate-output behavior, including values that cannot fit the control-field bound;
- actionable refusal for every malformed, missing, duplicate or excess state.

Keep parent result parsing confined to these bounded records. Canonical data remains opaque to the parent and is validated through the supervised held-FD seam.

This requires a specification table, not a new general parser or founder fork.

**Limit arithmetic:** the transport limits are not inherently impossible. An 8 MiB canonical result, 1,024 × 512-byte typed records, all 4,096 × 64-byte headers and 256 KiB diagnostics sum to exactly **9 MiB**. The protocol must say which streams count toward that total. The frame-count, frame-size and total-byte limits apply together; their separate maxima need not all be attainable simultaneously.

### F2 — P1: post-timeout persistence needs a bounded path

**Claim/source:** correction:186–195 retains the period lock during termination/reap and says the parent records a conservative partial/frozen outcome before releasing it. The same document requires supervised ledger encoding/validation and one absolute budget with no phase reset.

It does not specify what happens when decoder termination/reap consumes the remaining invocation budget and the next conservative record would require another encoder or validator.

**Falsifiable consequence:** an implementation could reset the budget for cleanup decoding, serialize/validate corruption-prone data unsupervised, or indefinitely retain the lock while trying to produce a new record. Conversely, it could release the lock and acknowledge a state whose conservative persistence was never established.

**Smallest complete cure:** specify the expired-budget branch explicitly:

- No new supervised phase receives a reset deadline.
- No unsupervised ledger/recovery/result decoder replaces the failed child.
- The parent retains ownership through termination and successful reap.
- Name the already-durable intent/reservation or bounded fixed failure record on which subsequent recovery relies.
- If new persistence cannot be established, acknowledge no transaction, release no liability, preserve all existing evidence and return operational failure.
- Define when the owned lock may be released and how the next independent invocation recognizes the incomplete state before admitting anything.
- A later recovery invocation has its own disclosed budget and may establish newly observed durability; it does not manufacture historical acknowledgement.

A bounded constant/fixed-record failure path is possible. Its exact representation and recovery predicate must be declared. Failed signal/reap remains ERROR, never expected-refusal PASS.

### F3 — P2, dispatch-blocking: witness allotment adequacy is unproved

**Claim/source:** correction:568–602 and HOC34/PS-61 allot four run slots and eight generation slots per run for each case. Correction:675–739 requires numerous subcontrols, independent harmful variants, interruption barriers and unchanged-control repair evidence.

The plan does not map those exercises to the allotted slots.

Case27 alone has ten named subcontrols. Several require mutually different terminal outcomes: normal memory observation, unsupported facility, API error, wrong identity, failed setup, termination/reap failure and positive baseline fit. These cannot simply be asserted from one successful run. Some may safely share an aggregate witness result; others need separate instrument invocations and retained state. The proposed map does not distinguish them.

**Falsifiable consequence:** the witness author exhausts the four run slots or eight generation slots, then reuses a pending/result slot, overwrites evidence, omits a mutant or drops an interruption/repetition while reporting all 32 cases complete.

**Smallest complete cure:** append a finite exercise-allocation table before source/witness dispatch:

```text
case / subcontrol / source variant / repetition
→ issued exercise identity and exact run slot
→ expected publication and generation consumption
→ retained interruption/recovery slots
```

State whether the current namespace is a **per-exercise namespace** or the **entire campaign allotment**. If additional separately issued namespaces are needed, enumerate their finite identities and exact expansion. Reconcile file counts, directory counts and PS-61 through append-only correction.

Safely aggregated controls may share a publication only where the table proves that all intended decisions are exercised and separately evidenced. Slot exhaustion still freezes/refuses; it must never trigger reset or evidence deletion.

This is ordinary finite preparation. It does not require a larger indefinite namespace or a founder decision.

## 3. C1–C5 dispositions

### C1 — substantially cured; F1/F2 remain

The corrected division of responsibility resolves the original unsupervised-data-decoding defect in principle:

- External checked startup identity precedes launch.
- Manifest authority comes from externally fixed expected digests.
- Every manifest, snapshot, recovery, period, ledger, result and generation decoder has a fixed supervised operation.
- Same-buffer hashing/parsing and held-FD result validation avoid pathname reopen.
- Size admission precedes untrusted allocation.
- Children close unassigned descriptors and receive fixed operations rather than input-selected modules or callbacks.
- The parent hashes opaque streams and accepts bounded control facts.
- Directory-FD access is accurately described as fixed-code discipline, not kernel-enforced read-only capability.
- Sequential supervised phases share one absolute deadline.

The parent remains trusted code with finite buffers and arithmetic. This is not an arbitrary-code OS sandbox or a hard bound on trusted startup, filesystem calls or total command elapsed time.

**Disposition:** qualified SAFE architecture; complete C1 closure waits for F1/F2.

### C2 — SAFE accounting contract

The corrected logical attempt identity is stable across governing-basis refresh. Execution identity and governing accounting basis are separate.

The admission invariant includes baseline incurred, external reservations, unknown liabilities, settled local charges and unresolved local exposure. Atomic settlement incorporates the final charge before releasing only the proved unused remainder. Identical final replay is idempotent; changed final evidence conflicts.

I symbolically checked the required counterexamples:

| Counterexample | Required result |
|---|---|
| Cap10, reserve7, final5 | Settled5; available5; new7 refused |
| Duplicate identical final receipt | Charge remains5 |
| Interrupted settlement before durable completion | Prior ceiling or conservative uncertainty retained; no apparent balance10 |
| Durable settlement, lost client acknowledgement | Replay returns existing settled5 |
| Observed9 against ceiling7 | Preserve9 and freeze, even though cap10 arithmetically leaves1 |
| Refresh includes settled5 with attribution | Count once |
| Refresh omits settled or unresolved liability | Freeze/refuse |
| New period omits prior uncertainty | Freeze |
| Changed execution under existing attempt | Conflict |

Two implementation interpretations must be pinned in the protocol/schema:

1. “Observed charge to date” means the proved **cumulative liability**, with receipt attribution preventing duplicate incorporation. It must not mean merely the largest individual partial receipt.
2. Arithmetic and aggregate-field overflow refuses visibly; it never clips a charge, wraps an amount or converts unknown into zero.

The refresh attribution mechanism, receipt encoding and checked lock/publication primitives may be implemented by the maker once the complete contract is frozen. No actual charge/account evidence is supplied by these synthetic examples.

**Disposition:** SAFE semantic accounting cure; runtime acceptance remains owed.

### C3 — literal consolidation reconciles

I independently counted the proposed file blocks:

```text
11 source/build
12 witness
17 manifest/schema/cohort
28 snapshots
 7 publication
—
75 named files
```

The runtime expansion also reconciles to **7,744 file slots and 160 directories**. This verifies the expansion arithmetic, not F3’s adequacy for the complete witness campaign.

The eight application modules, seven public operations and eight internal supervised operations have explicit maps. Historical native executable references are withdrawn. Native source is limited to the conditional thin RSS binding.

Production and witness closures are separate. Witness socketpair support does not add production socket capability or authorize a network connection. Historical provider/model fields remain opaque metadata and cannot choose live dispatch, configuration or pricing.

The proposed 256 runtime-asset records per closure are receipt limits. They authorize no discovery, read, copy or installation of unlisted assets.

**Disposition:** SAFE consolidation, subject to F1/F3 and actual issued runtime/root receipts.

### C4 — registration matches; completeness remains qualified

I compared **all 41 HOC rows** with actual PS-28–68. Every row matched by:

- consecutive ID mapping, `PS number = HOC number + 27`;
- value, unit and scope;
- reason and history;
- revision trigger and observation;
- source/control consumers.

There were no field mismatches.

PS:44–46 correctly retains UNMEASURED status, fictional fixed-data scope, preserved denominators/floors and no execution grant. Registration fixes record absence; it proves neither suitability nor support.

The revised matrix explicitly assigns the previously omitted corruption, Unicode/duplicate-key, lock identity, no-overwrite, unknown-artifact, resource and exhaustion controls. Case27 correctly withdraws the native arena and hard Python/whole-process RSS claims.

F3 still prevents calling the witness allotment complete.

The numeric contract is supportable with these retained implementation obligations:

- Use the inherited canonical unsigned probability grammar and reject signs, exponents, whitespace alternatives, booleans, null and nonfinite values.
- Enforce byte admission before decode; Unicode, duplicate-key, structure and schema checks remain inside supervised decoding.
- Bound ordinary/control integers and exact rational operands before costly work; check results too.
- Apply a defined counted-operation budget.
- Preserve exact rational results separately from labelled approximate irrational displays.
- Pin approximation method and rounding; precision80/display12 alone is not proof of an error bound.
- Preserve expected denominators and unknown/refusal observations on every limit failure.

Routine choices such as concrete function names, exact checked arithmetic implementation and a no-overwrite primitive can be delegated after the specification and controls are frozen. Their factual support and behavior must then be demonstrated.

**Disposition:** registration SAFE; resource/control implementation and dispatch readiness remain refused.

### C5 — SAFE preservation and durability contract

The conflicting cleanup rules are cured: no separately allotted non-evidentiary scratch file exists, so cleanup deletes no files.

The selected contract preserves owner, intent, pending, partial, locks, generations and liabilities. Successful file and directory synchronization precede acknowledgement. A marker alone establishes neither final synchronization nor historical acknowledgement.

Restart may establish **newly observed current durability** through a validated new recovery generation and successful synchronization. It cannot invent a prior acknowledgement or release capacity merely from surviving marker presence. Slot exhaustion preserves and freezes.

The tranche control is correctly narrowed to specification/arithmetic. It accepts no implemented tranche issuer. Selecting that alternative later requires its complete manifest/interface/witness delta.

**Disposition:** SAFE C5 specification. F2/F3 and actual filesystem witnesses remain prerequisites to operational acceptance.

## 4. Challenge to PR230/231 and PS adoption

**PR230:2174–2176:** selecting pinned Python and withdrawing the full native stack is defensible for fixed-data parsing, hashing and exact arithmetic. The conditional RSS binding remains a factual necessity question. No evidence justifies a whole native supervisor or custom parser/hash/statistics stack.

PR230’s requirement for complete C1–C5 cures before implementation/witness dispatch remains unsatisfied by F1–F3. Root must not promote the correction’s self-dispositions into independent closure.

**PR230:2178 and PR231:2190:** the 41 registrations are exact and properly qualified. Their adoption is valid as a provisional exercise record. It does not establish that the 45-second budget, RSS trigger, sampling target, arithmetic limits or witness slots fit the workload. Each remains challengeable and revisable with preserved obligations.

**PR231’s floor clauses:** this recheck does not repeat the C33 floor review. Its retained incorporated-floor and no-promotion boundaries remain operative; offline resource refusal cannot alter those floors.

**Necessary qualification to the sequence:** the selected operational ledger is an ordinary design choice for the operational claims it elects to prove. It is not a factual prerequisite to preparing actual cost inputs. Correction:904–910 must not be treated as requiring all operational infrastructure to finish before workload/counting/billing preparation begins.

## 5. Simpler cost-evidence route and retained guarantees

Root can prepare a defensible **named numerical exposure package** without first completing this synthetic concurrent-ledger instrument.

A finite, read-only calculation package can provide:

1. One frozen workload with every request, variant, grader, repeat, retry and bounded attempt.
2. Exact prompt/state/framing limits and a permitted pinned counting basis.
3. Exact selected dispatch/version and effective billing rules.
4. Conservative treatment of interrupted and unknown-charge attempts.
5. A compatible dated allocation basis containing incurred, external reservations, unknown liabilities and the proposed allotment.
6. Exact arithmetic, category/rounding rules, typed unknowns and an independent calculation check.
7. An explicit freshness condition requiring revalidation before the proposed fire.

This preserves all guarantees relevant to the **numerical evidence claim**. It does not claim concurrent reservation enforcement, crash-recoverable instrument acceptance or measured expectation. Those operational claims retain their own selected proof obligations.

A fresh allocation basis may conservatively retain every unresolved ceiling instead of releasing capacity. That can reduce available budget, but it avoids requiring a newly implemented settlement mechanism merely to calculate exposure.

If root later chooses to replace concurrent shared allocation with exclusive custody, it must prove exclusive issuance, non-overlap, uncertainty retention and compatible reconciliation through the complete alternative delta. Ease alone is insufficient.

## 6. Actual cost dependency and next finite stage

No numerical maximum exists here because the correction lacks actual:

- workload/request/repeat/grader/retry identities;
- prompt, state and framing bounds;
- permitted pinned token-count/protocol basis;
- dispatch/version and effective billing categories/rates/cap semantics;
- compatible fresh incurred/reserved/unknown-liability allocation;
- reconciled conservative calculation.

Measured expectation additionally requires compatible observed usage/charges, matched attempts and billing categories, completed/interrupted/missing outcomes, sampling units and uncertainty/representativeness.

Synthetic pricing, legacy cumulative spend and PS registration supply none of those joins.

R143:148–152 still requires the command, measured expected cost and proof statement, followed by the founder’s fire or fresh consent in that firing session. No standing cap authorizes a run.

### Exact next preparation stage

Root may allocate **T0, read-only preparation only**:

- Append F1’s complete protocol table.
- Append F2’s expired-budget lock/persistence/recovery branch.
- Have a distinct witness planner produce F3’s finite exercise-to-slot schedule and reconcile any PS/allotment correction.
- Obtain a separate bounded provenance/support preparation assignment with exact admitted paths for the runtime, linked dependencies, RSS facility and filesystem/process primitives.
- Prepare the named workload/prompt/counting/billing/allocation package independently of the operational repair track.

After those artifacts are preserved, a different checker must assess the complete correction and factual prerequisites before source or witness implementation dispatch. Witness expectations remain independently owned; ordinary and bypass checkers must have made neither source nor witnesses.

No fresh founder choice is ready. Q22 remains unmeasured/unready; no first-measurement exception is prepared. Q26–29 remain pending, and earlier unanswered questions retain their scope.

## 7. Action boundary

No files were written. No source/product imports, builds, tests, support trials, runtime, containers, network/provider/paid calls, price searches, installations, account/config/environment/private access, held-source recovery, broad inventory or delegation occurred.

Whole sensitive/contact/session-reference lines were screened before display. No guard refusal occurred. All specific holds remain.

This report completes the finite recheck and returns the exact corrections for preservation. It establishes no implemented instrument, monetary bound, measured expectation, firing authority or audit-wide promotion.