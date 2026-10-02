Created [the append-only F1/F2 erratum](/Users/deepankerseth/Work/.libration-platform-worktrees/claude-continuation-20260923/exchange/session-prepared-2026-09-25/investigations/CODEX-HON-OFFLINE-F1-F2-LITERAL-ERRATUM-2026-10-02.md).

- **12459 bytes**,128 lines.
- **SHA256:** `d4419465caf9b713a7f4a17c21d473a546c63e83100c4052c5262465aa269f32`.

It addresses all three supported findings:

- Defines12 semantic keys and deterministic ID tie ordering, preserving separate generation/marker receipts.
- Fixes ENCODE request order to PERIOD→ATTEMPT→AMOUNT→TRANSACTION and supplies16 exact presence-mask rows.
- Separates expiry with no current child, an owned unreaped child and ambiguous ownership; remembered PIDs are never signalled.

Static checks verified table membership, mask arithmetic, branch coverage, exclusive creation and exact UTF-8/LF readback. No candidate execution or product change occurred.

T0/off-cliff drafting interval: `2026-10-02 00:29:40–00:33:25 UTC`. Requested Sol High; served telemetry unavailable. Runtime support, F3 and independent acceptance remain open.

**Stopped for preservation and root’s independent check.**