# Causal posture v2 — plan and proposed wire, 2026-09-14

Delegated T0/off-cliff preparation only. All writes are in posture-cure/v2; the frozen core 0752a314… packet and earlier evidence remain untouched. Proposed migration/source enactment stays reserved. No implementation begins until root agrees to this ordinary engineering contract.

## Design recommendation

Choose the third design proposed by root: nullable `current_episode_id uuid` on the two existing switch stores, default NULL for all legacy rows. The existing BEFORE human/transition guard forcibly assigns a new `gen_random_uuid()` on a real attempted flip. The existing AFTER trigger inserts the actual immutable episode with that landed UUID explicitly, and checks INSERT RETURNING against it. A deferrable FK from each switch pointer to episode identity preserves transaction-end existence. A check on send_policy permits a non-NULL pointer only on `global_send_freeze`, leaving all unrelated policy rows NULL. No pointer backfill and no automatic flip.

This is smaller and less privileged than both alternatives. A sidecar would need a new mixed-scope table, new RLS census exception, and protected writer privilege. A switch_version field in episodes would inherit 0116's broad app INSERT authority, so reliable causality would require narrowing grants and a separate trusted writer. A security-definer writer would additionally require an exception to apply_harness's current unconditional no-definer guard. The pointer design needs none of those grants, roles, policy exceptions, or definer exemptions; the existing guarded switch row protects the identity itself.

Actual ordering: both version-bump triggers sort before their corresponding human guard. The guard already refuses pointer-only/no-state-change UPDATEs. A moved UPDATE overrides any caller-supplied pointer. On campus UPSERT the speculative INSERT receives a discarded UUID and the actual UPDATE guard assigns its own landed UUID; AFTER fires only for the actual transition. DO NOTHING produces no episode. Initial false campus insertion remains refused in the AFTER guard. All four human/episode triggers remain ENABLE ALWAYS, so replica mode does not bypass the assignment or episode. Any failed episode insertion, returned-ID mismatch, FK failure, or pointer failure rolls back the whole transition. Direct fabricated episode rows remain permitted under the existing disclosed ceiling but cannot become a current pointer: legacy pointers stay NULL, attempted pointer-only writes refuse, and real flips overwrite supplied IDs and create their own immutable row. No trigger-depth or caller-set GUC is used as pointer authorization.

Proposed source scope: one additive, separately reserved candidate migration after actual 0124; copied console/posture.py; meaningful maintained tests; a bounded runner. Existing 0083/0093 source and immutable rows remain unchanged. The no-definer and policy-census guards need no relaxation. Numbered migration naming remains a proposal, not a claimed landing slot.

## Proposed wire

Keep all existing SendPosture fields, exact fence booleans/defaults/global precedence, and heartbeat semantics. Add exactly one field:

`attribution_source: "episode" | "campus_record" | "unavailable" | null`

- Open: source=null; scope=null; thrown_by/reason/at=null, as before.
- Frozen with a valid current pointer: source="episode"; scope is the controlling global/tenant scope; actor/reason/time come from the pointed actual episode. Validate pointed scope/tenant/action and current switch timestamp; for campus also validate current row actor/reason. No ranking by clock/sequence is used to invent a pointer.
- Legacy frozen campus with no valid pointer: source="campus_record"; scope="tenant"; actor/reason/time come directly from the existing guarded current campus row. This is truthful current attribution and does not claim exact historical episode identity.
- Legacy/invalid frozen global pointer: source="unavailable"; scope="global"; thrown_by/reason/at=null. Never select a matching/fabricated legacy episode as proof and never render “no episode recorded.”

One SQL statement returns the fence expression, heartbeat, current rows and pointer joins from one snapshot. The existing fence expression remains separately unchanged as a component of that SELECT, not widened with liveness policy. The exact action result envelope remains core v1, with this expanded nested posture; actual request episode identification stays independent.

Proposed routine factual unavailable copy for independent D10 classification: “Platform sends are stopped. Attribution is unavailable in this record.” Existing truthful campus name/reason presentation can remain unchanged for both episode and campus_record. No provider recall, delivery, resending, new authority, or historical full-actor review proof claim.

## Verification plan

On owned worker4286, using existing Python3.12 with no install: red reverse-start and one-snapshot regressions; fresh and legacy current attribution; legacy fake matching episodes ignored; caller-supplied pointer overwrite/refusal; same-transaction/upsert/DO NOTHING behavior; replica ALWAYS behavior; forced episode-ID rewrite/failure rollback; deferred FK existence; app-role tenant isolation and direct-insert ceiling; cap row pointer constraint; causal concurrent writes; core freeze/notice compatibility. Existing no-definer/role/policy facts are asserted with bounded catalog queries, not a bypass or execution of the protected full oracle. The original two diagnostic probes are reused only as copied new maintained witnesses; original logs remain untouched.

Root agreement and correction, 2026-09-14: implementation proceeds with the reused switch pointer and this wire. The forced UUID plus scope/tenant/action is causal identity. The episode-source display uses the actual pointed episode timestamp; it does not require equality with the current switch timestamp, because first campus INSERT permits an explicit initial updated_at/version. Campus actor/reason consistency remains checked. No timestamp matching substitutes for UUID identity. Root owns the separately found uppercase-config core cure; this packet keeps its exact frozen core base.
