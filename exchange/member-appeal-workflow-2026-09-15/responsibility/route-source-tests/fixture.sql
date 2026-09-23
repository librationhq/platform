\set ON_ERROR_STOP on
SET statement_timeout='15s';
SET lock_timeout='3s';

CREATE ROLE route_source_probe NOLOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE
    NOINHERIT NOREPLICATION NOBYPASSRLS;
GRANT USAGE ON SCHEMA spine,case_sql_test TO route_source_probe;
GRANT EXECUTE ON FUNCTION spine.appeal_route_source(uuid,uuid,uuid,jsonb),
    case_sql_test.id(integer),case_sql_test.context(uuid),
    case_sql_test.assert_true(boolean,text),case_sql_test.expect_error(text,text,text)
    TO route_source_probe;

CREATE FUNCTION case_sql_test.route_metadata() RETURNS jsonb LANGUAGE sql AS $$
    SELECT jsonb_build_object('version',1,'kind','routed',
      'expected_revisions',jsonb_build_object('answer',1),
      'duties',jsonb_build_object('answer',jsonb_build_object(
        'owner_operator_id',case_sql_test.id(201)::text,'clock_policy_ref',NULL,
        'due_at',NULL,'route_policy_ref','fictional:route-v1')),
      'recorded_by_operator_id',NULL)
$$;
CREATE FUNCTION case_sql_test.route_payload(actor jsonb) RETURNS jsonb LANGUAGE sql AS $$
    SELECT jsonb_build_object('appeal_id',case_sql_test.id(81)::text,
      'responsibility',case_sql_test.route_metadata(),'_actor',actor,
      'to',case_sql_test.id(201)::text,'reason','FICTIONAL-HIDDEN-REASON',
      'concerns',jsonb_build_object('sentinel','FICTIONAL-HIDDEN-CONCERN'),
      'by','FICTIONAL-HIDDEN-OPENER')
$$;
REVOKE ALL ON FUNCTION case_sql_test.route_metadata(),case_sql_test.route_payload(jsonb)
    FROM PUBLIC,spine_app;
GRANT EXECUTE ON FUNCTION case_sql_test.route_metadata() TO route_source_probe;

BEGIN;
SELECT case_sql_test.context(case_sql_test.id(1));
-- Structurally fictional staged claims, not authorized producers or answers.
INSERT INTO spine.event_staging(staging_id,tenant_id,card_id,literal,payload)
SELECT case_sql_test.id(n),case_sql_test.id(1),NULL,'appeal.routed',
       case_sql_test.route_payload(actor)
FROM (VALUES
 (2001,jsonb_build_object('type','human','ref',case_sql_test.id(202)::text)),
 (2002,jsonb_build_object('type','human','ref','{'||upper(case_sql_test.id(202)::text)||'}')),
 (2003,jsonb_build_object('type','human','ref','urn:uuid:'||case_sql_test.id(202)::text)),
 (2004,jsonb_build_object('type','human','ref',replace(case_sql_test.id(202)::text,'-',''))),
 (2005,jsonb_build_object('type','system_job','ref','fictional.route.worker')),
 (2006,jsonb_build_object('type','human','ref',upper(case_sql_test.id(202)::text))),
 (2030,jsonb_build_object('type','robot','ref','FICTIONAL-HIDDEN-ACTOR')),
 (2031,'["FICTIONAL-HIDDEN-ACTOR"]'::jsonb),
 (2032,jsonb_build_object('type','human','ref',case_sql_test.id(202)::text,'extra','FICTIONAL-HIDDEN-ACTOR')),
 (2033,'null'::jsonb),
 (2034,jsonb_build_object('type','human','ref',jsonb_build_object('secret','FICTIONAL-HIDDEN-ACTOR'))),
 (2035,jsonb_build_object('type','human','ref','FICTIONAL-HIDDEN-ACTOR')),
 (2036,jsonb_build_object('type','human','ref','ca5e0000_0000_0000_0000_000000000202')),
 (2037,jsonb_build_object('type','human','ref',' '||case_sql_test.id(202)::text)),
 (2038,jsonb_build_object('type','human','ref',repeat('０',32))),
 (2039,jsonb_build_object('type','system_job','ref','')),
 (2040,jsonb_build_object('type','system_job','ref','fictional hidden actor')),
 (2041,jsonb_build_object('type','system_job','ref',repeat('x',201))),
 (2042,jsonb_build_object('type','system_job','ref','fictional'||chr(10)||'actor')),
 (2043,jsonb_build_object('type','system_job','ref','fictional.actor'||chr(10))),
 (2044,jsonb_build_object('type','human','ref',case_sql_test.id(202)::text||chr(10)))
) AS actors(n,actor);

INSERT INTO spine.event_staging(staging_id,tenant_id,card_id,literal,payload)
SELECT case_sql_test.id(n),case_sql_test.id(1),NULL,literal,payload
FROM (VALUES
 (2010,'appeal.opened',case_sql_test.route_payload(jsonb_build_object('type','human','ref',case_sql_test.id(202)::text))),
 (2011,'appeal.routed',jsonb_set(case_sql_test.route_payload(jsonb_build_object('type','human','ref',case_sql_test.id(202)::text)),
   '{appeal_id}',to_jsonb(case_sql_test.id(82)::text))),
 (2013,'appeal.routed',jsonb_set(case_sql_test.route_payload(jsonb_build_object('type','human','ref',case_sql_test.id(202)::text)),
   '{responsibility,version}','1.0'::jsonb)),
 (2014,'appeal.routed',jsonb_set(case_sql_test.route_payload(jsonb_build_object('type','human','ref',case_sql_test.id(202)::text)),
   '{responsibility,version}','true'::jsonb)),
 (2015,'appeal.routed',case_sql_test.route_payload(jsonb_build_object('type','human','ref',case_sql_test.id(202)::text)) #- '{responsibility,version}'),
 (2016,'appeal.routed',jsonb_set(case_sql_test.route_payload(jsonb_build_object('type','human','ref',case_sql_test.id(202)::text)),
   '{responsibility,extra}','"FICTIONAL-HIDDEN-METADATA"'::jsonb)),
 (2050,'appeal.routed',jsonb_set(case_sql_test.route_payload(jsonb_build_object('type','human','ref',case_sql_test.id(202)::text)),
   '{to}',to_jsonb(upper(case_sql_test.id(201)::text)))),
 (2051,'appeal.routed',jsonb_set(case_sql_test.route_payload(jsonb_build_object('type','human','ref',case_sql_test.id(202)::text)),
   '{to}',to_jsonb('{'||case_sql_test.id(201)::text||'}'))),
 (2052,'appeal.routed',jsonb_set(case_sql_test.route_payload(jsonb_build_object('type','human','ref',case_sql_test.id(202)::text)),
   '{to}',to_jsonb(replace(case_sql_test.id(201)::text,'-','')))),
 (2053,'appeal.routed',jsonb_set(case_sql_test.route_payload(jsonb_build_object('type','human','ref',case_sql_test.id(202)::text)),
   '{to}','null'::jsonb)),
 (2054,'appeal.routed',jsonb_set(case_sql_test.route_payload(jsonb_build_object('type','human','ref',case_sql_test.id(202)::text)),
   '{to}','{"secret":"FICTIONAL-HIDDEN-DESTINATION"}'::jsonb)),
 (2055,'appeal.routed',jsonb_set(case_sql_test.route_payload(jsonb_build_object('type','human','ref',case_sql_test.id(202)::text)),
   '{to}',to_jsonb(case_sql_test.id(203)::text)))
) AS cases(n,literal,payload);
COMMIT;
