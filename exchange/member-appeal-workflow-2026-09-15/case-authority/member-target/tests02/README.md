Independent test successor — T0/off-cliff, source/static preparation only.

This preserves the original `tests/test_member_target_independent.py` as an exact 34,154-byte prefix and appends two methods (21 total). The grant fixture is byte-identical. The predecessor, its evidence and all implementation bytes remain unchanged. Runtime module aliases, configure arguments, local worker 4338/9839 and bounds remain those in the predecessor README.

The first new schedule changes a rejected notice to draft in an uncommitted transaction. The resolver initially sees the old eligible state, then must wait at the notice row. `pg_blocking_pids` witnesses that wait; after commit, the resolver must refuse the now-ineligible notice.

The requested delivery-recipient mutation is impossible through the selected ordinary schema: `0089_the_accept_moment_stops_moving.sql:82` retains the whole-row-minus-mutable guard; recipient, channel and notice identity are excluded from mutable keys. `0071:56` installs the UPDATE trigger and enables it ALWAYS. The successor asserts the actual recipient-change refusal inside a savepoint. It then uses a lawful race: lock the chosen SMS row, observe the resolver waiting, and commit an additional own email delivery with a lower UUID on another connection. The ongoing admission must retain the originally selected SMS association; a subsequent fresh admission must select the new lower-ID email association. This discriminates an exact-association reread from silently rerunning the unbounded selection. No guard is disabled and no fabricated recipient rewrite is claimed.

Notice eligibility updates retain all content and approval columns. The named base-state check and `0106` content/approval guard permit the tested rejected→draft change; a real runtime constraint failure must still be preserved rather than treated as candidate refusal.

Syntax and finite hashes only were checked here; no imports, SQL, tests or services ran. These schedules establish no results yet, no real recipient grant, delivery, protected-content authority, full appeal acceptance or landing approval. `PREPARATION.json` binds the exact inputs and predecessor-preservation checks.
