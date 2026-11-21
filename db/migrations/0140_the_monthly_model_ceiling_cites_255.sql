-- 0140 — ruling 255(a), as quoted in the public record for issue #463.
-- The shared ceiling is USD 200 per calendar month across the mind and
-- any paid review. Preserve the existing token price basis and 0117's
-- Gate B re-ratification. This migration adds the later authority to the
-- record. The existing policy trigger advances its version.
BEGIN;

UPDATE spine.send_policy
SET value = jsonb_set(value, '{usd_month}', '200'::jsonb),
    ratified_by = ratified_by ||
        ' Reaffirmed by ruling 255(a), 2026-10-11: USD 200 per calendar month '
        'across the mind and any paid review.',
    ratified_at = '2026-10-11'
WHERE policy_key = 'ai_spend_ceiling';

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0140', '(computed by the apply harness at apply time)');

COMMIT;
