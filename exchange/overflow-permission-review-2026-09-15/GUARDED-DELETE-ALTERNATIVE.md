# Addendum: guarded DELETE changes the preferred design candidate

2026-09-15. This adds to, and does not rewrite, [the frozen assessment](ASSESSMENT.md), SHA256 `35ea68705422c1f2ec4f185f857037ee174d299ceca096ff8d6315648bae19d6`. It examines a distinct alternative requested afterward: table-specific DELETE with a mandatory immediate, row-level, **ALWAYS BEFORE DELETE** transfer guard running SECURITY INVOKER.

**Updated preference: prepare guarded DELETE first; retain a constrained SECURITY DEFINER consume routine as second-best.** Neither a bare grant nor a tenant-only guard meets this recommendation. The guarded grant can enforce the same exact transfer rule without a new privileged function owner, membership/credential boundary or separately callable deletion interface. This is a lower-maintenance design candidate, not an implemented or qualified cure. The destination-binding and failure-classification work identified in the original assessment remains necessary.

## Independent PostgreSQL observations

I authored and ran [three finite semantic methods](trigger-alternative/probe.py) using the named historical127 fixture, actual `spine_app`, and a **hypothetical** trigger added only to the disposable overflow table. The illustrative trigger verifies tenant and an exact existing quarantine source-ID/payload match; it is deliberately not a proposed complete consume implementation. The [capture](trigger-alternative/run01/results.json) records 3/3 passing methods in 16.312s, 281 unchanged inputs, and label-checked removal of worker4319 and its volumes. Existing pinned PG18 image, loopback9820, 1GiB/2CPU/256PIDs; no pull. An initial sandbox attempt stopped at Docker preflight before creating a database; the authorized bounded retry supplied this capture.

| Attempt under the fixture's application role | Observed result |
|---|---|
| DELETE pending row without its checked destination | 23514; source retained |
| Disable or drop the trigger; replace its function | Each 42501 |
| Set `session_replication_role=replica` | 42501 |
| `TRUNCATE intake_overflow CASCADE` | 42501 |
| DELETE the tenant | 42501 |
| Exact destination INSERT + guarded source DELETE, then transaction rollback | Destination absent; source restored |
| Exact destination INSERT + guarded DELETE, then UPDATE destination payload before COMMIT | Committed: source absent, destination payload `{}` |
| Separately added fixture-only parent DELETE/CASCADE, with no destination | Guard fired23514; both parent and source retained |

The last cascade test **adds** a parent/FK/DELETE grant; it does not claim that route exists in the current schema. It establishes that referential DELETE did not skip the user trigger. Its error detail recorded `current_user=postgres` during the referential action, whereas direct app DELETE recorded `spine_app`. Thus an invoker trigger must not infer the caller's tenant or authorization from `current_user`. Explicit tenant reassertion against `OLD.tenant_id` remains necessary, including during cascades.

These are independent semantic observations, not a full bypass audit or a replay of the actual intake performer under a finished guard. No destination transfer design, current migration sequence, deployment login, pooler or full platform is qualified.

## Why the mechanism is defensible

Under the verified nonowner/NOSUPERUSER/NOBYPASSRLS role, table DELETE does not confer table ownership, trigger DDL, TRUNCATE or parameter-setting rights. The test confirms the relevant direct attempts fail on the selected fixture. Use ALWAYS to avoid dependence on the default replication firing mode. The role must continue to lack ownership, trigger/function replacement powers, TRUNCATE, privileged role membership and permission to change replication mode. Future changes to those capabilities require requalification; a trigger is not a defense against its administrator.

There is an existing public precedent for separating mutation privilege from enforced mutation law: [0002](</Users/deepankerseth/.codex/worktrees/c380/Libration AI Platform/db/migrations/0002_sealed_store.sql:136>) installs the ALWAYS insert-only event guard, while [0116](</Users/deepankerseth/.codex/worktrees/c380/Libration AI Platform/db/migrations/0116_the_role_that_rls_binds.sql:50>) later gives the application broad UPDATE on `spine` tables. The invariant is enforced by the guard even though an SQL privilege exists. This supports the mechanism; it does not itself authorize this new DELETE exception.

A fixed-search-path invoker guard can read the existing application-visible destinations through the current role and RLS. It must fail explicitly when a destination cannot be verified, inspect the exact locked `OLD` row, verify the actual unique association, and reject missing/foreign/stale evidence. It must not merely find some report with matching text, trust a supplied success flag, or silently return NULL and let the caller call a zero-row deletion success. New target associations need insertion-time provenance and protection against reassignment/reuse, not just an app-written reference. The function must not create a new raw payload audit copy or duplicate Python intake policy in SQL.

## The same unresolved evidence boundary applies to both designs

The immediate check is a **point-in-time check**. The observed same-transaction destination UPDATE succeeds despite the guard's `FOR SHARE` lock: a transaction may change rows it has locked itself. A one-time check inside a definer function has the same limitation. Other transactions can also alter mutable evidence after the consuming transaction commits. An opaque association alone is not proof that the associated destination preserved the input.

The minimal durable addition should bind the exact source identity to the actual existing destination at insertion, and protect the necessary association/evidence from later falsification. Prefer typed origin data in those existing records, without another payload ledger or raw-content digest. Preserve lawful content shredding and the existing salted commitment/envelope scheme; do not freeze every destination field or claim that retained raw text is required forever. Any immediate/deferred validation and later mutation guards must be designed around that actual retention lifecycle. Current broad source UPDATE, caller-selected tenant GUC and broader app-SQL compromise remain explicit limitations unless separately narrowed; neither trigger nor definer resolves them merely by existing.

Root subsequently named [0110](</Users/deepankerseth/.codex/worktrees/c380/Libration AI Platform/db/migrations/0110_one_dead_letter_per_destroyed_report.sql:78>), which I read in full. Its partial unique index already enforces at most one **open** quarantine row per tenant/overflow ID. This narrows the original assessment's concurrency uncertainty: two open poison destinations are not freely admissible. It does not bind successful report admission to that queue ID, prove the preserved payload is current, or by itself settle stale-poison versus successful-admission schedules. Preserve this existing index; do not add a duplicate ledger to reproduce its guarantee.

## Decision and acceptance boundary

Proceed to a small exact guarded-transfer design, with the same mandatory classifier correction: the root-measured42501 path must retain valid queued input and expose infrastructure failure rather than committing a false poison disposition. Prove source/destination association, post-check mutation behavior, legitimate shred/reconciliation, concurrent/direct callers, whole rollback, retries and row-count truth on the actual intended role. Couple migration and code so no deployment interval exposes a bare DELETE grant; use the existing guarded-migration review lane.

Prefer the definer alternative only if the real consumer needs a narrowly elevated destination capability that the invoker cannot safely obtain, or if a reviewed indivisible transfer operation demonstrably simplifies the actual performer. That would justify its extra owner/grant audit. It is not inherently stronger against post-check mutation or a caller-selected tenant. A bare table grant remains the smaller but weaker fallback from the original report, not a coequal first recommendation.

The recommendation changes because the additional option enforces the proposed invariant at every DELETE without the new privileged-owner boundary. It does **not** reduce the required exact association or retention work. Both implementations replace0116's explicit no-DELETE safeguard and still require the founder's reserved enactment/merge under the selected authority boundary. No new intake, outward-message or retention policy is inferred. All prior candidate refusals remain unresolved until an exact cure is qualified.
