# Independent member-action admission test preparation

T0, off-cliff, exchange-only. Thirteen real-PostgreSQL unittest methods are frozen in `test_member_action_independent.py`. AST parsing passed. This reviewer has executed no test, database, service, container, or network operation. Exact named input/test hashes are in `BINDINGS.json`.

Tests require explicit DSNs for the parent's owned worker 4335, 127.0.0.1:9836, with postgres/member_candidate roles. They import the actual full member-session module and actual tenant transaction owner. Fictional random bearers are stored as independently computed SHA256 digests in real directory/session fixtures. No login/provider, protected storage, appeal completion, or permission capability is simulated.

Expected coverage includes exact WhoAmI fields and no implicit commit; uniform authentication refusals; missing/mismatched ownership; later revocation and disable blocking; refusal after earlier revocation/disable commits; expiry during a lock wait; rollback release; independent member/different-session progress; member-before-session lock order; the deliberately narrow member_id UPDATE fixture privilege and immutable-identity trigger; and unchanged nonlocking snapshot reads.

The thirteenth method records the clarified savepoint boundary: rollback of the savepoint containing admission releases its locks, even while the outer tenant owner remains. External revocation may then commit; a fresh guard must refuse. A previously returned WhoAmI is identity data, not reusable mutation permission.

Every background connection and tenant owner is created, used, and closed in its executing thread. Known backend IDs and `pg_blocking_pids` prove lock ordering. PostgreSQL `clock_timestamp()` proves expiry; bounded Event waits merely throttle observation or reap jobs. Per-connection statement/lock timeouts and targeted cancellation/join bound failures. Query results are never mocked.

Preparation used only the named predecessor member-session, schema, fictional fixture, and tenant-owner helper; candidate implementation was not read to shape these tests. Root must fully review the tests and finite harness, including the extra fictional key-column grant, before execution. No runtime success, commit-time expiry guarantee, general concurrency claim, operator/case authority, completed appeal, production authorization, or landing verdict is established here.
