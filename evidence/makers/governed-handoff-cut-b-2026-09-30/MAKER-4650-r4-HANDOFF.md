# PR94 — three bounded Cut-B source corrections, frozen r4

**Maker source proposal only; no runtime, SAFE, full-B or admission claim.** T2 fictional proof/authority engineering, no real-use cliff executed. Prepared under the exact PR94 section and complete released brief after whole reads of the independent producer and SQL reports. Frozen r3, its refusals, every prior report and all committed witnesses remain unchanged. No agent was spawned. Stop after this handback for independent cure review.

## Deliverable and exact basis

Basis: `538fbb461b0613d078259581279b45e07cf4a7e6`, tree `62048bfb9c2828e07f5469bcf6b573ed2e19eb3c`. Product is still absent from that source. The committed 178,964-byte test file, SHA256 `1ab9925357a5fa00d80bccb5fd1a2c58ef07d849a21eab07e85446d4b065993c`, contains 71 methods and is untouched.

Only two changed full candidates are supplied here:

| File | Bytes | SHA256 |
|---|---:|---|
| `0127_governed_emergency_handoff.sql` | 143699 | `3a88ac65fde359fde702f6aea8211ea4c2d893ef4a25b412526bff9e2a1fb325` |
| `handoff.py` | 39579 | `99a0d25cb008e8fcb9cc5d692cc8630dcaef12c14c58d22810449b32bc350783` |
| `r3-to-r4.patch` | 20155 | `9399bfed14f882bb7b42859e704bb9524a9d89456a5b72c09aaef2765b547530` |
| `product.patch` | 194715 | `f44ae6fdf42e761e0acc25482cfb4c3dba9ae2d030600acf5287f8bb8c00882a` |

The delta patch compares the two frozen r3 files with r4. The complete product patch targets exactly the same six product paths on 538f: new0127, new triage/handoff.py, console_api.py, statespec/model.py, store/fold.py and public EXPORT_FORMAT.md. It contains the four **unchanged** r3 candidate byte streams below, referenced rather than duplicated as separate files in this package:

| Under sibling `governed-handoff-cut-b-4650-r3/` | Bytes | SHA256 |
|---|---:|---|
| `console_api.candidate.py.txt` | 196932 | `86feb140915938baacd8196088c17cee4c197d540e54df76dd4a20108c160cd3` |
| `statespec-model.candidate.py.txt` | 45673 | `6ec03578e9dd84d98c3bafccbd5ee74e9e26a3ac2ac6c0620eabdbb3fed34815` |
| `fold.candidate.py.txt` | 32052 | `3985c1f1ffc0c2d010e33e5cc1695832792f9fceb3685e985c251ceb3978d3f0` |
| `EXPORT_FORMAT.candidate.md` | 34446 | `c8affda1884036b8fcdb47fd1df9495287a22bd37bd7f5d45a143ac6117915b5` |

## FP-1 / SQ-1: classify each occurrence before the aggregate

The former single-source Python reader is extracted to private `_source_stage`; its existing exact payload/actor, canonical UUID, same-tenant/report/card/channel, quarantine, prior deflection stage, folded contact, canonical chain and prior deflection-chain checks remain. SQL makes the corresponding extraction into `eh_predecessor_stage(t,c,stage_id)`, reading the actual stage by its key rather than accepting a caller-supplied row. Contact seals are correlated to the individual report. The SQL local is named `source_report` to avoid colliding with the actual reports.report_id column; the public JSON key and column remain unchanged. This is a source-refactor precaution, not a claimed measured SQL failure.

The aggregate Python/SQL classifiers separately count all same-card member-web contact seals, so per-report filtering cannot silently discard an unmatched extra seal. Multiple stages qualify as **unsupported occurrence only if every one is individually eligible**, reports are distinct, the first retained source exactly equals the existing episode's pinned tenant+seq+row_hash identity, and later stage order has strictly increasing sealed contact sequences. All sealed contacts must be accounted for. The returned SQL source retains the first source's original origin/staging/predecessor fields; neither helper writes any source or allocates any episode, slot, attempt or permit.

| Source shape | Classification intended by the corrected predicates |
|---|---|
| One compatible source, no pin yet or unchanged matching pin | Existing eligible result; replay does not change identity |
| One un-folded valid source, no contact seal | Existing awaiting-fold result and original stage aging |
| Exact original stage duplicate, same report repeated, extra uncorrelated seal, non-increasing source/chain order | Ambiguous |
| Multiple sources but no retained matching original episode pin | Ambiguous; no invented first/second occurrence |
| Retained matching original plus genuinely later distinct compatible folded source(s), all fully bound | Unsupported occurrence, original source identity retained |
| Multiple sources with any invalid/quarantined/un-folded/missing correlation | Ambiguous, preserving the old multi-row refusal instead of promoting invalid evidence to a second occurrence |
| Single replacement seal while the original pin no longer matches | Ambiguous rather than falsely calling a missing original a lawful subsequent occurrence |

Single-source incompatible/quarantine/no-prior-deflection handling otherwise remains the existing behavior. The public reader's old “eligible but different pin” shortcut is removed; the shared classification conditions must establish the retained-original requirement. SQL `eh_invalid_reason` preserves an actual `unsupported_occurrence` result before its incumbent generic predecessor_changed branch. Existing manualization therefore can record that precise reason with the original episode/slots intact. Duplicate/corrupt-source invalid-work handling retains its previous generic predecessor-changed mapping; no new reason enum or re-engagement API is invented.

The committed distinct-occurrence witness exercises the intended positive refusal plus same-episode precise manualization; exact duplicate is a separate committed case. No witness ran here, and historical structural fixture attainability remains subject to actual unchanged guards.

## SQ-2: one finite current-actor predicate for the disposition

`eh_authority_actors(a,task_owner)` is a private read-only, ordinary security-invoker boolean predicate. It requires the actual tenant directory's active ratifier with the immutable declared handle, active artifact owner with the immutable declared owner handle, and active current task owner by identity. It introduces no grant, secret, role, security-definer behavior, caller permission flag or observation authority. The artifact owner handle check aligns SQL with the already-existing Python `load_authority` predicate; it is not a new institutional role.

The same predicate is used by current entry, initial episode discovery, waiting-proof authority binding and durable invalid-reason classification. Initial discovery retains the artifact's named owner even when another required authority actor is unavailable, but seats manual_required/owner_unavailable rather than an unusable queued claim. Later invalidation can yield the same safe manual reason and pending or genuinely excluded/not_seen cancellation through the **unchanged** transition/proof machinery. A legitimately claimed, distinct active task owner does not cure an inactive artifact owner or ratifier. Conversely it is not overwritten: waiting-proof authority binding now retains an existing owner, defaulting to the artifact owner only when unassigned.

Priority is preserved: human confirmation and existing absorbing manual reasons precede fresh actor classification; artifact missing/revoked/expired retains its existing ordering. Temporary global/tenant freeze, cap and due-time predicates stay in the current-entry fence and are **not** absorbed into owner_unavailable. Existing head, graph, proof readiness and source requirements remain. No general mapping from arbitrary entry errors to manual actor failure was added.

The claim handler, immutable artifact snapshots, historical receipt validation, known-outcome/recovery code, cancellation rules, protected captures and proof emitters are unchanged bytes. This preserves their intended separation from fresh current authority; actual historical-outcome-after-directory-change behavior still needs its own runtime witnesses. The committed disabled-ratifier/distinct-owner witness covers an existing episode with the owner selected at ratification. Root retains initial-discovery, later task-claimed-owner and historical-outcome coverage gaps explicitly; this correction does not pretend that the existing witness covers all those dimensions.

## SQ-3: identical numeric bound, unchanged scanner

The bound is expressed as `(2::numeric^31-1)`. Own Python integer arithmetic confirms equality to the prior integer; PostgreSQL evaluation has not run. The exact unchanged PHONE/ALLOWED_PHONE literal patterns were extracted as AST data from pinned `packages/spine/pii.py`, without importing/executing it. The frozen SQL has exactly one unexempted ten-byte match at offset23354/line390; corrected raw migration and corrected handoff.py have zero. No scanner, exemption, fixture or rule changed, and the old numeric token is not labeled real person data. This is extracted-pattern evidence, not execution of the complete gate.

## Actual static checks and conservation

`build_source.py` transforms the two exact frozen candidates only into this new directory. `check_static.py` is own stdlib source auditing: hashing, AST parsing/compile without execution, literal-pattern extraction and independent in-memory patch reconstruction. It imports no project module. The first passing static account is retained as `STATIC-CHECKS-first.json`; after the extracted SQL local-name precaution and unused Python read-local cleanup, final checks passed again. No failed product/test run exists or is concealed.

* Full six-path patch reconstructs the intended bytes exactly in memory against 538f; no checkout/index/ref operation occurred.
* Four old SQL function bodies change (`eh_predecessor`, `eh_current_epoch`, `eh_episode_guard`, `eh_invalid_reason`); the two finite helpers are added. All other old SQL function bodies, table DDL, trigger DDL, policy DDL and ALTER TABLE statements are exact. Lexical counts are eight tables, fifty functions, thirty-six explicit triggers. These are not live RI/ALWAYS/RLS/catalogue totals. No census expectation is edited.
* Python changes only `_source_read`, `read_card_handoff`, and the new `_source_stage`. All other old Python top-level definitions are AST-conserved. The unchanged console/model/fold candidates conserve all 68/17/3 incumbent definitions.
* All126 predecessor migration byte identities match the r3 source basis. Worker/release/paging/concrete fake/races remain exact. The complete 71-method committed witness file is hash-verified and not a patch target.
* The exact incumbent raw SELECT-INTO regex has zero matches in both old and corrected full migrations. This is only that extracted check, not the full migration test module or SQL parsing.

`INPUTS.json` has148 receipts, with whole report reads, targeted affected source reads, source-basis conservation, identity-only migration receipts and the exact PR94 section distinguished. Identity verification is not substantive rereading. Outside the affected source functions, this cure reuses the prior whole independent reviews and unchanged-byte evidence; it does not claim another whole SQL/Python examination. Four unchanged candidate hashes are listed above and bound by the manifest.

## Remaining limits and stop

No SQL parse/application, PostgreSQL engine/version/catalogue measurement, API or database test, project import, fake/SQLite store, Docker/port/resource probe, OpenSSL/TSA, network or external action ran. No resource/lease was acquired; no host-wide absence or client acknowledgment claim follows. All behavior and final commit/lock/deferred timing require actual later authorized runtime. Missing schema/import/setup/unrelated named error is not the intended RED.

Root-owned B gaps remain: lawful intended-predecessor quarantine attainability, genuinely overdue page-stale positive, and the SQ-2 initial-discovery/task-claim/history dimensions. All71 tests are still unrun source commitments. C performer, real fake acceptance/recovery, uncertain commit acknowledgment, contested lock/process schedules, whole proof/verifier COVERAGE, full oracle, AC4/SEC5 and admission remain separate. No source cue here authorizes a callback or establishes cryptographic SQL-to-HTTP/SQLite provenance. PR63/PR76, token/EXCLUSIVE maintenance, metadata/register, sealed/vault, held verifier/per-card sequencing, queued render, founder decisions, providers/person-data and real-use/external holds remain unchanged.

Frozen r3 and the two independent CONDITIONAL reports remain the complete prior accounts. This r4 is the bounded proposed correction, ready for independent **source** re-review, not a self-issued SAFE. No further work is armed in this lane.
