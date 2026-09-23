-- Actual pre-terminal installation fixture. Apply AFTER acceptance144 and BEFORE
-- terminal schema. No guard is disabled; every registry/pass/attempt/settlement
-- write takes its actual predecessor path. No provider traffic or qualification
-- authenticity is claimed: manifests, metadata and terminal facts below are
-- explicit synthetic SQL inputs, evidence_kind remains fictional-unverified.
-- SQL-only cooperating transaction declarations: each BEGIN seats a fresh LOCAL
-- nonce and tenant, then takes the unchanged actual SQL admission lock. This
-- does not invoke or prove Python tenant_transaction registry ownership.
BEGIN;
SET LOCAL app.tenant_id='ee000000-0000-4000-8000-000000000001';
SELECT set_config('app.tenant_transaction',gen_random_uuid()::text,true);
INSERT INTO spine.tenants(tenant_id,slug,display_name,synthetic) VALUES
 ('ee000000-0000-4000-8000-000000000001','capture-effective-legacy','Fictional accounting upgrade fixture',true);
INSERT INTO spine.case_security_fences(tenant_id) VALUES(spine.current_tenant());
SELECT spine.enter_case_security_admission(spine.current_tenant());
INSERT INTO spine.inference_qualification_scopes(scope_id,tenant_id,issuer_role) VALUES
 ('ee000000-0000-4000-8000-000000000002',spine.current_tenant(),'qual_fixture_issuer');
INSERT INTO spine.inference_attempt_scopes VALUES
 ('ee000000-0000-4000-8000-000000000002','attempt_fixture_runner');
INSERT INTO spine.ai_model_routing(step,rank,provider,model_id,model_version,authority,cite,ratified_at)
 VALUES('u1',0,'anthropic','fictional-effective-legacy','fictional-v1','FOUNDER_RATIFIED','FIXTURE 2026-09-20','2199-01-01');
CREATE TABLE spine.effective_legacy_fixture(kind text PRIMARY KEY,tenant_id uuid NOT NULL,
 card_id uuid NOT NULL,attempt_id uuid NOT NULL,settlement_id uuid,snapshot jsonb);
REVOKE ALL ON spine.effective_legacy_fixture FROM PUBLIC,spine_app;
GRANT SELECT ON spine.effective_legacy_fixture TO attempt_fixture_runner;
COMMIT;

SET SESSION AUTHORIZATION qual_fixture_issuer;
BEGIN;
SET LOCAL app.tenant_id='ee000000-0000-4000-8000-000000000001';
SELECT set_config('app.tenant_transaction',gen_random_uuid()::text,true);
SELECT spine.enter_case_security_admission(spine.current_tenant());
INSERT INTO spine.inference_configurations(scope_id,configuration_id,stage,routing_id,manifest_bytes)
 SELECT 'ee000000-0000-4000-8000-000000000002','ee000000-0000-4000-8000-000000000003','u1',routing_id,
 convert_to('{"body":{"capability_profile":{"name":"fictional-capability","sha256":"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa","version":"fixture-v1"},"egress_region":"fictional-region","evaluated_model_id":null,"evaluated_model_version":null,"execution_boundary":"cloud","identity_evidence":null,"inputs_leave_controlled_boundary":true,"manifest_id":"ee000000-0000-4000-8000-000000000005","policy":{"name":"fictional-policy","sha256":"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa","version":"fixture-v1"},"provider_retention":{"name":"fictional-retention","sha256":"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa","version":"fixture-v1"},"requested_model_id":"fictional-effective-legacy","requested_model_version":"fictional-v1","requested_provider":"anthropic","runtime_id":null,"runtime_version":null,"scope":{"execution_policy":{"name":"fictional-policy","sha256":"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa","version":"fixture-v1"},"plan":"single","prompt":{"name":"fictional-prompt","sha256":"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa","version":"fixture-v1"},"schema":{"name":"fictional-schema","sha256":"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa","version":"fixture-v1"},"settings":{"first_progress_seconds":6,"hard_timeout_seconds":30,"host":"api.anthropic.com","include_usage":null,"path":"/v1/messages","port":443,"reasoning_effort":null,"stream":true,"tls":true,"token_limit":64,"token_limit_field":"max_tokens","wire":"anthropic"},"stage":"u1"},"version":1},"format":"inference-backend-candidate/v1","provenance":"application-recorded"}','UTF8')
 FROM spine.ai_model_routing WHERE model_id='fictional-effective-legacy';
INSERT INTO spine.inference_qualifications(scope_id,qualification_id,candidate_generation,configuration_id,
 envelope_bytes,verifier_name,verifier_version,verifier_sha256)
 VALUES('ee000000-0000-4000-8000-000000000002','ee000000-0000-4000-8000-000000000004',1,
 'ee000000-0000-4000-8000-000000000003',convert_to('{"body":{"payload":{"evidence":{"achieved_results":{"name":"fictional-achieved_results","sha256":"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa","version":"fixture-v1"},"cohort":{"name":"fictional-cohort","sha256":"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa","version":"fixture-v1"},"corpus":{"name":"fictional-corpus","sha256":"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa","version":"fixture-v1"},"grading":{"name":"fictional-grading","sha256":"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa","version":"fixture-v1"},"required_floors":{"name":"fictional-required_floors","sha256":"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa","version":"fixture-v1"}},"expires_at_ms":4102444800000,"generation":1,"issued_at_ms":1,"manifest_commitment":"38e4d6c9636ed25fab4ca34202398e30f1514a4e01a43873318d066d7b7b23ec","not_before_ms":0,"qualification_id":"ee000000-0000-4000-8000-000000000004","rollback":null},"signature":{"format":"fictional-unverified","key_ref":"fictional-key","signature":"bm90LWEtc2lnbmF0dXJl"}},"format":"unverified-backend-qualification/v1","provenance":"application-recorded"}','UTF8'),
 'explicit-sql-fictional-not-a-verifier','fixture-v1',repeat('a',64));
INSERT INTO spine.inference_qualification_heads(scope_id,qualification_id) VALUES
 ('ee000000-0000-4000-8000-000000000002','ee000000-0000-4000-8000-000000000004');
INSERT INTO spine.inference_qualification_transitions(scope_id,qualification_id,authorization_epoch,
 candidate_generation,state,reason_name,reason_version,reason_sha256) VALUES
 ('ee000000-0000-4000-8000-000000000002','ee000000-0000-4000-8000-000000000004',1,1,'active',
 'fictional-upgrade-only','fixture-v1',repeat('a',64));
UPDATE spine.inference_qualification_heads SET authorization_epoch=1,candidate_generation=1,state='active'
 WHERE scope_id='ee000000-0000-4000-8000-000000000002';
INSERT INTO spine.inference_configuration_heads(scope_id,stage) VALUES
 ('ee000000-0000-4000-8000-000000000002','u1');
INSERT INTO spine.inference_configuration_transitions(scope_id,stage,configuration_epoch,configuration_id,qualification_id)
 VALUES('ee000000-0000-4000-8000-000000000002','u1',1,'ee000000-0000-4000-8000-000000000003',
 'ee000000-0000-4000-8000-000000000004');
UPDATE spine.inference_configuration_heads SET configuration_epoch=1,
 configuration_id='ee000000-0000-4000-8000-000000000003',qualification_id='ee000000-0000-4000-8000-000000000004'
 WHERE scope_id='ee000000-0000-4000-8000-000000000002';
COMMIT;
RESET SESSION AUTHORIZATION;

-- Setup identities belong to the disposable schema owner. The actual ordinary
-- runner below creates the attempts and invokes the real settlement function.
BEGIN;
SET LOCAL app.tenant_id='ee000000-0000-4000-8000-000000000001';
SELECT set_config('app.tenant_transaction',gen_random_uuid()::text,true);
SELECT spine.enter_case_security_admission(spine.current_tenant());
DO $$ DECLARE n integer; card uuid; pass uuid; report uuid; dek uuid; b jsonb; versions jsonb; BEGIN
 FOR n IN 1..4 LOOP
  card:=('ee000000-0000-4000-8000-'||lpad((100+n)::text,12,'0'))::uuid;
  pass:=('ee000000-0000-4000-8000-'||lpad((200+n)::text,12,'0'))::uuid;
  report:=('ee000000-0000-4000-8000-'||lpad((500+n)::text,12,'0'))::uuid;
  dek:=('ee000000-0000-4000-8000-'||lpad((1200+n)::text,12,'0'))::uuid;
  INSERT INTO spine.cards(card_id,tenant_id,base) VALUES(card,spine.current_tenant(),'understanding');
  -- Actual fictional source rows/witnesses are generated through their guards.
  -- Wrapped bytes are declared fixture bytes, never cryptographic qualification.
  INSERT INTO spine.reports(report_id,tenant_id,card_id,source_channel,verification_tier,
    intake_priority,content_text,provenance) VALUES(report,spine.current_tenant(),card,
    'member_web','unverified','normal','Fictional pre-terminal accounting report.',
    '{"fixture":"fictional-effective-upgrade"}');
  INSERT INTO spine.dek_registry(dek_id,tenant_id,card_id,person_ref,data_class,wrapped_dek,salt_commitment)
    VALUES(dek,spine.current_tenant(),card,'anonymous','report_content',
      convert_to('fictional-wrapped-key','UTF8'),convert_to('fictional-salt','UTF8'));
  SELECT jsonb_agg(jsonb_build_array(source_kind,source_id,revision,live) ORDER BY source_kind,source_id)
    INTO versions FROM spine.case_security_source_versions WHERE tenant_id=spine.current_tenant()
      AND ((source_kind='report' AND source_id=report) OR (source_kind='dek' AND source_id=dek));
  PERFORM spine.enter_case_security_admission(spine.current_tenant());
  -- SQL-assembled fixture metadata, not a Python capture-producer claim.
  b:=jsonb_build_object('reports',jsonb_build_array(jsonb_build_array(report,card,NULL)),
    'versions',versions,'ancestry',jsonb_build_array(jsonb_build_array(report,card)),
    'receipts','[]'::jsonb,'cards',jsonb_build_array(card),'deks',jsonb_build_array(jsonb_build_array(dek,card)),
    'graph_nodes','[]'::jsonb,'graph_release',NULL,'taxonomy_release','issue-taxonomy/v0',
    'taxonomy_leaves',jsonb_build_array('access.vertical_transport'));
  INSERT INTO spine.understanding_pass_heads(tenant_id,card_id) VALUES(spine.current_tenant(),card);
  INSERT INTO spine.understanding_passes(tenant_id,card_id,pass_id,generation,capture_id,basis)
    VALUES(spine.current_tenant(),card,pass,1,gen_random_uuid(),b);
  UPDATE spine.understanding_pass_heads SET generation=1,pass_id=pass
    WHERE tenant_id=spine.current_tenant() AND card_id=card;
  INSERT INTO spine.effective_legacy_fixture(kind,tenant_id,card_id,attempt_id,settlement_id)
    VALUES((ARRAY['executed_unallocated','proven_not_called','unsettled','associated_result'])[n],spine.current_tenant(),card,
      ('ee000000-0000-4000-8000-'||lpad((300+n)::text,12,'0'))::uuid,
      CASE WHEN n<>3 THEN ('ee000000-0000-4000-8000-'||lpad((400+n)::text,12,'0'))::uuid END);
 END LOOP;
END $$;
COMMIT;

SET SESSION AUTHORIZATION attempt_fixture_runner;
BEGIN;
SET LOCAL app.tenant_id='ee000000-0000-4000-8000-000000000001';
SELECT set_config('app.tenant_transaction',gen_random_uuid()::text,true);
SELECT spine.enter_case_security_admission(spine.current_tenant());
INSERT INTO spine.inference_attempts(tenant_id,attempt_id,scope_id,card_id,pass_id,pass_generation,step,
 configuration_id,configuration_epoch,qualification_id,authorization_epoch,candidate_generation,
 routing_revision,routing_id,effective_manifest_commitment,provider)
 SELECT f.tenant_id,f.attempt_id,c.scope_id,f.card_id,p.pass_id,1,'u1',c.configuration_id,1,
 'ee000000-0000-4000-8000-000000000004',1,1,rr.revision,c.routing_id,
 encode(sha256(convert_to('libration/inference-backend-candidate/v1','UTF8')||decode('00','hex')||c.manifest_bytes),'hex'),'anthropic'
 FROM spine.effective_legacy_fixture f JOIN spine.understanding_passes p USING(tenant_id,card_id)
 CROSS JOIN spine.inference_configurations c CROSS JOIN spine.inference_routing_revision rr
 WHERE c.configuration_id='ee000000-0000-4000-8000-000000000003';
SELECT spine.admit_fictional_attempt_health(spine.current_tenant(),'ee000000-0000-4000-8000-000000000301');
SELECT spine.settle_fictional_inference_attempt(spine.current_tenant(),'ee000000-0000-4000-8000-000000000301',
 'ee000000-0000-4000-8000-000000000401',
 '{"call_started":true,"transport_started":true,"request_write_attempted":false,"terminal_seen":false,
 "outcome":"transport_error","qualification_at_acceptance":"not_assessed","qualification_reason":null,
 "refusal_signals":[],"tokens_in":null,"tokens_out":null,"tokens_in_source":"unknown","tokens_out_source":"unknown",
 "latency_ms":1,"observed_at_ms":1,"error_code":"socket_error","cleanup_error_code":null}');
SELECT spine.settle_fictional_inference_attempt(spine.current_tenant(),'ee000000-0000-4000-8000-000000000302',
 'ee000000-0000-4000-8000-000000000402',
 '{"call_started":false,"transport_started":false,"request_write_attempted":false,"terminal_seen":false,
 "outcome":"not_dispatched","qualification_at_acceptance":"not_assessed","qualification_reason":null,
 "refusal_signals":[],"tokens_in":null,"tokens_out":null,"tokens_in_source":"unknown","tokens_out_source":"unknown",
 "latency_ms":null,"observed_at_ms":1,"error_code":null,"cleanup_error_code":null}');
COMMIT;
-- A genuine predecessor association before the terminal protocol is installed.
-- Ordinary calls below enforce phase/current/source/reciprocal-ID constraints.
-- The wire/identity facts are declared synthetic inputs, not authenticated wire.
BEGIN;
SET LOCAL app.tenant_id='ee000000-0000-4000-8000-000000000001';
SELECT set_config('app.tenant_transaction',gen_random_uuid()::text,true);
SELECT spine.enter_case_security_admission(spine.current_tenant());
SELECT spine.record_fictional_dispatch_phase(spine.current_tenant(),'ee000000-0000-4000-8000-000000000304',
 'ee000000-0000-4000-8000-000000000904','ee000000-0000-4000-8000-000000001004',capture_id,
 '127.0.0.1',9890,false,'prepared') FROM spine.understanding_passes
 WHERE tenant_id=spine.current_tenant() AND card_id='ee000000-0000-4000-8000-000000000104';
SELECT spine.admit_fictional_attempt_health(spine.current_tenant(),'ee000000-0000-4000-8000-000000000304');
SELECT spine.record_fictional_dispatch_phase(spine.current_tenant(),'ee000000-0000-4000-8000-000000000304',
 'ee000000-0000-4000-8000-000000000904','ee000000-0000-4000-8000-000000001004',capture_id,
 '127.0.0.1',9890,false,'before_connect') FROM spine.understanding_passes
 WHERE tenant_id=spine.current_tenant() AND card_id='ee000000-0000-4000-8000-000000000104';
SELECT spine.record_fictional_dispatch_phase(spine.current_tenant(),'ee000000-0000-4000-8000-000000000304',
 'ee000000-0000-4000-8000-000000000904','ee000000-0000-4000-8000-000000001004',capture_id,
 '127.0.0.1',9890,false,'before_request') FROM spine.understanding_passes
 WHERE tenant_id=spine.current_tenant() AND card_id='ee000000-0000-4000-8000-000000000104';
SELECT spine.settle_fictional_inference_attempt(spine.current_tenant(),'ee000000-0000-4000-8000-000000000304',
 'ee000000-0000-4000-8000-000000000404',
 '{"call_started":true,"transport_started":true,"request_write_attempted":true,"terminal_seen":true,
 "outcome":"completed_valid","qualification_at_acceptance":"not_assessed","qualification_reason":null,
 "refusal_signals":[],"tokens_in":30,"tokens_out":10,"tokens_in_source":"reported","tokens_out_source":"reported",
 "latency_ms":1,"observed_at_ms":1,"error_code":null,"cleanup_error_code":null}');
COMMIT;
BEGIN;
SET LOCAL app.tenant_id='ee000000-0000-4000-8000-000000000001';
SELECT set_config('app.tenant_transaction',gen_random_uuid()::text,true);
SELECT spine.enter_case_security_admission(spine.current_tenant());
INSERT INTO spine.ai_runs(run_id,tenant_id,card_id,step,model_id,model_version,prompt_hash,input_refs,source_refs,
 output,tokens_in,tokens_out,tokens_estimated,latency_ms,provider,understanding_pass_id,result_acceptance_id,identity_projection_version)
 VALUES('ee000000-0000-4000-8000-000000000604',spine.current_tenant(),'ee000000-0000-4000-8000-000000000104',
 'u1','fictional-effective-legacy','fictional-v1',decode(repeat('a',64),'hex'),
 '["report:ee000000-0000-4000-8000-000000000504"]','["report:ee000000-0000-4000-8000-000000000504"]',
 '{"campus_relevant":true,"emergency_like":false,"person_implicating":false,"confidence":0.9,"_prose_withheld":["rationale"]}',
 30,10,false,1,'anthropic','ee000000-0000-4000-8000-000000000204','ee000000-0000-4000-8000-000000000704',1);
DO $$ DECLARE ident jsonb:='{"version":1,"raw_identity":"omitted","observation_present":true,"model_echo_present":true,
 "fingerprint_echo_present":false,"identity_count":1,"empty_identity_count":0,"invalid_identity_count":0,
 "identity_overflow":false,"conflicting_identity_kinds":[]}'; BEGIN
 INSERT INTO spine.event_staging(staging_id,tenant_id,card_id,literal,payload,result_acceptance_id)
 VALUES('ee000000-0000-4000-8000-000000000804',spine.current_tenant(),'ee000000-0000-4000-8000-000000000104',
 'understand.step_completed',jsonb_build_object('step','u1','ai_run_id','ee000000-0000-4000-8000-000000000604',
 'model',jsonb_build_object('id','fictional-effective-legacy','version','fictional-v1'),
 'model_requested','fictional-effective-legacy','model_served',NULL,
 '_actor',jsonb_build_object('type','ai_run','ref','ee000000-0000-4000-8000-000000000604'),
 'identity_projection_version',1,'model_observation',ident,'result_acceptance_id','ee000000-0000-4000-8000-000000000704'),
 'ee000000-0000-4000-8000-000000000704');
 PERFORM spine.store_fictional_stage_result(spine.current_tenant(),'ee000000-0000-4000-8000-000000000304',
 'ee000000-0000-4000-8000-000000000404','ee000000-0000-4000-8000-000000000904','ee000000-0000-4000-8000-000000001004',
 'ee000000-0000-4000-8000-000000000704','ee000000-0000-4000-8000-000000000604','ee000000-0000-4000-8000-000000000804',
 'understand.step_completed',ident,'{"latency_ms":1,"tokens_estimated":false,"tokens_in":30,"tokens_in_source":"reported","tokens_out":10,"tokens_out_source":"reported"}');
END $$;
COMMIT;
RESET SESSION AUTHORIZATION;
BEGIN;
SET LOCAL app.tenant_id='ee000000-0000-4000-8000-000000000001';
SELECT set_config('app.tenant_transaction',gen_random_uuid()::text,true);
SELECT spine.enter_case_security_admission(spine.current_tenant());
UPDATE spine.effective_legacy_fixture f SET snapshot=(SELECT to_jsonb(s) FROM spine.inference_attempt_settlements s
 WHERE s.tenant_id=f.tenant_id AND s.attempt_id=f.attempt_id);
COMMENT ON TABLE spine.effective_legacy_fixture IS
'Saved BEFORE terminal schema installed: actual guarded predecessor SQL, synthetic input facts, no provider/qualification authenticity. Immutable target rows must remain equal after upgrade; fixture metadata alone is owner-controlled.';
COMMIT;
