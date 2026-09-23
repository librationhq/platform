# Independent PostgreSQL test preparation

T0, off-cliff, exchange-only. The frozen `test_postgres_proof_independent.py` contains ten focused unittest methods. AST parsing passed; this reviewer has executed no tests, database, container, service, or network operation. Exact subject and input hashes are in `BINDINGS.json`.

The suite exercises prospective tenant checkpoint production and file export with actual PostgreSQL queries, the canonical public fold, and the previously inspected fictional LocalTSA/OpenSSL helper. It requires explicit DSNs for the parent's worker 4332 at 127.0.0.1:9833 and verifies that the application role is neither superuser nor BYPASSRLS. Fixture staging and card writes use the explicit-tenant admin connection; checkpoint production and exports use the application connection.

Coverage includes system-only and mixed event chains, mandatory card proofs, legacy card-only compatibility, exact-head refusal after append, context guards, cross-tenant isolation, and schema/immutability refusals. Mutation probes require the relevant grants and inspect SQLSTATE, avoiding a false pass caused by absent privileges. Replica-mode admin probes check the always-enabled trigger. Savepoints preserve fixtures after expected refusals.

The export interleaving is declared instrumentation: a wrapper returns unchanged rows from the actual complete event SELECT, then commits a real append and both checkpoints through second connections before subsequent proof reads. It checks the captured prefix against its earlier external head and rejects the later head. This is a deterministic interleaving, not a claim of simultaneous execution or general concurrency coverage.

The parent must review the entire module and bind the finite runner, first 123 historical SQL inputs, prospective SQL, binaries, imports, and owned cleanup before execution. This preparation establishes no PostgreSQL result, migration approval, production behavior, member-view privacy claim, or landing verdict. The tests stage fictional typed events directly; they do not exercise an API event producer.

Bounded prior-evidence disclosure: the parent reported that the retained original no-service runner omitted the bytecode guard and created or updated an ignored verifier cache. Earlier results remain bound to that original runner; no source changed. The parent reports that both successor runners disable bytecode. This note preserves the earlier reports and makes no new runtime claim.
