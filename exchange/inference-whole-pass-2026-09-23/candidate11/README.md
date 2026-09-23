# Source11: immediate wrapper assertions

T0/off-cliff, exchange-only maker preparation. No target import, SQL, test or runtime executed; no landing claim.

The selected attempt-store and qualification-store entry wrappers each validate UUIDs, perform a tenant assertion, then immediately call enter_security_admission. The unchanged fence performs that exact assertion before entering its savepoint, repeats it inside, and executes the actual tenant-row admission lock. There is no intervening domain operation in either wrapper. Remove only the wrapper's first copy and its now-unused import. Both fence assertions, its savepoint/rollback behavior and its actual SQL lock invocation remain byte-identical.

Canonical UUID validation remains first; registry's scoped synthetic-tenant query remains after admission. Missing owner, wrong thread, isolation/GUC mismatch and refused lock still encounter the fence's original pre-savepoint assertion and error mapping. No permission is cached, no owned transaction is shared across phases, and no lock mode or currentness check is changed. Every other definition in these two modules is AST-identical.

The actual source10 worker run remains failed. This deletion removes avoidable protocol commands; it does not prove sufficient speed, worker correctness, arrival-to-visibility or complete-platform acceptance. Source10's component pass remains limited to its inspector. Exact source review and appropriate unchanged boundary/worker regression qualification are still required. The deeper per-phase SQL multiplicity may need another bounded cure; its extent must follow evidence rather than deadline relaxation.
