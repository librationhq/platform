Prepared the exchange-only correction proposal:

- [Report](/Users/deepankerseth/Work/.libration-platform-worktrees/claude-continuation-20260923/exchange/session-prepared-2026-09-25/investigations/CODEX-PROMPT-ESTIMATE-CORRECTION-PROPOSAL-2026-10-02.md): **22,736 bytes**, SHA256 `651329b92d25ec7371c24626727b9621dfc359dadd10b2b5417c68cabdefc46f`
- [Primary patch A](/Users/deepankerseth/Work/.libration-platform-worktrees/claude-continuation-20260923/exchange/session-prepared-2026-09-25/investigations/CODEX-PROMPT-ESTIMATE-CORRECTION-PROPOSAL-2026-10-02.patch): **5,436 bytes**, SHA256 `c9e1ecdc6611574ed00b5c5b9fef35da5baa2efb768ebf848f1d8d14a7c11ec9`

**A** counts system and user Unicode code points separately, preserves bare-string behavior, and corrects unsupported payment claims.

**Separate proposal B** guards the confirmed overwrite of known output usage when input usage is missing. Its exact diff and independent mixed-usage controls are in the report. Single-flag and late-thread snapshot limits remain explicit.

Seventeen future controls cover type-aware sizing, Unicode, supplied/missing usage, refusals, errors and estimate propagation. Saved-byte, strict in-memory diff-context and AST checks passed.

No patch was applied or executed. Product and earlier artifacts remain unchanged; guard refusals: none. Independent review, actual implementation ceremony, full cost evidence and Q22 remain pending. Stopped for preservation and different review.