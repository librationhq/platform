# Paging worker ownership seam — independent entry finding

**Disposition: no registered-owner/source-fence adapter change is justified by the selected composition.** T0/off-cliff, exchange-only, source investigation. No implementation, imports, SQL, services, outward sends or tests ran. This is not a general paging acceptance verdict.

The selected worker imports the actual `sweep_pages` and calls it from the page organ (worker:1273–1284), preserving the calendar seam guard. Its existing `_connect` supplies autocommit and tenant context; `beat` does not wrap the organs in a shared transaction. Selected tenancy's `assert_session_tenant` (82–127) intentionally remains available to this legacy shape; it is not an assertion of registered ownership.

Actual `paging.py` (1–334) reads the policy, pages, on-call contact, restore-reach tasks/notices, escalation tasks and quarantine rows. It writes only `pages`, `event_staging`, and quarantine `paged_at`. The stale arm (107–151) pairs each stale mark with its staged event in one transaction and increments its count afterward. `_page` (246–292) pairs a new page, `page.sent` staging and optional quarantine mark in one transaction; the unique subject constraint makes duplicate insertion return zero without staging another event. The high-need arm runs before the window callback; escalation/quarantine arms follow it. The callback runs outside these per-item transactions.

Neither `pages`, `event_staging` nor `staging_quarantine` is included in the selected source-fence relation set or case-access source mutation additions. A pages-to-card FK lock does not mutate cards. The selected receipt event guard returns unchanged for page literals. Historical 0101's reconciliation check does not require changing reconciliation fields when only `paged_at` changes; 0120/0121 supply the actual page schema and subject uniqueness. No provider is called: this is the existing seam channel, not proof of a transmitted or received message. Existing `pages_sent` naming does not enlarge that commitment.

The parent-authorized narrow receipt check matters: `keep_intake_source` (receipt SQL:344–401) leaves `changed=false` for a `paged_at`-only update. Receipt-backed quarantine rows still invoke `receipt_rc` (109–114) and lock their receipt `FOR UPDATE`, but this requires READ COMMITTED, not registered Python ownership. With no raw-content change, it performs no `intake_receipts` UPDATE and thus enters no receipt source-write trigger. Unlinked quarantine rows skip that branch. Existing guards and ordinary role privileges must remain present; no bypass or new grant is proposed.

**Smallest course: preserve the current entry.** An outer owner around the sweep would turn existing per-item commits into savepoints and make later failure undo earlier items, changing its present contract without curing a demonstrated incompatibility. Direct private/helper callers using an ambient transaction are a separate caller-contract question; this finding covers the worker's idle/autocommit convention, not arbitrary callers or modified default isolation.

Owed proof is an actual ordinary-role PostgreSQL integration check under the exact selected schema: each arm, duplicate subjects, linked and unlinked quarantine marking, row/event/mark rollback after injected failure, preserved legacy context and per-item commits. A real source-guard refusal or receipt mutation on the paged-only branch would falsify this source conclusion. Full caller inventory, concurrency/eligibility races, paging policy, live contact delivery, raw payload/privacy consumers and proof/fold qualification remain outside it.

## Finite bindings

SHA256; repository-relative paths. Worker review was limited to the import/call/connection and relevant beat spans, not a whole-worker audit.

| Source | SHA256 |
| --- | --- |
| `exchange/member-appeal-workflow-2026-09-15/case-authority/security/source-fence/beat-log-privacy/candidate01/worker.py` | `beda7be141ff45382ef186eded6e167310222f000a0c683604baac1484f7bd88` |
| `packages/spine/paging.py` | `2d9a62d09f6bd40030e97d0fb4cc2bb9a4e3f5f4acd3793bcbb2ce7e331f32b6` |
| `exchange/member-appeal-workflow-2026-09-15/case-authority/security/source-fence/tenant-context-errors/candidate01/tenancy.py` | `bbd3d8f5368626b7d20ee5de02abc9ff69fb04a671029183a6fe6183e251a6cc` |
| `exchange/member-appeal-workflow-2026-09-15/case-authority/security/source-fence/schema/source_fence.prospective.sql` | `8b565bed2207f95f6d17b6e2c9e2e141a367eccbbf6d40a30d623dfe323835e5` |
| `exchange/member-appeal-workflow-2026-09-15/case-authority/security/case-access/schema/case_access.prospective.sql` | `743cf5acadb72ec47eb96933bd4ac4c267adf5b8d757bfc247bdeccb72ecd3de` |
| `db/migrations/0002_sealed_store.sql` | `784601f174778ec302a3201839f4693f4edd100686395b3fcf0684fff2b23476` |
| `db/migrations/0101_the_quarantine_learns_who_put_a_report_back.sql` | `e0abea1ed745d4f62acf865638225db7758beef0102e8dae3f4cc2dce0364107` |
| `db/migrations/0120_the_page_lane.sql` | `fa5c1598f96c12876d48524dcd094d0b201a1817c0c193c96626c54922d59639` |
| `db/migrations/0121_the_high_need_arm.sql` | `d1715f8abe5c3832b7b69624919a64cd728498032273150539a7327ac37ca74c` |
| `exchange/r3-intake-engagement-2026-09-15/iterations/iteration-06/prospective/receipt_engagement.sql` | `c2b8132682295ac51b8d355ca000c52ac55035b4f2795da2d77944bb7508c7d5` |

Filename discovery also returned `db/migrations/0033_the_quarantine_follows_the_edges.sql` (`c7027e4890a918aa7e6d5a9d33bf7b375706915bfc5a43850408fdc882447b4f`). Its inspected content concerns graph views, not the paging quarantine relation, and supports no conclusion here. No broader migration or source scan followed.
