-- Apply after all 149 qualified base SQL units, BEFORE ordered schema.
-- Synthetic SQL fixture; real old guards/roles, no guard disabling or backfill.
BEGIN;
SET LOCAL app.tenant_id='ef000000-0000-4000-8000-000000000001';
SELECT set_config('app.tenant_transaction',gen_random_uuid()::text,true);
INSERT INTO spine.tenants(tenant_id,slug,display_name,synthetic) VALUES
 ('ef000000-0000-4000-8000-000000000001','capture-ordered-legacy','Fictional accounting upgrade fixture',true);
INSERT INTO spine.case_security_fences(tenant_id) VALUES(spine.current_tenant());
SELECT spine.enter_case_security_admission(spine.current_tenant());
INSERT INTO spine.inference_qualification_scopes(scope_id,tenant_id,issuer_role) VALUES
 ('ef000000-0000-4000-8000-000000000002',spine.current_tenant(),'qual_fixture_issuer');
INSERT INTO spine.inference_attempt_scopes VALUES
 ('ef000000-0000-4000-8000-000000000002','attempt_fixture_runner');
INSERT INTO spine.ai_model_routing(step,rank,provider,model_id,model_version,authority,cite,ratified_at)
 VALUES('u1',0,'anthropic','fictional-effective-legacy','fictional-v1','FOUNDER_RATIFIED','FIXTURE 2026-09-20','2199-01-01');
CREATE TABLE spine.ordered_legacy_fixture(kind text PRIMARY KEY,tenant_id uuid NOT NULL,
 card_id uuid NOT NULL,attempt_id uuid NOT NULL,settlement_id uuid,snapshot jsonb,terminal_snapshot jsonb,observation_snapshot jsonb,snapshot_text text,terminal_text text,observation_text text);
REVOKE ALL ON spine.ordered_legacy_fixture FROM PUBLIC,spine_app;
GRANT SELECT ON spine.ordered_legacy_fixture TO attempt_fixture_runner;
COMMIT;

SET SESSION AUTHORIZATION qual_fixture_issuer;
BEGIN;
SET LOCAL app.tenant_id='ef000000-0000-4000-8000-000000000001';
SELECT set_config('app.tenant_transaction',gen_random_uuid()::text,true);
SELECT spine.enter_case_security_admission(spine.current_tenant());
INSERT INTO spine.inference_configurations(scope_id,configuration_id,stage,routing_id,manifest_bytes)
 SELECT 'ef000000-0000-4000-8000-000000000002','ef000000-0000-4000-8000-000000000003','u1',routing_id,
 convert_to('{"body":{"capability_profile":{"name":"fictional-capability","sha256":"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa","version":"fixture-v1"},"egress_region":"fictional-region","evaluated_model_id":null,"evaluated_model_version":null,"execution_boundary":"cloud","identity_evidence":null,"inputs_leave_controlled_boundary":true,"manifest_id":"ef000000-0000-4000-8000-000000000005","policy":{"name":"fictional-policy","sha256":"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa","version":"fixture-v1"},"provider_retention":{"name":"fictional-retention","sha256":"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa","version":"fixture-v1"},"requested_model_id":"fictional-effective-legacy","requested_model_version":"fictional-v1","requested_provider":"anthropic","runtime_id":null,"runtime_version":null,"scope":{"execution_policy":{"name":"fictional-policy","sha256":"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa","version":"fixture-v1"},"plan":"single","prompt":{"name":"fictional-prompt","sha256":"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa","version":"fixture-v1"},"schema":{"name":"fictional-schema","sha256":"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa","version":"fixture-v1"},"settings":{"first_progress_seconds":6,"hard_timeout_seconds":30,"host":"api.anthropic.com","include_usage":null,"path":"/v1/messages","port":443,"reasoning_effort":null,"stream":true,"tls":true,"token_limit":64,"token_limit_field":"max_tokens","wire":"anthropic"},"stage":"u1"},"version":1},"format":"inference-backend-candidate/v1","provenance":"application-recorded"}','UTF8')
 FROM spine.ai_model_routing WHERE model_id='fictional-effective-legacy' ORDER BY routing_id DESC LIMIT 1;
INSERT INTO spine.inference_qualifications(scope_id,qualification_id,candidate_generation,configuration_id,
 envelope_bytes,verifier_name,verifier_version,verifier_sha256)
 VALUES('ef000000-0000-4000-8000-000000000002','ef000000-0000-4000-8000-000000000004',1,
 'ef000000-0000-4000-8000-000000000003',convert_to('{"body":{"payload":{"evidence":{"achieved_results":{"name":"fictional-achieved_results","sha256":"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa","version":"fixture-v1"},"cohort":{"name":"fictional-cohort","sha256":"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa","version":"fixture-v1"},"corpus":{"name":"fictional-corpus","sha256":"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa","version":"fixture-v1"},"grading":{"name":"fictional-grading","sha256":"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa","version":"fixture-v1"},"required_floors":{"name":"fictional-required_floors","sha256":"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa","version":"fixture-v1"}},"expires_at_ms":4102444800000,"generation":1,"issued_at_ms":1,"manifest_commitment":"553b4adc04f35af950a37e50ba9d92f3685e79dafb63d6bb66f03939d017391a","not_before_ms":0,"qualification_id":"ef000000-0000-4000-8000-000000000004","rollback":null},"signature":{"format":"fictional-unverified","key_ref":"fictional-key","signature":"bm90LWEtc2lnbmF0dXJl"}},"format":"unverified-backend-qualification/v1","provenance":"application-recorded"}','UTF8'),
 'explicit-sql-fictional-not-a-verifier','fixture-v1',repeat('a',64));
INSERT INTO spine.inference_qualification_heads(scope_id,qualification_id) VALUES
 ('ef000000-0000-4000-8000-000000000002','ef000000-0000-4000-8000-000000000004');
INSERT INTO spine.inference_qualification_transitions(scope_id,qualification_id,authorization_epoch,
 candidate_generation,state,reason_name,reason_version,reason_sha256) VALUES
 ('ef000000-0000-4000-8000-000000000002','ef000000-0000-4000-8000-000000000004',1,1,'active',
 'fictional-upgrade-only','fixture-v1',repeat('a',64));
UPDATE spine.inference_qualification_heads SET authorization_epoch=1,candidate_generation=1,state='active'
 WHERE scope_id='ef000000-0000-4000-8000-000000000002';
INSERT INTO spine.inference_configuration_heads(scope_id,stage) VALUES
 ('ef000000-0000-4000-8000-000000000002','u1');
INSERT INTO spine.inference_configuration_transitions(scope_id,stage,configuration_epoch,configuration_id,qualification_id)
 VALUES('ef000000-0000-4000-8000-000000000002','u1',1,'ef000000-0000-4000-8000-000000000003',
 'ef000000-0000-4000-8000-000000000004');
UPDATE spine.inference_configuration_heads SET configuration_epoch=1,
 configuration_id='ef000000-0000-4000-8000-000000000003',qualification_id='ef000000-0000-4000-8000-000000000004'
 WHERE scope_id='ef000000-0000-4000-8000-000000000002';
COMMIT;
RESET SESSION AUTHORIZATION;

-- Setup identities belong to the disposable schema owner. The actual ordinary
-- runner below creates the attempts and invokes the real settlement function.
BEGIN;
SET LOCAL app.tenant_id='ef000000-0000-4000-8000-000000000001';
SELECT set_config('app.tenant_transaction',gen_random_uuid()::text,true);
SELECT spine.enter_case_security_admission(spine.current_tenant());
DO $$ DECLARE n integer; card uuid; pass uuid; report uuid; dek uuid; b jsonb; versions jsonb; BEGIN
 FOR n IN 1..1 LOOP
  card:=('ef000000-0000-4000-8000-'||lpad((100+n)::text,12,'0'))::uuid;
  pass:=('ef000000-0000-4000-8000-'||lpad((200+n)::text,12,'0'))::uuid;
  report:=('ef000000-0000-4000-8000-'||lpad((500+n)::text,12,'0'))::uuid;
  dek:=('ef000000-0000-4000-8000-'||lpad((1200+n)::text,12,'0'))::uuid;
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
  INSERT INTO spine.ordered_legacy_fixture(kind,tenant_id,card_id,attempt_id,settlement_id)
    VALUES('decimal_v1',spine.current_tenant(),card,
      ('ef000000-0000-4000-8000-'||lpad((300+n)::text,12,'0'))::uuid,
      CASE WHEN n<>3 THEN ('ef000000-0000-4000-8000-'||lpad((400+n)::text,12,'0'))::uuid END);
 END LOOP;
END $$;
COMMIT;

SET SESSION AUTHORIZATION attempt_fixture_runner;
BEGIN;
SET LOCAL app.tenant_id='ef000000-0000-4000-8000-000000000001';
SELECT set_config('app.tenant_transaction',gen_random_uuid()::text,true);
SELECT spine.enter_case_security_admission(spine.current_tenant());
INSERT INTO spine.inference_attempts(tenant_id,attempt_id,scope_id,card_id,pass_id,pass_generation,step,
 configuration_id,configuration_epoch,qualification_id,authorization_epoch,candidate_generation,
 routing_revision,routing_id,effective_manifest_commitment,provider)
 SELECT f.tenant_id,f.attempt_id,c.scope_id,f.card_id,p.pass_id,1,'u1',c.configuration_id,1,
 'ef000000-0000-4000-8000-000000000004',1,1,rr.revision,c.routing_id,
 encode(sha256(convert_to('libration/inference-backend-candidate/v1','UTF8')||decode('00','hex')||c.manifest_bytes),'hex'),'anthropic'
 FROM spine.ordered_legacy_fixture f JOIN spine.understanding_passes p USING(tenant_id,card_id)
 CROSS JOIN spine.inference_configurations c CROSS JOIN spine.inference_routing_revision rr
 WHERE c.scope_id='ef000000-0000-4000-8000-000000000002' AND c.configuration_id='ef000000-0000-4000-8000-000000000003';
SELECT spine.record_fictional_dispatch_phase(spine.current_tenant(),'ef000000-0000-4000-8000-000000000301',
 'ef000000-0000-4000-8000-000000000901','ef000000-0000-4000-8000-000000001001',capture_id,
 '127.0.0.1',9890,false,'prepared') FROM spine.understanding_passes
 WHERE tenant_id=spine.current_tenant() AND card_id='ef000000-0000-4000-8000-000000000101';
SELECT spine.admit_fictional_attempt_health(spine.current_tenant(),'ef000000-0000-4000-8000-000000000301');
SELECT spine.record_fictional_dispatch_phase(spine.current_tenant(),'ef000000-0000-4000-8000-000000000301',
 'ef000000-0000-4000-8000-000000000901','ef000000-0000-4000-8000-000000001001',capture_id,
 '127.0.0.1',9890,false,'before_connect') FROM spine.understanding_passes
 WHERE tenant_id=spine.current_tenant() AND card_id='ef000000-0000-4000-8000-000000000101';
SELECT spine.record_fictional_dispatch_phase(spine.current_tenant(),'ef000000-0000-4000-8000-000000000301',
 'ef000000-0000-4000-8000-000000000901','ef000000-0000-4000-8000-000000001001',capture_id,
 '127.0.0.1',9890,false,'before_request') FROM spine.understanding_passes
 WHERE tenant_id=spine.current_tenant() AND card_id='ef000000-0000-4000-8000-000000000101';
SELECT spine.store_fictional_terminal_meter(spine.current_tenant(),'ef000000-0000-4000-8000-000000000301',
 'ef000000-0000-4000-8000-000000000401','ef000000-0000-4000-8000-000000000901','ef000000-0000-4000-8000-000000001001',
 'ef000000-0000-4000-8000-000000000701','ef000000-0000-4000-8000-000000000601','ef000000-0000-4000-8000-000000000801',
 decode(repeat('a',64),'hex'),'{"version":1.0,"raw_identity":"omitted","observation_present":true,"model_echo_present":true,"fingerprint_echo_present":false,"identity_count":1.0,"empty_identity_count":0.0,"invalid_identity_count":0.0,"identity_overflow":false,"conflicting_identity_kinds":[]}','consistent_unverified','{"version":1.0,"estimator":"observed_char_floor_v1","prompt_chars":40.0,"answer_chars":0.0,"tokens_in":9223372036854775807.0,"tokens_out":0.0,"tokens_in_source":"reported","tokens_out_source":"reported","status":"resolved","latency_ms":1.0,"tokens_estimated":false,"invalid_usage_fields":[],"overflow_usage_fields":[]}','{"call_started":true,"transport_started":true,"request_write_attempted":true,"terminal_seen":true,"outcome":"refusal","qualification_at_acceptance":"not_assessed","qualification_reason":null,"refusal_signals":["anthropic_stop_reason_refusal"],"tokens_in":9223372036854775807,"tokens_out":0,"tokens_in_source":"reported","tokens_out_source":"reported","latency_ms":1,"observed_at_ms":1,"error_code":null,"cleanup_error_code":null}');
SELECT spine.store_fictional_attempt_observation(spine.current_tenant(),'ef000000-0000-4000-8000-000000000301',
 'ef000000-0000-4000-8000-000000000401','ef000000-0000-4000-8000-000000000601',
 'ef000000-0000-4000-8000-000000001301',2,'{"protocol":"anthropic","exit_code":"complete","frame_count":3.0,"stream_bytes":100.0,"identity_count":1.0,"empty_identity_count":0.0,"invalid_identity_count":0.0,"identity_overflow":false,"conflicting_identity_kinds":[],"answer_chars":0.0,"tokens_in":9223372036854775807.0,"tokens_out":0.0,"invalid_usage_fields":[],"overflow_usage_fields":[],"terminal_seen":true,"refusal_signals":["anthropic_stop_reason_refusal"],"http_status":200.0,"error_code":null,"cleanup_error_code":null}');
COMMIT;
RESET SESSION AUTHORIZATION;
BEGIN;
SET LOCAL app.tenant_id='ef000000-0000-4000-8000-000000000001';
SELECT set_config('app.tenant_transaction',gen_random_uuid()::text,true);
SELECT spine.enter_case_security_admission(spine.current_tenant());
UPDATE spine.ordered_legacy_fixture f SET
 snapshot=(SELECT to_jsonb(s) FROM spine.inference_attempt_settlements s WHERE s.tenant_id=f.tenant_id AND s.attempt_id=f.attempt_id),
 terminal_snapshot=(SELECT to_jsonb(m) FROM spine.inference_terminal_meters m WHERE m.tenant_id=f.tenant_id AND m.attempt_id=f.attempt_id),
 observation_snapshot=(SELECT to_jsonb(o) FROM spine.inference_attempt_observations o WHERE o.tenant_id=f.tenant_id AND o.attempt_id=f.attempt_id),
 snapshot_text=(SELECT to_jsonb(s)::text FROM spine.inference_attempt_settlements s WHERE s.tenant_id=f.tenant_id AND s.attempt_id=f.attempt_id),
 terminal_text=(SELECT to_jsonb(m)::text FROM spine.inference_terminal_meters m WHERE m.tenant_id=f.tenant_id AND m.attempt_id=f.attempt_id),
 observation_text=(SELECT to_jsonb(o)::text FROM spine.inference_attempt_observations o WHERE o.tenant_id=f.tenant_id AND o.attempt_id=f.attempt_id);
COMMENT ON TABLE spine.ordered_legacy_fixture IS 'Saved BEFORE ordered schema: guarded v1 SQL terminal and late records with integral decimal metadata. All inputs synthetic; no real-wire or provider authenticity claim. Stored preimages immutable in tests.';
COMMIT;
