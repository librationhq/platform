# Erratum: resolved expiry authority and the actual dispatch index

2026-09-15. This appended correction controls the conflicting statements in `SUPPLEMENT.md` SHA `0d0cc35236a6841a649f909b77af0be9cc45ee36d43185666d2c3d51bed39e41`, its README, and the original `../PROTOCOL-PROPOSAL.md`. All frozen predecessor bytes remain unchanged. Report-only T0/off-cliff; no runtime or schema change.

## A39 was resolved, not left for another decision

The dated **THIRD COUNCIL — SEATED 2026-08-13 ~15:30 IST** appears at `fix_plan.md:7547–7548`. C3-3 at lines 7565–7567 explicitly permits **ANY WITNESSED SEAT** to set a confession's expiry and says the operator setting the window is itself sealed. The exact lines 7549–7567 hash to `012974e2ee4c6e5e310ee98aa20b77f134098a9d413ff3fecb2700279fc1d559`, independently matching root's supplied range hash.

I incorrectly promoted the stale `console_api.py:2254–2261` comment into an unresolved authority question. Remove A39 from the supplement's unresolved-decision list and from its README's limitations. The original protocol's statement that this authority remains unresolved is likewise superseded here. Do not ask the founder this question again, restrict the act to the original correcting author, or add a second approver.

The interface must distinguish the current witnessed **expiry setter** from the **author recorded on the correction and derived approval**. That distinction remains true and necessary; their permitted difference is now grounded in C3-3, rather than merely preserved as an undecided implementation. No current five-field actor projection can invent the original author's historical full identity or prove that author saw wording chosen later.

The same ruling's setter-sealing requirement is an implementation obligation, not evidence furnished by a response field. In the exact server54 path, `console_api.py:2305–2308` passes no setter identity into C1c and `:2322–2323` returns `authorized_by` from the session. `confession.py:305–307` has no setter parameter, while `:959–998` writes expiry and outbox without a setter event. C1b's approval uses the correction's original author. These inspected statements do not establish a sealed record of the separate setter. The future implementation must trace and qualify that existing ruled requirement, and cure any missing producer/association without substituting the original author or claiming response attribution is a seal. This is not a reopened policy choice or a proposal for a new authority class. No new event literal is chosen here.

Other historic approvals in the nearby council entry do not reauthorize provider calls, spend, real identity crossings or deployment in this task. The current report-only exclusions and reserved gates remain in force.

## A37's index exists: one dispatch item per notice

The finite correction45 `migration_bootstrap` manifest names 124 migration files. Inspecting those names identified **0097_one_rail_item_per_notice.sql**; the index is not inferred from 0088 or from migration 0087's older commentary. The actual 0097 bytes match the frozen bootstrap hash `d9fe925c53c1ec5bdf77e452992cd00dd510d9497108010ef8bc15be42e00600`.

Migration 0097 cites C3-2 (A37) at lines 3–10. Lines 105–107 define:

```sql
CREATE UNIQUE INDEX outbox_one_dispatch_per_notice
    ON spine.outbox (tenant_id, (payload_ref->>'notice_id'))
    WHERE side_effect_type = 'notice.dispatch';
```

This is a tenant-scoped, per-notice dispatch constraint across all outbox states. It is not partial on pending/claimed state. It compares the stored textual notice identifier; missing `notice_id` produces SQL NULL and is outside its uniqueness guarantee. Other side-effect types are outside its predicate. These are the index's actual limits, not a proposed policy change.

The worker's current `_arm_approved` implementation (`worker.py:711–727`) uses the same dispatch type and notice-ID expression and excludes harm corrections. C1c's actual outbox INSERT (`confession.py:995–998`) also lands under 0097. The future C1c lock/revalidation plan must account for this unique-index wait before its final phase's last authorization check, or otherwise prove an equally strong correctly ordered reservation. No new source alteration is made in this erratum.

The per-notice rail constraint and the cross-notice correction-event rule have different keys. Migration 0097 itself expressly distinguishes them at lines 69–93: a second C1c can create a different notice, which is not the same index key. Its approved-but-unarmed orphan discussion preserves a deliberate retry and the worker exclusion. The supplement's point about the **correction-event** lease and partial recovery is therefore retained, but any implication that the rail has no unique schema constraint is withdrawn. The precise replacement is:

> Migration 0097 already prevents duplicate dispatch items for the same tenant and notice. C1c also serializes its supported multi-transaction callers by correction event and checks prior notices/arming. The per-notice index does not by itself enforce one notice across a correction event, identify a multi-transaction attempt, or make a blind retry safe.

This is source inspection of the exact named migration and current selected writers, not a fresh database catalog or exhaustive later-DDL audit. Do not infer the current schema's complete state from 0087 alone or transfer historic STOP/emergency claims from migration comments into current behavior.

## Evidence and disposition

`authority-bindings.json` records the two verified parent manifests, the exact ledger ranges, the selected source hashes, the 124-name migration inventory and all preserved supplement-file digests. No directory-wide migration-content scan, runtime test, PG fixture, oracle, provider or source edit was performed. The original frozen proposal/supplement remain historical evidence of this mistake; this correction does not relabel their earlier findings as complete.

The agreed sequence remains initial correction review → shared causal receipt → pre-C1c plan/current eligibility → phase-aware confirmation and recovery. A39 is settled. Historical source access/selection, legacy continuation, other coupled duties and the actual setter-sealing implementation remain separate concrete work. Stop here pending the shared receipt API and root's next implementation assignment.
