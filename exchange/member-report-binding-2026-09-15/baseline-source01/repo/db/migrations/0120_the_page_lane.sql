-- 0120_the_page_lane.sql — the on-call page (the ruled arc under
-- "Prep + on-call page", 2026-08-28; channel RULED the same day: THE SEAM).
--
-- THE CHARTER (his ruling, verbatim in 0119's campus_window row): after
-- hours the machine does ALL the work and holds NONE of the authority;
-- "urgent breaches page the on-call human (the page lane is its own owed
-- arc under this ruling)." This migration is that arc's schema act.
--
-- THE VOCABULARY, RATIFIED: three words enter §5.7's closed literal table
-- by this versioned schema act — founder RATIFIED 2026-08-28, in council,
-- as the page lane's own question ("Ratify all three"):
--     page.sent             (system act — the page fired, or on the seam,
--                            would have; the row and the seal are the record)
--     page.acknowledged     (a NAMED HUMAN's act — the on-call answered)
--     page.stale_escalated  (system act — the ack clock ran out unanswered;
--                            the payload says no further cascade exists,
--                            per ARCHITECTURE §8.4: never a pretended NOC)
-- The mirror in statespec/model.py's CLOSED_LITERALS lands in the same
-- change; a word and its table row travel together.
--
-- THE CHANNEL IS THE SEAM, BY CONSTRUCTION: `oncall_contacts.channel`
-- admits exactly 'seam' — the CHECK makes a second dialect impossible
-- until the wire gate versions this constraint alongside a real adapter
-- (sms.py's own pattern: no provider, no credential, no network exists
-- behind the seam in this repo). A page row with channel='seam' claims
-- only that the LAW ran: the trigger fired, the row exists, the seal is
-- in the chain, the ack clock is live. Nothing physical was sent, and
-- nothing here may dress the seam as delivery (§5.6a's honesty ceiling).
--
-- ONE ON-CALL HUMAN: the ruling's own words. `oncall_contacts` keys on
-- tenant_id alone — one row per campus, enforced by the primary key.
--
-- THE ACK CLOCK IS BORROWED, AND SAYS SO (0115's own discipline): no
-- page-ack number was ever ratified, so v1 borrows founder seed #12's
-- RATIFIED 30-minute urgent ack (D-048, 2026-07-28) — the same borrow
-- the escalation clocks rode to the window hour, where he ratified the
-- values as his own. His page number supersedes by a version-2 row.

BEGIN;

-- (0) the words themselves — §5.7's closed table AS THE DATABASE KEEPS IT
-- (spine.event_literals, the FK every staged seal must pass; 0084's own
-- form). The Python mirror in statespec/model.py travels in this change.
INSERT INTO spine.event_literals (literal, namespace, added_version, note)
VALUES
  ('page.sent', 'page', 'v1-page-lane',
   'founder RATIFIED 2026-08-28 (the page lane''s council question under '
   'his "Prep + on-call page" + seam rulings): a breach was carried to '
   'the on-call human — on the seam channel, the row and this seal ARE '
   'the record — nothing physical fired and nothing claims it did.'),
  ('page.acknowledged', 'page', 'v1-page-lane',
   'founder RATIFIED 2026-08-28: the on-call human answered the page, by '
   'name — a HUMAN act (seated in the fold''s HUMAN_ACT_LITERALS beside '
   'assign.acknowledged).'),
  ('page.stale_escalated', 'page', 'v1-page-lane',
   'founder RATIFIED 2026-08-28: the page''s own ack clock ran out '
   'unanswered. The payload carries cascade: none_configured — §8.4''s '
   'never-a-pretended-NOC, kept in the record itself.');

-- (0b) the card-scope law learns the page's shape (0003's constraint,
-- restated whole by its own DROP+re-ADD discipline; every prior arm
-- byte-identical). An escalation-task page carries its card; a
-- fold-quarantine page has NO card — the quarantined row is the
-- record's own machinery failing, system-scoped by nature — so the
-- three page literals join the enumerated card-free list, and any
-- card-free page seal must say scope in its payload like every other
-- card-free row.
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
                           'page.stale_escalated')
        )
    )
);

-- (1) the one on-call human per campus
CREATE TABLE spine.oncall_contacts (
    tenant_id   uuid PRIMARY KEY REFERENCES spine.tenants (tenant_id),
    contact_ref text NOT NULL,
    channel     text NOT NULL DEFAULT 'seam' CHECK (channel = 'seam'),
    created_at  timestamptz NOT NULL DEFAULT now()
);

ALTER TABLE spine.oncall_contacts ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.oncall_contacts FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.oncall_contacts
    USING (tenant_id = spine.current_tenant());

-- (2) the page ledger. One page per subject EVER (the unique pair): a
-- task resolved and later re-breached is a NEW task_id and pages anew;
-- re-paging the same open breach every beat would bury the page that
-- mattered (escalation._open's own idempotence reasoning). The ack pair
-- is both-or-neither (0115's named-resolution CHECK); `stale_sealed_at`
-- is the stale arm's idempotence marker, set once when the overdue seal
-- lands.
CREATE TABLE spine.pages (
    page_id         uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id       uuid NOT NULL REFERENCES spine.tenants (tenant_id),
    subject_kind    text NOT NULL CHECK (subject_kind IN
                        ('escalation_task', 'fold_quarantine')),
    subject_id      uuid NOT NULL,
    card_id         uuid,
    contact_ref     text NOT NULL,
    channel         text NOT NULL,
    sent_at         timestamptz NOT NULL DEFAULT now(),
    ack_deadline    timestamptz NOT NULL,
    acked_at        timestamptz,
    acked_by        text,
    stale_sealed_at timestamptz,
    CONSTRAINT page_ack_is_named CHECK (
        (acked_at IS NULL) = (acked_by IS NULL)),
    CONSTRAINT page_one_per_subject UNIQUE (tenant_id, subject_kind,
                                            subject_id),
    -- the governed-edge law (test_tenant_coherence): an edge into a
    -- tenant-scoped table carries tenancy — composite, per 0004's cure.
    CONSTRAINT pages_card_fkey FOREIGN KEY (tenant_id, card_id)
        REFERENCES spine.cards (tenant_id, card_id)
);

-- the sweep's own read paths: unpaged-breach joins and the stale arm
CREATE INDEX pages_open_by_tenant
    ON spine.pages (tenant_id)
    WHERE acked_at IS NULL AND stale_sealed_at IS NULL;

ALTER TABLE spine.pages ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.pages FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.pages
    USING (tenant_id = spine.current_tenant());

-- (3) the ack clock the sweep reads — allowlist widened by one shape,
-- every prior arm restated untouched (0091's discipline, byte-copied
-- from 0119's constraint).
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
);

INSERT INTO spine.send_policy (policy_key, value, version, ratified_by,
                               ratified_at) VALUES
  ('oncall_page_ack', '{"minutes": 30}', 1,
   'BORROWED INTERIM (the page lane under his 2026-08-28 seam ruling): '
   'founder seed #12''s RATIFIED 30-minute urgent ack (D-048, 2026-07-28) '
   'borrowed for the page ack clock — no page number was ever ratified, '
   'and a machine may not invent one. His number supersedes by a '
   'version-2 row.',
   '2026-08-28');

-- (5) the live catalog stops contradicting this migration (0101's own
-- re-issue precedent: a COMMENT is standing schema state, restated when
-- the semantics move — migration FILES stay immutable history). 0101's
-- table comment ended "paged_at has been permanently NULL since 0002 and
-- stays so: no paging channel exists in packages/" — false the moment
-- this migration's sweep writes that column. Restated whole, the tail
-- lifted; every earlier sentence byte-identical.
COMMENT ON TABLE spine.staging_quarantine IS
    'THE DEAD-LETTER FOR THINGS THE MACHINE COULD NOT PROCESS AND WOULD '
    'OTHERWISE HAVE DESTROYED (0002, the B-19a poison-isolation cure). '
    'Three writers: store/fold.py preserves an UNFOLDABLE STAGED EVENT '
    'whole rather than stalling a tenant''s whole chain; intake/damper.py '
    'preserves an UNDRAINABLE QUEUED REPORT and one that names no usable '
    'source_channel. The two shapes are told apart by staging_row->>''source'' '
    '— ''spine.intake_overflow'' marks the report-shaped rows, and only '
    'those can be re-admitted, because re-entry runs through the real '
    'intake path and an unfoldable EVENT is not a report. READABLE since '
    '0101 (founder ruling C4-3, 2026-08-14): console/quarantine_read.py '
    'surfaces the OPEN rows to a witnessed operator seat and '
    'intake/damper.py::readmit_quarantined puts one back, by a named '
    'human''s hand. reconciled_at IS NULL is the OPEN predicate the read '
    'and the re-admit CAS both stand on. paged_at — NULL since 0002 while '
    'no paging channel existed — is written since 0120 (the page lane, '
    'founder-ruled 2026-08-28): paging.py''s quarantine arm pages the '
    'on-call after hours and stamps it, on the seam channel, which claims '
    'the LAW ran and nothing physical fired.';

-- 0091's high_need comment grounded its (still-true) mark-is-not-told
-- conclusion on a reason this migration retires. Restated: the
-- conclusion stands on the class's own unwired state, said plainly.
COMMENT ON COLUMN spine.restore_reach_tasks.high_need IS
    'THIS MARK IS THE WHOLE PAGE. The founder ruled that an unreached '
    'high-need person "pages the named human immediately at timeout". A '
    'paging channel exists since 0120 (the page lane, 2026-08-28) — but '
    'this class is deliberately NOT wired to it: its ratified recipient '
    '("the named human", not the on-call) is the founder''s open fork, '
    'flagged on sheets/PAGE_LANE.md. So the page is still a recorded, '
    'urgent MARK on a row a human must come look at, exactly what canon '
    '§8.4 promises for the pilot ("honest visibility, never a pretended '
    'NOC") and no more. Do not read it as "someone was told."';

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0120', '(computed by the apply harness at apply time)');

COMMIT;
