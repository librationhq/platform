# ACT-0 — second independent whole-plan recheck

**Overall: REFUSED for dispatch of the whole amended candidate.**

| Part | Verdict |
|---|---|
| **A — activation-sheet proposal** | **SAFE**, with retained source and real-use qualifications |
| **I — infrastructure as expanded by erratum2** | **REFUSED**: admission/payload contract remains incomplete |
| **T — finite terminal integration design** | **SAFE as a static plan**; dispatch remains stopped pending a complete I/admission cut |
| **Admission/promotion stage** | **REFUSED**: fingerprint boundary and acceptance-receipt protocol need exact definitions |

The previous ownership, direct-local-call, SQL-dependency and helper-namespace findings are materially cured. The remaining problems arise from the additional admission machinery, not the retained terminal safety design. They are ordinary engineering matters and require no new founder question.

## Identity, scope and exact bytes

Independent checker; authored none of the original, errata1/2, product or witnesses. Requested GPT-6.1 Sol High under founder219. Independently observable served-model/effort evidence remains unavailable.

T0, off-cliff, report-only. Review interval:

```text
2026-10-01T15:31:06.282895Z–15:40:09.052103Z
```

Pinned main, unchanged at closure:

```text
f05c1bc6be77437b03643cf3e9b7aac83a8eb36b
```

The complete original, original refusal, erratum1 and first recheck remain the basis previously read in full. Erratum2, the root-check record and the second-recheck brief were read completely. Shared walls/live-authority instructions remain binding.

Opening and closing record checks agreed:

| Record | Bytes | SHA256 |
|---|---:|---|
| Original plan | 45,025 | `42822f993c883989caa05170df1df5fade633c7f5a7577d58c766a1bed1cf586` |
| Original refusal | 22,865 | `effd4e12ff7309df7072281db5dc33dbde4f6624bb17b6b77b742f4b4aaf78b0` |
| Erratum1 | 34,689 | `b7746c3041adb0b988db761e5684b6dadc08d46df61f1e0bd271d54bf2cd8ec3` |
| First recheck | 17,762 | `81f1d7fc996be3c43bf1d8c420a7c1cee88d9e808f4d18ff50adcb06159181cd` |
| Erratum2 | 45,534 | `5472325ed0d12803a82ccb93b4ff0fc82acaa12bd3bfedecc12b21baee30ea4e` |
| Erratum2 root check | 1,459 | `089df21948155660b58f69db0ca39cc9bccbcce6178459dfe43ed7346d3c7d33` |

The candidate is the whole original with both operative errata. The root-check record supplies independently checkable evidence; it is not implementation or plan approval.

## Remaining blockers

### P1 — The admission-only stage lacks an exact immutable payload/fingerprint boundary

**Claim:** Admission bookkeeping can change while the accepted implementation remains identical.

**Evidence:**

- Erratum2 §1:79 makes `enclosure_declarations.py` an operative generated payload containing declaration and source/schema fingerprints.
- §1:90–92 makes that packaged payload the runtime declaration source, validated against the closed schema.
- §2.5:226–235 excludes completion state/evidence bookkeeping from the policy projection, but requires the accepted implementation and witnesses to remain identical in a later admission-only change.
- Neither section specifies the exact packaged payload shape or which source-fingerprint domain it contains.

If the packaged payload includes full declarations, their completion/evidence fields, or the full declaration-file digest, the advertised promotion changes an operative Python module. Its raw implementation fingerprint then changes. Excluding fields from a separate policy hash does not exclude them from that module’s bytes.

A consistent design is possible, but the accepted plan must choose it. A maker should not have to decide which operative bytes are exempt from fresh behavioral acceptance.

**Falsifiable consequence:** A generator may correctly update metadata but make an old behavioral acceptance stale under §2.5. Conversely, a validator may exempt a changed operative module without an explicitly accepted projection rule.

**Complete finite cure:**

1. Specify a **policy-only packaged payload** and its exact closed schema.
2. State that completion states, evidence references, admission results and full-file fingerprints that change with those fields are absent from that payload.
3. Define each fingerprint’s byte domain: implementation, witnesses, schema, policy projection and mutable admission/inventory records.
4. Define stage2’s allowed paths and fields. Require the packaged Python module, runtime schema and all behavioral implementation/witness bytes to remain identical.
5. Add independent controls that:
   - bookkeeping-only regeneration leaves those operative bytes identical;
   - policy, schema, consumer or implementation changes make prior acceptance stale;
   - an excluded field cannot alter runtime capabilities, purposes or the fictional predicate.

Alternatively, take the smaller cut below and defer promotion entirely.

### P1 — Evidence admission is still an outline of fields, rather than a closed receipt protocol

**Claim:** The generator can strictly validate promotion against the existing independent ceremony without inventing acceptance semantics.

**Evidence:** Erratum2 §§2.2–2.4 provide reference kinds and a substantial list of acceptance-body fields. They correctly distinguish source, behavior and independent acceptance. They do not yet define:

- the exact body schema for each evidence/acceptance role;
- an explicit accepted/refused decision and its admitted representation;
- which receipt is the admission root and which are leaves;
- a finite acyclic reference topology;
- which bodies must contain which references;
- exact path/digest/commit-snapshot resolution rules for each edge;
- how the two landing receipts and the aggregate ordinary/bypass/run evidence are bound to the same target;
- how the post-CI, post-landing receipt becomes a trusted-main input for the separate admission change.

The same generic field list contains ordinary, bypass and landing references. Applying it indiscriminately to every acceptance record would introduce self-reference or mutual-reference problems. Treating some bodies as leaves resolves that problem, but the leaf/aggregate rule is not presently specified.

The existing human ceremony can establish provenance and independence. A parser cannot reconstruct that authority from names, file presence or a plausible scope string. The candidate acknowledges this limit but has not completed the machine-consumed receipt contract.

**Falsifiable consequence:** Two implementations can accept different evidence bundles while satisfying the field-name outline. A refusal or unrelated acceptance can be rejected only after the maker chooses decision, role and binding semantics that the plan has not fixed.

**Complete finite cure for the broader road:**

- Define versioned, closed **leaf run/sabotage/ordinary/bypass/landing receipt schemas** and one admission manifest schema.
- Include an explicit decision field; only the specified accepted verdict is admissible. Refused, incomplete and unknown verdicts must fail.
- Make the reference graph acyclic, with no receipt hashing itself or requiring a later admission result.
- Specify exact commit-snapshot lookup and digest verification, ancestry/trusted-main requirements, target relationships and fingerprint equality rules.
- Specify the two distinct built-nothing checker receipt requirements and how human provenance judgment is recorded without claiming machine identity verification.
- Name allowed capability/scope/purpose values for this stage, including the distinct infrastructure and terminal claims.
- Add independent controls for refused receipts, wrong-role receipts, cycles, cross-target mixtures, mutable path substitution, incomplete/postponed CI or clone evidence, duplicate checker identities, stale fingerprints and unsupported claims.
- Give the new stage its own finite path/hunk ownership, witness mapping and landing order.

This does not call for cryptographic identity infrastructure or a new ratification office. It calls for a concrete encoding of the existing ceremony.

### Digest correction required before operative use

I independently reproduced the root correction using:

```text
SHA256(ast.get_source_segment(source, assignment_node).encode("utf-8"))
```

Correct `_LIVE_TOKEN` assignment digest:

```text
2fd734d39b669d4c4c38deb80201476528b2f45e5e8aa6b00535e5c062a8b318
```

Erratum2:462 still prints the truncated value. Preserve that historical record and explicitly replace its operative value before building a declaration. Strict digest validation must reject the truncated value.

The expression and resolved-string digests match:

```text
expression:
be3966a8fd4658ccdae42b12b2d697a7c1657ec26a1eaa53f405b3fe8305db3b

resolved string:
3d7ff3f6598645584287a26492ec47586aebc4de1c82a801d081dffdd806dff5
```

All three `_NEWEST_ASK` digests and all nine complete-source hashes in erratum2 §8 independently match pinned main. This correction supplies no behavioral credit.

## Smallest complete legal cut

**Recommended next cut:** retain the actual primitive, strict policy declarations, bounded census and terminal integration; defer machine evidence admission/promotion to its own accepted finite plan.

Concretely:

1. Keep the non-root maker ownership established by erratum2.
2. Specify and generate the policy-only packaged runtime payload.
3. Keep the 34-ID inventory, closed purposes, exact four-path subject, source/binding/dependency digests and all bidirectional/staleness controls.
4. Implement no evidence-granted runtime permission.
5. Uniformly refuse requests for machine promotion to `shared_enforced`; do not simulate an accepted receipt.
6. Keep admission machinery explicitly planned/owed. Remove its implementation and promotion claims from this dispatch’s allowlist and completion statement.
7. Keep the actual `closable` and terminal-commit integration, E1–E4, unchanged C1–C4, proof verification, lock races and per-hunk sabotages.
8. Independently checked human landing records may truthfully report the implemented finite behavior. Operative planning/admission metadata must state that promotion remains unimplemented.
9. Preserve ordinary/bypass acceptance, full actual oracle/CI, real-clock/clone requirements and two independent built-nothing landing checkers.

This remains infrastructure **plus an existing consumer**. It does not revert to the disconnected-helper road rejected by PR-219. It creates no real-campus, provider, words, floor or universal-enforcement grant.

The second road is to complete the broader receipt protocol now using the cures above. That adds instrument work and independently witnessed admission stages.

Neither road is approved for dispatch by this report; the exact amended cut needs its fresh whole-plan acceptance.

## Disposition of prior findings

| Area | Judgment |
|---|---|
| **A1 timezone** | Retained SAFE proposal. Actual validator is PostgreSQL timezone recognition; separate campus IANA/seating evidence remains required. |
| **A2 timestamp ceiling** | Retained SAFE proposal: combined1,200/day/campus across two authorities, code cap before real switch; fees, quotas, trust and real runs remain unearned. |
| **A3 SMS dependencies/stages** | Retained SAFE proposal: SB-1/FD-2 before U5, SMS-1 rungs, signed/replay-safe routes, damper, selector/refusal, STOP, words and ruling136 choices; account verification, landed implementation and real-send authorization remain separate. |
| **B1 finite scope** | Retained SAFE design. ACT-1, WS-1 and other integrations remain separately owed. |
| **B2 behavioral reds** | Retained SAFE static plan. E1/E2 inspect actual terminal state, E3 actual retaining-lock behavior, E4 incumbent context refusal; import/setup failures earn no behavioral red. |
| **B3 transaction/proof/locking** | Retained SAFE static design. Tenant SHARE precedes card NO KEY UPDATE; outer transaction retains the lock through incumbent guarded effect/checkpoint/staged seal. |
| **B4 ACT-1** | Retained SAFE reservation. Durable authority/mutation/revision/fencing remains independently planned; laneM remains unproved. |
| **B5 ownership/local calls/SQL** | Prior defects cured in design. Expanded admission contract remains refused as above. |
| **B6 helper/fixture contract** | Prior namespace gap cured. Runtime compatibility, cleanup, duration and capture execution remain unmeasured. |

### Ownership cure accepted in design

Erratum2 explicitly assigns the declaration, schema, packaged payload, admissions, machine inventory, generator and generated sheet block to a non-root product/instrument maker. Witnesses have a separate maker. Independent checkers author their actual acceptance evidence. Root records reviewed prose and decisions.

Future parsed sheet/words/status bytes must receive explicit operative ownership before use. Their file location does not determine their role.

### Census cure accepted in design

The new grammar explicitly covers:

- exact direct-local `_fictional` calls and binding/shadow checks;
- qualified `ride_back.closable` and unaliased `enclosure.require_enclosure`;
- fixed literal capability/purpose expressions;
- alias, shadow, reassignment, dynamic and unknown-form refusals;
- literal-string/registered-name/`Add` SQL dependency closure;
- `_NEWEST_ASK`, `_LIVE_TOKEN`, source-expression and resolved-string fingerprints;
- the exact handoff table-lock tuple/loop as protected context, without widening ordinary SQL grammar.

The finite handoff lock context and the four-path census remain separate from a repository-wide claim. The independent witness must retain literal expected membership rather than import the product answer.

### Fixture/helper cure accepted in design

The plan now names `ASK`, setup constants, class-local state, actual defining classes, module aliases, defaults and the standalone helper.

Independently checked dependencies include:

- `tv.RideBackWindowsEnd._silent` and `_unobtainable`;
- `ll.LivingLoop._skeptic`;
- the local TSA helper re-export and actual implementation;
- the quiet-window helper;
- the standalone verifier binding;
- capture wrappers and their lifecycle;
- direct `db_util.start_db()` in the new class.

The new class still derives only from `unittest.TestCase`; no borrowed database, teardown, imported TestCase-class binding or hidden bound edit is allotted.

## Retained safeguards and important ceilings

- `commit_action` uses **`FOR NO KEY UPDATE`** for the card. Its nested transaction is compatible with the caller’s retaining outer transaction.
- Flip-first refuses; terminal-lock-first completes its admitted fictional close before the flip commits.
- Source review establishes no repository-wide deadlock proof.
- E1–E4 and C1–C4 retain their substantive state, ask, proof, newest-No, open-window and protect assertions.
- Proposed module caps remain1,200/30 seconds; the sealed1,800-second cap remains unchanged.
- Shard indices2/3 are now explicitly one-based, with proposed shards1/2. Every shifted shard still needs actual measurement.
- Ordinary RED IDs preserve the212-line LF-joined prefix; shared QG/LED writes must use the actual landing base and remain serialized.
- New predicates/generator/admission controls require ordinary and bypass64 acceptance.
- Any scope expansion reaching a bound/sealed source stops for its exact authority and binding ceremony.

**Capture ceiling:** `Capture.check_story`, pinned source293–300, admits only the existing five checked stories. A newly named ACT test is not automatically one of them. Ordinary helper execution with no active capture context is supported by the wrappers’ existing behavior. This plan earns no claim that E1 was captured by the stranger apparatus. Do not spoof an existing test ID, bypass capture or silently edit bound story declarations. The existing clone ceremony and any desired new capture scope are distinct obligations.

**E* ceiling:** doctrine’s202 count and the original171-name list do not establish a complete matching set. The loss of names remains attached. Record actual case identities/reach or NONE against the operative candidate; no complete-set attestation may follow from a count alone.

The pyproject source establishes declared dependencies, not a demonstrated built distribution containing the new generated module. Packaging remains an actual candidate verification item; no sealed packaging edit is authorized.

## Presumed-ruling challenges

| Basis | Judgment |
|---|---|
| **PR-192/193** | Sequencing/tier gives no completion or real authority. |
| **PR-195** | Fake-first preparation is lawful; metadata cannot grant real use. The smaller cut preserves actual consumer integration. |
| **PR-196/197** | Complete finite engineering remains required. Admission field lists do not yet complete that expanded stage. |
| **PR-198** | Separately owed two-person/fallback machinery remains intact. |
| **PR-207** | Actual behavioral reds, per-hunk sabotages and identified E* reach remain required. Counts or setup errors cannot substitute. |
| **PR-208** | Non-root operative makers and two built-nothing landing checkers are now explicit. Future receipts must encode their actual acceptance coherently. |
| **PR-210/211** | Registry/retention/canonical-format obligations remain unchanged. |
| **PR-216/217** | Assigned onset, adoption, Inspect, recovery and classification work stays with its owners. |
| **PR-218** | AUTH-R1/SEC-7 limitations remain. This presumed number does not answer reserved founder218/Q21. |
| **PR-219** | Finite infrastructure plus terminal integration remains the selected direction. It does not require incomplete admission machinery to masquerade as finished infrastructure. |
| **Founder219** | Requested Sol High and maker/checker separation remain binding. Root now owns coordination and judgment, not the operative inputs. |
| **64; 201/203/205/208/209/214/215; 136/161/191** | Instrument, word, relay/reveal, translation, twin, campus-value/language/name, SMS and timestamp authorities remain distinct and preserved. |

Q21, Q23–Q25 and their existing reservations remain pending. **Q22 remains unasked** pending actual cost measurement. No founder question is created by this refusal.

## Limits, refusals and next act

No writes, product/test imports or execution, tests, containers, Docker inspection, network/provider/paid calls, worktrees, commits, pushes, agents, vault/secrets/held-source reads occurred. Standard-library bounded read/AST/hash inspection only.

**This review received no guard refusal.** Root’s denied Docker inspection remained stopped and was not retried or rerouted. Its verbatim denial was not supplied in this brief; I make no independent claim about its wording.

No new contact-bearing fixture literals were displayed. Earlier output-wall deviations, corrected handling and the withdrawal of the unverified fictional-value characterization remain attached. Source hashes cover original bytes.

No runtime credit is given for fixture discovery, helper delegation, capture, cleanup, races, proof subprocesses, sabotage effectiveness, shard duration, packaging, CI/clone/real-clock acceptance, providers or real readiness. Historical saved-sweep/adapter claims retain their earlier qualifications.

**Next act:** append the exact finite cut or complete the broader admission protocol, include the corrected operative digest, then obtain independent whole-plan acceptance. Keep witness/product dispatch stopped until that acceptance. This report is neither a landing signature nor an activation grant.