\set ON_ERROR_STOP on
-- Separate SQL-only fictional instrument. No Python tenancy/auth/API claim.
-- Apply the exact selected real schemas first. Never disable their triggers.
SET statement_timeout='15s';
SET lock_timeout='3s';
BEGIN;
CREATE SCHEMA case_sql_test;
CREATE ROLE case_sql_writer NOLOGIN NOSUPERUSER NOBYPASSRLS NOINHERIT NOCREATEDB NOCREATEROLE NOREPLICATION;
CREATE ROLE case_sql_reader NOLOGIN NOSUPERUSER NOBYPASSRLS NOINHERIT NOCREATEDB NOCREATEROLE NOREPLICATION;
CREATE FUNCTION case_sql_test.id(n integer) RETURNS uuid LANGUAGE sql IMMUTABLE AS $$
    SELECT ('ca5e0000-0000-0000-0000-'||lpad(n::text,12,'0'))::uuid
$$;
CREATE FUNCTION case_sql_test.context(t uuid) RETURNS void LANGUAGE plpgsql AS $$
BEGIN
    PERFORM set_config('app.tenant_id',t::text,true);
    PERFORM set_config('app.tenant_transaction',gen_random_uuid()::text,true);
    PERFORM set_config('app.case_source_fence','',true);
END $$;
CREATE FUNCTION case_sql_test.assert_true(ok boolean,label text) RETURNS void LANGUAGE plpgsql AS $$
BEGIN
    IF ok IS DISTINCT FROM true THEN RAISE EXCEPTION 'SQL ASSERTION FAILED: %',label; END IF;
END $$;
CREATE FUNCTION case_sql_test.expect_error(command text,expected_state text,expected_message text)
RETURNS void LANGUAGE plpgsql AS $$
DECLARE observed_state text; observed_message text; refused boolean:=false;
BEGIN
    BEGIN
        EXECUTE command;
    EXCEPTION WHEN OTHERS THEN
        GET STACKED DIAGNOSTICS observed_state=RETURNED_SQLSTATE,observed_message=MESSAGE_TEXT;
        IF observed_state IS DISTINCT FROM expected_state
           OR observed_message IS DISTINCT FROM expected_message THEN
            RAISE EXCEPTION 'Wrong refusal: expected % / %, got % / %',
                expected_state,expected_message,observed_state,observed_message;
        END IF;
        refused:=true;
    END;
    -- Outside the caught block: an unexpected success cannot count as refusal.
    IF NOT refused THEN RAISE EXCEPTION 'Expected SQL refusal did not occur: %',command; END IF;
END $$;
REVOKE ALL ON SCHEMA case_sql_test FROM PUBLIC;
REVOKE ALL ON ALL FUNCTIONS IN SCHEMA case_sql_test FROM PUBLIC,spine_app;
GRANT USAGE ON SCHEMA case_sql_test,spine TO case_sql_writer,case_sql_reader;
GRANT EXECUTE ON ALL FUNCTIONS IN SCHEMA case_sql_test TO case_sql_writer,case_sql_reader;
GRANT EXECUTE ON FUNCTION spine.current_tenant(),spine.case_source_fence_mode(uuid),
    spine.enter_case_source_write(uuid),spine.enter_case_security_admission(uuid)
    TO case_sql_writer,case_sql_reader;
GRANT SELECT,UPDATE(tenant_id) ON spine.case_security_fences TO case_sql_writer,case_sql_reader;
GRANT SELECT ON spine.tenants TO case_sql_writer,case_sql_reader;
-- Deliberately separate structural SQL writer, not the future metadata API role.
GRANT SELECT,INSERT,UPDATE,DELETE ON spine.cards,spine.reports,spine.dek_registry TO case_sql_writer;
GRANT SELECT,INSERT ON spine.report_identity_reservations,spine.report_card_ancestry TO case_sql_writer;
GRANT SELECT,INSERT,UPDATE ON spine.intake_receipts TO case_sql_writer;
GRANT SELECT,INSERT,UPDATE,DELETE ON spine.intake_overflow TO case_sql_writer;
GRANT SELECT ON spine.staging_quarantine,spine.intake_ground_revisions,spine.emergency_engagements TO case_sql_writer;
GRANT USAGE ON SCHEMA console TO case_sql_writer;
GRANT SELECT ON console.receipt_card_subjects TO case_sql_writer;
GRANT SELECT ON spine.case_security_source_versions TO case_sql_writer,case_sql_reader;
GRANT SELECT ON spine.case_security_config_heads,spine.case_security_configs,spine.case_security_seats,
    spine.case_security_jurisdictions,spine.case_security_assessments,
    spine.case_security_assessment_sources,spine.case_security_assessment_implicated_seats TO case_sql_reader;
-- No source-witness INSERT/UPDATE, no trigger-owner membership or EXECUTE grant,
-- no configuration publication, no issuer grant, and no production role implied.
COMMIT;

BEGIN;
SELECT case_sql_test.context(case_sql_test.id(1));
INSERT INTO spine.tenants(tenant_id,slug,display_name,synthetic)
VALUES(case_sql_test.id(1),'case-sql-a','Fictional SQL campus A',true);
INSERT INTO spine.case_security_fences VALUES(case_sql_test.id(1));
INSERT INTO spine.cards(tenant_id,card_id) VALUES(case_sql_test.id(1),case_sql_test.id(11));
INSERT INTO spine.dek_registry(tenant_id,dek_id,person_ref,data_class,card_id,wrapped_dek,salt_commitment)
VALUES(case_sql_test.id(1),case_sql_test.id(51),'fictional-member','report_content',case_sql_test.id(11),
       decode('11','hex'),decode(repeat('22',32),'hex'));
INSERT INTO spine.releases(release_id,kind,ratified_by,ratified_at,note)
VALUES('case-sql-foreign-graph/v0','graph','fictional-unqualified-publisher','2026-09-19','Fictional schema test only');
INSERT INTO spine.graph_releases(tenant_id,release_id,ontology_release,compiled_from)
SELECT case_sql_test.id(1),r,'synthetic-campus-ontology/v0','{"fixture":"SQL-only, unqualified"}'::jsonb
FROM unnest(ARRAY['meridian-ridge-graph/v0','case-sql-foreign-graph/v0']) AS r;
INSERT INTO spine.graph_nodes(tenant_id,release_id,ontology_release,node_id,node_type,label,epistemic_class,provenance)
SELECT case_sql_test.id(1),r,'synthetic-campus-ontology/v0',n,k,'Fictional SQL node','asserted_fact',
       '{"fixture":"SQL-only, unqualified"}'::jsonb
FROM unnest(ARRAY['meridian-ridge-graph/v0','case-sql-foreign-graph/v0']) AS r
CROSS JOIN (VALUES('sql-campus','campus'),('sql-officer','duty_seat'),('sql-backup','duty_seat'),
                  ('sql-later','duty_seat')) AS nodes(n,k);
INSERT INTO spine.operators(tenant_id,operator_id,handle,display_name,password_hash)
SELECT case_sql_test.id(1),case_sql_test.id(i),'sql-operator-'||i,'Fictional SQL operator',crypt('fictional-only',gen_salt('bf'))
FROM unnest(ARRAY[201,202,203]) AS i;
INSERT INTO spine.members(tenant_id,member_id,identity_namespace,subject,handle,display_name)
VALUES(case_sql_test.id(1),case_sql_test.id(61),'synthetic-local','fictional-sql-subject','fictional-sql-member','Fictional SQL member');
INSERT INTO spine.member_sessions(tenant_id,session_id,member_id,token_digest,expires_at)
VALUES(case_sql_test.id(1),case_sql_test.id(71),case_sql_test.id(61),decode(repeat('33',32),'hex'),clock_timestamp()+interval '1 hour');
-- Direct SQL metadata seeds exercise actual schema constraints only. They are
-- not a call of the Python opening/responsibility producers or a proof digest.
INSERT INTO spine.appeals(tenant_id,appeal_id,opened_by,concerns)
VALUES(case_sql_test.id(1),case_sql_test.id(81),case_sql_test.id(61)::text,
       '{"concern_ref":"fictional:sql-unvalidated","reference_validation":"not_evaluated"}');
INSERT INTO spine.event_staging(tenant_id,staging_id,card_id,literal,payload)
SELECT tenant_id,case_sql_test.id(91),NULL,'appeal.opened',jsonb_build_object(
    'appeal_id',appeal_id::text,'by',opened_by,'_actor',jsonb_build_object('type','human','ref',opened_by),
    'concerns',concerns,'scope',jsonb_build_object('appeal_id',appeal_id::text),
    'responsibility',jsonb_build_object('version',1,'kind','opened','expected_revisions',jsonb_build_object('answer',0),
      'duties',jsonb_build_object('answer',jsonb_build_object('owner_operator_id',NULL,'clock_policy_ref',NULL,
         'due_at',NULL,'route_policy_ref',NULL)),'recorded_by_operator_id',NULL))
FROM spine.appeals WHERE tenant_id=case_sql_test.id(1) AND appeal_id=case_sql_test.id(81);
INSERT INTO spine.appeal_responsibility_revisions(tenant_id,appeal_id,duty_kind,revision,waiting_since,
    origin_staging_id,revision_staging_id,revision_source_digest,phase)
SELECT tenant_id,appeal_id,'answer',1,created_at,case_sql_test.id(91),case_sql_test.id(91),
       digest('Fictional SQL-only correlation marker, not Python producer evidence','sha256'),'awaiting_action'
FROM spine.appeals WHERE tenant_id=case_sql_test.id(1) AND appeal_id=case_sql_test.id(81);
INSERT INTO spine.member_appeal_openings(tenant_id,member_id,request_id,appeal_id,opening_session_id,
    opening_staging_id,created_at,concern_ref,target_kind)
SELECT tenant_id,case_sql_test.id(61),case_sql_test.id(101),appeal_id,case_sql_test.id(71),case_sql_test.id(91),
       created_at,'fictional:sql-unvalidated','unanchored'
FROM spine.appeals WHERE tenant_id=case_sql_test.id(1) AND appeal_id=case_sql_test.id(81);
INSERT INTO spine.case_security_config_heads VALUES(case_sql_test.id(1),0);
INSERT INTO spine.case_security_configs(tenant_id,revision,graph_release_id,valid_from,valid_until,route_policy_ref)
VALUES(case_sql_test.id(1),1,'meridian-ridge-graph/v0',clock_timestamp()-interval '1 hour',
       clock_timestamp()+interval '1 day','fictional:unqualified-route-policy');
INSERT INTO spine.case_security_seats(tenant_id,config_revision,graph_release_id,operator_id,seat_node_id,
    scope_node_id,capacity,backup_for_operator_id)
VALUES(case_sql_test.id(1),1,'meridian-ridge-graph/v0',case_sql_test.id(201),'sql-officer','sql-campus','shield_officer',NULL),
      (case_sql_test.id(1),1,'meridian-ridge-graph/v0',case_sql_test.id(202),'sql-backup','sql-campus','shield_backup',case_sql_test.id(201));
INSERT INTO spine.case_security_jurisdictions(tenant_id,config_revision,graph_release_id,appeal_id,scope_node_id)
VALUES(case_sql_test.id(1),1,'meridian-ridge-graph/v0',case_sql_test.id(81),'sql-campus');
UPDATE spine.case_security_config_heads SET revision=1 WHERE tenant_id=case_sql_test.id(1);
COMMIT;

BEGIN;
SELECT case_sql_test.context(case_sql_test.id(2));
INSERT INTO spine.tenants(tenant_id,slug,display_name,synthetic)
VALUES(case_sql_test.id(2),'case-sql-b','Fictional SQL campus B',true);
INSERT INTO spine.case_security_fences VALUES(case_sql_test.id(2));
INSERT INTO spine.cards(tenant_id,card_id) VALUES(case_sql_test.id(2),case_sql_test.id(12));
INSERT INTO spine.case_security_config_heads VALUES(case_sql_test.id(2),0);
COMMIT;
BEGIN;
SELECT case_sql_test.context(case_sql_test.id(3));
INSERT INTO spine.tenants(tenant_id,slug,display_name,synthetic)
VALUES(case_sql_test.id(3),'case-sql-nonsynthetic','Fictional negative-boundary tenant',false);
INSERT INTO spine.case_security_fences VALUES(case_sql_test.id(3));
INSERT INTO spine.cards(tenant_id,card_id) VALUES(case_sql_test.id(3),case_sql_test.id(13));
COMMIT;
