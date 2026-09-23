# Stale sweep ownership: evidenced integration gap

T0/off-cliff, source-only delegated investigation; no implementation, imports, SQL, services or tests executed. The five selected source pins were read; relevant named migration spans were discovered by filename and read. Findings are prospective composition findings, not observed runtime failures.

**P1 — a newly opened stale task cannot complete on the selected worker connection.** `beat` calls `sweep_stale` directly (worker:1272). That sweep validates only the legacy session tenant and reads the policy, overdue notices/cards and unacknowledged assignments. `_open` (escalation:246–276) starts `conn.transaction()`, inserts an escalation task, inserts a staged event, and updates `cards.stale_pending=true`. The worker's `_connect` establishes session tenant context on an autocommit connection; a plain transaction neither registers an owner nor supplies its LOCAL nonce.

The selected source SQL attaches an ALWAYS BEFORE STATEMENT trigger to cards. `case_source_fence_mode` requires the transaction nonce and READ COMMITTED context; without it the card update refuses with PFS03 (assuming the ordinary role has the selected required privileges). All three writes then roll back. A first new overdue task therefore aborts the stale organ; beat records the failure and continues. An already-open task returns zero before the card update, and an empty sweep never attempts it: neither case establishes working escalation. Falsification is direct: seed a lawful overdue, nonterminal card without an open task, run this selected composition, and inspect the error and absence of its task/event/axis change.

The task INSERT already takes a card FK lock (`0003`). Adding source entry immediately before the final UPDATE would establish the wrong ordering. Cards are also witnessed by the selected case schema, so the eventual successful stale-axis mutation participates in source invalidation; this is not a rail-only write like dispatch arming.

**Recommended smallest correction:** give the selected sweep a required keyword `write_dsn: str`, supplied explicitly from the worker's existing database seam. Keep its legacy connection for the existing guarded enumeration reads; open one separate clean autocommit writer connection, with no session tenant laundering. Each `_open` on that writer enters a real `tenant_transaction` and source-S before the task INSERT/FK, then retains the same three-write body/idempotence. Increment a counter only after that opening's owner exits successfully; close the owned connection before returning final counts. Use the existing selected owner and source helper, not a marker imitation or owner factory. No provider or whole-beat wrapper is involved.

Required configuration is preferable to an optional legacy fallback: every genuinely new opening mutates the guarded card, so silently retaining the old lane leaves the demonstrated failure reachable. This is an explicit caller-signature change. Direct sweep/private-helper callers must be identified and deliberately adapted before implementation freezes; their compatibility is not established by this finite investigation. A default that raises when absent is possible but offers no useful functional alternative. Do not convert missing configuration into zero opened tasks.

Preserve one independently durable transaction per opening. A later SQL/commit failure must propagate while prior successful openings remain; wrapping the whole sweep in one owner would change this commitment contract. Read queries, database clocks, waiting classes, thresholds, payloads and literals stay unchanged. Existing candidate-freshness races—including movement after enumeration and terminal-CHECK refusal—remain explicit; this cure must not invent eligibility or policy. Staging insertion is not completed sealing or proof. `resolve_stale_task` separately updates the guarded card inside only a plain transaction; that sibling integration debt remains owed, but is not part of the beat opening cure.

Future focused evidence: all three opening arms and idempotence; real source-S ordering before the FK; deferred failure rolling back exactly the current three writes with an earlier opening retained; context/ambient rejection without resetting the caller; and truthful failure/count/connection cleanup. No current runtime or whole escalation-service qualification is claimed.

## Finite source bindings

SHA-256 values below bind the exact files inspected, not a claim that every migration or unrelated function was reviewed.

| File | SHA-256 |
|---|---|
| `exchange/member-appeal-workflow-2026-09-15/case-authority/security/source-fence/beat-log-privacy/candidate01/worker.py` | `beda7be141ff45382ef186eded6e167310222f000a0c683604baac1484f7bd88` |
| `packages/spine/escalation.py` | `0295b010df2aaa0a0f213b7f8134822e6447ed10ab15bf45633ee5f3078c3361` |
| `exchange/member-appeal-workflow-2026-09-15/case-authority/security/source-fence/tenant-context-errors/candidate01/tenancy.py` | `bbd3d8f5368626b7d20ee5de02abc9ff69fb04a671029183a6fe6183e251a6cc` |
| `exchange/member-appeal-workflow-2026-09-15/case-authority/security/source-fence/schema/source_fence.prospective.sql` | `8b565bed2207f95f6d17b6e2c9e2e141a367eccbbf6d40a30d623dfe323835e5` |
| `exchange/member-appeal-workflow-2026-09-15/case-authority/security/case-access/schema/case_access.prospective.sql` | `743cf5acadb72ec47eb96933bd4ac4c267adf5b8d757bfc247bdeccb72ecd3de` |
| `db/migrations/0002_sealed_store.sql` | `784601f174778ec302a3201839f4693f4edd100686395b3fcf0684fff2b23476` |
| `db/migrations/0003_cards_and_tuple.sql` | `4a46525ac69891c490b6a073c730ebfec33c416e3b21abc88b03883298df597d` |
| `db/migrations/0006_approvals_and_projections.sql` | `cd65ffbe716555752233d11970f69cfe13b6693a7e26cb0db136cea2f3ab32bd` |
| `db/migrations/0048_the_assignment_and_the_restraint.sql` | `34923afca1643bd8385dc4052f7ae88a6e6ec548912b56ba6b407ef1851aed73` |
| `db/migrations/0115_the_clock_over_waiting.sql` | `e5503b991bb50c4d968af2b9e1e9ba5e877e91865079dcae3fd7c1274f1de3d6` |
| `db/migrations/0118_the_window_hour.sql` | `46a58abd846625dcbf716a48edc1c79f4d830aa92b5e73b91afb31c8173b4699` |
