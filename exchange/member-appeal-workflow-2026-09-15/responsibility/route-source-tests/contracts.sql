\set ON_ERROR_STOP on
\pset tuples_only on
\pset format unaligned
SET statement_timeout='15s';
SET lock_timeout='3s';

BEGIN;
SELECT case_sql_test.context(case_sql_test.id(1));
SET LOCAL ROLE route_source_probe;
SELECT case_sql_test.assert_true((SELECT NOT rolsuper AND NOT rolbypassrls AND NOT rolinherit
    FROM pg_roles WHERE rolname=current_user),'ordinary projection role');
SELECT case_sql_test.assert_true(NOT pg_has_role(current_user,'appeal_route_source_reader','MEMBER'),
    'caller cannot become source owner');
SELECT case_sql_test.assert_true(NOT has_column_privilege(current_user,'spine.event_staging','payload','SELECT')
    AND NOT has_column_privilege(current_user,'spine.appeals','concerns','SELECT')
    AND NOT has_column_privilege(current_user,'spine.appeals','opened_by','SELECT'),'no raw source privileges');
SELECT case_sql_test.expect_error('SELECT payload FROM spine.event_staging LIMIT 1',
    '42501','permission denied for table event_staging');
SELECT case_sql_test.expect_error('SELECT concerns FROM spine.appeals LIMIT 1',
    '42501','permission denied for table appeals');
SELECT case_sql_test.expect_error('SELECT opened_by FROM spine.appeals LIMIT 1',
    '42501','permission denied for table appeals');
DO $$ DECLARE r record; BEGIN
    SELECT * INTO STRICT r FROM spine.appeal_route_source(case_sql_test.id(1),case_sql_test.id(81),
      case_sql_test.id(2001),case_sql_test.route_metadata());
    PERFORM case_sql_test.assert_true(r.card_id IS NULL AND r.created_at IS NOT NULL
      AND r.appeal_matches AND r.metadata_matches AND r.actor_shape_valid AND r.actor_reference_valid
      AND r.actor_type='human' AND r.actor_ref=case_sql_test.id(202)::text
      AND r.destination_operator_id=case_sql_test.id(201),'actual canonical safe projection');
    PERFORM case_sql_test.assert_true(NOT (to_jsonb(r) ?| ARRAY['payload','concerns','opened_by','reason','responsibility','by'])
      AND position('FICTIONAL-HIDDEN' IN to_jsonb(r)::text)=0,'no raw field or sentinel projection');
END $$;
COMMIT;
SELECT 'PASS: route-source/ordinary-role-boundary';

BEGIN;
SELECT case_sql_test.context(case_sql_test.id(1));
SET LOCAL ROLE route_source_probe;
SELECT case_sql_test.assert_true((SELECT count(*)=0 FROM spine.appeal_route_source(case_sql_test.id(2),
    case_sql_test.id(81),case_sql_test.id(2001),case_sql_test.route_metadata())),'wrong requested tenant');
SELECT case_sql_test.assert_true((SELECT count(*)=0 FROM spine.appeal_route_source(case_sql_test.id(1),
    case_sql_test.id(81),case_sql_test.id(2010),case_sql_test.route_metadata())),'wrong literal');
SELECT case_sql_test.assert_true((SELECT count(*)=0 FROM spine.appeal_route_source(case_sql_test.id(1),
    case_sql_test.id(81),case_sql_test.id(2999),case_sql_test.route_metadata())),'absent source');
SELECT case_sql_test.assert_true((SELECT appeal_matches IS FALSE FROM spine.appeal_route_source(case_sql_test.id(1),
    case_sql_test.id(81),case_sql_test.id(2011),case_sql_test.route_metadata())),'source appeal mismatch');
SELECT case_sql_test.assert_true((SELECT appeal_matches IS FALSE FROM spine.appeal_route_source(case_sql_test.id(1),
    case_sql_test.id(82),case_sql_test.id(2001),case_sql_test.route_metadata())),'requested appeal mismatch');
SELECT case_sql_test.context(case_sql_test.id(2));
SELECT case_sql_test.assert_true((SELECT count(*)=0 FROM spine.appeal_route_source(case_sql_test.id(2),
    case_sql_test.id(81),case_sql_test.id(2001),case_sql_test.route_metadata())),'RLS hides other tenant source');
COMMIT;
SELECT 'PASS: route-source/source-correlation';

BEGIN;
SELECT case_sql_test.context(case_sql_test.id(1));
SET LOCAL ROLE route_source_probe;
DO $$ DECLARE n integer; r record; BEGIN
    FOREACH n IN ARRAY ARRAY[2013,2014,2015,2016] LOOP
        SELECT * INTO STRICT r FROM spine.appeal_route_source(case_sql_test.id(1),case_sql_test.id(81),
          case_sql_test.id(n),case_sql_test.route_metadata());
        PERFORM case_sql_test.assert_true(r.metadata_matches IS FALSE,'decimal/bool/missing/extra metadata '||n);
        PERFORM case_sql_test.assert_true(position('FICTIONAL-HIDDEN' IN to_jsonb(r)::text)=0,'no mismatched metadata echo');
    END LOOP;
    SELECT * INTO STRICT r FROM spine.appeal_route_source(case_sql_test.id(1),case_sql_test.id(81),
      case_sql_test.id(2001),jsonb_set(case_sql_test.route_metadata(),'{version}','1.0'::jsonb));
    PERFORM case_sql_test.assert_true(r.metadata_matches IS FALSE,'decimal expected metadata differs from integer source');
    SELECT * INTO STRICT r FROM spine.appeal_route_source(case_sql_test.id(1),case_sql_test.id(81),
      case_sql_test.id(2001),NULL);
    PERFORM case_sql_test.assert_true(r.metadata_matches IS FALSE,'NULL expected metadata cannot match');
END $$;
COMMIT;
SELECT 'PASS: route-source/strict-metadata';

BEGIN;
SELECT case_sql_test.context(case_sql_test.id(1));
SET LOCAL ROLE route_source_probe;
DO $$ DECLARE n integer; r record; BEGIN
    FOREACH n IN ARRAY ARRAY[2001,2002,2003,2004,2006] LOOP
        SELECT * INTO STRICT r FROM spine.appeal_route_source(case_sql_test.id(1),case_sql_test.id(81),
          case_sql_test.id(n),case_sql_test.route_metadata());
        PERFORM case_sql_test.assert_true(r.actor_shape_valid AND r.actor_reference_valid
          AND r.actor_type='human' AND r.actor_ref=case_sql_test.id(202)::text,'ordinary human UUID form '||n);
    END LOOP;
    SELECT * INTO STRICT r FROM spine.appeal_route_source(case_sql_test.id(1),case_sql_test.id(81),
      case_sql_test.id(2005),case_sql_test.route_metadata());
    PERFORM case_sql_test.assert_true(r.actor_shape_valid AND r.actor_reference_valid
      AND r.actor_type='system_job' AND r.actor_ref='fictional.route.worker','system_job remains accepted structurally');
    FOREACH n IN ARRAY ARRAY[2030,2031,2032,2033,2034,2035,2036,2037,2038,2039,2040,2041,2042,2043,2044] LOOP
        SELECT * INTO STRICT r FROM spine.appeal_route_source(case_sql_test.id(1),case_sql_test.id(81),
          case_sql_test.id(n),case_sql_test.route_metadata());
        PERFORM case_sql_test.assert_true(r.actor_reference_valid IS FALSE
          AND r.actor_type IS NULL AND r.actor_ref IS NULL,'malformed actor suppressed '||n);
        IF n<=2033 THEN
            PERFORM case_sql_test.assert_true(r.actor_shape_valid IS FALSE,'malformed actor shape '||n);
        ELSE
            PERFORM case_sql_test.assert_true(r.actor_shape_valid IS TRUE,'shape retained apart from malformed reference '||n);
        END IF;
    END LOOP;
END $$;
COMMIT;
SELECT 'PASS: route-source/actor-structure-no-echo';

BEGIN;
SELECT case_sql_test.context(case_sql_test.id(1));
SET LOCAL ROLE route_source_probe;
DO $$ DECLARE n integer; r record; BEGIN
    FOREACH n IN ARRAY ARRAY[2050,2051,2052,2053,2054] LOOP
        SELECT * INTO STRICT r FROM spine.appeal_route_source(case_sql_test.id(1),case_sql_test.id(81),
          case_sql_test.id(n),case_sql_test.route_metadata());
        PERFORM case_sql_test.assert_true(r.destination_operator_id IS NULL,'noncanonical/malformed destination '||n);
        PERFORM case_sql_test.assert_true(position('FICTIONAL-HIDDEN' IN to_jsonb(r)::text)=0,'no invalid destination echo');
    END LOOP;
    SELECT * INTO STRICT r FROM spine.appeal_route_source(case_sql_test.id(1),case_sql_test.id(81),
      case_sql_test.id(2055),case_sql_test.route_metadata());
    PERFORM case_sql_test.assert_true(r.destination_operator_id=case_sql_test.id(203)
      AND r.destination_operator_id<>case_sql_test.id(201),'typed differing destination remains visible to Python correlation check');
END $$;
COMMIT;
SELECT 'PASS: route-source/exact-destination';

BEGIN;
SELECT case_sql_test.context(case_sql_test.id(1));
SELECT case_sql_test.assert_true((SELECT NOT rolcanlogin AND NOT rolsuper AND NOT rolbypassrls
    FROM pg_roles WHERE rolname='appeal_route_source_reader'),'isolated ordinary function owner');
SELECT case_sql_test.assert_true((SELECT count(*)=0 FROM pg_auth_members
    WHERE roleid='appeal_route_source_reader'::regrole),'owner has no members');
SELECT case_sql_test.assert_true(NOT has_function_privilege('spine_app',
    'spine.appeal_route_source(uuid,uuid,uuid,jsonb)','EXECUTE'),'no inherited spine_app function access');
SELECT case_sql_test.assert_true(has_column_privilege('appeal_route_source_reader','spine.event_staging','staging_id','UPDATE')
    AND NOT has_column_privilege('appeal_route_source_reader','spine.event_staging','payload','UPDATE'),
    'owner has key-lock privilege without payload mutation privilege');
SAVEPOINT transient_source;
INSERT INTO spine.event_staging(staging_id,tenant_id,card_id,literal,payload)
VALUES(case_sql_test.id(2060),case_sql_test.id(1),NULL,'appeal.routed',
    case_sql_test.route_payload(jsonb_build_object('type','human','ref',case_sql_test.id(202)::text)));
SET LOCAL ROLE route_source_probe;
SELECT case_sql_test.assert_true((SELECT appeal_matches AND metadata_matches AND actor_reference_valid
    FROM spine.appeal_route_source(case_sql_test.id(1),case_sql_test.id(81),case_sql_test.id(2060),
    case_sql_test.route_metadata())),'source visible within savepoint');
RESET ROLE;
ROLLBACK TO SAVEPOINT transient_source;
SET LOCAL ROLE route_source_probe;
SELECT case_sql_test.assert_true((SELECT count(*)=0 FROM spine.appeal_route_source(case_sql_test.id(1),
    case_sql_test.id(81),case_sql_test.id(2060),case_sql_test.route_metadata())),'rollback removes actual staged source');
RESET ROLE;
RELEASE SAVEPOINT transient_source;
SELECT case_sql_test.assert_true((SELECT count(*)=33 FROM spine.event_staging
    WHERE tenant_id=case_sql_test.id(1) AND staging_id>=case_sql_test.id(2001)
      AND staging_id<=case_sql_test.id(2055)),'projection did not add/remove staged sources');
COMMIT;
SELECT 'PASS: route-source/owner-and-rollback';
