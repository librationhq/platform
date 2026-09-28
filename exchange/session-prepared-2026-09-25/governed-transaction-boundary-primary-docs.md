# Transaction boundary: primary documentation check

Checked 2026-09-28T22:46:10.655776+00:00. Documentation reasoning only; no database execution.

PostgreSQL 16 documents `pg_current_xact_id()` as returning `xid8`, assigning an ID when needed and returning the top-level transaction ID within subtransactions. `txid_current()` is a deprecated `bigint` compatibility variant. Prefer the native form for a new private schema field, subject to the actual application-role test. [PostgreSQL 16 transaction information functions](https://www.postgresql.org/docs/16/functions-info.html#FUNCTIONS-TXID-SNAPSHOT).

Read Committed statements can see their own uncommitted changes. Inference: a database-derived immutable preparation ID distinct from the current top-level ID can exclude same-transaction preparation, when combined with row visibility and the enforced isolation level. It does not establish that a client received a commit acknowledgment. [PostgreSQL 16 transaction isolation](https://www.postgresql.org/docs/16/transaction-iso.html#XACT-READ-COMMITTED).

No new secret, grant, configuration or code was created by this source check. Real runtime witnesses, independent review and the existing no-call-after-uncertain-commit rule remain necessary.
