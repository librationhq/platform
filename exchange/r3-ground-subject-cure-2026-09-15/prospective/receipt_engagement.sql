-- UNNUMBERED PROSPECTIVE CANDIDATE. No migration/enactment claim.
-- Raw input remains in the existing overflow/report/quarantine stores.
BEGIN;

CREATE TABLE spine.intake_receipts (
    receipt_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id uuid NOT NULL REFERENCES spine.tenants,
    source_channel text NOT NULL,
    request_id uuid,
    input_format text NOT NULL CHECK (input_format='r3-intake-input/v1'),
    normalizer_version text NOT NULL,
    decision_generation text NOT NULL CHECK (decision_generation='r3-receipt-entry/v1'),
    accepted_at timestamptz NOT NULL DEFAULT clock_timestamp(),
    affirmative_request boolean NOT NULL,
    lexical_hit boolean NOT NULL,
    lexicon_version text NOT NULL,
    attention_priority text NOT NULL CHECK(attention_priority IN
        ('tripwire_lexicon','lep_low_confidence','normal')),
    configured_operator_id uuid,
    work_policy_ref text,
    first_overflow_id uuid,
    source_kind text CHECK(source_kind IN ('overflow','report','quarantine')),
    source_id uuid,
    report_id uuid,
    original_card_id uuid,
    comparison_available boolean NOT NULL DEFAULT true,
    UNIQUE(tenant_id,receipt_id),
    UNIQUE(tenant_id,source_channel,request_id),
    UNIQUE(first_overflow_id),
    CHECK((configured_operator_id IS NULL)=(work_policy_ref IS NULL)),
    CHECK((source_kind IS NULL)=(source_id IS NULL)),
    CHECK((report_id IS NULL)=(original_card_id IS NULL))
);
CREATE TABLE spine.intake_ground_revisions (
    ground_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id uuid NOT NULL,
    receipt_id uuid NOT NULL,
    kind text NOT NULL CHECK(kind IN ('affirmative_request','unresolved_lexical_cues')),
    source_version text NOT NULL,
    observed_at timestamptz NOT NULL,
    revision integer NOT NULL CHECK(revision>0),
    FOREIGN KEY(tenant_id,receipt_id) REFERENCES spine.intake_receipts(tenant_id,receipt_id),
    UNIQUE(tenant_id,receipt_id,kind,source_version)
);
CREATE TABLE spine.emergency_engagements (
    engagement_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id uuid NOT NULL,
    receipt_id uuid NOT NULL,
    revision integer NOT NULL CHECK(revision>0),
    opened_at timestamptz NOT NULL,
    state text NOT NULL DEFAULT 'open' CHECK(state='open'),
    configured_operator_id uuid,
    work_policy_ref text,
    FOREIGN KEY(tenant_id,receipt_id) REFERENCES spine.intake_receipts(tenant_id,receipt_id),
    UNIQUE(tenant_id,receipt_id),
    UNIQUE(tenant_id,engagement_id),
    CHECK((configured_operator_id IS NULL)=(work_policy_ref IS NULL))
);
-- An engagement is owed work, never contact, human acceptance or a completed
-- protected-support obligation. This unit deliberately has no release writer.
ALTER TABLE spine.intake_ground_revisions ADD COLUMN opened_staging_id uuid;
ALTER TABLE spine.intake_ground_revisions ADD COLUMN engagement_id uuid NOT NULL;
ALTER TABLE spine.intake_ground_revisions ADD CONSTRAINT ground_engagement
FOREIGN KEY(tenant_id,engagement_id) REFERENCES spine.emergency_engagements(tenant_id,engagement_id)
DEFERRABLE INITIALLY DEFERRED;

DO $$ DECLARE t text; BEGIN
    FOREACH t IN ARRAY ARRAY['intake_receipts','intake_ground_revisions','emergency_engagements'] LOOP
        EXECUTE format('ALTER TABLE spine.%I ENABLE ROW LEVEL SECURITY',t);
        EXECUTE format('ALTER TABLE spine.%I FORCE ROW LEVEL SECURITY',t);
        EXECUTE format('CREATE POLICY tenant_isolation ON spine.%I USING (tenant_id=spine.current_tenant())',t);
        EXECUTE format('REVOKE ALL ON spine.%I FROM PUBLIC,spine_app',t);
        EXECUTE format('GRANT SELECT,INSERT,UPDATE ON spine.%I TO spine_app',t);
        EXECUTE format('CREATE TRIGGER no_receipt_delete BEFORE DELETE OR TRUNCATE ON spine.%I FOR EACH STATEMENT EXECUTE FUNCTION spine.forbid_release_mutation()',t);
        EXECUTE format('ALTER TABLE spine.%I ENABLE ALWAYS TRIGGER no_receipt_delete',t);
    END LOOP;
END $$;

ALTER TABLE spine.intake_overflow ADD COLUMN intake_receipt_id uuid;
ALTER TABLE spine.intake_overflow ADD COLUMN admission_pending boolean NOT NULL DEFAULT false;
ALTER TABLE spine.intake_overflow ADD COLUMN source_quarantine_id uuid;
ALTER TABLE spine.reports ADD COLUMN intake_receipt_id uuid;
ALTER TABLE spine.reports ADD COLUMN source_overflow_id uuid UNIQUE;
ALTER TABLE spine.reports ADD COLUMN intake_transfer_xid xid8;
ALTER TABLE spine.staging_quarantine ADD COLUMN intake_receipt_id uuid;
ALTER TABLE spine.staging_quarantine ADD COLUMN intake_overflow_origin uuid;
ALTER TABLE spine.staging_quarantine ADD COLUMN intake_transfer_xid xid8;
-- No FK retains raw input. Identity-bearing columns below are insert-bound.
CREATE UNIQUE INDEX one_receipt_report ON spine.reports(intake_receipt_id)
    WHERE intake_receipt_id IS NOT NULL;
CREATE UNIQUE INDEX one_receipt_queue ON spine.intake_overflow(intake_receipt_id)
    WHERE intake_receipt_id IS NOT NULL;
CREATE UNIQUE INDEX one_overflow_transfer_quarantine ON spine.staging_quarantine(intake_overflow_origin)
    WHERE intake_overflow_origin IS NOT NULL;

-- Narrow internal parent gate/index capability. No base ancestry SELECT for
-- spine_app, no raw narrative, no new human protected-record authorization.
GRANT SELECT(tenant_id,receipt_id,report_id,original_card_id) ON spine.intake_receipts TO spine_console_owner;
CREATE VIEW console.receipt_card_subjects WITH (security_barrier=true) AS
SELECT i.tenant_id,i.receipt_id,i.original_card_id AS card_id FROM spine.intake_receipts i
WHERE i.tenant_id=spine.current_tenant() AND i.original_card_id IS NOT NULL
UNION
SELECT i.tenant_id,i.receipt_id,a.card_id FROM spine.intake_receipts i
JOIN spine.report_card_ancestry a ON a.tenant_id=i.tenant_id AND a.report_id=i.report_id
WHERE i.tenant_id=spine.current_tenant();
ALTER VIEW console.receipt_card_subjects OWNER TO spine_console_owner;
GRANT SELECT ON console.receipt_card_subjects TO spine_app;

CREATE FUNCTION spine.receipt_rc() RETURNS void LANGUAGE plpgsql SECURITY INVOKER AS $$
BEGIN
    IF current_setting('transaction_isolation') <> 'read committed' THEN
        RAISE EXCEPTION 'Receipt work requires READ COMMITTED' USING ERRCODE='25000';
    END IF;
END $$;
CREATE FUNCTION spine.lock_receipt_cards(t uuid,r uuid) RETURNS void
LANGUAGE plpgsql SECURITY INVOKER AS $$
DECLARE c uuid; BEGIN
    PERFORM spine.receipt_rc();
    -- Receipt lock precedes all parent locks. A current ground read never
    -- waits on a report/DEK row while holding those parents.
    PERFORM 1 FROM spine.intake_receipts WHERE tenant_id=t AND receipt_id=r FOR UPDATE;
    FOR c IN SELECT card_id FROM console.receipt_card_subjects
        WHERE tenant_id=t AND receipt_id=r ORDER BY card_id LOOP
        PERFORM 1 FROM spine.cards WHERE tenant_id=t AND card_id=c FOR NO KEY UPDATE;
        IF NOT FOUND THEN
            RAISE EXCEPTION 'Receipt subject is unavailable' USING ERRCODE='23514';
        END IF;
    END LOOP;
END $$;
CREATE FUNCTION spine.card_has_receipt_generation(t uuid,c uuid) RETURNS boolean
LANGUAGE sql STABLE SECURITY INVOKER AS $$
    SELECT EXISTS(SELECT 1 FROM console.receipt_card_subjects s
        WHERE s.tenant_id=t AND s.card_id=c)
$$;
CREATE FUNCTION spine.card_has_receipt_work(t uuid,c uuid) RETURNS boolean
LANGUAGE sql STABLE SECURITY INVOKER AS $$
    SELECT EXISTS(SELECT 1 FROM spine.emergency_engagements e
      JOIN console.receipt_card_subjects s ON s.tenant_id=e.tenant_id AND s.receipt_id=e.receipt_id
      WHERE s.tenant_id=t AND s.card_id=c AND e.state='open')
$$;

CREATE FUNCTION spine.keep_receipt() RETURNS trigger LANGUAGE plpgsql SECURITY INVOKER AS $$
DECLARE q spine.intake_overflow; p spine.reports; k spine.staging_quarantine;
BEGIN
    IF NEW.tenant_id IS DISTINCT FROM spine.current_tenant() THEN
        RAISE EXCEPTION 'Receipt tenant is unavailable' USING ERRCODE='42501';
    END IF;
    IF TG_OP='INSERT' THEN
        IF NEW.source_kind IS NOT NULL OR NEW.first_overflow_id IS NOT NULL
           OR NEW.report_id IS NOT NULL OR NOT NEW.comparison_available THEN
            RAISE EXCEPTION 'Receipt source must be an actual insertion' USING ERRCODE='23514';
        END IF;
        IF NEW.configured_operator_id IS NOT NULL THEN
            PERFORM 1 FROM spine.operators o WHERE o.tenant_id=NEW.tenant_id
              AND o.operator_id=NEW.configured_operator_id AND o.active FOR SHARE;
            IF NOT FOUND THEN RAISE EXCEPTION 'Configured receipt owner is unavailable' USING ERRCODE='23514'; END IF;
        END IF;
        RETURN NEW;
    END IF;
    IF (to_jsonb(NEW)-ARRAY['first_overflow_id','source_kind','source_id','report_id','original_card_id','comparison_available'])
       IS DISTINCT FROM (to_jsonb(OLD)-ARRAY['first_overflow_id','source_kind','source_id','report_id','original_card_id','comparison_available'])
       OR (OLD.first_overflow_id IS NOT NULL AND NEW.first_overflow_id IS DISTINCT FROM OLD.first_overflow_id)
       OR (OLD.report_id IS NOT NULL AND (NEW.report_id,NEW.original_card_id) IS DISTINCT FROM (OLD.report_id,OLD.original_card_id))
       OR (NOT OLD.comparison_available AND NEW.comparison_available) THEN
        RAISE EXCEPTION 'Receipt identity and original clock cannot change' USING ERRCODE='23514';
    END IF;
    IF OLD.first_overflow_id IS NULL AND NEW.first_overflow_id IS NOT NULL AND NEW.source_kind<>'overflow' THEN
        RAISE EXCEPTION 'Receipt birth requires actual source' USING ERRCODE='23514';
    END IF;
    IF NEW.report_id IS DISTINCT FROM OLD.report_id AND NEW.source_kind<>'report' THEN
        RAISE EXCEPTION 'Receipt report requires actual source' USING ERRCODE='23514';
    END IF;
    IF (NEW.source_kind,NEW.source_id) IS DISTINCT FROM (OLD.source_kind,OLD.source_id) THEN
        IF NEW.source_kind='overflow' THEN
            SELECT * INTO q FROM spine.intake_overflow WHERE tenant_id=NEW.tenant_id AND overflow_id=NEW.source_id;
            IF q.intake_receipt_id IS DISTINCT FROM NEW.receipt_id
               OR (OLD.source_kind IS NULL AND NEW.first_overflow_id IS DISTINCT FROM q.overflow_id)
               OR (OLD.source_kind IS NOT NULL AND (OLD.source_kind<>'quarantine' OR q.source_quarantine_id IS DISTINCT FROM OLD.source_id)) THEN
                RAISE EXCEPTION 'Receipt transfer is unavailable' USING ERRCODE='23514';
            END IF;
        ELSIF NEW.source_kind='report' THEN
            SELECT * INTO p FROM spine.reports WHERE tenant_id=NEW.tenant_id AND report_id=NEW.source_id;
            IF OLD.source_kind<>'overflow' OR p.intake_receipt_id IS DISTINCT FROM NEW.receipt_id
               OR p.source_overflow_id IS DISTINCT FROM OLD.source_id
               OR NEW.report_id IS DISTINCT FROM p.report_id OR NEW.original_card_id IS DISTINCT FROM p.origin_card_id THEN
                RAISE EXCEPTION 'Receipt transfer is unavailable' USING ERRCODE='23514';
            END IF;
        ELSIF NEW.source_kind='quarantine' THEN
            SELECT * INTO k FROM spine.staging_quarantine WHERE tenant_id=NEW.tenant_id AND quarantine_id=NEW.source_id;
            IF OLD.source_kind<>'overflow' OR k.intake_receipt_id IS DISTINCT FROM NEW.receipt_id
               OR k.intake_overflow_origin IS DISTINCT FROM OLD.source_id THEN
                RAISE EXCEPTION 'Receipt transfer is unavailable' USING ERRCODE='23514';
            END IF;
        ELSE
            RAISE EXCEPTION 'Receipt transfer is unavailable' USING ERRCODE='23514';
        END IF;
    END IF;
    RETURN NEW;
END $$;
CREATE TRIGGER receipt_identity BEFORE INSERT OR UPDATE ON spine.intake_receipts
FOR EACH ROW EXECUTE FUNCTION spine.keep_receipt();
ALTER TABLE spine.intake_receipts ENABLE ALWAYS TRIGGER receipt_identity;

CREATE FUNCTION spine.check_report_transfer(t uuid,s uuid,p uuid) RETURNS boolean
LANGUAGE sql STABLE SECURITY INVOKER AS $$
SELECT EXISTS(SELECT 1 FROM spine.intake_overflow q JOIN spine.reports r
  ON r.tenant_id=q.tenant_id AND r.source_overflow_id=q.overflow_id
 WHERE q.tenant_id=t AND q.overflow_id=s AND r.report_id=p
   AND r.intake_receipt_id IS NOT DISTINCT FROM q.intake_receipt_id
   AND r.source_channel=q.payload->>'source_channel'
   AND r.verification_tier=q.payload->>'verification_tier'
   AND r.reporter_ref IS NOT DISTINCT FROM q.payload->>'reporter_ref'
   AND r.content_text IS NOT DISTINCT FROM q.payload->>'content_text'
   AND r.occurred_at IS NOT DISTINCT FROM (q.payload->>'occurred_at')::timestamptz
   AND r.provenance=q.payload->'provenance')
$$;

-- Actual top-level transaction identity, not wall time or row xmin. The
-- latter changes across subtransactions and ordinary later updates. This
-- insert-bound scalar contains no source text and gives no reader authority.
CREATE FUNCTION spine.bind_intake_transfer_transaction() RETURNS trigger
LANGUAGE plpgsql SECURITY INVOKER AS $$
DECLARE origin_id uuid; BEGIN
    origin_id=(to_jsonb(NEW)->>(CASE TG_TABLE_NAME WHEN 'reports' THEN 'source_overflow_id' ELSE 'intake_overflow_origin' END))::uuid;
    NEW.intake_transfer_xid=CASE WHEN origin_id IS NULL THEN NULL ELSE pg_current_xact_id() END;
    RETURN NEW;
END $$;
CREATE TRIGGER intake_transfer_transaction BEFORE INSERT ON spine.reports
FOR EACH ROW EXECUTE FUNCTION spine.bind_intake_transfer_transaction();
CREATE TRIGGER intake_transfer_transaction BEFORE INSERT ON spine.staging_quarantine
FOR EACH ROW EXECUTE FUNCTION spine.bind_intake_transfer_transaction();
ALTER TABLE spine.reports ENABLE ALWAYS TRIGGER intake_transfer_transaction;
ALTER TABLE spine.staging_quarantine ENABLE ALWAYS TRIGGER intake_transfer_transaction;

CREATE FUNCTION spine.observe_intake_source() RETURNS trigger LANGUAGE plpgsql SECURITY INVOKER AS $$
DECLARE q spine.intake_overflow; k spine.staging_quarantine; r spine.intake_receipts;
BEGIN
    IF TG_TABLE_NAME='intake_overflow' THEN
        IF EXISTS(SELECT 1 FROM spine.intake_receipts i WHERE i.first_overflow_id=NEW.overflow_id
                   AND i.receipt_id IS DISTINCT FROM NEW.intake_receipt_id)
           OR EXISTS(SELECT 1 FROM spine.reports p WHERE p.source_overflow_id=NEW.overflow_id)
           OR EXISTS(SELECT 1 FROM spine.staging_quarantine prior_q WHERE prior_q.intake_overflow_origin=NEW.overflow_id) THEN
            RAISE EXCEPTION 'Transferred source identity is unavailable' USING ERRCODE='23514';
        END IF;
        IF NEW.intake_receipt_id IS NULL THEN
            IF NEW.admission_pending OR NEW.source_quarantine_id IS NOT NULL THEN
                RAISE EXCEPTION 'Receipt source is unavailable' USING ERRCODE='23514';
            END IF;
            RETURN NULL;
        END IF;
        SELECT * INTO r FROM spine.intake_receipts WHERE tenant_id=NEW.tenant_id AND receipt_id=NEW.intake_receipt_id FOR UPDATE;
        IF r.receipt_id IS NULL OR r.report_id IS NOT NULL THEN
            RAISE EXCEPTION 'Receipt source is unavailable' USING ERRCODE='23514';
        END IF;
        IF r.source_kind IS NOT NULL THEN
            SELECT * INTO k FROM spine.staging_quarantine WHERE tenant_id=NEW.tenant_id AND quarantine_id=NEW.source_quarantine_id;
            IF r.source_kind<>'quarantine' OR r.source_id IS DISTINCT FROM k.quarantine_id
               OR k.intake_receipt_id IS DISTINCT FROM r.receipt_id OR k.reconciled_at IS NULL
               OR k.staging_row->'payload' IS DISTINCT FROM NEW.payload THEN
                RAISE EXCEPTION 'Receipt source is unavailable' USING ERRCODE='23514';
            END IF;
        ELSIF NEW.source_quarantine_id IS NOT NULL OR r.source_channel IS DISTINCT FROM NEW.source_channel THEN
            RAISE EXCEPTION 'Receipt source is unavailable' USING ERRCODE='23514';
        END IF;
        UPDATE spine.intake_receipts SET first_overflow_id=COALESCE(first_overflow_id,NEW.overflow_id),
          source_kind='overflow',source_id=NEW.overflow_id WHERE tenant_id=NEW.tenant_id AND receipt_id=NEW.intake_receipt_id;
    ELSIF TG_TABLE_NAME='reports' THEN
        IF NEW.source_overflow_id IS NULL THEN
            IF NEW.intake_receipt_id IS NOT NULL OR NEW.intake_transfer_xid IS NOT NULL THEN
                RAISE EXCEPTION 'Receipt report requires actual source' USING ERRCODE='23514';
            END IF;
            RETURN NULL;
        END IF;
        SELECT * INTO q FROM spine.intake_overflow WHERE tenant_id=NEW.tenant_id AND overflow_id=NEW.source_overflow_id FOR UPDATE;
        IF NEW.intake_transfer_xid IS DISTINCT FROM pg_current_xact_id()
           OR q.overflow_id IS NULL OR NOT spine.check_report_transfer(NEW.tenant_id,q.overflow_id,NEW.report_id) THEN
            RAISE EXCEPTION 'Intake transfer does not match its source' USING ERRCODE='23514';
        END IF;
        IF NEW.intake_receipt_id IS NOT NULL THEN
            UPDATE spine.intake_receipts SET source_kind='report',source_id=NEW.report_id,
              report_id=NEW.report_id,original_card_id=NEW.origin_card_id
             WHERE tenant_id=NEW.tenant_id AND receipt_id=NEW.intake_receipt_id;
            PERFORM spine.lock_receipt_cards(NEW.tenant_id,NEW.intake_receipt_id);
        END IF;
    ELSE
        IF NEW.intake_overflow_origin IS NULL THEN
            IF NEW.intake_receipt_id IS NOT NULL OR NEW.intake_transfer_xid IS NOT NULL THEN
                RAISE EXCEPTION 'Receipt quarantine requires actual source' USING ERRCODE='23514';
            END IF;
            RETURN NULL;
        END IF;
        SELECT * INTO q FROM spine.intake_overflow WHERE tenant_id=NEW.tenant_id AND overflow_id=NEW.intake_overflow_origin FOR UPDATE;
        IF NEW.intake_transfer_xid IS DISTINCT FROM pg_current_xact_id()
           OR q.overflow_id IS NULL OR NEW.intake_receipt_id IS DISTINCT FROM q.intake_receipt_id
           OR NEW.staging_row IS DISTINCT FROM jsonb_build_object('source','spine.intake_overflow','overflow_id',q.overflow_id::text,'payload',q.payload) THEN
            RAISE EXCEPTION 'Intake transfer does not match its source' USING ERRCODE='23514';
        END IF;
        IF NEW.intake_receipt_id IS NOT NULL THEN
            UPDATE spine.intake_receipts SET source_kind='quarantine',source_id=NEW.quarantine_id
             WHERE tenant_id=NEW.tenant_id AND receipt_id=NEW.intake_receipt_id;
        END IF;
    END IF;
    RETURN NULL;
END $$;
DO $$ DECLARE t text; BEGIN
    FOREACH t IN ARRAY ARRAY['intake_overflow','reports','staging_quarantine'] LOOP
        EXECUTE format('CREATE TRIGGER intake_source_observed AFTER INSERT ON spine.%I FOR EACH ROW EXECUTE FUNCTION spine.observe_intake_source()',t);
        EXECUTE format('ALTER TABLE spine.%I ENABLE ALWAYS TRIGGER intake_source_observed',t);
    END LOOP;
END $$;

CREATE FUNCTION spine.complete_intake_transfer() RETURNS trigger LANGUAGE plpgsql SECURITY INVOKER AS $$
DECLARE source_id uuid; BEGIN
    IF TG_TABLE_NAME='reports' THEN
        source_id=NEW.source_overflow_id;
        IF source_id IS NULL THEN RETURN NULL; END IF;
        IF NOT EXISTS(SELECT 1 FROM spine.reports p WHERE p.tenant_id=NEW.tenant_id
                      AND p.report_id=NEW.report_id AND p.source_overflow_id=source_id
                      AND p.intake_receipt_id IS NOT DISTINCT FROM NEW.intake_receipt_id) THEN
            RAISE EXCEPTION 'Intake transfer destination must survive commit' USING ERRCODE='23514';
        END IF;
    ELSE
        source_id=NEW.intake_overflow_origin;
        IF source_id IS NULL THEN RETURN NULL; END IF;
        IF NOT EXISTS(SELECT 1 FROM spine.staging_quarantine k WHERE k.tenant_id=NEW.tenant_id
                      AND k.quarantine_id=NEW.quarantine_id AND k.intake_overflow_origin=source_id
                      AND k.intake_receipt_id IS NOT DISTINCT FROM NEW.intake_receipt_id
                      AND k.staging_row=NEW.staging_row) THEN
            RAISE EXCEPTION 'Intake transfer destination must survive commit' USING ERRCODE='23514';
        END IF;
    END IF;
    IF EXISTS(SELECT 1 FROM spine.intake_overflow q WHERE q.tenant_id=NEW.tenant_id AND q.overflow_id=source_id) THEN
        RAISE EXCEPTION 'Intake transfer must remove the original source in the same transaction' USING ERRCODE='23514';
    END IF;
    RETURN NULL;
END $$;
CREATE CONSTRAINT TRIGGER report_transfer_complete AFTER INSERT ON spine.reports
DEFERRABLE INITIALLY DEFERRED FOR EACH ROW EXECUTE FUNCTION spine.complete_intake_transfer();
CREATE CONSTRAINT TRIGGER quarantine_transfer_complete AFTER INSERT ON spine.staging_quarantine
DEFERRABLE INITIALLY DEFERRED FOR EACH ROW EXECUTE FUNCTION spine.complete_intake_transfer();
ALTER TABLE spine.reports ENABLE ALWAYS TRIGGER report_transfer_complete;
ALTER TABLE spine.staging_quarantine ENABLE ALWAYS TRIGGER quarantine_transfer_complete;

CREATE FUNCTION spine.keep_intake_source() RETURNS trigger LANGUAGE plpgsql SECURITY INVOKER AS $$
DECLARE rid uuid; changed boolean; c uuid;
BEGIN
    rid=OLD.intake_receipt_id;
    IF TG_OP='UPDATE' THEN
        IF NEW.tenant_id IS DISTINCT FROM OLD.tenant_id OR NEW.intake_receipt_id IS DISTINCT FROM rid
           OR (TG_TABLE_NAME='intake_overflow' AND (to_jsonb(NEW)->'overflow_id' IS DISTINCT FROM to_jsonb(OLD)->'overflow_id' OR to_jsonb(NEW)->'source_quarantine_id' IS DISTINCT FROM to_jsonb(OLD)->'source_quarantine_id'))
           OR (TG_TABLE_NAME='reports' AND to_jsonb(NEW)->'source_overflow_id' IS DISTINCT FROM to_jsonb(OLD)->'source_overflow_id')
           OR (TG_TABLE_NAME<>'intake_overflow' AND to_jsonb(NEW)->'intake_transfer_xid' IS DISTINCT FROM to_jsonb(OLD)->'intake_transfer_xid')
           OR (TG_TABLE_NAME='staging_quarantine' AND (to_jsonb(NEW)->'quarantine_id' IS DISTINCT FROM to_jsonb(OLD)->'quarantine_id' OR to_jsonb(NEW)->'intake_overflow_origin' IS DISTINCT FROM to_jsonb(OLD)->'intake_overflow_origin')) THEN
            RAISE EXCEPTION 'Intake source identity cannot change' USING ERRCODE='23514';
        END IF;
    END IF;
    IF TG_OP='DELETE' THEN changed=true;
    ELSIF TG_TABLE_NAME='reports' THEN
        changed=(NEW.reporter_ref,NEW.content_text,NEW.occurred_at,NEW.provenance,NEW.source_channel,NEW.verification_tier)
            IS DISTINCT FROM (OLD.reporter_ref,OLD.content_text,OLD.occurred_at,OLD.provenance,OLD.source_channel,OLD.verification_tier);
    ELSIF TG_TABLE_NAME='intake_overflow' THEN changed=NEW.payload IS DISTINCT FROM OLD.payload;
    ELSE changed=NEW.staging_row IS DISTINCT FROM OLD.staging_row;
    END IF;
    -- A SET CONSTRAINTS flush cannot release this immediate origin-transaction
    -- guard. Reconciliation metadata is allowed; later lawful raw cleanup is
    -- still allowed, and then makes comparison unavailable below.
    IF changed AND TG_TABLE_NAME<>'intake_overflow'
       AND (to_jsonb(OLD)->>'intake_transfer_xid')::xid8=pg_current_xact_id() THEN
        RAISE EXCEPTION 'Intake transfer raw destination must survive its transaction' USING ERRCODE='23514';
    END IF;
    IF rid IS NOT NULL THEN
        PERFORM spine.receipt_rc();
        PERFORM 1 FROM spine.intake_receipts WHERE tenant_id=OLD.tenant_id AND receipt_id=rid FOR UPDATE;
        IF TG_TABLE_NAME='reports' AND TG_OP='UPDATE' THEN
            IF NEW.card_id IS DISTINCT FROM OLD.card_id THEN
                -- The receipt fence makes the ancestry set stable for a new
                -- ground writer. NO KEY UPDATE preserves DEK/proof FK order.
                FOR c IN SELECT DISTINCT x FROM unnest(ARRAY[OLD.card_id,NEW.card_id]) x ORDER BY x LOOP
                    PERFORM 1 FROM spine.cards WHERE tenant_id=OLD.tenant_id AND card_id=c FOR NO KEY UPDATE;
                    IF NOT FOUND THEN RAISE EXCEPTION 'Receipt subject is unavailable' USING ERRCODE='23514'; END IF;
                END LOOP;
            END IF;
        END IF;
        -- A completed transfer changes the pointer before source removal.
        -- A later raw cleanup/mutation is lawful but comparison cannot revive.
        IF changed THEN
            UPDATE spine.intake_receipts SET comparison_available=false
             WHERE tenant_id=OLD.tenant_id AND receipt_id=rid
               AND source_kind=CASE TG_TABLE_NAME WHEN 'reports' THEN 'report' WHEN 'intake_overflow' THEN 'overflow' ELSE 'quarantine' END
               AND source_id=(to_jsonb(OLD)->>(CASE TG_TABLE_NAME WHEN 'reports' THEN 'report_id' WHEN 'intake_overflow' THEN 'overflow_id' ELSE 'quarantine_id' END))::uuid;
        END IF;
    END IF;
    IF TG_OP='DELETE' THEN RETURN OLD; END IF;
    RETURN NEW;
END $$;
DO $$ DECLARE t text; BEGIN
    FOREACH t IN ARRAY ARRAY['intake_overflow','reports','staging_quarantine'] LOOP
        EXECUTE format('CREATE TRIGGER intake_source_identity BEFORE UPDATE OR DELETE ON spine.%I FOR EACH ROW EXECUTE FUNCTION spine.keep_intake_source()',t);
        EXECUTE format('ALTER TABLE spine.%I ENABLE ALWAYS TRIGGER intake_source_identity',t);
    END LOOP;
END $$;

-- The OLD payload remains transaction-local only. Both the immediate guard
-- and deferred guard validate the actual destination, including modifications
-- after DELETE in that transaction. Later lawful shred does not retain raw.
CREATE FUNCTION spine.check_overflow_removal() RETURNS trigger LANGUAGE plpgsql SECURITY INVOKER AS $$
DECLARE good boolean; BEGIN
    IF OLD.tenant_id IS DISTINCT FROM spine.current_tenant() THEN
        RAISE EXCEPTION 'Intake transfer tenant is unavailable' USING ERRCODE='42501';
    END IF;
    SELECT EXISTS(SELECT 1 FROM spine.staging_quarantine k WHERE k.tenant_id=OLD.tenant_id
      AND k.intake_overflow_origin=OLD.overflow_id AND k.intake_receipt_id IS NOT DISTINCT FROM OLD.intake_receipt_id
      AND k.staging_row=jsonb_build_object('source','spine.intake_overflow','overflow_id',OLD.overflow_id::text,'payload',OLD.payload)) INTO good;
    IF NOT good THEN
      BEGIN
        SELECT EXISTS(SELECT 1 FROM spine.reports p WHERE p.tenant_id=OLD.tenant_id
          AND p.source_overflow_id=OLD.overflow_id AND p.intake_receipt_id IS NOT DISTINCT FROM OLD.intake_receipt_id
          AND p.source_channel=OLD.payload->>'source_channel' AND p.verification_tier=OLD.payload->>'verification_tier'
          AND p.reporter_ref IS NOT DISTINCT FROM OLD.payload->>'reporter_ref'
          AND p.content_text IS NOT DISTINCT FROM OLD.payload->>'content_text'
          AND p.occurred_at IS NOT DISTINCT FROM (OLD.payload->>'occurred_at')::timestamptz
          AND p.provenance=OLD.payload->'provenance') INTO good;
      EXCEPTION WHEN invalid_datetime_format OR datetime_field_overflow THEN good=false;
      END;
    END IF;
    IF NOT good THEN
        RAISE EXCEPTION 'Intake removal requires its retained transfer' USING ERRCODE='23514';
    END IF;
    RETURN OLD;
END $$;
CREATE TRIGGER overflow_transfer_before_delete BEFORE DELETE ON spine.intake_overflow
FOR EACH ROW EXECUTE FUNCTION spine.check_overflow_removal();
CREATE CONSTRAINT TRIGGER overflow_transfer_at_commit AFTER DELETE ON spine.intake_overflow
DEFERRABLE INITIALLY DEFERRED FOR EACH ROW EXECUTE FUNCTION spine.check_overflow_removal();
ALTER TABLE spine.intake_overflow ENABLE ALWAYS TRIGGER overflow_transfer_before_delete;
ALTER TABLE spine.intake_overflow ENABLE ALWAYS TRIGGER overflow_transfer_at_commit;
GRANT DELETE ON spine.intake_overflow TO spine_app;

CREATE FUNCTION spine.check_receipt_complete() RETURNS trigger LANGUAGE plpgsql SECURITY INVOKER AS $$
DECLARE r spine.intake_receipts; BEGIN
    SELECT * INTO r FROM spine.intake_receipts WHERE tenant_id=NEW.tenant_id AND receipt_id=NEW.receipt_id;
    IF (SELECT count(*) FROM spine.intake_ground_revisions g WHERE g.tenant_id=r.tenant_id AND g.receipt_id=r.receipt_id) <> (r.affirmative_request::int+r.lexical_hit::int)
       OR r.first_overflow_id IS NULL OR r.source_kind IS NULL
       OR (r.source_kind='overflow' AND NOT EXISTS(SELECT 1 FROM spine.intake_overflow q WHERE q.tenant_id=r.tenant_id AND q.overflow_id=r.source_id AND q.intake_receipt_id=r.receipt_id))
       OR (r.source_kind='report' AND NOT EXISTS(SELECT 1 FROM spine.reports p WHERE p.tenant_id=r.tenant_id AND p.report_id=r.source_id AND p.intake_receipt_id=r.receipt_id))
       OR (r.source_kind='quarantine' AND NOT EXISTS(SELECT 1 FROM spine.staging_quarantine k WHERE k.tenant_id=r.tenant_id AND k.quarantine_id=r.source_id AND k.intake_receipt_id=r.receipt_id)) THEN
        RAISE EXCEPTION 'Receipt acceptance requires its actual retained source' USING ERRCODE='23514';
    END IF;
    RETURN NULL;
END $$;
CREATE CONSTRAINT TRIGGER receipt_acceptance_complete AFTER INSERT ON spine.intake_receipts
DEFERRABLE INITIALLY DEFERRED FOR EACH ROW EXECUTE FUNCTION spine.check_receipt_complete();
ALTER TABLE spine.intake_receipts ENABLE ALWAYS TRIGGER receipt_acceptance_complete;

CREATE FUNCTION spine.keep_receipt_ground() RETURNS trigger LANGUAGE plpgsql SECURITY INVOKER AS $$
DECLARE r spine.intake_receipts; BEGIN
    IF TG_OP='UPDATE' THEN
        IF (to_jsonb(NEW)-'opened_staging_id') IS DISTINCT FROM (to_jsonb(OLD)-'opened_staging_id')
           OR OLD.opened_staging_id IS NOT NULL OR NEW.opened_staging_id IS NULL THEN
            RAISE EXCEPTION 'Receipt ground is immutable' USING ERRCODE='23514';
        END IF;
        RETURN NEW;
    END IF;
    SELECT * INTO r FROM spine.intake_receipts WHERE tenant_id=NEW.tenant_id AND receipt_id=NEW.receipt_id FOR UPDATE;
    IF r.receipt_id IS NULL OR NEW.observed_at<>r.accepted_at
       OR (NEW.kind='affirmative_request' AND (NOT r.affirmative_request OR NEW.source_version<>r.input_format))
       OR (NEW.kind='unresolved_lexical_cues' AND (NOT r.lexical_hit OR NEW.source_version<>r.lexicon_version)) THEN
        RAISE EXCEPTION 'Receipt ground requires its accepted observation' USING ERRCODE='23514';
    END IF;
    SELECT count(*)+1 INTO NEW.revision FROM spine.intake_ground_revisions WHERE tenant_id=NEW.tenant_id AND receipt_id=NEW.receipt_id;
    PERFORM spine.lock_receipt_cards(NEW.tenant_id,NEW.receipt_id);
    RETURN NEW;
END $$;
CREATE TRIGGER receipt_ground_identity BEFORE INSERT OR UPDATE ON spine.intake_ground_revisions
FOR EACH ROW EXECUTE FUNCTION spine.keep_receipt_ground();
ALTER TABLE spine.intake_ground_revisions ENABLE ALWAYS TRIGGER receipt_ground_identity;
CREATE FUNCTION spine.keep_receipt_engagement() RETURNS trigger LANGUAGE plpgsql SECURITY INVOKER AS $$
DECLARE r spine.intake_receipts; n integer; BEGIN
    SELECT * INTO r FROM spine.intake_receipts WHERE tenant_id=NEW.tenant_id AND receipt_id=NEW.receipt_id;
    SELECT count(*) INTO n FROM spine.intake_ground_revisions WHERE tenant_id=NEW.tenant_id AND receipt_id=NEW.receipt_id AND engagement_id=NEW.engagement_id;
    IF r.receipt_id IS NULL OR NEW.revision<>n OR n=0 OR NEW.opened_at<>r.accepted_at
       OR (NEW.configured_operator_id,NEW.work_policy_ref) IS DISTINCT FROM (r.configured_operator_id,r.work_policy_ref)
       OR (TG_OP='UPDATE' AND (to_jsonb(NEW)-'revision') IS DISTINCT FROM (to_jsonb(OLD)-'revision')) THEN
        RAISE EXCEPTION 'Current engagement must retain its receipt grounds and clock' USING ERRCODE='23514';
    END IF;
    PERFORM spine.lock_receipt_cards(NEW.tenant_id,NEW.receipt_id);
    RETURN NEW;
END $$;
CREATE TRIGGER receipt_engagement_identity BEFORE INSERT OR UPDATE ON spine.emergency_engagements
FOR EACH ROW EXECUTE FUNCTION spine.keep_receipt_engagement();
ALTER TABLE spine.emergency_engagements ENABLE ALWAYS TRIGGER receipt_engagement_identity;

CREATE FUNCTION spine.check_ground_complete() RETURNS trigger LANGUAGE plpgsql SECURITY INVOKER AS $$
DECLARE g spine.intake_ground_revisions; e spine.emergency_engagements; i spine.intake_receipts; body jsonb;
BEGIN
    SELECT * INTO g FROM spine.intake_ground_revisions WHERE tenant_id=NEW.tenant_id AND ground_id=NEW.ground_id;
    SELECT * INTO e FROM spine.emergency_engagements WHERE tenant_id=g.tenant_id AND engagement_id=g.engagement_id AND receipt_id=g.receipt_id;
    SELECT * INTO i FROM spine.intake_receipts WHERE tenant_id=g.tenant_id AND receipt_id=g.receipt_id;
    body=jsonb_build_object('generation','r3-intake-receipt/v1','scope',jsonb_build_object('kind','intake_receipt','receipt_id',g.receipt_id::text),
        'receipt_id',g.receipt_id::text,'engagement_id',e.engagement_id::text,'revision',g.revision,
        'decision_generation',i.decision_generation,'ground_id',g.ground_id::text,
        '_actor',jsonb_build_object('type','system_job','ref','r3-receipt-intake'));
    IF e.engagement_id IS NULL OR e.revision<>(SELECT count(*) FROM spine.intake_ground_revisions WHERE tenant_id=g.tenant_id AND receipt_id=g.receipt_id AND engagement_id=g.engagement_id)
       OR NOT EXISTS(SELECT 1 FROM spine.event_staging s WHERE s.tenant_id=g.tenant_id AND s.staging_id=g.opened_staging_id
          AND s.literal='redirect.engaged' AND s.payload=body) THEN
        RAISE EXCEPTION 'Emergency ground requires current work and its exact staging receipt' USING ERRCODE='23514';
    END IF;
    RETURN NULL;
END $$;
CREATE CONSTRAINT TRIGGER receipt_ground_complete AFTER INSERT OR UPDATE ON spine.intake_ground_revisions
DEFERRABLE INITIALLY DEFERRED FOR EACH ROW EXECUTE FUNCTION spine.check_ground_complete();
ALTER TABLE spine.intake_ground_revisions ENABLE ALWAYS TRIGGER receipt_ground_complete;

CREATE FUNCTION spine.guard_receipt_terminal() RETURNS trigger LANGUAGE plpgsql SECURITY INVOKER AS $$
BEGIN
    IF NEW.base IS DISTINCT FROM OLD.base AND NEW.base IN ('resolved','closed_unverified','closed_not_campus','merged') THEN
        PERFORM spine.receipt_rc();
        IF spine.card_has_receipt_work(NEW.tenant_id,NEW.card_id) THEN
            RAISE EXCEPTION 'Current emergency engagement remains owed' USING ERRCODE='23514';
        END IF;
    END IF;
    IF NEW.overlay IS DISTINCT FROM OLD.overlay AND NEW.overlay IN ('contact_attempted','handoff_confirmed')
       AND spine.card_has_receipt_generation(NEW.tenant_id,NEW.card_id) THEN
        RAISE EXCEPTION 'Legacy handoff cannot act on receipt-generation work' USING ERRCODE='23514';
    END IF;
    RETURN NEW;
END $$;
CREATE TRIGGER receipt_terminal_guard BEFORE UPDATE ON spine.cards
FOR EACH ROW EXECUTE FUNCTION spine.guard_receipt_terminal();
ALTER TABLE spine.cards ENABLE ALWAYS TRIGGER receipt_terminal_guard;

CREATE FUNCTION spine.guard_receipt_event() RETURNS trigger LANGUAGE plpgsql SECURITY INVOKER AS $$
DECLARE g spine.intake_ground_revisions; e spine.emergency_engagements; expected jsonb;
BEGIN
    IF TG_OP='UPDATE' THEN
        -- The source subject is the one validated at INSERT, including NULL
        -- before admission. Later receipt/card movement cannot rewrite it.
        IF (OLD.literal='redirect.engaged' OR NEW.literal='redirect.engaged')
           AND (NEW.tenant_id,NEW.staging_id,NEW.card_id,NEW.literal,NEW.payload)
               IS DISTINCT FROM (OLD.tenant_id,OLD.staging_id,OLD.card_id,OLD.literal,OLD.payload) THEN
            RAISE EXCEPTION 'Receipt ground staging identity is immutable' USING ERRCODE='23514';
        END IF;
        RETURN NEW;
    END IF;
    IF NEW.literal IN ('redirect.deflection_sealed','redirect.contact_attempted','redirect.handoff_confirmed') AND NEW.card_id IS NOT NULL THEN
        PERFORM spine.receipt_rc();
        PERFORM 1 FROM spine.cards WHERE tenant_id=NEW.tenant_id AND card_id=NEW.card_id FOR NO KEY UPDATE;
        IF spine.card_has_receipt_generation(NEW.tenant_id,NEW.card_id) THEN
            RAISE EXCEPTION 'Legacy handoff cannot act on receipt-generation work' USING ERRCODE='23514';
        END IF;
    END IF;
    IF NEW.literal<>'redirect.engaged' THEN RETURN NEW; END IF;
    SELECT * INTO g FROM spine.intake_ground_revisions WHERE tenant_id=NEW.tenant_id AND ground_id=spine.try_uuid(NEW.payload->>'ground_id');
    SELECT * INTO e FROM spine.emergency_engagements WHERE tenant_id=g.tenant_id AND engagement_id=g.engagement_id;
    expected=jsonb_build_object('generation','r3-intake-receipt/v1',
        'scope',jsonb_build_object('kind','intake_receipt','receipt_id',g.receipt_id::text),
        'receipt_id',g.receipt_id::text,'engagement_id',g.engagement_id::text,'revision',g.revision,
        'decision_generation','r3-receipt-entry/v1','ground_id',g.ground_id::text);
    IF TG_TABLE_NAME='event_staging' THEN
        IF g.opened_staging_id IS NOT NULL OR NEW.card_id IS DISTINCT FROM (SELECT original_card_id FROM spine.intake_receipts WHERE tenant_id=g.tenant_id AND receipt_id=g.receipt_id) THEN
            RAISE EXCEPTION 'Engagement event requires its actual current subject' USING ERRCODE='23514';
        END IF;
        expected=expected||jsonb_build_object('_actor',jsonb_build_object('type','system_job','ref','r3-receipt-intake'));
    ELSIF NEW.actor_type<>'system_job' OR NEW.actor_ref<>'r3-receipt-intake'
       OR NEW.fold_staging_id IS DISTINCT FROM g.opened_staging_id THEN
        RAISE EXCEPTION 'Engagement event requires its actual staged ground' USING ERRCODE='23514';
    END IF;
    IF g.ground_id IS NULL OR e.engagement_id IS NULL OR NEW.payload IS DISTINCT FROM expected THEN
        RAISE EXCEPTION 'Engagement event requires its actual staged ground' USING ERRCODE='23514';
    END IF;
    RETURN NEW;
END $$;
CREATE TRIGGER receipt_event_shape BEFORE INSERT OR UPDATE ON spine.event_staging
FOR EACH ROW EXECUTE FUNCTION spine.guard_receipt_event();
CREATE TRIGGER receipt_event_shape BEFORE INSERT ON spine.events
FOR EACH ROW EXECUTE FUNCTION spine.guard_receipt_event();
ALTER TABLE spine.event_staging ENABLE ALWAYS TRIGGER receipt_event_shape;
ALTER TABLE spine.events ENABLE ALWAYS TRIGGER receipt_event_shape;

CREATE VIEW spine.intake_receipt_input WITH (security_invoker=true) AS
SELECT i.tenant_id,i.receipt_id,i.input_format,i.comparison_available,i.affirmative_request,i.normalizer_version,
       COALESCE(p.source_channel,q.payload->>'source_channel',k.staging_row->'payload'->>'source_channel') AS source_channel,
       COALESCE(p.verification_tier,q.payload->>'verification_tier',k.staging_row->'payload'->>'verification_tier') AS verification_tier,
       CASE i.source_kind WHEN 'report' THEN p.reporter_ref WHEN 'overflow' THEN q.payload->>'reporter_ref' ELSE k.staging_row->'payload'->>'reporter_ref' END AS reporter_ref,
       CASE i.source_kind WHEN 'report' THEN p.content_text WHEN 'overflow' THEN q.payload->>'content_text' ELSE k.staging_row->'payload'->>'content_text' END AS content_text,
       CASE i.source_kind WHEN 'report' THEN p.occurred_at::text WHEN 'overflow' THEN q.payload->>'occurred_at' ELSE k.staging_row->'payload'->>'occurred_at' END AS occurred_at,
       CASE i.source_kind WHEN 'report' THEN p.provenance WHEN 'overflow' THEN q.payload->'provenance' ELSE k.staging_row->'payload'->'provenance' END AS provenance
FROM spine.intake_receipts i
LEFT JOIN spine.intake_overflow q ON i.source_kind='overflow' AND q.tenant_id=i.tenant_id AND q.overflow_id=i.source_id AND q.intake_receipt_id=i.receipt_id
LEFT JOIN spine.reports p ON i.source_kind='report' AND p.tenant_id=i.tenant_id AND p.report_id=i.source_id AND p.intake_receipt_id=i.receipt_id
LEFT JOIN spine.staging_quarantine k ON i.source_kind='quarantine' AND k.tenant_id=i.tenant_id AND k.quarantine_id=i.source_id AND k.intake_receipt_id=i.receipt_id
WHERE (q.overflow_id IS NOT NULL OR p.report_id IS NOT NULL OR k.quarantine_id IS NOT NULL);
GRANT SELECT ON spine.intake_receipt_input TO spine_app;

INSERT INTO spine.event_literals(literal,namespace,added_version,note)
VALUES('redirect.engaged','redirect','r3-receipt/v1','Prospective receipt-time emergency duty; never contact');
-- Preserve every inherited branch of card_scope and add only this typed subject.
DO $$ DECLARE old_expression text; BEGIN
    SELECT pg_get_expr(conbin,conrelid) INTO old_expression FROM pg_constraint
     WHERE conrelid='spine.events'::regclass AND conname='card_scope';
    IF old_expression IS NULL THEN RAISE EXCEPTION 'Existing event scope is unavailable'; END IF;
    ALTER TABLE spine.events DROP CONSTRAINT card_scope;
    EXECUTE 'ALTER TABLE spine.events ADD CONSTRAINT card_scope CHECK ((' || old_expression || ') OR (card_id IS NULL AND literal=''redirect.engaged'' AND payload->>''generation''=''r3-intake-receipt/v1'' AND payload->''scope''->>''kind''=''intake_receipt''))';
END $$;
COMMIT;
