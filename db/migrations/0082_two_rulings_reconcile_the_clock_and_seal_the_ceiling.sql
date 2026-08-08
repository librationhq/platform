-- 0082 — card-7 rulings (2026-08-08), implemented exactly as ruled.
-- (1) QUIET HOURS RECONCILED: the founder had ratified two values —
-- 22:00–07:00 (D-048 §7d row 13, 2026-07-28) and 21:00–08:00 (slate H,
-- 2026-08-07). He ruled the ORIGINAL STANDS; slate H is WITHDRAWN, and
-- the withdrawal is recorded here rather than anywhere silent.
-- (2) SLATE I RATIFIED: the $200/mo ceiling and the `spend_ceiling`
-- cause word are HIS (card 7); the per-MTok rates remain per-route facts
-- maintained from vendors' published prices — never his name on a number
-- he did not rule, never an unratified name on a number he did.
BEGIN;
UPDATE spine.send_policy SET value = '{"start": "22:00", "end": "07:00"}',
    version = version + 1,
    ratified_by = 'founder re-affirmed 22:00-07:00 (card 7, 2026-08-08; '
        'slate H 21:00-08:00 WITHDRAWN by the same ruling; D-048 s7d row '
        '13 stands)',
    ratified_at = '2026-08-08', updated_at = now()
  WHERE policy_key = 'quiet_hours';
UPDATE spine.send_policy SET version = version + 1,
    ratified_by = 'founder RATIFIED the $200/mo ceiling and the '
        'spend_ceiling cause word (card 7, 2026-08-08); the per-MTok '
        'rates are per-route facts maintained from published vendor '
        'prices',
    ratified_at = '2026-08-08', updated_at = now()
  WHERE policy_key = 'ai_spend_ceiling';
INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0082', '(computed by the apply harness at apply time)');
COMMIT;
