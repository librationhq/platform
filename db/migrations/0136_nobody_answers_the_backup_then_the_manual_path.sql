-- 0136_nobody_answers_the_backup_then_the_manual_path.sql — PG-2: when nobody
-- answers a page by its deadline, the roster's named backup is paged over the
-- same SMS seam, and when no backup is named, or the backup does not answer
-- by its own deadline, the campus's manual path is asked for and a witnessed
-- seat records its outcome as page.manual_fallback_recorded. The number is provisional for local application only, not reserved; the lander re-keys it on then-current main.
--
-- WHAT THIS ADDS: the human word below; card_scope restated with that word
-- in its card-free list; send_policy_value_is_typed restated with one arm
-- for the backup's ack clock, and that clock's first row; the escalation
-- table spine.page_deliveries (one row per escalated page: the cascade read
-- from the page's own stale seal, the bound roster revision when a backup is
-- paged, the phase backup or manual_required, and the backup's deadline);
-- and spine.page_manual_fallbacks (insert-only, one record per page).
--
-- WHAT THIS SUPERSEDES IN WORDS (a landed row and a landed file are never
-- edited): 0120's header and its registry note for page.stale_escalated say
-- the seal's cascade is none_configured and that no further cascade exists.
-- From PG-2 the stale seal names the backup when the campus's current roster
-- names one, and none_configured otherwise, so that note now describes one of
-- the two values. 0134's paragraph on what it does not create named this
-- phase machine as PG-2's; this migration creates it, by CREATE TABLE.
--
-- THE WORD, AND ITS PROVENANCE: page.manual_fallback_recorded enters §5.7's
-- closed table by this versioned schema act. PG-2's fictional software
-- behavior is the build owner's engineering choice under A56/ruling 327
-- and A64/ruling 374; no substitute-founder settlement is claimed.
-- It is a HUMAN act: the actor is the witnessed seat that
-- records it, never a body field. The mirrors travel in this change:
-- statespec's CLOSED_LITERALS, ARCHITECTURE §5.7's page cell and card-free
-- list, the fold's HUMAN_ACT_LITERALS, the console lexicon (a null entry: no
-- sentence is seated) and DESIGN §11's A20 and A35 rows.
--
-- THE HONESTY CEILING (ruling 302): a backup attempt that the wire accepted
-- means only that the wire took the message, never that anyone was told, and
-- every wire in this repository is a fake (A9). A manual-path record is a
-- person's claim about an act outside the system, never proof that anyone
-- was reached.
--
-- STAFF ENDPOINTS ARE FICTIONAL ONLY, as 0134 says: the backup's endpoint is
-- read from the same roster, which no route writes on a campus whose
-- synthetic flag is not true, and the delivery organ delivers nothing there.
--
-- Dropped from the design this reuses, each for want of a producer or a
-- ruling: the acknowledged and expired phases and every ack column (the ack
-- is read from spine.pages.acked_at and stored nowhere else), the root
-- binding, the prepared receipt, and the retention and purge fields
-- (retention for this class is unruled).

BEGIN;

-- (0) the word, as the database keeps §5.7's closed table (0134's form).
INSERT INTO spine.event_literals (literal, namespace, added_version, note)
VALUES
  ('page.manual_fallback_recorded', 'page', 'v1-page-escalation',
   'Provenance: PG-2''s fictional software behavior is the build owner''s '
   'engineering choice under A56/ruling 327 and A64/ruling 374; '
   'no substitute-founder settlement is claimed. '
   'A human act: a witnessed seat records the outcome of the campus''s own '
   'manual path after the page remained unacknowledged. A person''s claim '
   'about an act outside the system, never proof that the wire reached '
   'anyone.');

-- (0b) card scope, by 0120's discipline, restated whole from its newest form
-- (0134): every arm byte-identical, one token added to the card-free list. A
-- fold-quarantine page has no card, so its manual-path record must say scope.
-- Re-witnessed by name in db/apply_harness.py (probe_page_escalation_word).
ALTER TABLE spine.events DROP CONSTRAINT card_scope;
ALTER TABLE spine.events ADD CONSTRAINT card_scope CHECK (
    (card_id IS NOT NULL AND split_part(literal, '.', 1) NOT IN ('degrade','restore','anchor'))
    OR (
        card_id IS NULL
        AND payload ? 'scope'
        AND (
            split_part(literal, '.', 1) IN ('degrade','restore','anchor')
            OR literal IN ('access.member_view','access.door_answered',
                           'access.holder_registered',
                           'appeal.opened','appeal.routed','appeal.answered',
                           'page.sent','page.acknowledged',
                           'page.stale_escalated','page.delivery_attempted',
                           'page.manual_fallback_recorded')
        )
    )
    OR (card_id IS NULL AND payload ? 'scope'
        AND literal IN ('emergency_handoff.artifact_ratified','emergency_handoff.artifact_revoked'))
);

-- (1) the backup's ack clock: the typed-value allowlist restated whole from
-- its newest statement (0120), every prior arm byte-identical, one arm added
-- in oncall_page_ack's shape; then its first row, PROVISIONAL (ruling 72;
-- exchange/PROVISIONAL_SETTINGS.md, PS-118).
ALTER TABLE spine.send_policy DROP CONSTRAINT send_policy_value_is_typed;
ALTER TABLE spine.send_policy ADD CONSTRAINT send_policy_value_is_typed CHECK (
    (policy_key = 'global_send_freeze'
        AND jsonb_typeof(value) = 'object'
        AND value ? 'frozen'
        AND jsonb_typeof(value->'frozen') = 'boolean')
    OR (policy_key = 'blast_radius_cap'
        AND jsonb_typeof(value) = 'object'
        AND value ? 'cap'
        AND jsonb_typeof(value->'cap') = 'number')
    OR (policy_key = 'fallback_cascade_window'
        AND jsonb_typeof(value) = 'object'
        AND value ? 'minutes'
        AND jsonb_typeof(value->'minutes') = 'number'
        AND (value->>'minutes')::numeric >= 0)
    OR (policy_key = 'quiet_hours'
        AND jsonb_typeof(value) = 'object'
        AND value ? 'start' AND value ? 'end'
        AND jsonb_typeof(value->'start') = 'string'
        AND jsonb_typeof(value->'end') = 'string'
        AND value->>'start' ~ '^([01][0-9]|2[0-3]):[0-5][0-9]$'
        AND value->>'end' ~ '^([01][0-9]|2[0-3]):[0-5][0-9]$')
    OR (policy_key = 'page_fetch_suppression'
        AND jsonb_typeof(value) = 'object'
        AND value ? 'seconds'
        AND jsonb_typeof(value->'seconds') = 'number'
        AND (value->>'seconds')::numeric >= 0)
    OR (policy_key = 'ai_spend_ceiling'
        AND jsonb_typeof(value) = 'object'
        AND value ? 'usd_month'
        AND value ? 'usd_per_mtok_in'
        AND value ? 'usd_per_mtok_out'
        AND jsonb_typeof(value->'usd_month') = 'number'
        AND jsonb_typeof(value->'usd_per_mtok_in') = 'number'
        AND jsonb_typeof(value->'usd_per_mtok_out') = 'number'
        AND (value->>'usd_month')::numeric >= 0
        AND (value->>'usd_per_mtok_in')::numeric >= 0
        AND (value->>'usd_per_mtok_out')::numeric >= 0)
    OR (policy_key IN ('channel_timeout_sms', 'channel_timeout_email')
        AND jsonb_typeof(value) = 'object'
        AND value ? 'minutes'
        AND jsonb_typeof(value->'minutes') = 'number'
        AND (value->>'minutes')::numeric > 0)
    OR (policy_key IN ('restore_reach_opens_at_timeout',
                       'high_need_pages_at_timeout')
        AND jsonb_typeof(value) = 'object'
        AND value ? 'immediate'
        AND jsonb_typeof(value->'immediate') = 'boolean')
    OR (policy_key = 'approval_escalation'
        AND jsonb_typeof(value) = 'object'
        AND value ? 'urgent_minutes'
        AND value ? 'routine_minutes'
        AND jsonb_typeof(value->'urgent_minutes') = 'number'
        AND jsonb_typeof(value->'routine_minutes') = 'number'
        AND (value->>'urgent_minutes')::numeric > 0
        AND (value->>'routine_minutes')::numeric > 0)
    OR (policy_key = 'waiting_card_escalation'
        AND jsonb_typeof(value) = 'object'
        AND value ? 'minutes'
        AND jsonb_typeof(value->'minutes') = 'number'
        AND (value->>'minutes')::numeric > 0)    -- R-3 (2026-08-28): the campus's answering window — HIS numbers.
    OR (policy_key = 'campus_window'
        AND jsonb_typeof(value) = 'object'
        AND value ? 'open_local' AND value ? 'close_local'
        AND value ? 'days'
        AND jsonb_typeof(value->'open_local') = 'string'
        AND jsonb_typeof(value->'close_local') = 'string'
        AND value->>'open_local' ~ '^([01][0-9]|2[0-3]):[0-5][0-9]$'
        AND value->>'close_local' ~ '^([01][0-9]|2[0-3]):[0-5][0-9]$'
        AND jsonb_typeof(value->'days') = 'string'
        AND value->>'days' IN ('weekdays', 'every_day'))
    -- the page lane (0120): the on-call ack clock
    OR (policy_key = 'oncall_page_ack'
        AND jsonb_typeof(value) = 'object'
        AND value ? 'minutes'
        AND jsonb_typeof(value->'minutes') = 'number'
        AND (value->>'minutes')::numeric > 0)
    -- PG-2: the named backup's ack clock (register row PS-118)
    OR (policy_key = 'oncall_backup_ack'
        AND jsonb_typeof(value) = 'object'
        AND value ? 'minutes'
        AND jsonb_typeof(value->'minutes') = 'number'
        AND (value->>'minutes')::numeric > 0)
);

INSERT INTO spine.send_policy (policy_key, value, version, ratified_by,
                               ratified_at) VALUES
  ('oncall_backup_ack', '{"minutes": 30}', 1,
   'PROVISIONAL (PG-2; register row PS-118): the on-call page clock''s '
   '30 minutes (oncall_page_ack, PS-24), itself a borrowed number, reused '
   'as the named backup''s ack clock. No backup number has been ratified. '
   'A version-2 row supersedes it.',
   '2026-11-11');

-- (2) the escalation: one row per escalated page, written by page_delivery
-- when it acts on the page's stale seal. No row means the primary phase.
-- A backup row is bound to a roster revision whose backup row exists (the
-- composite key through backup_slot, which can only say backup); a page
-- whose seal or roster names no backup goes straight to manual_required.
-- The only UPDATE the code issues moves backup to manual_required.
CREATE TABLE spine.page_deliveries (
    tenant_id          uuid NOT NULL REFERENCES spine.tenants (tenant_id),
    page_id            uuid NOT NULL,
    sealed_cascade     text NOT NULL CHECK (sealed_cascade IN
                           ('backup','none_configured')),
    roster_revision    bigint,
    backup_slot        text CHECK (backup_slot = 'backup'),
    phase              text NOT NULL CHECK (phase IN
                           ('backup','manual_required')),
    escalated_at       timestamptz NOT NULL DEFAULT now(),
    backup_deadline    timestamptz,
    manual_required_at timestamptz,
    ack_minutes        numeric,
    ack_policy_version integer,
    PRIMARY KEY (tenant_id, page_id),
    FOREIGN KEY (tenant_id, page_id)
        REFERENCES spine.pages (tenant_id, page_id),
    FOREIGN KEY (tenant_id, roster_revision, backup_slot)
        REFERENCES spine.oncall_roster (tenant_id, revision, slot),
    CHECK (isfinite(escalated_at)),
    CHECK ((
        (roster_revision IS NOT NULL AND backup_slot = 'backup'
         AND sealed_cascade = 'backup'
         AND ack_minutes > 0 AND ack_policy_version IS NOT NULL
         AND backup_deadline = escalated_at + ack_minutes * interval '1 minute')
        OR
        (roster_revision IS NULL AND backup_slot IS NULL
         AND ack_minutes IS NULL AND ack_policy_version IS NULL
         AND backup_deadline IS NULL AND phase = 'manual_required')
    ) IS TRUE),
    CHECK (phase <> 'backup' OR manual_required_at IS NULL),
    CHECK (phase <> 'manual_required' OR manual_required_at IS NOT NULL),
    CHECK (manual_required_at IS NULL OR (isfinite(manual_required_at)
           AND manual_required_at >= escalated_at) IS TRUE)
);

ALTER TABLE spine.page_deliveries ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.page_deliveries FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.page_deliveries
    USING (tenant_id = spine.current_tenant())
    WITH CHECK (tenant_id = spine.current_tenant());

-- (3) the manual path's record: one per page, insert-only by the house
-- refusal function. actor_ref is the witnessed seat; reached_ref is a seat
-- ref, present exactly when the outcome is reached. Its CHECK is the
-- roster's seat_ref shape, never stricter than the route's validator.
CREATE TABLE spine.page_manual_fallbacks (
    tenant_id   uuid NOT NULL REFERENCES spine.tenants (tenant_id),
    action_id   uuid NOT NULL DEFAULT gen_random_uuid(),
    page_id     uuid NOT NULL,
    actor_ref   text NOT NULL CHECK (actor_ref ~ '[^[:space:]]'),
    outcome     text NOT NULL CHECK (outcome IN
                    ('attempted','reached','unreachable')),
    reached_ref text CHECK (reached_ref ~ '^[!-~]{1,64}$'),
    recorded_at timestamptz NOT NULL DEFAULT now()
                    CHECK (isfinite(recorded_at)),
    PRIMARY KEY (tenant_id, action_id),
    CONSTRAINT page_manual_fallback_once UNIQUE (tenant_id, page_id),
    FOREIGN KEY (tenant_id, page_id)
        REFERENCES spine.page_deliveries (tenant_id, page_id),
    CHECK ((outcome = 'reached') = (reached_ref IS NOT NULL))
);

CREATE TRIGGER page_manual_fallbacks_insert_only
    BEFORE UPDATE OR DELETE OR TRUNCATE ON spine.page_manual_fallbacks
    FOR EACH STATEMENT EXECUTE FUNCTION spine.forbid_release_mutation();
ALTER TABLE spine.page_manual_fallbacks ENABLE ALWAYS TRIGGER page_manual_fallbacks_insert_only;

ALTER TABLE spine.page_manual_fallbacks ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.page_manual_fallbacks FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.page_manual_fallbacks
    USING (tenant_id = spine.current_tenant())
    WITH CHECK (tenant_id = spine.current_tenant());

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0136', '(computed by the apply harness at apply time)');

COMMIT;
