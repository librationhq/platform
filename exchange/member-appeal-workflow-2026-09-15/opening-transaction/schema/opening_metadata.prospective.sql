-- UNNUMBERED prospective private structural rehearsal. No public grants,
-- protected-reference validator, new literal, policy, or migration allocation.
-- Requires selected member sessions and responsibility v4 on historical basis.
BEGIN;

CREATE TABLE spine.member_appeal_openings (
    tenant_id uuid NOT NULL,
    member_id uuid NOT NULL,
    request_id uuid NOT NULL,
    appeal_id uuid NOT NULL,
    opening_session_id uuid NOT NULL,
    opening_staging_id uuid NOT NULL,
    created_at timestamptz NOT NULL CHECK(isfinite(created_at)),
    concern_ref text NOT NULL CHECK(concern_ref ~ '^[!-~]{1,200}$'),
    target_kind text NOT NULL CHECK(target_kind IN ('unanchored','report','origin_card','disposition','notice')),
    anchor_card_id uuid,
    report_id uuid,
    receipt_id uuid,
    original_card_id uuid,
    submitting_session_id uuid,
    report_accepted_at timestamptz CHECK(report_accepted_at IS NULL OR isfinite(report_accepted_at)),
    disposition_event_id uuid,
    disposition_sequence bigint CHECK(disposition_sequence>0),
    disposition_row_hash bytea CHECK(octet_length(disposition_row_hash)=32),
    disposition_recorded_at timestamptz CHECK(disposition_recorded_at IS NULL OR isfinite(disposition_recorded_at)),
    disposition_code text CHECK(disposition_code='not_campus'),
    notice_id uuid,
    notice_card_id uuid,
    notice_delivery_id uuid,
    notice_created_at timestamptz CHECK(notice_created_at IS NULL OR isfinite(notice_created_at)),
    notice_qualification text CHECK(notice_qualification='synthetic-local-member-record/v1'),
    initial_duty_kind text NOT NULL DEFAULT 'answer' CHECK(initial_duty_kind='answer'),
    initial_duty_revision bigint NOT NULL DEFAULT 1 CHECK(initial_duty_revision=1),
    PRIMARY KEY(tenant_id,member_id,request_id),
    UNIQUE(tenant_id,appeal_id),
    UNIQUE(tenant_id,opening_staging_id),
    FOREIGN KEY(tenant_id,member_id) REFERENCES spine.members(tenant_id,member_id),
    FOREIGN KEY(tenant_id,opening_session_id) REFERENCES spine.member_sessions(tenant_id,session_id),
    FOREIGN KEY(tenant_id,appeal_id) REFERENCES spine.appeals(tenant_id,appeal_id),
    FOREIGN KEY(tenant_id,anchor_card_id) REFERENCES spine.cards(tenant_id,card_id),
    FOREIGN KEY(tenant_id,appeal_id,initial_duty_kind,initial_duty_revision)
        REFERENCES spine.appeal_responsibility_revisions(tenant_id,appeal_id,duty_kind,revision),
    CHECK((target_kind IN ('report','origin_card','disposition') AND
               num_nonnulls(report_id,receipt_id,original_card_id,submitting_session_id,report_accepted_at)=5)
       OR (target_kind NOT IN ('report','origin_card','disposition') AND
               num_nonnulls(report_id,receipt_id,original_card_id,submitting_session_id,report_accepted_at)=0)),
    CHECK((target_kind='disposition' AND
               num_nonnulls(disposition_event_id,disposition_sequence,disposition_row_hash,
                            disposition_recorded_at,disposition_code)=5)
       OR (target_kind<>'disposition' AND
               num_nonnulls(disposition_event_id,disposition_sequence,disposition_row_hash,
                            disposition_recorded_at,disposition_code)=0)),
    CHECK((target_kind='notice' AND
               num_nonnulls(notice_id,notice_card_id,notice_delivery_id,notice_created_at,notice_qualification)=5)
       OR (target_kind<>'notice' AND
               num_nonnulls(notice_id,notice_card_id,notice_delivery_id,notice_created_at,notice_qualification)=0)),
    CHECK((target_kind='origin_card' AND anchor_card_id IS NOT NULL AND anchor_card_id=original_card_id)
       OR (target_kind<>'origin_card' AND anchor_card_id IS NULL))
);

-- Source references above are historical relationship witnesses, deliberately
-- not live FKs: e.g. an owned report remains appealable with no original card.
-- Staging is a temporary source, not an immutable proof object. The retained
-- initial responsibility key and admitted typed facts survive source changes.
ALTER TABLE spine.member_appeal_openings ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.member_appeal_openings FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.member_appeal_openings
    USING(tenant_id=spine.current_tenant()) WITH CHECK(tenant_id=spine.current_tenant());
-- 0116 grants default future-table privileges; explicitly remove both paths.
REVOKE ALL ON spine.member_appeal_openings FROM PUBLIC,spine_app;

CREATE FUNCTION spine.check_member_appeal_opening() RETURNS trigger LANGUAGE plpgsql AS $$
DECLARE parent spine.appeals%ROWTYPE;
        initial spine.appeal_responsibility_revisions%ROWTYPE;
        staged spine.event_staging%ROWTYPE;
BEGIN
    IF NEW.tenant_id IS DISTINCT FROM spine.current_tenant() THEN
        RAISE EXCEPTION 'Opening tenant mismatch';
    END IF;
    IF NOT EXISTS(SELECT 1 FROM spine.member_sessions WHERE tenant_id=NEW.tenant_id
                  AND session_id=NEW.opening_session_id AND member_id=NEW.member_id) THEN
        RAISE EXCEPTION 'Opening session identity mismatch';
    END IF;
    SELECT * INTO parent FROM spine.appeals WHERE tenant_id=NEW.tenant_id AND appeal_id=NEW.appeal_id;
    IF NOT FOUND OR parent.card_id IS DISTINCT FROM NEW.anchor_card_id
       OR parent.opened_by IS DISTINCT FROM NEW.member_id::text
       OR parent.created_at IS DISTINCT FROM NEW.created_at
       OR parent.concerns IS DISTINCT FROM jsonb_build_object(
           'concern_ref',NEW.concern_ref,'reference_validation','not_evaluated') THEN
        RAISE EXCEPTION 'Opening does not match retained appeal';
    END IF;
    SELECT * INTO initial FROM spine.appeal_responsibility_revisions
        WHERE tenant_id=NEW.tenant_id AND appeal_id=NEW.appeal_id AND duty_kind='answer' AND revision=1;
    IF NOT FOUND OR initial.waiting_since IS DISTINCT FROM NEW.created_at
       OR initial.origin_staging_id IS DISTINCT FROM NEW.opening_staging_id
       OR initial.revision_staging_id IS DISTINCT FROM NEW.opening_staging_id
       OR num_nonnulls(initial.owner_operator_id,initial.clock_policy_ref,initial.due_at,
                      initial.route_policy_ref,initial.recorded_by_operator_id,initial.action_staging_id)<>0
       OR initial.phase IS DISTINCT FROM 'awaiting_action' THEN
        RAISE EXCEPTION 'Opening requires its unassigned initial answer duty';
    END IF;
    SELECT * INTO staged FROM spine.event_staging
        WHERE tenant_id=NEW.tenant_id AND staging_id=NEW.opening_staging_id FOR SHARE;
    IF NOT FOUND OR staged.card_id IS DISTINCT FROM NEW.anchor_card_id
       OR staged.literal IS DISTINCT FROM 'appeal.opened'
       OR staged.payload->>'appeal_id' IS DISTINCT FROM NEW.appeal_id::text
       OR staged.payload->>'by' IS DISTINCT FROM NEW.member_id::text
       OR staged.payload->'_actor' IS DISTINCT FROM jsonb_build_object('type','human','ref',NEW.member_id::text)
       OR staged.payload->'concerns' IS DISTINCT FROM parent.concerns
       OR (NEW.anchor_card_id IS NULL AND staged.payload->'scope' IS DISTINCT FROM
           jsonb_build_object('appeal_id',NEW.appeal_id::text)) THEN
        RAISE EXCEPTION 'Opening staging does not match its retained unit';
    END IF;
    RETURN NEW;
END $$;
CREATE TRIGGER check_member_appeal_opening BEFORE INSERT ON spine.member_appeal_openings
    FOR EACH ROW EXECUTE FUNCTION spine.check_member_appeal_opening();
ALTER TABLE spine.member_appeal_openings ENABLE ALWAYS TRIGGER check_member_appeal_opening;

CREATE FUNCTION spine.keep_member_appeal_opening() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN RAISE EXCEPTION 'Member opening associations are immutable'; END $$;
CREATE TRIGGER keep_member_appeal_opening BEFORE UPDATE OR DELETE OR TRUNCATE ON spine.member_appeal_openings
    FOR EACH STATEMENT EXECUTE FUNCTION spine.keep_member_appeal_opening();
ALTER TABLE spine.member_appeal_openings ENABLE ALWAYS TRIGGER keep_member_appeal_opening;

-- These are SECURITY INVOKER trigger functions, not callable writer APIs.
-- No new reader/writer role or public function interface is granted here.
COMMIT;
