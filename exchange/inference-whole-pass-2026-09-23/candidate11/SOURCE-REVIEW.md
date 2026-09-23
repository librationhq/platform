# Independent source11 review

**APPROVE the exact source preparation for separate regression qualification.** No concrete defect found in the two assertion removals. This is a T0, off-cliff, source-only verdict, not a runtime pass, execution authorization, performance claim or landing approval. I authored none of these candidate inputs.

Reviewed binding: `../BINDINGS-v11.json`, SHA-256 `cd5a28245542b019031b31239a6516a32b151310eef99dafbb4d34fa821058b9`.

| Input | SHA-256 |
| --- | --- |
| `attempts.py` | `f179965e203798e198f30680fe9ea6791f3cf21931fac653d7fff16876acbd5f` |
| `qualification_store.py` | `509bfa73f4c0571ce1a615ec3c54d23ee3f24fa8c5519b993b76abf33cc20313` |
| `source.patch` | `38f5d1017a8784f871138564da1b9112d2e3cc492ea69fb8487e8835eefb848f` |

Independent static checks rehashed all 197 reference occurrences covering 167 paths and checked declared byte lengths. All match. The selected product inventory still has 76 modules, including 11 empty packages, and parses without importing targets. Compared with source10, only `inference_attempt_store` and `qualification_store` change. The schema, fence, tenancy module and every other selected alias are unchanged. The unified patch reproduces exactly. In the two changed modules, only `_enter` changes among 45 top-level function/class definitions; the other 43 are AST-identical. The only additional changes remove the now-unused imports. No remaining name use or selected product `from` import requires those removed re-exports.

The attempt wrapper still rejects anything other than exact UUID values before admission. The registry wrapper still validates both tenant and scope UUIDs before admission and performs its scoped synthetic-tenant query afterward. Neither wrapper gains a SQL, currentness, role or data-access bypass.

Both removed assertions were immediately followed by `enter_security_admission`, with no intervening domain read or mutation. The unchanged fence canonicalizes the same validated tenant and calls the same `assert_tenant_transaction` **before** creating its savepoint. That assertion still checks the actual connection registry, owner tenant, owning thread, open connection, active transaction, transaction-local tenant/nonce and READ COMMITTED isolation. It is repeated inside the savepoint before the real SQL admission call.

A bad owner, wrong thread or changed GUC therefore still refuses at the original pre-savepoint boundary. There is no new rollback of unrelated caller work. Inside the savepoint, the original actual row lock, shared-to-exclusive refusal and `PFS01`/`PFS02`/`PFS03` mapping remain unchanged. Successful savepoint release retains the lock; a containing rollback still requires real acquisition on re-entry. No cached marker or historical observation is substituted for that acquisition.

I found no error, savepoint or process-control requirement for the extra wrapper assertion before the fence's identical initial assertion. Eliminating a synchronous query naturally eliminates that query's own timeout/interruption opportunity; the successor does not catch, relabel or suppress a control from any remaining operation. This verdict is for the actual selected cooperating ownership implementation, not arbitrary hostile connection objects or concurrent misuse of one supposedly exclusive connection.

All qualification parsing, scope/issuer checks, complete sorted head locking, authorization epochs, current pass/attempt checks, post-wait time checks, health semantics and phase boundaries are unchanged. The independent SQL authority remains unchanged. There is no permission transfer across transaction, connection, thread, savepoint rollback or network phase.

Runtime qualification remains owed for wrong owner/thread/tenant, malformed or stale GUC/nonce, isolation mismatch, savepoint rollback/re-entry, refusal/error propagation, real source-writer/admission ordering and the composed worker path. Use the existing exact assertions and clocks; do not infer adequate latency from the removed statement count. The failed source10 worker evidence remains failed, and its late teardown-contaminated transport errors remain distinct from its clean prefix. This source approval does not change any Q5, production, parked-package or founder-reserved boundary.

No target import, SQL/test/runtime execution, candidate-input edit, Git, canon or parked-package access occurred. Only this report was written.

**Source11 preparation approved; runtime and performance qualification remain unestablished.**
