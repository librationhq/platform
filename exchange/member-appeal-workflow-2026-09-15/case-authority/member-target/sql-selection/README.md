Source-only SQL selection for member-target tests. T0/off-cliff; no execution.

`ORDERED-SQL.json` preserves all 123 entries, order and hashes from the supplied historical manifest (`c3a60f6300900266ba8c37c77a98373b388d1743abce7b3ac4664a9e5fc31d2b`). Each named file was mechanically rehashed and matched. This is an intact historical basis, not a claim that every historical file is an individually minimal dependency or that the current complete migration sequence is qualified.

Apply those entries first, followed by these whole selected files in the recorded order:

1. Fold outcomes `0128_fold_outcomes_keep_their_actual_source.sql` from `r3-receipt-engagement-2026-09-15/v2/files/db/migrations/`.
2. Report origins `0131_report_origins_do_not_move.sql` from `report-origin-access-foundation-2026-09-15/v2/files/db/migrations/`.
3. `member-session-foundation-2026-09-15/backend/member_sessions.prospective.sql`.
4. `r3-intake-engagement-2026-09-15/iterations/iteration-06/prospective/receipt_engagement.sql`.

These are 127 schema files before the separately reviewed fictional test-role fixture. The order numbers are test setup positions; no migration number is allocated or changed.

The fold-outcome schema supplies `events.fold_staging_id`, referenced by the receipt event guard, and preserves null-origin legacy insert behavior. It depends on the historical event/staging/quarantine tables, not a correction schema. The origin schema supplies immutable `reports.origin_card_id` and `report_card_ancestry`, which the receipt transfer guard and `console.receipt_card_subjects` view require. It retains its applying-owner visibility checks, reservations, console view and triggers. Its historical prerequisites include the real report/AI stores, release immutability function, `spine_console_owner`, `try_uuid`, ancestry shielding and `spine_app`. The historical basis already supplies these, plus operator/crypto, overflow-channel and quarantine definitions. Member/session tables depend on that same tenancy/crypto basis and precede fixture creation.

The receipt file was read in full for dependency selection. Its actual source-transfer, deferred completion, comparison availability, event-shape and receipt/card writer guards remain intact. No stripped schema, substituted function, temporary trigger disabling, correction/policy/responsibility schema or old composite runtime is selected.

Fixtures must satisfy the real receipt lifecycle: create the receipt with its actual overflow source, transfer matching fields into a report, and remove the overflow in that transfer transaction. False affirmative/lexical flags require zero ground revisions; they do not justify fabricated emergency engagement. Existing canonical fold can produce non-redirect disposition events with null fold origin. This selection does not authorize an R3 Python fold, worker, retry, provider or protected-content path.

The root harness still owns full source review, independently bound grants, actual application and behavioral tests. No SQL execution, imports, tests, database operation or schema mutation occurred during this selection; resolver candidate01 remains unchanged.
