# Protocol qualification note

Root, 15 September 2026; T0/off-cliff exchange preparation.

The proposed parent lock has the intended compatibility in PostgreSQL18:
NO KEY UPDATE conflicts with itself while permitting KEY SHARE. This supports
the design rationale; it does not prove the whole application's lock order.
[Official lock table](https://www.postgresql.org/docs/18/explicit-locking.html).

Constraint triggers can defer to transaction end or be forced by SET CONSTRAINTS.
Their WHEN predicates are evaluated immediately, so eligibility must not be
mistaken for a deferred final-state check. The candidate should read final rows
inside its validator. [CREATE TRIGGER](https://www.postgresql.org/docs/18/sql-createtrigger.html).

READ COMMITTED gives successive statements fresh snapshots. Trigger visibility
also depends on function volatility; STABLE/IMMUTABLE is unsuitable for reading
the triggering command's changes. These facts justify the proposed separate
post-wait query but do not establish the exact deferred PL/pgSQL race behavior.
[Isolation](https://www.postgresql.org/docs/18/transaction-iso.html),
[trigger visibility](https://www.postgresql.org/docs/18/trigger-datachanges.html).

Keep the independent design's targeted two-commit-order PostgreSQL tests mandatory,
including two existing FK holders, immediate constraints, rollback, real roles,
and final operator authentication after all relevant waits. No guard implementation,
schema action, policy amendment or enforcement result is asserted by this note.
