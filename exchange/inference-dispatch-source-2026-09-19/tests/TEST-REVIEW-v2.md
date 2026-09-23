# Independent generated-channel fixture correction review

2026-09-19. T0, off-cliff, source-only review. I authored neither this correction nor the dispatch tests, fixture, inspector or launcher. I authored unchanged retained-pass/shared-context dependencies; no independent reapproval of those subjects is claimed. No target import, SQL, Docker, network/provider, Git, canonical or parked-package action occurred.

**Disposition: no material defect found in this exact fixture correction and binding. Suitable for a separately reviewed fresh run; no passing receipt scenario is yet established.** The original run remains failed as recorded in `../rehearsal-v2/OUTCOME-run01.md` (`96860cc80eb1bc8584a226011efbd6acbba2aa3e122028b06513edcade9649c5`).

| Independently hashed artifact | SHA-256 |
| --- | --- |
| `test_dispatch_sources_v2.py` | `0ae3ea507416b8c9c9bcbbd17ac42db306d672ce6d1cff89c4ddb0194e76dbb4` |
| `generated-channel-v2.patch` | `9ee4d948e0025dfe781efa67d0f04a34b23aad1c1c8accf745fcde1b09432f5a` |
| `PREPARATION-v3.json` | `7a759d92a9a987581e6166714cefab9a388e08092fb911052d8ea7d44af6cb5c` |
| `BINDINGS-v3.json` | `20f556fcd250048d7b26382550b10931d36a906f8135f4929cfc93a8c0e4c68a` |
| Selected `0010_overflow_channel.sql` | `782076fd640ddfa1bcc3df2b619a83983ef495364a6849681b703f6b7494593b` |
| Selected `receipt_engagement.sql` | `c2b8132682295ac51b8d355ca000c52ac55035b4f2795da2d77944bb7508c7d5` |

I read the complete two-line diff, whole `receipt_report` helper, affected test, selected generated-column definition and actual receipt/transfer/retention triggers. A mechanical diff reproduces the supplied patch exactly. The helper is the sole changed function; all seven method bodies and every other helper are AST-identical. All 83 assertion calls remain.

The actual saved `GeneratedAlways` failure is at the helper's overflow INSERT, before any inspector assertion in that method. Migration 0010 derives `source_channel` from a recognized payload channel. The successor removes only the explicit generated column and its literal value. Its unchanged payload supplies `source_channel='member_web'`; all four remaining placeholders match the unchanged overflow UUID, tenant UUID, JSON payload and receipt UUID arguments. There is no new SQL/schema/privilege change and no relaxation of the generated-column rule. My preceding test review missed this fixture incompatibility; this is a new correction, not a rewrite of that judgment.

The genuine transfer remains intact under one actual typed owner and source-write fence. The receipt is inserted without forged source/report linkage. The real overflow AFTER INSERT trigger derives its association, compares the generated channel with the receipt, and records the first overflow identity. The report still references that actual overflow and receipt and copies the exact channel, verification tier, reporter, content, time and provenance that `check_report_transfer` requires. Its real insertion binds the transaction identity and updates the receipt's actual report/origin linkage. The helper still deletes exactly one overflow row before leaving the owner; immediate/deferred removal guards, destination-survival and receipt-completeness constraints remain enabled. Existing `spine_app` overflow DELETE permission is unchanged. No fabricated receipt pointer, disabled trigger, direct generated-column write or synthetic successful transfer substitutes for these operations.

The later ordinary report edit remains a separate owned transaction, so the original-transfer guard does not mistake it for deleting the just-transferred destination. Its unchanged test still requires comparison availability to move true→false, an increased report revision, and unchanged source observation after unrelated graph/taxonomy additions. Those assertions were previously unexecuted and must all finish in the fresh run.

I rehashed all 202 preparation/bindings reference occurrences across 193 distinct paths with zero mismatches. Only alias `dispatch_source_contracts` selects the new test file. The 140 ordered SQL inputs, 30-module/four-empty shape, seven IDs, attempt base PREPARATION-v4, inspector bytes, role fixture, runtime and loopback configuration remain unchanged. The recomputed module-map digest is `83875dd79564a8bb9f262b1233403f0a341f624005cb9fb5415f17738517923f`, matching preparation. Changed remaining metadata records predecessor/correction provenance and execution prerequisites.

Exact successor launcher review, actual execution and saved-outcome audit remain separate. This correction does not qualify the whole intake producer, emergency receipt policy, lawful model disclosure, complete protection history, production retention or platform completion.
