# Independent final instrument readiness

**Approved for the single bounded fictional PostgreSQL run of these exact inputs.** No concrete execution-readiness blocker found. This is source review, not evidence that tests have passed, full appeal acceptance, production authorization or landing approval. T0/off-cliff; reviewer built none of the candidate, tests, fixture or runner. No imports, tests, SQL, Docker, services or browser actions were executed by this reviewer.

Correction to the preserved `RUNTIME-DRAFT-REVIEW.md`: the actual directory is lowercase `sql-selection/`, not `SQL-selection/`. Its recorded manifest digest was correct.

| Final input | SHA-256 |
| --- | --- |
| `run_db02.py` | `0d8f7dd972e5879ef85643c31d2fe545f4e25a8f76735ab88c3b4f682c1b3e72` |
| `DB-BOUND-FILES-02.json` | `03b6644b9654efa378fddea5b4d27615acd55e8ebb8edb90a6adb4356de3f3a1` |
| `tests02/test_member_target_independent.py` | `c3bb63c4dc8ba5335d0a1d9d72fa4cc977cdbf8ab6091de0492c6c93bcfbd340` |
| `tests02/fixture.sql` | `a7ae66997098e2f7cbfdff6b61d6573e4160f22245b4998c5dfb5abcb411a986` |
| `candidate01/member_target.py` | `9a1128295874cd98a76499ba3d75849b349d5cb32bfc08062fa4241417010070` |
| `sql-selection/ORDERED-SQL.json` | `5d51438c31ba5e3e5fca0f7b2f11f8f53ef2f164dcbf84e9cabea41e23588255` |
| `sql-selection/FIXTURE-CHECK.md` | `1a8aded81ca30674ddf02dc129ebcea09bf12bab7030d97aa25d53392fa05b7b` |

All141 unique final file bindings hash-match. Every one of the10 import paths and128 SQL paths is bound. The SQL order is exactly the independently checked127-schema selection followed by the fictional fixture. The final manifest changes only expected count19→21, test path/hash and the byte-identical fixture path. The final runner changes only the two manifest-name occurrences and its bound digest from the fully read initial runner (`067662bb04135f79e248806ec77a59fca8c462aee6e73c771df6f3273b075bcf`). The initial runner differs from reviewed draft `b16d696a…` only by filling the manifest digest. Cleanup, isolation, process bounds and fail-on-incomplete-evidence logic are unchanged.

Complete original618-line test source, fixture, READMEs and preparation records read. The original34,154 test bytes remain an exact prefix of the successor; only two methods append, giving21 methods by AST inspection. Candidate and identity/tenancy helpers remain unchanged. Assertions compare identities, exact relationships, receipt/origin values, refusal classes, local event sequence/hash/time, absence of raw narrative in results, and caller transaction/lock survival. Direct local event fixtures explicitly establish neither canonical-chain nor timestamp proof.

Concurrency is observed using `pg_blocking_pids`, not inferred from sleep. Schedules cover receipt cleanup before admission, retained receipt fences after successful savepoint release without inverse report locking, original-card removal, synthetic-tenant changes, current-session revocation before/after admission, database-clock expiry during a receipt wait, rollback/revalidation, backend timeout classification and another member's progress. Threads own their connections/transactions, use statement/lock timeouts, and are joined or cancelled during cleanup; the parent independently caps/reaps the child.

The additions address the prior notice gap. A rejected→draft update blocks notice SHARE admission, then must cause fresh refusal. The delivery schedule first asserts the actual0089 recipient-immutability refusal within a savepoint. It holds the selected SMS row, observes the resolver blocked, commits an own email association with a genuinely lower UUID and verifies both sorted IDs. The waiting admission must retain SMS; a new admission must choose email. This discriminates exact-association rereading without disabling a guard. The selected whole-row delivery trigger and notice content/approval guard are consistent with these operations.

The fictional role is NOSUPERUSER/NOBYPASSRLS/NOINHERIT with explicit column reads and UPDATE-column privileges required for SHARE locks. Those local privileges are not a production grant design or a blanket no-mutation guarantee. Receipt seeds exercise real overflow→report transfer guards and deferred constraints; notice seeds preserve real foreign keys while deliberately lacking guidance. They test relationship admission, not actual intake/delivery producer qualification.

Execution remains worker4338 on127.0.0.1:9839, exact cached image/interpreter, no pull/volume/API, with360-second main-work and120-second child bounds and label-checked disposal. Success must require all21 methods, zero skips/failures/errors, stable bindings and recorded cleanup. Any fixture, constraint or privilege failure must remain evidence, not be recast as a candidate refusal. Real-campus notice mapping, protected-content access, operator grants, departed-member proofing, appeal persistence/routing, full current migrations and proof sealing remain outside this run.
