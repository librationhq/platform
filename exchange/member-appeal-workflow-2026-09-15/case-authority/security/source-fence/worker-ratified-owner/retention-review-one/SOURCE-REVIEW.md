# Independent retention candidate 01 source review

2026-09-19 · `/root/runtime_preflight_review` · T0/off-cliff static review. I authored none of this candidate. Only this review was written. No target import, SQL, Docker, install, Git, private/parked access or product modification occurred. Public PostgreSQL documentation was consulted for snapshot/trigger semantics. This is not execution evidence or a landing door.

**Disposition: one material producer-contract finding requires correction or its exact governed amendment.** The metadata/schema/worker direction is coherent enough for bounded further preparation, but candidate01 cannot be accepted as preserving existing ratification semantics. No definite additional schema privilege, snapshot or identity-reuse defect was identified statically; those mechanisms still require actual PostgreSQL qualification.

## Exact reviewed files

All paths below are under sibling `retention-candidate01/`.

| File | SHA-256 |
|---|---|
| `schema.sql` | `339a1c5985bf22a1f912cf3bec048a74da76945b82df6e9eff3709139983d8be` |
| `worker.py` | `f5a85230c595521376429b9f0fd7160ebb1fadc31c518cef5a559d99bc49641a` |
| `ratify.py` | `f7d39d308744c1a01a015d75fb7282f5775fe38a2ca26c9b93f6db538e2d4e7c` |
| `SOURCE-BINDINGS.json` | `602fd8a02d59241a455a9f6ba2a877b707d8b1d0315a9e504888175aef1871a8` |
| `README.md` | `da04c9fc317452cea93bd5757d464593984f53533474f81977774abaf59bac5b` |

I read the full schema, README, bindings and both exact Python patches; the complete changed functions and unchanged owned route; source-fence and 0116 grants; and relevant 0123/0128, fold, tenant and writer interfaces. All declared input/output hashes and generated patches independently match. AST comparison confirms only `ratify`, `_ratified_claims`, `_route_ratified`, and the named worker SQL constant change; no functions are added or removed.

## P1 — A captured poisoned source is not necessarily a previous human ratification

`schema.sql:200–213` deliberately treats every captured same-card claim source as prior and treats terminal quarantine as unresolved. `ratify.py:305–343` then emits `claim.reratified` with `supersedes_seq=null` even when the only predecessor was an actorless source already terminally quarantined, with `folded=true` or with raw content erased.

This is more than preserving the previous pending-row approximation. The actual `event_literals.note` inserted by `db/migrations/0123_the_second_ratification_names_the_first.sql:117–130` defines the literal as a named human's second/later ratification and limits the null-pointer case to a prior act still staged and not yet folded. The earlier producer counted only raw `folded=false` rows. The current fold explicitly refuses to invent a missing human attribution (`packages/spine/store/fold.py:22–36,46–55,195–210`). A durable four-field identity establishes none of the missing actor or validity facts.

Concrete regression: capture a claim source without a human actor; give it its exact terminal quarantine outcome; retain or delete the raw row; then invoke the otherwise valid current ratifier. Candidate01 produces a reratification/null despite having no established earlier human act and despite the predecessor already having a terminal fold result. Its comment that metadata does not prove an actor does not correct the emitted record's meaning.

Keep the ordinary producer within an established predecessor contract. A bounded refusal for established quarantine or otherwise unclassifiable predecessor cases is a safe preparation direction while the separate recovery contract defines their exact representation. Alternatively, explicitly prepare the necessary vocabulary/pointer-semantics amendment; do not declare it already implied by the old pending count or by the proposed recovery direction. Do not fix this by treating missing history as a new first ratification, guessing an actor, silently discharging the blocker, or inventing a predecessor sequence. The pending founder decision is not presumed answered here.

## Schema, privilege and race assessment

- **Capture/identity:** claim INSERT obtains actual source S; the AFTER trigger captures in the same transaction. Identity changes and nonclaim→claim conversion refuse. The AFTER lookup follows raw unique-key arbitration, including reuse under another literal. Nullable card capture preserves NULL without manufacturing a card association. Existing unchanged raw identity can still lose payload or disappear; the witness survives. These are source-level conclusions, not demonstrated race results.
- **Privileges:** the new role is NOLOGIN/NOINHERIT/NOBYPASSRLS, owns no table, receives no membership, and has bounded witness/fence capabilities. Witness FORCE RLS, fixed function paths, explicit tenant/relation/operation checks and revocation of 0116's default application grants are present. No ordinary application enable or witness-mutation capability is granted. Actual selected runtime grants and negative privilege probes remain owed; invoking trigger functions is not itself an application-granted writer API.
- **Coverage:** existing tenants default false. The sole supplied invalidator acquires real X before its update and cannot enable coverage. The row guard by itself recognizes a context marker, not proof of X; correctness therefore depends on preserving the supplied privilege boundary and routing coverage changes through that real-lock invalidator. No application coverage UPDATE is granted. Fresh-population truth remains a reviewed bootstrap obligation, not a fact proved by the boolean. Invalidation is tenant-wide, and purge/restoration remain absent.
- **Snapshot:** the invoker SQL function reads only metadata and uses the calling statement's snapshot; it grants no stronger access than its caller possesses. The default-volatile AFTER function can refresh its lookup after a conflicting insertion resolves under READ COMMITTED. This matches PostgreSQL's documented [volatility/snapshot behavior](https://www.postgresql.org/docs/current/xfunc-volatility.html) and [transactional trigger timing](https://www.postgresql.org/docs/current/trigger-definition.html). Neither documentation nor inspection replaces paired-schedule tests.
- **Publication:** the new event guard requires exact tenant/source/card/literal provenance and preserves selected 0128's actual source/payload and commit-time completion checks. NULL-card source identities remain malformed input for the existing event card-scope/quarantine path. Historical NULL-origin events are unchanged; the old canonical fold is correctly disclosed as an incompatible new publisher. No publication or recovery qualification is supplied here.

## Compatibility and Python behavior

The all-staging identity check is a real compatibility tightening. Nonclaim INSERT and identity movement now require a matching session tenant and READ COMMITTED, although they do not acquire the new claim-specific S lock. For example, an otherwise admissible same-tenant nonclaim INSERT in REPEATABLE READ now refuses. This is justified by this particular fresh-snapshot reuse check, not proof that every existing or future caller already meets it. A targeted source search found the explicit console REPEATABLE READ transactions are read-only and dispatch already rejects non-READ-COMMITTED; it did not establish all-writer compatibility. Representative nonclaim writers, malformed context, identity moves, rollback and the concurrent insert/delete/reuse schedule must be included in qualification. No definite current production caller failure was established by this review.

Queue and owned read use the same deferred condition, `NOT covered OR unresolved`; queue filtering remains before LIMIT and counts remain disjoint. The owned query now rechecks `triaged` under the unchanged X-owned route. Its lateral event selection includes `AND NOT v.deferred` (`worker.py:905–910`), so a deferred row has no matched payload; the outer column list is not evidence of a privacy leak. The owned route still returns without writes on defer. Reason propagation to the operator is explicitly incomplete.

The producer retains the current actor/reason/claims checks, X-before-card ordering, card lock, legal-base check and action CAS. Those checks validate the same inputs as before; this review does not elevate a nonblank actor reference into proof of authenticated case authority. Its new unknown-coverage refusal occurs before action mutation. Its predecessor classification is the material exception identified above.

## Required evidence and scope

Before treating the implementation as working, correct the producer finding and qualify actual nonowner grants/RLS, capture rollback, pending/quarantined erasure, NULL-card identity, same-ID reuse under another literal, both source/card lock orders, forged markers, coverage invalidation versus queued/owned work, exact publication/completion, producer classification/pointers, and queue counts/starvation. Supported entry adapters must acquire source S/X before earlier card/source locks; a row trigger cannot prove or repair every caller's ordering.

Recovery/discharge, raw retention/purge, historical qualification/restoration, operator view/API, complete publisher integration and real-use activation remain explicitly absent. Their absence does not prohibit independent capture/worker engineering. It does prevent claiming a complete operator recovery journey or platform acceptance from this source candidate.
