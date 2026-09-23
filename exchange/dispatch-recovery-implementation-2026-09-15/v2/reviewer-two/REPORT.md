# Dispatch recovery v2 — independent review two

**REFUSED for complete record-local recovery.** The activation cure passes an independently designed real-entry wait witness, and the original missing-body case now permits unrelated progress. A neighboring incomplete stored approval still repeatedly aborts the worker before its independent receipt/debt consumers. The original strict wire/event P0 refusal also remains controlling for full dispatch. This report does not approve a landing or full workflow.

I authored no v2 runtime code. This review inspected the complete narrow delta, source manifest, README, runners, relevant persistence/helper/worker code and my preserved original refusal. The evidence below is one independent five-method PostgreSQL run: **four passes, one assertion failure, zero errors**, with exactly two newly authored methods and three explicitly reused maintained methods. No maker aggregate is substituted for that result.

## Controlling findings

**F1 — P2: incomplete hash-input records still starve independent recovery.** `_drive_queued` at send.py:869 calls `artifact_hash` before a complete stored-artifact shape check. `compose._legacy_artifact_hash` indexes `artifact['link_rule']`; its `KeyError` is not the new `ApprovalRecordRefused` subtype caught by `release_deferred`. Consequently `worker._dispatch` exits before `reconcile_dispatch_receipts` and `dispatch_recovery_debt`.

The independent fixture first prepared, sent through the fictional adapter and actually folded a healthy dispatch, leaving its outbox executed with a sufficient sealed receipt. It then used the existing immutable approval INSERT compatibility helper to store a populated artifact with string `rendered_body` but no `link_rule`, and an actual due queued delivery. The artifact was copied from a fixture approval and made incomplete before INSERT; no immutable record was rewritten, trigger disabled, performer replaced or hash exception mocked.

Two actual `_dispatch` invocations each raised **`KeyError('link_rule')`**. After each, the healthy outbox remained **executed**; the wrapped real debt reader was called **zero** times; there were **zero** new adapter calls. The incomplete approval/delivery remained unchanged. The exact actual receipt resolver immediately acknowledged the healthy outbox when called directly. Thus this is the same consequential ordering failure through another persisted record shape, not an unrelated programming fault injected into the engine.

The README honestly disclaims isolation of every malformed historical record, but that limit does not establish the requested property that an unprocessable stored approval cannot suppress independent recovery. The missing-body example is cured; the broader record-local prerequisite is not. A successor should validate the stored record's required shape before hashing/consuming it and produce an explicit record-local refusal for that input failure, while keeping unrelated engine/database faults visible. This is not a recommendation to catch arbitrary `KeyError`/`ValueError` around the whole release loop, discard the duty, remint work or invent a new retry policy. Root owns the separately versioned cure; this source and failing probe remain unchanged.

**F2 — P0: the original strict wire/event refusal is preserved.** The original three actual captures remain RED for STOP, freeze and token invalidation winning after database entry but before the provider call, with one call and a `notice.dispatched` staging record in each case. I did not rerun them. Exact AST checks confirm `run_send`, `_begin_delivery` and `_move` are unchanged; `_drive_queued` changes only the six explicit exception types, not its wire loop. Dispatch.py remains byte-identical to the measured source. V2 neither closes the post-entry wire fence nor cures that event's timing/meaning. No full AC-2/AC-10 acceptance follows.

## What this version does establish

- **Activation after actual delivery entry:** the new probe calls the real `_begin_delivery`, including its existing notice/delivery/freeze/consent checks and actual `queued→sending` move. An instrumentation wrapper pauses after the real move while the caller transaction remains open. The activation connection demonstrably blocks on that entry backend. After entry commits, activation returns **false**, the notice stays **dispatching** and its delivery is **sending**. No provider executes in this probe. This validates the separate post-lock observation against an actual entry transaction, rather than only manually acquiring a similar lock.
- **Original missing-body refusal:** the unchanged maintained successor method runs two real worker dispatch passes, sees the healthy outbox acknowledged on both, calls the real debt reader twice, preserves the bad queued record and returns its exact refusal without new calls. Its direct resolver now correctly returns none after the worker has already acknowledged; this does not weaken the original progress requirement.
- **Later eligible notice:** the unchanged maintained neighbor method preserves the earlier refused duty while actually driving the later healthy queued notice. After actual fold, the next worker pass acknowledges only qualified work, with no duplicate call.
- **Unrelated faults remain visible:** the selected maintained check injects an unrelated engine ValueError and invokes an actual PostgreSQL division error during release. Both propagate, neither acquires record-local semantics, and a later healthy release succeeds. This is release-function evidence, not logging-service qualification.

The notice `FOR NO KEY UPDATE` conflicts with supported delivery entry's `FOR SHARE`, while ordinary FK `KEY SHARE` remains compatible by lock mode. The separate delivery read occurs after the notice wait in the owned READ COMMITTED transaction. No new delivery write-lock order is introduced. Already-active later work retains its existing meaning. Those are bounded source judgments; arbitrary SQL writers, all deadlock schedules, provider latency and throughput were not qualified here.

## Exact sources and verification

| Subject | SHA-256 |
|---|---|
| Manifest,61 targets | `e9efa42a5d27b7007850fa4c8a1fde8c0e53c84b7c65f642572c54c6742d1d4e` |
| Own two-target delta | `7b99b29be59c1b9c948d56959aad043e80e27af8b4f3342663f23b09f7708b78` |
| Cumulative candidate patch | `c9201a3a75941db04cc14cea631eacfdc1064ce7434712bbb12b99354429d8c2` |
| send.py | `ab32443e3b8529dda26885d7c11d89ff9278078e975e75359ebabfbba687fa7a` |
| test_dispatch_recovery.py | `7cce76dad19e1dd32f7e7a3adddf06326aaadeb8aabb29a40cc1791ee7fc4066` |

All61 candidates and59 unchanged parent targets were checked. Both patches reverse to their exact recorded historical bases and forward to exact candidates without fuzz/offset. All57 Python sources compile. All30 predecessor class methods/helpers remain AST-identical; this includes helpers, not30 tests. The old refusal report remains SHA `fca7339006ca989a81b34dc651374f149bee508c794a64d7b3789d592955d62d`.

Actual run: **18.229 seconds** in unittest,18.295 seconds including cleanup;282 inputs unchanged. Python3.12.14, existing pinned PG18 image `sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a`, exclusive worker4317/loopback9818, no pull,1GiB/2CPU/256PIDs, label preflight and label-checked volume/container removal. Final absence passed. No runtime remains.

The runtime used exact historical128 migrations and candidate-over-original alias precedence. The selected approval-review test is the frozen candidate `01aacba4799f4b04c85dfcf3830e8724b93fd16d235947d7b2b559ebba3c871d`; its suite is not claimed run. No current numbering/P0 integration, privileged setup, provider, full oracle, protected or parked-source access belongs to this review.

## Copy and scope

The runtime adds no operator-facing sentence. `record_refused` is a routine factual internal result key under the selected D10 boundary: a named stored-record prerequisite refused this notice's drive. The six diagnostic texts are inherited unchanged. Reusing them does not enact the initial wording/guard amendment, establish a legacy re-approval workflow, attribute new words to the founder or prove no earlier side effects. No epoch-refusal event was falsely reused for this different fact.

Historical refusal, provider ambiguity/reconciliation, strict wire authorization, event meaning, retry/dead-letter/paging, current numbering, full population/load qualification and reserved enactment remain owed. The preserved P0 and new measured P2 prevent an overall dispatch approval. Work stops at this exact report; implementation remains with the separately assigned maker.

## Evidence

| Artifact | SHA-256 |
|---|---|
| Independent probe source | `02d8c9f4770885be8fe1a514a1527f2d085889f0c2221a3effa1076868548d23` |
| Owned run.py | `0ba6a000186b51964de9718c4c7002bb02379824771e91740e7fd8a6340dd950` |
| Owned run_env.py | `4656ad42cd8ea16ab80edf1bdd0d5b90ccd0d52f4f352ca0a6c802795d4c4f90` |
| Source verification | `80d662430df2ed570cb74636d4b21fb7ecc8062bfe4ead947106e241bec0a02a` |
| PG test log | `9020515f6309f63b70fbacc78b19871bb0a63f649662d65787cb07762408b68c` |
| Actual observations/results | `defa896f0ffdfa910c49d5b3537fcd10c185037d342fa2e58f86d8514af4b172` |

REFUSED — partial cures do not establish complete recovery or landing authority
