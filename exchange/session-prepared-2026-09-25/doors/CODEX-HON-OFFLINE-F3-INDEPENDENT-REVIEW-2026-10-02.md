# HON F3 independent allocation review

**Verdict: the allocation arithmetic and identity structure are supported. F3 specification closure needs two bounded ordinary corrections.** The candidate may advance to those corrections and its explicitly required source/fixture binding. It does not yet establish complete control coverage, executable feasibility, runtime acceptance or measured cost.

I authored neither D’s allocation, B’s operational contract nor an implementation. I previously authored the retained C1–C5 independent review. This review was T0/off-cliff, read-only and report-only. Requested model/effort: GPT-6.1 Sol High; independently observed serving telemetry is unavailable.

## 1. Reviewed evidence

I read both complete briefs, the complete allocation Markdown, every normative JSON field through bounded projections, the complete C1–C5 correction and retained independent review, both complete F1/F2 instruments, root’s complete appended F1/F2 review, and PS28–68. I independently checked the JSON identities, field shapes, original-control coverage and arithmetic using standard-library text/JSON analysis. No candidate executable code was run.

Verified identities:

| Artifact under P, except PS | Bytes | SHA256 |
|---|---:|---|
| `investigations/CODEX-HON-OFFLINE-F3-WITNESS-ALLOCATION-2026-10-02.md` | 24,394 | `67c48d4b37f22153393a4cdc822eb894b1064adb8089ea005303298c67943523` |
| Sibling allocation JSON | 280,240 | `b6029c6685479bb7f6385efac7012160e1c2a148a140bc2cac6c7727c82b8fd8` |
| `investigations/CODEX-HON-OFFLINE-C1-C5-CORRECTION-2026-10-01.md` | 61,972 | `7e36d71b56406a3be2b92be217ece75de15be47b4004b9705277ebc327938e33` |
| `doors/CODEX-HON-OFFLINE-C1-C5-INDEPENDENT-RECHECK-2026-10-01.md` | 22,837 | `5cad41d0dec308a815a30f3fca5982d8d9713eef78dc053390a3d21c98caa26e` |
| `investigations/CODEX-HON-OFFLINE-F1-F2-EXACT-CURE-REPORT-2026-10-02.md` | 19,743 | `e4c6c4c2decaeca2e623cd28ec38d454ada2db84f0537107eeefcb3eb085dd56` |
| `investigations/CODEX-HON-OFFLINE-F1-F2-LITERAL-ERRATUM-2026-10-02.md` | 12,459 | `d4419465caf9b713a7f4a17c21d473a546c63e83100c4052c5262465aa269f32` |
| `doors/CODEX-HON-OFFLINE-F1-F2-ROOT-REVIEW-2026-10-02.md` | 10,057 | `0df565a9769dafcda459866e894132711c92737d86f7a1f27d6817edef199351` |
| `C/exchange/PROVISIONAL_SETTINGS.md` | 17,953 | `a7b45cd03e8d756021cdbb698bbf257c2dd3a4bf02904a9d7444bf2f64dccac3` |

## 2. Independently supported counts

All 32 case identifiers occur in order. Their atom counts independently reproduce:

```text
11,3,3,3,2,4,3,3,4,3,2,2,4,3,3,7,
5,5,4,5,3,6,5,7,69,12,8,18,30,7,10,7
```

| Claim | Independent result |
|---|---:|
| Controls; unique control identities | 261; 261 |
| Five-lane experiments; unique namespaces | 1,305; 1,305 |
| Run slots | 5,220 |
| Generation slots | 41,760 |
| Allocation slots | 41,760 |
| Normal base file slots | 161,820 |
| Normal pending slots | 153,990 |
| Normal file slots | 315,810 |
| Fixture file slots | 10,440 |
| Topology/unknown-entry slots | 2,090 |
| Shared named files / JSON sidecars | 75 / 58 |
| Original / mutant build slots | 12 / 3,132 |
| **Total file pathname slots** | **331,617** |
| **Total directory pathname slots** | **9,622** |
| Scheduled step identities | 8,465 |
| Other case addresses expressly unadmitted | 40,455 |
| Full-32-case interface file capacity, expressly unadmitted | 10,105,920 |

The file total is:

```text
315810 + 10440 + 2090 + 75 + 58 + 12 + 3132 = 331617
```

The directory total is:

```text
7830 + 1305 + 50 + 271 + 166 = 9622
```

Case/run/fixture/build arrays contain respectively 70/43/8/12 unique names. The ordinary namespace therefore has `70 + 4×43 = 242` file slots.

I checked every experiment’s exact five-field record against its deterministic lane/namespace expansion. Every observation and checker field remains null, and every status is `NOT_RUN`. The profile counts are basic175, race9, account29, recover18 and resource30; their five-lane step expansion reproduces 8,465.

These are **pathname authorization ceilings**. They establish neither populated files nor distinct physical objects, disk consumption, elapsed cost or measured resource fit. Preservation movement does not create another inode merely because another pathname is reserved.

## 3. Two required literal corrections

### F3-A — Some atoms lose their governing outcome

**Finding:** P1 for the asserted complete specification; ordinary plan correction.

Allocation Markdown:40 claims that original controls retain their “full case precondition and expected clause.” The JSON does not consistently do that.

Exact example:

- JSON `/cases/13/controls/0`, `c13.a000`, has expected `"before ledger publication."`
- `/cases/13/controls/1`, `c13.a001`, has expected `"during supervised ledger encoding."`
- The controlling C1–C5 row:690 also requires **preserve intent/partial evidence, no ownership acknowledgement and no automatic reset**.
- Those outcomes appear only in `c13.a002`’s copied expected text.

The same extraction pattern matters beyond case13. For example, C1–C5:698 gives every durability interruption the governing outcome “No false completion/release”; a barrier name alone does not state that oracle.

**Falsifiable consequence:** a checker following an atom’s local expected field can record that the interruption occurred while failing to reject an improper acknowledgement, reset or release. A source pointer identifies authority but does not repair the report’s claim that the complete expected clause is already present in each atom.

**Smallest complete cure:** explicitly make every original atom inherit its complete controlling case preconditions and postconditions, either through structured case-level fields that are mandatorily expanded into each oracle or through complete atom-level fields. Preserve each atom’s particular stimulus. Reconcile the finite original-row extraction against C1–C5:677–708 and the separate case27 contract; do not repeat a source census.

This correction needs no additional experiment namespaces or larger path bound.

### F3-B — “Omitted or extra” does not allocate both outcomes

**Finding:** P1 for the asserted complete operation-cardinality coverage; ordinary schedule correction.

Allocation Markdown:96 promises **complete, omitted and extra required facts for all eight operations**. JSON `/cases/24/controls/61` through `/cases/24/controls/68`, `c24.a061`–`c24.a068`, instead specify:

> “complete admitted successful facts, then omit one required or add unissued fact”

Each uses `run_profiles.basic`, which supplies one target invocation and one paired benign/boundary invocation. The held-byte validation step does not explicitly issue a second negative operation.

The governing F1/F2 cure:199–218 requires externally issued successful cardinalities; the literal erratum preserves those requirements.

**Falsifiable consequence:** execution may choose the omission branch, obtain its intended refusal and close the atom while never testing an extra unissued fact—or choose the reverse. The Markdown then overstates observed coverage.

**Smallest complete cure:** allocate, for every operation and lane, separately identified complete, missing-fact and extra-fact invocations, their immutable fixtures, individual expected outcomes and independent result fields. Replace the disjunction with that mandatory allocation.

An explicit revised trajectory may fit these three invocations and their observations within four runs and eight generations per run. Prove that fit against the frozen publication/fixture map; do not enlarge the campaign automatically. Recompute affected step counts and the corrected JSON identity. If separate atoms or additional paths are chosen instead, amend all resulting totals and the PS61 proposal before dispatch.

## 4. Other controls: supported design, bounded binding obligations

**Coverage labels:** all 113 named original controls in C1–C5:677–708 occur exactly once. Case27’s separate ten outcomes are retained through 18 controls. Case24 contains 16 conditional-mask controls, 24 identical/differing-key controls and eight operation-cardinality controls. Those cardinalities are supported; F3-B qualifies their complete semantic allocation.

**Case27:** the schedule separates input limits, live RSS, overshoot, unsupported/error facilities, three child-identity failures, CPU/stack setup outcomes, owned/failed signal/reap, withdrawn hard-memory claims and positive fit. It preserves actual support, samples and timing as future evidence. Neither the 256MiB trigger nor the 25ms target establishes a hard RSS ceiling.

**Reader/protocol boundary:** the schedule distinguishes the current full-contract digest from header byte01 and carries total-order, ENCODE-order, duplicate/conflict, mask and stream controls. `24-old-reader` expects rejection of the obsolete externally pinned basis. A missing old artifact is setup ERROR; an accepted new-reader receipt cannot substitute for an observed old-basis rejection.

**Ownership and budgets:** the race profiles preserve one common period, cap and verified lock for the two parents. Separate lanes retain separate fictional periods without refunding preceding liability. Recovery output identity remains distinct from the unchanged logical attempt being recovered. No role-local cap or fresh recovery attempt identity is authorized.

**Expiry:** NONE, REAPED, OWNED_UNREAPED, AMBIGUOUS, release failure and post-expiry work have distinct controls. The profile’s proposed acts do not authorize signalling a remembered PID, unsafe release, a fresh cleanup budget or old-deadline persistence.

**Publication slots:** ordinary profiles use at most seven proposed generation slots in a run, preserving g07 as stated reserve. That is not proof that the future callable trace fits. The explicit pre-launch phase-to-publication binding at Markdown:32–34 is a legitimate prerequisite, rather than an automatic defect from absent future functions.

That binding must make these details concrete:

- `04b` must retain its complete case/run-parent scope; its run-shaped topology entries alone do not demonstrate both physical realizations.
- Each exhaustion fixture must identify the untouched, once-written refusal/result custody and the existing aggregate owner/intent. An occupied owner or generation cannot be overwritten to record the excess request.
- Recovery must distinguish historical acknowledgement from any newly completed recovery act and retain failed synchronization and liability history.

The text admits realizations of these requirements; I found no demonstrated impossibility requiring a larger bound. They remain conditions of the already-required finite binding, not accepted runtime facts.

## 5. PS61, complexity and remaining work

The proposed PS61 amendment at Markdown:152–158 is explicit: full campaign scope, one admitted case per atom/lane namespace, four runs, eight generations and 32 allocation slots, exact amended totals, unchanged history and unmeasured status. It preserves other possible case addresses as unadmitted. Root must reconcile the corrected schedule’s identity, counts and version before any dispatch. This review does not enact that numerical proposal.

The 331,617 path ceiling does not require eager creation of that many files, duplication of immutable inputs, compilation of every unused path or creation of conditional thin-RSS artifacts. The candidate already allows shared held inputs and absent unused slots. I found no evidence that a larger infrastructure arrangement is necessary. Conversely, merely reducing namespaces or observations would not preserve the required mutant and three unchanged repaired observations.

Remaining scope:

| Owner | Required next work / trigger |
|---|---|
| Distinct planner D | Correct F3-A and F3-B; return exact revised identities and affected arithmetic |
| Different checker | Review those finite corrections |
| Root | Reconcile the ordinary PS61 proposal before dispatch |
| Source maker, separate from witness maker | Supply exact callable, descriptor, immutable fixture/source and publication bindings |
| Witness maker and different checker | Obtain actual control outcomes and unchanged repair repeats when separately authorized |
| Runtime/support evidence owners | Establish actual pinned closure, RSS/OS/filesystem support, durability and resource fit |

No new founder policy question follows from these engineering corrections. Q22 remains unasked and full-cost gated; this allocation provides no numerical graded-fire cost.

**Recorded stop:** no files were written, no runtime was executed and no held source was reopened. The prior LED1 write remains stopped under pending Q33; it was not retried or saved elsewhere.