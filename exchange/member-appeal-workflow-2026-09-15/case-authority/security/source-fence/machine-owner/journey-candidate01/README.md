# Current claims and bounded worker diagnostics

2026-09-19. T2 integrity/privacy successor prepared under the root hand's explicit assignment. Source-only; no target import or execution. Two existing tail-candidate01 files are copied here; their frozen originals and every canonical file remain unchanged.

`walk.py` changes only the final successful branch of `understand_route_and_draft`: wait for `_finish_machine_tail_owned` to return after commit/close, then return its fields plus the actual current `claims` dictionary. This preserves object identity and nested claim instances; it does not reconstruct claims from storage, fabricate an answer or reread a prior pass. Both private definitions remain byte-identical. Human/sticky returns, transaction boundaries and all other behavior remain unchanged. The discovered consumer is `evals/tranche/run_tranche.py:517`, which reads `walked.get('claims', {})`; no grader or canonical caller is changed here.

`worker.py` changes exactly two `_understand` diagnostic expressions: recovery failure becomes `recover: {exception type}`, and walk/pipeline failure becomes `understand: {exception type}`. Card identity and per-card continuation are preserved. Arbitrary exception text is no longer copied into these returned diagnostics. The other 27 definitions remain byte-identical. Other organs' diagnostics are outside this cure; this does not claim all logging is content-free.

The associated `journey-tests` suite uses real complete selected worker/walk/pipeline modules, actual typed claims, prompts, durable health and PostgreSQL owners. It observes real function returns without replacing callables, checks exact claims identity and value preservation, and independently observes actual fictional database exceptions while requiring phase/type-only returned diagnostics. Its prompt-failure case verifies that the next queued card still completes.

The frozen prior recovery test at `../tests/test_worker_recovery_independent.py:281` requires the old complete exception message. It remains historical evidence for its original subject and is not edited or silently treated as compatible. New recovery-commit coverage independently confirms the exact fictional fault and preserved database state before checking the narrowed diagnostic.

Risks: callers expecting the old diagnostic prose need migration; non-sticky successful walk results now retain current in-memory claim objects, whose downstream display/export must preserve existing access controls. Neither change permits publishing report text or sending it to another vendor. This candidate does not amend model grading, thresholds, sealed prompts, caller guards, storage policy or served-model qualification.

The patches and `SOURCE-BINDINGS.json` name exact predecessors, changed definitions and current source hashes. No test result, independent acceptance, landing or activation is claimed.
