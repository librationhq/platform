-- 0079 — Q-34 ratified: `delivery.release_refused` joins the chain.
--
-- **THE AUTHORITY IS THE FOUNDER'S RULING (card 4, 2026-08-08).** When
-- `verify_hold_epoch` refuses a held send's release — the cap moved, the
-- approval was revoked, a freeze went live — the fact lived only on the
-- delivery row's `detail` and in the sweep's return value, because 0002
-- carried no honest word for it (measured at Q-34's seating: `delivery.*`
-- was outcomes and suppressions; `notice.stale_escalated` is an approval
-- past SLA, not an authorization that moved under a hold). The founder
-- ratified the word. `release_deferred` now seals it beside the row it
-- already marks, so an operator asking "why didn't the morning batch go?"
-- has a sealed fact, not a row-detail string.
--
-- `delivery.*` is card-scoped (0002's card_scope CHECK), and the seal
-- carries its card — the same shape as every delivery literal beside it.

BEGIN;

INSERT INTO spine.event_literals (literal, namespace, added_version, note)
VALUES ('delivery.release_refused', 'delivery', 'v1-d3',
        'Q-34 ratified 2026-08-08: a held send''s release was REFUSED by '
        'the post-hold epoch check (verify_hold_epoch) — a cap lowered, '
        'an approval revoked, or a freeze thrown while the rows waited. '
        'The rows stay queued (recoverable, never an ending); this is the '
        'sealed record of the refusal the sweep already writes onto the '
        'row''s detail. Payload: notice_id, reason.');

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0079', '(computed by the apply harness at apply time)');

COMMIT;
