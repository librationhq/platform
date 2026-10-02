# Rehearsal accounting F1/F2 recheck

**Verdict: F1 and F2 are closed at implementation-plan scope.** No additional design blocker or founder policy question is established. This accepts the corrected contract for distinct source and witness preparation; it establishes no implemented control, runtime result, custody authority, measured cost or permission to fire.

I am different from maker B and authored neither plan nor correction. This was T0/off-cliff, read-only review. Requested GPT-6.1 Sol High; serving-model/effort telemetry was unavailable.

## Identity and coverage

The effective plan matches **42477 bytes**, SHA256 `5d45fcd164ac364821b0e1aee02d158eca1b59e6a91bd117499c4156efbc6de0`.

Its original **24163-byte prefix** remains unchanged, SHA256 `430946d3a1dcdb32a64cecb561fb62a82ec608d590a95694b6f65830737f6bb6`. The complete **18314-byte correction** matches SHA256 `0346f287ef0679986f2e5cf673e6ee7fef7b9d941b4a04eac5fe07e07caa6961`.

Coverage comprises the previously authenticated/read prefix, complete correction, complete recheck brief including A1, correction-maker brief, root review and PR262, with retained PR261 context. I freshly read the admitted complete report seater, bounded migration selector/apply/`psql` definitions and whole `0001_tenants_and_rls.sql`; all three source identities matched. These are bounded static reading receipts, not transitive runtime proof.

## F1 — closed, with the stated admission boundary

Correction A8–24 and A95 replace the defective common gate with:

- **G:** serializes request starts and may enclose blocking request work.
- **S:** protects monotonic block publication and final admission; encloses no network, database or other blocking work.
- **L:** final admission under S, requiring ARMED, an unblocked latch and the exact one-use permit bound to an acknowledged durable attempt/body.
- **B:** block publication under S. Every L ordered after B refuses.

The original counterexample is excluded: A can stall while holding G; B publishes through S without awaiting G or ledger persistence; C subsequently acquiring G must refuse. If C already consumed a durable permit but B precedes L, C still refuses and conservatively retains liability.

If L precedes B, the request remains already admitted—even when its first physical byte follows B. **This is a publication/admission ordering guarantee, not instantaneous cancellation at the wall-clock moment an observer notices a problem.** The correction expressly preserves that limit.

Block-persistence failure cannot clear the latch. Permit-commit uncertainty produces no request and retains ambiguous exposure. Publication/accounting failure terminates further admission; process death destroys permission without erasing liabilities. Recovery cannot reuse the predecessor execution or old authority.

A26–36 specify distinct, NOTRUN controls for both sides of L/B, stalled requests, late observers, failed persistence and death. No lock fairness or remote recall is assumed.

## F2 — closed as proposed interfaces

### Fixture and session

A42–57 provide named consumers, exact frozen input, allocated outputs, source/admission evidence, checked dedicated sessions, an immutable interval and default-refusal points.

The correction properly supersedes the original “fresh tenant” wording: preserve the existing synthetic seed tenant, with `activated_at` remaining NULL. The whole `0001` source confirms its seed, tenant-context predicate and FORCE RLS. Setting the tenant GUC establishes declared scope; it does not authenticate a role or activate a campus.

The admitted seater proves only the report INSERT contract. The proposed interface separately owns card/report allocation, complete fixture seating, release selection, session capabilities and immutability. Report-writer success cannot substitute for those predicates.

**LOCAL_FAKE PROPOSED/UNRATIFIED labels are not a positive release-admission or natural-prompt witness.** Positive local controls must exercise the intended readers/rendering against the complete simulated fixture and explicitly fake authority seams; they cannot report legitimate admission from database presence. REAL requires the separate actual admission evidence and otherwise refuses.

### Store, installation and custody

A61–78 and A95 bind the migration to the existing sorted migration consumer and version-registration/SHA contract. All four tables remain tenant-scoped with ENABLE/FORCE RLS; no new GLOBAL exception is introduced.

The proposed nonlogin, nonsuperuser, non-bypass owner and fixed SECURITY DEFINER operations are compatible with the admitted tenant predicate. Runtime receives fixed-operation EXECUTE privileges, not origin creation or direct ledger mutation. Actual role and privilege results remain unproved.

The custody interface is more than a renamed validation flag: it requires an independently reviewed, custodian-installed, protected binding outside runtime write authority, with issuer/operative scope, allocation, period, liabilities and generation checked at concrete preparation/admission consumers.

Its authentication basis is **trusted issuance, independent review and protected installation**, not opaque strings, hashes or a populated row. Storage encoding and adapter implementation can be delegated; replacing that trusted installation with caller-supplied “approved” metadata would violate the accepted contract.

Recovery preserves complete predecessor liabilities and requires reviewed fresh generation/grant binding. Missing predecessor evidence means UNKNOWN and refusal. Hostile copies, forged custody and rollback outside that trusted process remain expressly uncontained.

## PR261/262 and next action

PR261’s narrow ordinary assignment remains sound. PR262 correctly recorded the original blockers; this recheck supports closing those blockers prospectively, without changing their historical verdict.

**Next lawful step:** root registers the exact R209 rehearsal/witness settings, then assigns different source and concrete witness makers for this bounded unit. Source/independent checking must establish protected-binding installation, fixture/release behavior, privileges, durability and the specified adverse interleavings.

The fixed factory, natural prior-round prompts, one pass/seven slots/U5 zero, complete context, no retry/re-entry and default no-provider remain mandatory. M2048 remains rehearsal-only. R138/R143, measured expectation and fresh-fire requirements, Q22’s full-cost gate, Q33’s separate stopped write and every held operation survive.

No new file, mutation, runtime, provider/account action or guard refusal occurred. The maker’s disclosed display-filter omission remains recorded; it establishes no private/held/contact exposure. **Stopped for root preservation.**