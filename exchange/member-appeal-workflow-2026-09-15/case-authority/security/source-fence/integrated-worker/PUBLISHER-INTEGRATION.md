# Next publisher integration route

2026-09-19 · `dispatch_db_runner` · T0/off-cliff, read-only dependency investigation. Only this report is authored. No target imports, publisher/fold execution, tests, database, source edits, Git, private/protected or parked-package access. The stopped normalizer07, ground-subject, iteration06 and composite Python were not read. Findings concern the selected candidate03 heartbeat, not an authorization to run it.

**Recommendation: reuse the existing exact-origin v2 receipt publisher through a newly admitted, finite source review and current-schema integration packet. Do not run the old composite or reimplement its publisher from these documents.** Canonical fold is importable but is not compatible with current ratification publication. Neither the older receipt pass nor the recent structural human tests establishes the missing publisher→human journey.

## Current source mismatch

The following current bytes were independently rehashed:

| Input | SHA-256 |
|---|---|
| Canonical `packages/spine/store/fold.py` | `3ab6394a391318d3392b8735e57cc48fd692a7f38fd9559a5a284f26497193f6` |
| Exact-origin v2 `0128_fold_outcomes_keep_their_actual_source.sql` | `87f6fbd6dd29d14d6669a1462428f657d09cc8f549d4e27385ec4c517fe8c517` |
| `worker-ratified-owner/retention-candidate02/schema.sql` | `339a1c5985bf22a1f912cf3bec048a74da76945b82df6e9eff3709139983d8be` |
| `integrated-worker/candidate03/worker.py` | `29c203d863fc3cc28551e314350aaf10c4e741549d6ffa5d52fad46f63cd668d` |

Here and below source-fence-relative paths start at `exchange/member-appeal-workflow-2026-09-15/case-authority/security/source-fence/`; the exact-origin schema lives at `exchange/r3-receipt-engagement-2026-09-15/v2/files/db/migrations/`.

Canonical `fold_staging` opens one batch transaction, locks chain_state, selects pending staging ordered by created_at/staging_seq, and gives each row a savepoint (`fold.py:179,214,318,325`). It does not lock that selected staging set. Its event insertion at 443 and quarantine insertion at 468 omit `fold_staging_id`; its general catch at 454 treats provenance/infrastructure exceptions as poison, then marks staging folded. It never creates an exact outcome association.

0128 deliberately permits legacy null-origin inserts, but only a nonnull actual origin invokes `associate_inserted_fold_outcome` (181). That same INSERT creates the immutable event-or-quarantine association; the validator locks and matches the actual pending source (30), and deferred completion requires its folded marker at commit (161). Quarantine binding availability additionally depends on the actual source snapshot. These fields are internal causal provenance, outside canonical event hashes.

The newer retention schema captures ratification identities at real insertion (85,124), requires exact captured origin for a ratification event (164), and raises **P0F01** when it is absent. Therefore a valid captured ratification presented to canonical fold cannot become a ratification event. Canonical fold catches that origin failure as ordinary poison and may commit an unbound quarantine plus folded flag instead. The retained identity still has no exact event outcome, so the actual human reader correctly remains unresolved. This is a source-derived consequence, not a new executed failure claim.

Non-ratification canonical inserts may still succeed with null origins under 0128's deliberate legacy behavior; their success does not establish a usable exact receipt. The unchanged actor policy must also survive: missing human attribution is refused, but an explicit machine declaration can be faithfully recorded. Publication must not upgrade that declaration; the separate human consumer must refuse it.

Candidate03 `_seal` (1147–1184) checks the tenant, calls the selected `fold_staging`, then optionally checkpoints cards and tenant head. It does not bypass the mismatch. Calling `_seal` with signing absent would exercise real publication without a network signer, but is **not admitted by this investigation** and would not qualify anchoring. Its selected full-worker module currently still imports canonical fold.

## Mechanism already prepared; do not duplicate it

Public `exchange/r3-receipt-engagement-2026-09-15/v2/README.md`, `v2/INTERFACE-ERRATUM.md`, and the two independent review reports identify the existing four-target foundation:

- Exact-origin schema above; v2 fold identity **`5fb4da854c874d358a07299a61e9d512944b1479f625bf430344196b2693f8c7`**; existing helper **`a8306f89d67871def406672b6fb70018a2ddfdb8f988c4e5eeb17d7e676093a3`**; own tests **`d72d14091fe7699a603261753d5fcd425296c5bfda481d1961eae733897caab0`**.
- Public records describe source row locks after chain-state lock, origin supplied by each actual event/quarantine INSERT, no obsolete second Python outcome write, and fixed `FoldOutcomeWriteFailed` for P0F01 that aborts the batch. Ordinary content poison remains isolated. Actor mapping, canonical serializer/hash format and count return stay unchanged.
- Maker records report 38 methods on the prior 128-file schema; each independent review has its own preserved failures and successor passes for origin creation, transaction visibility, cancellation/late batch rollback and completed-ID reuse. These are historical evidence, not fresh qualification on the current capture schema/runtime.
- The internal `FoldBinding`/`resolve_fold_receipt` reader is already selected in the coherent worker closure. It is not a publisher, HTTP authorization mechanism, proof of contact or permission to retry unavailable work. The v2 erratum expressly removes `record_outcome` as a Python API. No new outcome table, duplicate receipt mechanism or competing migration number is needed.

The v2 Python and its stopped tests were **not opened or hashed in this task**. Their identities and behavior above are attributed to the named public records. Before selection, the accountable next preparation must explicitly admit those exact narrow source files, read them in full, verify their actual origins/deltas and decide compatibility with current retention. A prior approval cannot substitute for that review.

## What stopped, and what the records do not establish

`exchange/BUILDOUT-CONTINUATION-2026-09-15.md:486–487` explicitly says not to execute the old composite/R3 fold and to use canonical public fold if needed. Its later correction at 2558–2564 says the broader no-fold-import wording was a bounded preparation restriction, not permanent founder law, and admits canonical definitions only—not fold/main/provider entry. The current module-selection README likewise forbids publisher execution in the six-machine profile. The recent diagnostic profile admits only its two stopped/fault schedules.

The two public September 15 receipt reviews are bounded technical approvals of the exact foundation, not an instruction to reopen any stopped workflow. No founder-authored §4.8b HOLD on this narrow foundation was found in the finite records read. The checkpoint refers to service-stopped broader backend work but does not identify its originating directive or cause here; that is an explicit evidence gap. Absence of such a directive in this set is **not** a grant to run the stopped sources. The current no-execution instruction remains operative until a legitimate new finite scope is supplied.

Doctrine's founder-owned HOLD and the four parked packages are separate and remain untouched. Existing reserved schema/safeguard enactment and real-use acts are not settled by a publisher preparation. Do not classify every local source-admission decision as a new founder policy question, and do not infer authority to advance a stopped run from the active platform goal alone.

## Qualification owed on the current composition

First qualify the normal publication route, without inventing recovery or activating sends. Reuse the current 61-module selection, current retention schema, actual ratifier and candidate03 human consumer; change only the explicitly reviewed publisher selection and the bounded fixture/test additions. Reuse the existing qualified runtime/lifecycle and preserve all older runs.

The current human suite's `ratification-tests/test_ratification_integration_v2.py:254–269` directly inserts structural events with `b'Fictional structural event, not a verified chain'`, calculates seq by max+1, then sets folded. It honestly tests SQL origin/consumer semantics; it is **not** the actual publisher or chain. New publisher journeys must call real fold and inspect actual events, outcomes, source completion, chain head and canonical hashes. Do not relabel that helper or replace real fold/owner behavior with a stub.

The minimum meaningful integration evidence is:

1. **Ordinary role and transaction.** Use a genuine nonowner/NOBYPASSRLS role with real tenant context and exact required grants. 0116 gives broad application table capabilities/defaults, but current retention explicitly revokes its new reader/witness capabilities; the fixture must seat the intended finite reads/functions, not run as admin to hide missing grants. Fresh covered fictional populations must have capture from their first source; a fresh fence row alone proves nothing. Test wrong/missing tenant and missing grants. The old privileged explicit-tenant/no-GUC receipt case is not automatically compatible with current claim-trigger tenant checks.
2. **Real producer → publisher → consumer.** Actual first ratification is pending and unroutable; actual committed fold creates exact origin/outcome and a verifiable chain event; candidate03 consumes the greatest qualified folded claim and commits route/assessment/draft once. Repeat while pending preserves 0123's null predecessor meaning; after publication a later act uses the actual prior seq. No stale older-claim fallback, invented actor, duplicate draft or publication-as-contact claim. Reuse current human fixture graph and truthful role/erasure successor; keep earlier structural tests separate.
3. **Batch failure and visibility.** Ordinary poison remains quarantine with an exact origin and remains unresolved for human routing. A real late association/origin failure or cancellation aborts the complete fold transaction, including earlier event/quarantine/outcome work, chain head and folded flags. Another connection sees only committed outcomes; caller rollback remains rollback. Default deferred constraints are the supported mode. Immediate-constraint override and raw deletion before fold commit must continue to refuse atomically; raw cleanup after committed exact publication must not erase the retained association.
4. **Actual paired ordering.** Replace direct SQL publication in focused human schedules with the real publisher: pending-source SHARE versus publisher row locks in both orders, commit and rollback; captured-source deletion/update races; publication versus current human read. Observe PostgreSQL blocking and final state rather than sleeps or hook-only order claims. The source fence excludes events/staging/outcomes; source X alone does not serialize every publisher. A trigger acquiring a lock late is not proof of a safe caller lock order. Reconcile existing chain→source ordering with producer X→card→source SHARE and maintenance order; do not add a blanket X or change lock order from convenience.
5. **Chain and heartbeat boundary.** Verify actual seq, prev_hash, row_hash, canonical bytes and explicit actor preservation using the existing proof verifier where its exact closure is admitted. Then prepare `_seal(sign=None)` integration with honest unconfigured anchoring; only afterward qualify a broader heartbeat with other actual organs and their separately resolved delivery/role dependencies. Internal association metadata is not cryptographically self-contained exported proof, and signing/TSA custody remains separate.

These are requirements for the new bounded packet, not assertions that every case needs a new bespoke framework or that any of them ran here. Existing receipt rollback/reuse/poison tests and human source-lock/consumer fixtures are the concrete reuse candidates once their precise sources are admitted and reviewed. Population/query cost, long batch lock duration and production migration timing remain measured operational work, not inferred from small fixture passes.

## Decisions and immediate next step

**First concrete step:** root explicitly selects the narrow existing v2 publisher source and its own source/test/interface bindings for static review against current 0128, retention schema and candidate03. Keep the stopped composite, normalizer07, ground-subject and iteration06 excluded. Produce only a compact successor selection/compatibility delta; if the existing publisher is sufficient, reuse its bytes. If a real incompatibility is found, prepare the smallest evidenced successor in exchange rather than silently changing its preserved history. Separate independent readiness and root's complete executable reads precede any newly authorized local run.

The second-best engineering route is to keep publisher execution deferred and continue independent caller/owned-organ integration. That is useful work but cannot establish the complete heartbeat. Writing a competing publisher from prose or retreating to canonical null-origin publication is not a credible alternative: it duplicates the prepared mechanism or fails the actual current contract.

No new founder judgment appears necessary for ordinary exact-origin publication preserving existing actor, retention and transaction policy. Genuine founder dependencies remain: any authority to discharge/reclassify unresolved quarantined or erased ratifications; historical coverage restoration/purge or a new retention purpose/clock; reserved schema/safeguard enactment; real data/privileged setup/activation. A current normal publication pass would discharge none of those. If an originating founder stop is later found to cover even this narrow new source admission, surface that exact instruction before proceeding. This report does not lift it.
