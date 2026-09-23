-- Prospective unnumbered fictional usable-result mechanics. No production grant.
BEGIN;
-- The existing evidence view depends on latency_ms. Recreate the exact selected
-- 0131 definition atomically, with its 0028/0116 grants and security options.
-- No CASCADE: an unselected dependent object must stop this prepared schema.
DROP VIEW console.card_evidence;
ALTER TABLE spine.ai_runs
    ALTER COLUMN tokens_in TYPE bigint,
    ALTER COLUMN tokens_out TYPE bigint,
    ALTER COLUMN latency_ms TYPE bigint,
    ADD COLUMN result_acceptance_id uuid,
    ADD COLUMN identity_projection_version smallint NOT NULL DEFAULT 0,
    ADD CONSTRAINT inference_result_run_version CHECK(
        (result_acceptance_id IS NULL AND identity_projection_version=0)
        OR (result_acceptance_id IS NOT NULL AND identity_projection_version=1 AND model_served IS NULL));
CREATE OR REPLACE VIEW console.card_evidence AS
SELECT a.card_id,a.step,a.model_id,a.model_version,a.confidence,a.latency_ms,
       a.created_at,w.withheld AS evidence_withheld,
       CASE WHEN w.withheld THEN NULL ELSE a.output END AS claim,
       CASE WHEN w.withheld THEN NULL ELSE a.prompt_hash END AS prompt_hash
FROM spine.ai_runs a
CROSS JOIN LATERAL (
    SELECT CASE
        WHEN EXISTS (SELECT 1 FROM spine.dek_registry d
                     WHERE d.tenant_id=a.tenant_id AND d.card_id=a.card_id
                       AND d.shredded_at IS NOT NULL) THEN true
        WHEN jsonb_typeof(a.source_refs)<>'array' THEN true
        WHEN jsonb_array_length(a.source_refs)=0 THEN true
        WHEN EXISTS (
            SELECT 1 FROM jsonb_array_elements_text(a.source_refs) AS r(ref)
            LEFT JOIN spine.reports rp ON rp.tenant_id=a.tenant_id
              AND rp.report_id=spine.try_uuid(
                  CASE WHEN r.ref LIKE 'report:%' THEN substring(r.ref from 8) END)
            WHERE rp.report_id IS NULL OR rp.origin_card_id IS NULL
               OR rp.shield_level='elevated'
               OR NOT EXISTS (SELECT 1 FROM spine.report_card_ancestry h
                              WHERE h.tenant_id=a.tenant_id AND h.report_id=rp.report_id
                                AND h.card_id=rp.origin_card_id)
               OR NOT EXISTS (SELECT 1 FROM spine.report_card_ancestry h
                              WHERE h.tenant_id=a.tenant_id AND h.report_id=rp.report_id
                                AND h.card_id=rp.card_id)
               OR EXISTS (
                    SELECT 1 FROM spine.report_card_ancestry h
                    LEFT JOIN spine.cards c ON c.tenant_id=h.tenant_id AND c.card_id=h.card_id
                    WHERE h.tenant_id=a.tenant_id AND h.report_id=rp.report_id
                      AND (c.card_id IS NULL OR EXISTS (
                          SELECT 1 FROM spine.dek_registry d
                          WHERE d.tenant_id=h.tenant_id AND d.card_id=h.card_id
                            AND d.shredded_at IS NOT NULL))
               )
        ) THEN true
        ELSE false
    END AS withheld OFFSET 0
) w
WHERE a.tenant_id=spine.current_tenant();
ALTER VIEW console.card_evidence OWNER TO spine_console_owner;
ALTER VIEW console.card_evidence SET (security_invoker=false);
ALTER VIEW console.card_evidence SET (security_barrier=true);
COMMENT ON VIEW console.card_evidence IS
    'Retained AI evidence with current ancestry shielding. Claim and prompt hash '
    'withhold together for malformed, missing, elevated, unknown-origin or '
    'shredded ancestry, including every card observed at report birth or later '
    'movement. Legacy origins remain unknown; later observations do not supply '
    'missing history. Row presence is not a grant.';

GRANT SELECT ON console.card_evidence TO spine_console_reader,spine_app;

ALTER TABLE spine.event_staging ADD COLUMN result_acceptance_id uuid;
COMMENT ON COLUMN spine.ai_runs.identity_projection_version IS
'0 retains the historical model_served/no-echo convention. 1 omits raw wire identity; the exact result association and event carry closed observation facts. No historical qualification backfill.';
COMMENT ON COLUMN spine.ai_runs.model_served IS
'Legacy identity_projection_version=0 retains 0108 meaning. Version1 deliberately omits raw untrusted wire identity; NULL in that version does not assert no observation. Read the versioned result projection.';

CREATE TABLE spine.inference_stage_results (
    tenant_id uuid NOT NULL, attempt_id uuid NOT NULL,
    acceptance_id uuid NOT NULL UNIQUE, run_id uuid NOT NULL UNIQUE,
    staging_id uuid NOT NULL UNIQUE, settlement_id uuid NOT NULL,
    dispatch_id uuid NOT NULL, request_id uuid NOT NULL,
    scope_id uuid NOT NULL, card_id uuid NOT NULL, pass_id uuid NOT NULL,
    step text NOT NULL CHECK(step='u1'),
    configuration_epoch bigint NOT NULL, authorization_epoch bigint NOT NULL,
    candidate_generation bigint NOT NULL, routing_revision bigint NOT NULL,
    literal text NOT NULL CHECK(literal IN ('understand.step_completed','understand.abstained')),
    identity_observation jsonb NOT NULL, metering jsonb NOT NULL,
    qualification_status text NOT NULL DEFAULT 'not_assessed' CHECK(qualification_status='not_assessed'),
    evidence_kind text NOT NULL DEFAULT 'fictional-unverified' CHECK(evidence_kind='fictional-unverified'),
    recorded_at timestamptz NOT NULL DEFAULT clock_timestamp(),
    assembling_xid xid8 NOT NULL, -- trigger-owned top-level birth, not an authority token
    PRIMARY KEY(tenant_id,attempt_id),
    FOREIGN KEY(tenant_id,attempt_id) REFERENCES spine.inference_attempts,
    FOREIGN KEY(settlement_id) REFERENCES spine.inference_attempt_settlements(settlement_id),
    FOREIGN KEY(dispatch_id) REFERENCES spine.inference_attempt_dispatches(dispatch_id),
    FOREIGN KEY(run_id) REFERENCES spine.ai_runs(run_id) DEFERRABLE INITIALLY DEFERRED
    -- No FK to erasable raw staging. Exact membership is checked at assembly COMMIT.
);
ALTER TABLE spine.ai_runs ADD CONSTRAINT inference_result_run_association
    FOREIGN KEY(result_acceptance_id) REFERENCES spine.inference_stage_results(acceptance_id)
    DEFERRABLE INITIALLY DEFERRED;
ALTER TABLE spine.event_staging ADD CONSTRAINT inference_result_event_association
    FOREIGN KEY(result_acceptance_id) REFERENCES spine.inference_stage_results(acceptance_id)
    DEFERRABLE INITIALLY DEFERRED;

CREATE FUNCTION spine.inference_identity_projection_valid(b jsonb) RETURNS boolean
LANGUAGE plpgsql IMMUTABLE SECURITY INVOKER SET search_path=pg_catalog AS $$
DECLARE k text; n numeric; conflicts jsonb;
BEGIN
    IF b IS NULL OR jsonb_typeof(b)<>'object' OR octet_length(b::text)>2048 THEN RETURN false; END IF;
    IF (SELECT array_agg(key ORDER BY key) FROM jsonb_object_keys(b) key) IS DISTINCT FROM ARRAY[
           'conflicting_identity_kinds','empty_identity_count','fingerprint_echo_present','identity_count',
           'identity_overflow','invalid_identity_count','model_echo_present','observation_present','raw_identity','version']
       OR b->'version' IS DISTINCT FROM '1'::jsonb OR b->>'raw_identity' IS DISTINCT FROM 'omitted' THEN RETURN false; END IF;
    FOREACH k IN ARRAY ARRAY['observation_present','model_echo_present','fingerprint_echo_present','identity_overflow'] LOOP
        IF jsonb_typeof(b->k) IS DISTINCT FROM 'boolean' THEN RETURN false; END IF;
    END LOOP;
    FOREACH k IN ARRAY ARRAY['identity_count','empty_identity_count','invalid_identity_count'] LOOP
        IF jsonb_typeof(b->k) IS DISTINCT FROM 'number' THEN RETURN false; END IF;
        n:=(b->>k)::numeric;
        IF n<>trunc(n) OR n<0 OR n>9223372036854775807 OR (k='identity_count' AND n>32) THEN RETURN false; END IF;
    END LOOP;
    conflicts:=b->'conflicting_identity_kinds';
    IF conflicts NOT IN ('[]'::jsonb,'["model"]'::jsonb,'["system_fingerprint"]'::jsonb,
                         '["model","system_fingerprint"]'::jsonb) THEN RETURN false; END IF;
    RETURN true;
END $$;

CREATE FUNCTION spine.guard_inference_result_member() RETURNS trigger
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,spine AS $$
DECLARE born xid8;
BEGIN
    IF TG_OP='DELETE' THEN
        IF TG_TABLE_NAME='event_staging' AND OLD.result_acceptance_id IS NOT NULL THEN
            SELECT assembling_xid INTO born FROM spine.inference_stage_results
              WHERE tenant_id=OLD.tenant_id AND acceptance_id=OLD.result_acceptance_id AND staging_id=OLD.staging_id;
            IF NOT FOUND OR born=pg_current_xact_id() THEN
                RAISE EXCEPTION 'Result event must survive its assembly owner';
            END IF;
        END IF;
        RETURN OLD; -- later raw cleanup remains lawful, without a raw-staging FK
    END IF;
    IF TG_OP='UPDATE' THEN
        IF NEW.result_acceptance_id IS DISTINCT FROM OLD.result_acceptance_id THEN
            RAISE EXCEPTION 'Result association cannot attach to historical members';
        END IF;
        IF TG_TABLE_NAME='event_staging' AND OLD.result_acceptance_id IS NOT NULL THEN
            IF ROW(NEW.tenant_id,NEW.staging_id,NEW.card_id,NEW.literal,NEW.payload,NEW.staging_seq,NEW.created_at)
               IS DISTINCT FROM ROW(OLD.tenant_id,OLD.staging_id,OLD.card_id,OLD.literal,OLD.payload,OLD.staging_seq,OLD.created_at) THEN
                RAISE EXCEPTION 'Result event source cannot change';
            END IF;
        END IF;
        RETURN NEW; -- actual folded updates and later lawful DELETE remain possible
    END IF;
    IF NEW.result_acceptance_id IS NOT NULL THEN
        IF NEW.tenant_id IS DISTINCT FROM spine.current_tenant()
           OR spine.case_source_fence_mode(NEW.tenant_id) IS DISTINCT FROM 'admission'
           OR current_setting('transaction_isolation')<>'read committed' THEN
            RAISE EXCEPTION 'Result member requires owned admission';
        END IF;
    END IF;
    RETURN NEW;
END $$;


CREATE FUNCTION spine.check_fictional_result_sources(a spine.inference_attempts) RETURNS void
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,spine AS $$
DECLARE b jsonb; source_report_ids uuid[]; source_card_ids uuid[]; source_receipt_ids uuid[]; source_dek_ids uuid[]; item jsonb;
        r record; v spine.case_security_source_versions;
        source_kind_name text; source_identity uuid; old_revision bigint;
BEGIN
    -- Metadata only. Admission X orders the actual source writers. No raw/key
    -- bytes are returned; report edits and comparison availability are not bans.
    SELECT basis INTO b FROM spine.understanding_passes
      WHERE tenant_id=a.tenant_id AND card_id=a.card_id AND pass_id=a.pass_id;
    SELECT array_agg((value->>0)::uuid) INTO source_report_ids FROM jsonb_array_elements(b->'reports');
    SELECT array_agg((value->>0)::uuid) INTO source_receipt_ids FROM jsonb_array_elements(b->'receipts');
    IF coalesce(cardinality(source_report_ids),0) NOT BETWEEN 1 AND 512 THEN
        RAISE EXCEPTION 'Result source inventory unavailable'; END IF;
    IF (SELECT count(*) FROM spine.report_card_ancestry
        WHERE tenant_id=a.tenant_id AND report_id=ANY(source_report_ids))>4096 THEN
        RAISE EXCEPTION 'Result ancestry inventory unavailable'; END IF;
    SELECT array_agg(DISTINCT card) INTO source_card_ids FROM (
      SELECT (value#>>'{}')::uuid AS card FROM jsonb_array_elements(b->'cards')
      UNION SELECT card_id FROM spine.report_card_ancestry WHERE tenant_id=a.tenant_id AND report_id=ANY(source_report_ids)
      UNION SELECT card_id FROM spine.reports WHERE tenant_id=a.tenant_id AND report_id=ANY(source_report_ids)
    ) all_cards;
    IF cardinality(source_card_ids)>512 OR EXISTS(SELECT 1 FROM unnest(source_card_ids) c
      WHERE NOT EXISTS(SELECT 1 FROM spine.cards WHERE tenant_id=a.tenant_id AND card_id=c)) THEN
        RAISE EXCEPTION 'Result ancestor inventory unavailable'; END IF;
    FOR item IN SELECT value FROM jsonb_array_elements(b->'reports') LOOP
        SELECT report_id,card_id,origin_card_id,intake_receipt_id INTO r
          FROM spine.reports WHERE tenant_id=a.tenant_id AND report_id=(item->>0)::uuid;
        IF NOT FOUND OR r.origin_card_id IS DISTINCT FROM (item->>1)::uuid
           OR r.intake_receipt_id IS DISTINCT FROM (item->>2)::uuid
           OR NOT EXISTS(SELECT 1 FROM spine.report_card_ancestry WHERE tenant_id=a.tenant_id
                         AND report_id=r.report_id AND card_id=r.card_id) THEN
            RAISE EXCEPTION 'Result report source unavailable'; END IF;
    END LOOP;
    IF EXISTS(SELECT 1 FROM jsonb_array_elements(b->'ancestry') entry
       WHERE NOT EXISTS(SELECT 1 FROM spine.report_card_ancestry WHERE tenant_id=a.tenant_id
                        AND report_id=(entry->>0)::uuid AND card_id=(entry->>1)::uuid))
       OR EXISTS(SELECT 1 FROM jsonb_array_elements(b->'receipts') entry
       WHERE NOT EXISTS(SELECT 1 FROM spine.intake_receipts WHERE tenant_id=a.tenant_id
           AND receipt_id=(entry->>0)::uuid AND report_id=(entry->>1)::uuid AND original_card_id=(entry->>2)::uuid)) THEN
        RAISE EXCEPTION 'Result source relationship unavailable'; END IF;
    SELECT array_agg(dek_id) INTO source_dek_ids FROM spine.dek_registry WHERE tenant_id=a.tenant_id
        AND (card_id=ANY(source_card_ids) OR dek_id IN (SELECT (value->>0)::uuid FROM jsonb_array_elements(b->'deks')));
    IF coalesce(cardinality(source_dek_ids),0)=0 OR cardinality(source_report_ids)+cardinality(source_card_ids)
         +coalesce(cardinality(source_receipt_ids),0)+cardinality(source_dek_ids)>512
       OR EXISTS(SELECT 1 FROM unnest(source_card_ids) c WHERE NOT EXISTS(SELECT 1 FROM spine.dek_registry
                  WHERE tenant_id=a.tenant_id AND card_id=c)) THEN
        RAISE EXCEPTION 'Result protection inventory unavailable'; END IF;
    FOR item IN SELECT value FROM jsonb_array_elements(b->'deks') LOOP
        IF NOT EXISTS(SELECT 1 FROM spine.dek_registry WHERE tenant_id=a.tenant_id
           AND dek_id=(item->>0)::uuid AND card_id=(item->>1)::uuid) THEN
            RAISE EXCEPTION 'Result captured protection unavailable'; END IF;
    END LOOP;
    -- Projection, not SELECT *: wrapped key material never enters this function.
    IF EXISTS(SELECT 1 FROM spine.dek_registry WHERE tenant_id=a.tenant_id AND dek_id=ANY(source_dek_ids)
              AND (card_id IS NULL OR NOT(card_id=ANY(source_card_ids)) OR shredded_at IS NOT NULL
                   OR hold_scoped_rewrap IS DISTINCT FROM false OR (octet_length(wrapped_dek)>0) IS NOT TRUE)) THEN
        RAISE EXCEPTION 'Result protection unavailable'; END IF;
    FOR source_kind_name,source_identity IN
        SELECT 'report',unnest(source_report_ids) UNION ALL SELECT 'receipt',unnest(source_receipt_ids)
        UNION ALL SELECT 'card',unnest(source_card_ids) UNION ALL SELECT 'dek',unnest(source_dek_ids)
    LOOP
        SELECT * INTO v FROM spine.case_security_source_versions WHERE tenant_id=a.tenant_id
            AND source_kind=source_kind_name AND source_id=source_identity;
        IF NOT FOUND OR NOT v.live THEN RAISE EXCEPTION 'Result source witness unavailable'; END IF;
        SELECT (value->>2)::bigint INTO old_revision FROM jsonb_array_elements(b->'versions')
            WHERE value->>0=source_kind_name AND value->>1=source_identity::text;
        IF (source_kind_name='dek' AND (old_revision IS NULL OR old_revision<>v.revision))
           OR (old_revision IS NOT NULL AND old_revision>v.revision) THEN
            RAISE EXCEPTION 'Result protection history unavailable'; END IF;
    END LOOP;
END $$;

CREATE FUNCTION spine.check_inference_result_members(x spine.inference_stage_results) RETURNS void
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,spine AS $$
DECLARE a spine.inference_attempts; s spine.inference_attempt_settlements;
        r spine.ai_runs; e spine.event_staging; d spine.inference_attempt_dispatches;
        expected jsonb; refs jsonb; registered jsonb; k text; n numeric;
BEGIN
    a:=spine.lock_fictional_attempt(x.tenant_id,x.attempt_id,true);
    IF ROW(x.scope_id,x.card_id,x.pass_id,x.step,x.configuration_epoch,x.authorization_epoch,
           x.candidate_generation,x.routing_revision) IS DISTINCT FROM
       ROW(a.scope_id,a.card_id,a.pass_id,a.step,a.configuration_epoch,a.authorization_epoch,
           a.candidate_generation,a.routing_revision) OR a.step<>'u1' OR cardinality(a.dependency_run_ids)<>0 THEN
        RAISE EXCEPTION 'Fictional result binding differs';
    END IF;
    SELECT * INTO s FROM spine.inference_attempt_settlements WHERE tenant_id=x.tenant_id AND attempt_id=x.attempt_id;
    IF NOT FOUND OR s.settlement_id IS DISTINCT FROM x.settlement_id OR s.facts->>'outcome' NOT IN ('completed_valid','model_declined_valid')
       OR s.facts->'refusal_signals'<>'[]'::jsonb OR s.facts->'terminal_seen'<>'true'::jsonb
       OR s.facts->'error_code'<>'null'::jsonb THEN RAISE EXCEPTION 'Result lacks a usable observed settlement'; END IF;
    SELECT * INTO d FROM spine.inference_attempt_dispatches WHERE tenant_id=x.tenant_id AND attempt_id=x.attempt_id;
    IF NOT FOUND OR ROW(d.dispatch_id,d.request_id) IS DISTINCT FROM ROW(x.dispatch_id,x.request_id)
       OR NOT EXISTS(SELECT 1 FROM spine.inference_attempt_dispatch_phases
                     WHERE tenant_id=x.tenant_id AND attempt_id=x.attempt_id AND phase='before_request') THEN
        RAISE EXCEPTION 'Result lacks its original dispatch';
    END IF;
    IF spine.inference_identity_projection_valid(x.identity_observation) IS NOT TRUE THEN
        RAISE EXCEPTION 'Fictional result identity observations are insufficient'; END IF;
    IF x.identity_observation->'observation_present'<>'true'::jsonb
       OR x.identity_observation->'model_echo_present'<>'true'::jsonb
       OR (x.identity_observation->>'identity_count')::numeric<1
       OR x.identity_observation->'identity_overflow'<>'false'::jsonb
       OR x.identity_observation->'invalid_identity_count'<>'0'::jsonb
       OR x.identity_observation->'conflicting_identity_kinds'<>'[]'::jsonb THEN
        RAISE EXCEPTION 'Fictional result identity observations are insufficient';
    END IF;
    IF jsonb_typeof(x.metering) IS DISTINCT FROM 'object' THEN RAISE EXCEPTION 'Result metering shape differs'; END IF;
    IF (SELECT array_agg(key ORDER BY key) FROM jsonb_object_keys(x.metering) key)
       IS DISTINCT FROM ARRAY['latency_ms','tokens_estimated','tokens_in','tokens_in_source','tokens_out','tokens_out_source'] THEN
        RAISE EXCEPTION 'Result metering shape differs';
    END IF;
    FOREACH k IN ARRAY ARRAY['tokens_in','tokens_out','latency_ms'] LOOP
        IF jsonb_typeof(x.metering->k) IS DISTINCT FROM 'number' THEN RAISE EXCEPTION 'Result metering is missing'; END IF;
        n:=(x.metering->>k)::numeric;
        IF n<>trunc(n) OR n<0 OR n>9223372036854775807 THEN RAISE EXCEPTION 'Result metering is out of range'; END IF;
    END LOOP;
    FOREACH k IN ARRAY ARRAY['tokens_in','tokens_out'] LOOP
        IF jsonb_typeof(x.metering->(k||'_source')) IS DISTINCT FROM 'string'
           OR x.metering->>(k||'_source') NOT IN ('reported','estimated')
           OR (s.facts->k<>'null'::jsonb AND
               (x.metering->k IS DISTINCT FROM s.facts->k OR x.metering->>(k||'_source')<>s.facts->>(k||'_source')))
           OR (s.facts->k='null'::jsonb AND x.metering->>(k||'_source')<>'estimated') THEN
            RAISE EXCEPTION 'Result metering rewrites the observed counterpart';
        END IF;
    END LOOP;
    IF x.metering->'latency_ms' IS DISTINCT FROM s.facts->'latency_ms'
       OR x.metering->'tokens_estimated' IS DISTINCT FROM to_jsonb(
            x.metering->>'tokens_in_source'='estimated' OR x.metering->>'tokens_out_source'='estimated') THEN
        RAISE EXCEPTION 'Result metering provenance differs';
    END IF;
    SELECT convert_from(manifest_bytes,'UTF8')::jsonb->'body' INTO registered
      FROM spine.inference_configurations WHERE scope_id=a.scope_id AND configuration_id=a.configuration_id;
    IF NOT FOUND THEN RAISE EXCEPTION 'Result registered model is unavailable'; END IF;
    SELECT * INTO r FROM spine.ai_runs WHERE run_id=x.run_id;
    IF NOT FOUND OR ROW(r.tenant_id,r.card_id,r.understanding_pass_id,r.step,r.result_acceptance_id)
       IS DISTINCT FROM ROW(x.tenant_id,x.card_id,x.pass_id,x.step,x.acceptance_id)
       OR r.identity_projection_version<>1 OR r.model_served IS NOT NULL
       OR to_jsonb(r.tokens_in) IS DISTINCT FROM x.metering->'tokens_in'
       OR to_jsonb(r.tokens_out) IS DISTINCT FROM x.metering->'tokens_out'
       OR to_jsonb(r.latency_ms) IS DISTINCT FROM x.metering->'latency_ms'
       OR to_jsonb(r.tokens_estimated) IS DISTINCT FROM x.metering->'tokens_estimated'
       OR r.provider IS DISTINCT FROM a.provider
       OR r.model_id IS DISTINCT FROM registered->>'requested_model_id'
       OR r.model_version IS DISTINCT FROM registered->>'requested_model_version' THEN RAISE EXCEPTION 'Result run differs'; END IF;
    SELECT jsonb_agg('report:'||(item->>0) ORDER BY ord) INTO refs FROM spine.understanding_passes p,
        jsonb_array_elements(p.basis->'reports') WITH ORDINALITY v(item,ord)
        WHERE p.tenant_id=x.tenant_id AND p.card_id=x.card_id AND p.pass_id=x.pass_id;
    IF r.source_refs IS DISTINCT FROM refs OR r.input_refs IS DISTINCT FROM refs THEN
        RAISE EXCEPTION 'Result run source references differ';
    END IF;
    IF x.literal IS DISTINCT FROM (CASE WHEN s.facts->>'outcome'='model_declined_valid'
         THEN 'understand.abstained' ELSE 'understand.step_completed' END)
       OR (x.literal='understand.abstained' AND (r.output->>'abstained' IS DISTINCT FROM 'true'
                                               OR r.output->>'cause' IS DISTINCT FROM 'low_confidence'))
       OR (x.literal='understand.step_completed' AND r.output->>'abstained'='true') THEN
        RAISE EXCEPTION 'Result literal or disposition differs';
    END IF;
    SELECT * INTO e FROM spine.event_staging WHERE tenant_id=x.tenant_id AND staging_id=x.staging_id;
    expected:=jsonb_build_object('step',r.step,'ai_run_id',r.run_id::text,
        'model',jsonb_build_object('id',r.model_id,'version',r.model_version),
        'model_requested',r.model_id,'model_served',NULL,
        '_actor',jsonb_build_object('type','ai_run','ref',r.run_id::text),
        'identity_projection_version',1,'model_observation',x.identity_observation,
        'result_acceptance_id',x.acceptance_id::text);
    IF x.literal='understand.abstained' THEN expected:=expected||jsonb_build_object('cause',r.output->>'cause'); END IF;
    IF e.staging_id IS NULL OR e.card_id IS DISTINCT FROM x.card_id OR e.literal IS DISTINCT FROM x.literal
       OR e.result_acceptance_id IS DISTINCT FROM x.acceptance_id OR e.payload IS DISTINCT FROM expected THEN
        RAISE EXCEPTION 'Result event differs';
    END IF;
    PERFORM spine.check_fictional_result_sources(a);
    PERFORM spine.assert_fictional_attempt_time(a);
END $$;

CREATE FUNCTION spine.store_fictional_stage_result(t uuid,i uuid,s uuid,d uuid,q uuid,
    a uuid,r uuid,e uuid,l text,ident jsonb,meter jsonb) RETURNS spine.inference_stage_results
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,spine AS $$
DECLARE attempt spine.inference_attempts; x spine.inference_stage_results;
BEGIN
    IF a IS NULL OR r IS NULL OR e IS NULL THEN RAISE EXCEPTION 'Result identity is missing'; END IF;
    attempt:=spine.lock_fictional_attempt(t,i,true);
    x.tenant_id:=t;x.attempt_id:=i;x.acceptance_id:=a;x.run_id:=r;x.staging_id:=e;x.settlement_id:=s;
    x.dispatch_id:=d;x.request_id:=q;x.scope_id:=attempt.scope_id;x.card_id:=attempt.card_id;
    x.pass_id:=attempt.pass_id;x.step:=attempt.step;x.configuration_epoch:=attempt.configuration_epoch;
    x.authorization_epoch:=attempt.authorization_epoch;x.candidate_generation:=attempt.candidate_generation;
    x.routing_revision:=attempt.routing_revision;x.literal:=l;x.identity_observation:=ident;x.metering:=meter;
    PERFORM spine.check_inference_result_members(x);
    INSERT INTO spine.inference_stage_results(tenant_id,attempt_id,acceptance_id,run_id,staging_id,settlement_id,
        dispatch_id,request_id,scope_id,card_id,pass_id,step,configuration_epoch,authorization_epoch,
        candidate_generation,routing_revision,literal,identity_observation,metering)
        VALUES(t,i,a,r,e,s,d,q,x.scope_id,x.card_id,x.pass_id,x.step,x.configuration_epoch,x.authorization_epoch,
               x.candidate_generation,x.routing_revision,l,ident,meter) RETURNING * INTO x;
    RETURN x;
END $$;

CREATE FUNCTION spine.require_inference_result_complete() RETURNS trigger
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,spine AS $$
DECLARE identity uuid; x spine.inference_stage_results;
BEGIN
    IF TG_TABLE_NAME='inference_stage_results' THEN identity:=NEW.acceptance_id;
    ELSE identity:=NEW.result_acceptance_id; END IF;
    IF TG_TABLE_NAME='event_staging' THEN
        -- AFTER actual unique arbitration, with a fresh statement at RC. A
        -- deleted raw row cannot lend its retained identity to an untagged act.
        SELECT * INTO x FROM spine.inference_stage_results
          WHERE tenant_id=NEW.tenant_id AND staging_id=NEW.staging_id;
        IF FOUND AND NEW.result_acceptance_id IS DISTINCT FROM x.acceptance_id THEN
            RAISE EXCEPTION 'A retained result staging identity cannot be reused';
        END IF;
    END IF;
    IF identity IS NULL OR TG_OP='UPDATE' THEN RETURN NULL; END IF;
    SELECT * INTO x FROM spine.inference_stage_results WHERE acceptance_id=identity;
    IF NOT FOUND THEN RAISE EXCEPTION 'Result member has no reciprocal association'; END IF;
    IF x.assembling_xid IS DISTINCT FROM pg_current_xact_id() THEN
        RAISE EXCEPTION 'Result members require the same assembly owner';
    END IF;
    IF TG_TABLE_NAME='ai_runs' THEN
        IF NEW.run_id IS DISTINCT FROM x.run_id THEN RAISE EXCEPTION 'Result run reverse membership differs'; END IF;
    ELSIF TG_TABLE_NAME='event_staging' THEN
        IF NEW.staging_id IS DISTINCT FROM x.staging_id THEN RAISE EXCEPTION 'Result event reverse membership differs'; END IF;
    END IF;
    PERFORM spine.check_inference_result_members(x);
    RETURN NULL;
END $$;

CREATE FUNCTION spine.set_inference_result_birth() RETURNS trigger
LANGUAGE plpgsql SECURITY INVOKER SET search_path=pg_catalog AS $$
BEGIN
    NEW.assembling_xid:=pg_current_xact_id();
    RETURN NEW;
END $$;
CREATE TRIGGER inference_result_birth BEFORE INSERT ON spine.inference_stage_results
    FOR EACH ROW EXECUTE FUNCTION spine.set_inference_result_birth();
ALTER TABLE spine.inference_stage_results ENABLE ALWAYS TRIGGER inference_result_birth;
CREATE TRIGGER inference_result_history BEFORE INSERT OR UPDATE OR DELETE ON spine.inference_stage_results
    FOR EACH ROW EXECUTE FUNCTION spine.guard_inference_attempt_history();
CREATE TRIGGER inference_result_no_truncate BEFORE TRUNCATE ON spine.inference_stage_results
    FOR EACH STATEMENT EXECUTE FUNCTION spine.forbid_release_mutation();
ALTER TABLE spine.inference_stage_results ENABLE ALWAYS TRIGGER inference_result_history;
ALTER TABLE spine.inference_stage_results ENABLE ALWAYS TRIGGER inference_result_no_truncate;
ALTER TABLE spine.inference_stage_results ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.inference_stage_results FORCE ROW LEVEL SECURITY;
CREATE POLICY inference_result_tenant ON spine.inference_stage_results
    USING(tenant_id=spine.current_tenant()) WITH CHECK(tenant_id=spine.current_tenant());
DO $$ DECLARE n text; BEGIN
    FOREACH n IN ARRAY ARRAY['ai_runs','event_staging'] LOOP
        EXECUTE format('CREATE TRIGGER inference_result_member BEFORE INSERT OR UPDATE OR DELETE ON spine.%I '
                       'FOR EACH ROW EXECUTE FUNCTION spine.guard_inference_result_member()',n);
        EXECUTE format('ALTER TABLE spine.%I ENABLE ALWAYS TRIGGER inference_result_member',n);
    END LOOP;
    FOREACH n IN ARRAY ARRAY['ai_runs','event_staging','inference_stage_results'] LOOP
        EXECUTE format('CREATE CONSTRAINT TRIGGER inference_result_complete AFTER INSERT OR UPDATE ON spine.%I '
                       'DEFERRABLE INITIALLY DEFERRED FOR EACH ROW EXECUTE FUNCTION spine.require_inference_result_complete()',n);
        EXECUTE format('ALTER TABLE spine.%I ENABLE ALWAYS TRIGGER inference_result_complete',n);
    END LOOP;
END $$;
REVOKE ALL ON spine.inference_stage_results FROM PUBLIC,spine_app;
REVOKE ALL ON FUNCTION spine.inference_identity_projection_valid(jsonb),spine.guard_inference_result_member(),
    spine.check_fictional_result_sources(spine.inference_attempts),
    spine.check_inference_result_members(spine.inference_stage_results),
    spine.store_fictional_stage_result(uuid,uuid,uuid,uuid,uuid,uuid,uuid,uuid,text,jsonb,jsonb),
    spine.require_inference_result_complete(),spine.set_inference_result_birth() FROM PUBLIC,spine_app;
COMMIT;
