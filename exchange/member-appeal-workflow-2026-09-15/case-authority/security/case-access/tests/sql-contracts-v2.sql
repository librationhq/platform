\set ON_ERROR_STOP on
\pset tuples_only on
\pset format unaligned
-- SQL protocol/trigger acceptance only. No Python owner-registry/API evidence.
SET statement_timeout='15s';
SET lock_timeout='3s';

BEGIN;
SELECT case_sql_test.context(case_sql_test.id(1));
SET LOCAL ROLE case_sql_writer;
SELECT case_sql_test.assert_true((SELECT NOT rolsuper AND NOT rolbypassrls AND NOT rolinherit
    FROM pg_roles WHERE rolname=current_user),'ordinary writer role');
SELECT case_sql_test.assert_true(NOT pg_has_role(current_user,'case_source_witness_writer','MEMBER'),
    'writer is not a witness owner member');
SELECT case_sql_test.assert_true(NOT has_table_privilege(current_user,'spine.case_security_source_versions','INSERT')
    AND NOT has_table_privilege(current_user,'spine.case_security_source_versions','UPDATE'),
    'writer has no witness-minting table privilege');
SELECT case_sql_test.expect_error(
    $$INSERT INTO spine.case_security_source_versions VALUES(case_sql_test.id(1),'report',case_sql_test.id(999),1,true)$$,
    '42501','permission denied for table case_security_source_versions');
SELECT case_sql_test.expect_error(
    $$UPDATE spine.case_security_source_versions SET revision=revision+1 WHERE tenant_id=case_sql_test.id(1)$$,
    '42501','permission denied for table case_security_source_versions');
SELECT case_sql_test.expect_error(
    $$DELETE FROM spine.case_security_source_versions WHERE tenant_id=case_sql_test.id(1)$$,
    '42501','permission denied for table case_security_source_versions');
SELECT case_sql_test.expect_error($$SELECT spine.case_access_source_version()$$,
    '42501','permission denied for function case_access_source_version');
CREATE TEMP TABLE ordinary_fake_source(tenant_id uuid,report_id uuid) ON COMMIT DROP;
SELECT case_sql_test.expect_error(
    $$CREATE TRIGGER forged_witness AFTER INSERT ON ordinary_fake_source FOR EACH ROW
      EXECUTE FUNCTION spine.case_access_source_version('report','report_id')$$,
    '42501','permission denied for function spine.case_access_source_version');
COMMIT;
SELECT 'PASS: case-sql/witness-role-isolation';

-- The real receipt source trigger performs nested receipt UPDATEs during both
-- overflow and report insertion. No hand-built receipt pointer or disabled guard.
BEGIN;
SELECT case_sql_test.context(case_sql_test.id(1));
SET LOCAL ROLE case_sql_writer;
INSERT INTO spine.intake_receipts(tenant_id,receipt_id,source_channel,input_format,normalizer_version,
    decision_generation,affirmative_request,lexical_hit,lexicon_version,attention_priority)
VALUES(case_sql_test.id(1),case_sql_test.id(31),'outage_page','r3-intake-input/v1','fictional-sql/v1',
       'r3-receipt-entry/v1',false,false,'fictional-sql/v1','normal');
INSERT INTO spine.intake_overflow(tenant_id,overflow_id,payload,priority,intake_receipt_id,admission_pending)
VALUES(case_sql_test.id(1),case_sql_test.id(41),jsonb_build_object('source_channel','outage_page',
       'reporter_ref',NULL,'verification_tier','unverified','content_text','Fictional SQL report A.',
       'occurred_at',NULL,'provenance',jsonb_build_object('source','fictional-sql','chain','direct')),
       'normal',case_sql_test.id(31),true);
INSERT INTO spine.reports(tenant_id,report_id,card_id,source_channel,reporter_ref,verification_tier,
    content_text,provenance,intake_receipt_id,source_overflow_id,intake_priority)
VALUES(case_sql_test.id(1),case_sql_test.id(21),case_sql_test.id(11),'outage_page',NULL,'unverified',
       'Fictional SQL report A.','{"source":"fictional-sql","chain":"direct"}',
       case_sql_test.id(31),case_sql_test.id(41),'normal');
DELETE FROM spine.intake_overflow WHERE tenant_id=case_sql_test.id(1) AND overflow_id=case_sql_test.id(41);
SELECT case_sql_test.assert_true((SELECT source_kind='report' AND source_id=case_sql_test.id(21)
    AND report_id=case_sql_test.id(21) AND original_card_id=case_sql_test.id(11) AND comparison_available
    FROM spine.intake_receipts WHERE tenant_id=case_sql_test.id(1) AND receipt_id=case_sql_test.id(31)),
    'actual retained transfer points to report');
SELECT case_sql_test.assert_true((SELECT revision=3 AND live FROM spine.case_security_source_versions
    WHERE tenant_id=case_sql_test.id(1) AND source_kind='receipt' AND source_id=case_sql_test.id(31)),
    'receipt insert and both nested transfer updates witnessed');
SELECT case_sql_test.assert_true((SELECT revision=1 AND live FROM spine.case_security_source_versions
    WHERE tenant_id=case_sql_test.id(1) AND source_kind='report' AND source_id=case_sql_test.id(21)),
    'real report insert witnessed');
SELECT case_sql_test.assert_true((SELECT count(*)=0 FROM spine.intake_overflow
    WHERE tenant_id=case_sql_test.id(1)),'actual source removed in transfer transaction');
COMMIT;
-- Deferred actual transfer/ground checks have now executed successfully.
SELECT 'PASS: case-sql/real-nested-receipt-transfer';

BEGIN;
SELECT case_sql_test.context(case_sql_test.id(1));
SELECT case_sql_test.assert_true((SELECT revision=1 FROM spine.case_security_config_heads
    WHERE tenant_id=case_sql_test.id(1)),'positive revision with named backup published');
SELECT case_sql_test.expect_error(
    $$INSERT INTO spine.case_security_seats(tenant_id,config_revision,graph_release_id,operator_id,
      seat_node_id,scope_node_id,capacity) VALUES(case_sql_test.id(1),1,'meridian-ridge-graph/v0',
      case_sql_test.id(203),'sql-later','sql-campus','ordinary')$$,
    'P0001','Assemble only the next unpublished case configuration');
SELECT case_sql_test.expect_error(
    $$UPDATE spine.case_security_configs SET valid_until=valid_until+interval '1 day'
      WHERE tenant_id=case_sql_test.id(1) AND revision=1$$,
    'P0001','Case configuration and assessment history are immutable');
INSERT INTO spine.case_security_configs(tenant_id,revision,graph_release_id,valid_from,valid_until,route_policy_ref)
VALUES(case_sql_test.id(1),2,'meridian-ridge-graph/v0',clock_timestamp()-interval '1 hour',
       clock_timestamp()+interval '1 day','fictional:unqualified-route-policy');
INSERT INTO spine.case_security_seats(tenant_id,config_revision,graph_release_id,operator_id,
    seat_node_id,scope_node_id,capacity,backup_for_operator_id)
VALUES(case_sql_test.id(1),2,'meridian-ridge-graph/v0',case_sql_test.id(202),
       'sql-backup','sql-campus','shield_backup',case_sql_test.id(203));
SELECT case_sql_test.expect_error(
    $$UPDATE spine.case_security_config_heads SET revision=2 WHERE tenant_id=case_sql_test.id(1)$$,
    'P0001','A shield backup must name an officer configured in the same revision and scope');
SELECT case_sql_test.assert_true((SELECT revision=1 FROM spine.case_security_config_heads
    WHERE tenant_id=case_sql_test.id(1)),'failed backup publication leaves old head');
ROLLBACK;
SELECT 'PASS: case-sql/published-config-and-backup-integrity';

BEGIN;
SELECT case_sql_test.context(case_sql_test.id(1));
INSERT INTO spine.case_security_assessments(tenant_id,appeal_id,revision,config_revision,
    concern_status,source_status,valid_from,valid_until)
VALUES(case_sql_test.id(1),case_sql_test.id(81),1,1,'ordinary','ordinary',
       clock_timestamp()-interval '1 hour',clock_timestamp()+interval '1 day');
INSERT INTO spine.case_security_assessment_sources(tenant_id,appeal_id,assessment_revision,
    source_kind,source_id,source_revision)
SELECT tenant_id,case_sql_test.id(81),1,source_kind,source_id,revision
FROM spine.case_security_source_versions WHERE tenant_id=case_sql_test.id(1)
  AND (source_kind,source_id) IN (('card',case_sql_test.id(11)),('dek',case_sql_test.id(51)),
       ('receipt',case_sql_test.id(31)),('report',case_sql_test.id(21)));
SELECT case_sql_test.assert_true((SELECT count(*)=4 FROM spine.case_security_assessment_sources
    WHERE tenant_id=case_sql_test.id(1) AND appeal_id=case_sql_test.id(81)),'four exact fixture source bindings');
SELECT case_sql_test.expect_error(
    $$INSERT INTO spine.case_security_assessment_implicated_seats VALUES(case_sql_test.id(1),
      case_sql_test.id(81),1,'case-sql-foreign-graph/v0','sql-later')$$,
    'P0001','Implicated seat must belong to the assessment configuration release');
INSERT INTO spine.case_security_assessment_implicated_seats VALUES(case_sql_test.id(1),
    case_sql_test.id(81),1,'meridian-ridge-graph/v0','sql-officer');
COMMIT;
BEGIN;
SELECT case_sql_test.context(case_sql_test.id(1));
INSERT INTO spine.cards(tenant_id,card_id) VALUES(case_sql_test.id(1),case_sql_test.id(14));
SELECT case_sql_test.expect_error(
    $$INSERT INTO spine.case_security_assessment_sources VALUES(case_sql_test.id(1),case_sql_test.id(81),
      1,'card',case_sql_test.id(14),1)$$,
    'P0001','Assessment source sets are sealed with their original transaction');
SELECT case_sql_test.expect_error(
    $$INSERT INTO spine.case_security_assessment_implicated_seats VALUES(case_sql_test.id(1),
      case_sql_test.id(81),1,'meridian-ridge-graph/v0','sql-backup')$$,
    'P0001','Assessment source sets are sealed with their original transaction');
SELECT case_sql_test.expect_error(
    $$UPDATE spine.case_security_assessments SET concern_status='unknown'
      WHERE tenant_id=case_sql_test.id(1) AND appeal_id=case_sql_test.id(81)$$,
    'P0001','Case configuration and assessment history are immutable');
SELECT case_sql_test.assert_true((SELECT count(*)=4 FROM spine.case_security_assessment_sources
    WHERE tenant_id=case_sql_test.id(1) AND appeal_id=case_sql_test.id(81)),'later insertion did not change retained set');
COMMIT;
SELECT 'PASS: case-sql/assessment-membership-and-release-binding';

BEGIN;
SELECT case_sql_test.context(case_sql_test.id(1));
SET LOCAL ROLE case_sql_writer;
UPDATE spine.reports SET content_text='Fictional SQL report B.'
    WHERE tenant_id=case_sql_test.id(1) AND report_id=case_sql_test.id(21);
UPDATE spine.reports SET content_text='Fictional SQL report A.'
    WHERE tenant_id=case_sql_test.id(1) AND report_id=case_sql_test.id(21);
SELECT case_sql_test.assert_true((SELECT revision=3 AND live FROM spine.case_security_source_versions
    WHERE tenant_id=case_sql_test.id(1) AND source_kind='report' AND source_id=case_sql_test.id(21)),
    'restored report bytes do not restore old version');
SELECT case_sql_test.assert_true((SELECT NOT comparison_available FROM spine.intake_receipts
    WHERE tenant_id=case_sql_test.id(1) AND receipt_id=case_sql_test.id(31)),
    'actual nested receipt invalidation cannot revive');
SELECT case_sql_test.assert_true((SELECT revision=4 AND live FROM spine.case_security_source_versions
    WHERE tenant_id=case_sql_test.id(1) AND source_kind='receipt' AND source_id=case_sql_test.id(31)),
    'nested comparison invalidation witnessed once, no-op second update not counted');
DO $$ DECLARE original spine.dek_registry%ROWTYPE; BEGIN
    SELECT * INTO STRICT original FROM spine.dek_registry
      WHERE tenant_id=case_sql_test.id(1) AND dek_id=case_sql_test.id(51);
    UPDATE spine.dek_registry SET wrapped_dek=decode('12','hex')
      WHERE tenant_id=original.tenant_id AND dek_id=original.dek_id;
    UPDATE spine.dek_registry SET wrapped_dek=original.wrapped_dek
      WHERE tenant_id=original.tenant_id AND dek_id=original.dek_id;
    PERFORM case_sql_test.assert_true((SELECT revision=3 AND live FROM spine.case_security_source_versions
      WHERE tenant_id=original.tenant_id AND source_kind='dek' AND source_id=original.dek_id),'DEK A-B-A retained');
    DELETE FROM spine.dek_registry WHERE tenant_id=original.tenant_id AND dek_id=original.dek_id;
    PERFORM case_sql_test.assert_true((SELECT revision=4 AND NOT live FROM spine.case_security_source_versions
      WHERE tenant_id=original.tenant_id AND source_kind='dek' AND source_id=original.dek_id),'deleted DEK tombstone retained');
    INSERT INTO spine.dek_registry SELECT (original).*;
    PERFORM case_sql_test.assert_true((SELECT revision=5 AND live FROM spine.case_security_source_versions
      WHERE tenant_id=original.tenant_id AND source_kind='dek' AND source_id=original.dek_id),'exact row recreation cannot reset version');
END $$;
COMMIT;
BEGIN;
SELECT case_sql_test.context(case_sql_test.id(1));
SET LOCAL ROLE case_sql_reader;
SELECT case_sql_test.assert_true((SELECT old.source_revision=1 AND current.revision=5
    FROM spine.case_security_assessment_sources old JOIN spine.case_security_source_versions current
      USING(tenant_id,source_kind,source_id)
    WHERE old.tenant_id=case_sql_test.id(1) AND old.appeal_id=case_sql_test.id(81) AND old.source_kind='dek'),
    'immutable assessment keeps its old binding; SQL test does not claim API refusal');
SELECT case_sql_test.assert_true((SELECT array_agg(column_name::text ORDER BY ordinal_position)=
    ARRAY['tenant_id','source_kind','source_id','revision','live']
    FROM information_schema.columns WHERE table_schema='spine' AND table_name='case_security_source_versions'),
    'witness rows contain structural identity/version only, no protected bytes or content hash');
COMMIT;
SELECT 'PASS: case-sql/tombstones-and-aba-retention';

BEGIN;
SELECT case_sql_test.context(case_sql_test.id(3));
SELECT case_sql_test.expect_error(
    $$INSERT INTO spine.case_security_config_heads VALUES(case_sql_test.id(3),0)$$,
    'P0001','Only an actual synthetic tenant can carry this private fixture configuration');
SELECT case_sql_test.assert_true((SELECT count(*)=0 FROM spine.case_security_config_heads
    WHERE tenant_id=case_sql_test.id(3)),'non-synthetic configuration not created');
SELECT case_sql_test.assert_true((SELECT count(*)=7 FROM pg_trigger WHERE tgname='case_fixture_tenant'
    AND tgenabled='A' AND tgrelid=ANY(ARRAY['spine.case_security_config_heads'::regclass,
      'spine.case_security_configs'::regclass,'spine.case_security_seats'::regclass,
      'spine.case_security_jurisdictions'::regclass,'spine.case_security_assessments'::regclass,
      'spine.case_security_assessment_sources'::regclass,'spine.case_security_assessment_implicated_seats'::regclass])),
    'every positive fixture relation carries its always-enabled tenant boundary');
COMMIT;
SELECT 'PASS: case-sql/synthetic-fixture-boundary';

BEGIN;
SELECT case_sql_test.context(case_sql_test.id(1));
SET LOCAL ROLE case_sql_reader;
SELECT case_sql_test.assert_true((SELECT NOT rolsuper AND NOT rolbypassrls AND NOT rolinherit
    FROM pg_roles WHERE rolname=current_user),'ordinary reader role');
SELECT case_sql_test.assert_true((SELECT count(*)=0 FROM spine.case_security_source_versions
    WHERE tenant_id=case_sql_test.id(2)),'reader cannot see other tenant witnesses');
SELECT case_sql_test.assert_true((SELECT count(*)=0 FROM spine.case_security_config_heads
    WHERE tenant_id=case_sql_test.id(2)),'reader cannot see other tenant head');
SELECT case_sql_test.assert_true((SELECT count(*)>=5 FROM spine.case_security_source_versions
    WHERE tenant_id=case_sql_test.id(1)),'reader can see actual own tenant witnesses');
SELECT case_sql_test.expect_error(
    $$INSERT INTO spine.case_security_config_heads VALUES(case_sql_test.id(1),0)$$,
    '42501','permission denied for table case_security_config_heads');
COMMIT;
BEGIN;
SELECT case_sql_test.context(case_sql_test.id(2));
SET LOCAL ROLE case_sql_reader;
SELECT case_sql_test.assert_true((SELECT count(*)=1 AND bool_and(tenant_id=case_sql_test.id(2))
    FROM spine.case_security_source_versions),'context change exposes only second tenant witness');
COMMIT;
BEGIN;
SELECT case_sql_test.context(case_sql_test.id(1));
SELECT case_sql_test.expect_error(
    $$UPDATE spine.cards SET base='triaged' WHERE tenant_id=case_sql_test.id(2) AND card_id=case_sql_test.id(12)$$,
    'PFS03','Source row tenant differs from fence');
SELECT case_sql_test.assert_true((SELECT revision=1 FROM spine.case_security_source_versions
    WHERE tenant_id=case_sql_test.id(2) AND source_kind='card' AND source_id=case_sql_test.id(12)),
    'privileged wrong-context source attempt did not mint a witness');
DO $$ DECLARE relation_name text; privilege text; BEGIN
    FOREACH relation_name IN ARRAY ARRAY['case_security_config_heads','case_security_configs','case_security_seats',
      'case_security_jurisdictions','case_security_source_versions','case_security_assessments',
      'case_security_assessment_sources','case_security_assessment_implicated_seats'] LOOP
        PERFORM case_sql_test.assert_true((SELECT relrowsecurity AND relforcerowsecurity FROM pg_class
          WHERE oid=('spine.'||relation_name)::regclass),'RLS FORCE '||relation_name);
        FOREACH privilege IN ARRAY ARRAY['SELECT','INSERT','UPDATE','DELETE','TRUNCATE'] LOOP
            PERFORM case_sql_test.assert_true(NOT has_table_privilege('spine_app','spine.'||relation_name,privilege),
              'spine_app default denied '||relation_name||'/'||privilege);
        END LOOP;
    END LOOP;
    PERFORM case_sql_test.assert_true(NOT has_function_privilege('spine_app','spine.case_access_source_version()','EXECUTE'),
      'spine_app cannot invoke isolated witness function');
    PERFORM case_sql_test.assert_true((SELECT NOT rolcanlogin AND NOT rolsuper AND NOT rolbypassrls
      FROM pg_roles WHERE rolname='case_source_witness_writer'),'isolated witness owner is no-login ordinary role');
    PERFORM case_sql_test.assert_true((SELECT count(*)=0 FROM pg_auth_members
      WHERE roleid='case_source_witness_writer'::regrole),'no witness-owner membership granted');
END $$;
CREATE TEMP TABLE admin_fake_source(tenant_id uuid,report_id uuid) ON COMMIT DROP;
CREATE TRIGGER forged_witness AFTER INSERT ON admin_fake_source FOR EACH ROW
    EXECUTE FUNCTION spine.case_access_source_version('report','report_id');
SELECT case_sql_test.expect_error(
    $$INSERT INTO admin_fake_source VALUES(case_sql_test.id(1),case_sql_test.id(999))$$,
    'P0001','Unbound source witness trigger');
SELECT case_sql_test.assert_true((SELECT count(*)=0 FROM spine.case_security_source_versions
    WHERE tenant_id=case_sql_test.id(1) AND source_id=case_sql_test.id(999)),
    'even privileged mounting on a fake relation cannot fabricate a source witness');
COMMIT;
SELECT 'PASS: case-sql/tenant-rls-and-default-denials';

BEGIN;
SELECT case_sql_test.context(case_sql_test.id(1));
SET LOCAL ROLE case_sql_writer;
SAVEPOINT witness_discard;
INSERT INTO spine.cards(tenant_id,card_id) VALUES(case_sql_test.id(1),case_sql_test.id(19));
SELECT case_sql_test.assert_true((SELECT revision=1 AND live FROM spine.case_security_source_versions
    WHERE tenant_id=case_sql_test.id(1) AND source_kind='card' AND source_id=case_sql_test.id(19)),
    'real source and witness visible in savepoint');
ROLLBACK TO SAVEPOINT witness_discard;
SELECT case_sql_test.assert_true((SELECT count(*)=0 FROM spine.cards
    WHERE tenant_id=case_sql_test.id(1) AND card_id=case_sql_test.id(19)),'source rolled back');
SELECT case_sql_test.assert_true((SELECT count(*)=0 FROM spine.case_security_source_versions
    WHERE tenant_id=case_sql_test.id(1) AND source_id=case_sql_test.id(19)),'witness rolled back with source');
RELEASE SAVEPOINT witness_discard;
COMMIT;
SELECT 'PASS: case-sql/source-and-witness-rollback';
