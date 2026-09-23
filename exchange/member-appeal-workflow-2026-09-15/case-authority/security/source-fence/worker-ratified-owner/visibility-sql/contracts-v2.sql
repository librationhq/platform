-- SOURCE ONLY until root owns a reviewed SQL-only rehearsal.
-- No host-file includes. prepare_queries.py inserts only its extracted PREPAREs.
\set ON_ERROR_STOP on
SET statement_timeout='10s';
SET lock_timeout='3s';
CREATE TEMP TABLE visibility_assertions (
    contract text PRIMARY KEY,
    passed boolean NOT NULL CHECK(passed)
);
GRANT INSERT,SELECT ON visibility_assertions TO ratified_visibility_candidate;
SET ROLE ratified_visibility_candidate;
-- INSERT EXTRACTED QUERY PREPARATIONS HERE
INSERT INTO visibility_assertions VALUES ('ordinary least-privilege reader',
    current_user='ratified_visibility_candidate'
    AND NOT (SELECT rolsuper OR rolbypassrls OR rolcanlogin FROM pg_roles WHERE rolname=current_user)
    AND NOT pg_has_role(current_user,'spine_app','MEMBER')
    AND NOT has_column_privilege(current_user,'spine.event_staging','payload','SELECT')
    AND NOT has_table_privilege(current_user,'spine.staging_quarantine','SELECT')
    AND NOT has_table_privilege(current_user,'spine.events','INSERT'));
RESET ROLE;
SELECT 'PASS: ordinary metadata role';

-- 1: actual old structural NULL-origin event plus a committed pending correction.
-- All event bytes/hashes here are fictional structural placeholders, not proofs.
\set tenant 'a6100000-0000-4000-8000-000000000001'
\set card 'a6101000-0000-4000-8000-000000000101'
BEGIN;
SET LOCAL app.tenant_id=:'tenant';
SET LOCAL app.tenant_transaction='a610ffff-0000-4000-8000-000000000001';
SELECT spine.enter_case_security_admission(:'tenant'::uuid);
INSERT INTO spine.cards(tenant_id,card_id,base) VALUES (:'tenant',:'card','triaged');
INSERT INTO spine.events(event_id,tenant_id,seq,card_id,literal,actor_type,actor_ref,payload,canonical_bytes,row_hash)
VALUES ('a6102000-0000-4000-8000-000000000101',:'tenant',10,:'card','claim.ratified','human',
 'a6109000-0000-4000-8000-000000000001','{"urgency":"routine"}',
 convert_to('fictional-query-fixture','UTF8'),decode(repeat('ab',32),'hex'));
INSERT INTO spine.event_staging(staging_id,tenant_id,card_id,literal,payload)
VALUES ('a6103000-0000-4000-8000-000000000101',:'tenant',:'card','claim.reratified',
 '{"urgency":"critical","_actor":{"type":"human","ref":"a6109000-0000-4000-8000-000000000001"}}');
COMMIT;
BEGIN;
SET LOCAL ROLE ratified_visibility_candidate;
SET LOCAL app.tenant_id=:'tenant';
EXECUTE visibility_claims(:'tenant'::uuid,:'card'::uuid,ARRAY['claim.ratified','claim.reratified'])
\gset claim_
INSERT INTO visibility_assertions VALUES ('pending suppresses old payload',
 :'claim_result'::jsonb='{"deferred":true,"event_id":null,"seq":null,"literal":null,"payload":null}'::jsonb);
EXECUTE visibility_queue(:'tenant'::uuid,ARRAY['claim.ratified','claim.reratified'],10)
\gset queue_
INSERT INTO visibility_assertions VALUES ('pending is counted outside ready window',
 :'queue_result'::jsonb='{"cards":[],"unclaimed":0,"deferred":1}'::jsonb);
COMMIT;
SELECT 'PASS: pending supersession';

-- Actual exact-origin publication, not a manually inserted outcome. The trigger
-- validates source/card/literal/actor/payload and deferred completion runs at COMMIT.
BEGIN;
SET LOCAL app.tenant_id=:'tenant';
INSERT INTO spine.events(event_id,tenant_id,seq,card_id,literal,actor_type,actor_ref,payload,
 canonical_bytes,row_hash,fold_staging_id)
SELECT 'a6102000-0000-4000-8000-000000000102',tenant_id,20,card_id,literal,
 payload->'_actor'->>'type',payload->'_actor'->>'ref',payload-'_actor',
 convert_to('fictional-query-fixture','UTF8'),decode(repeat('bc',32),'hex'),staging_id
FROM spine.event_staging WHERE staging_id='a6103000-0000-4000-8000-000000000101';
UPDATE spine.event_staging SET folded=true WHERE staging_id='a6103000-0000-4000-8000-000000000101';
COMMIT;
BEGIN;
SET LOCAL ROLE ratified_visibility_candidate;
SET LOCAL app.tenant_id=:'tenant';
INSERT INTO visibility_assertions VALUES ('real trigger recorded exact publication', EXISTS(
 SELECT 1 FROM spine.event_staging_outcomes
 WHERE tenant_id=:'tenant'::uuid AND staging_id='a6103000-0000-4000-8000-000000000101'
 AND event_id='a6102000-0000-4000-8000-000000000102'));
EXECUTE visibility_claims(:'tenant'::uuid,:'card'::uuid,ARRAY['claim.ratified','claim.reratified'])
\gset claim_
INSERT INTO visibility_assertions VALUES ('exact publication exposes newest identity',
 :'claim_result'::jsonb=jsonb_build_object('deferred',false,
 'event_id','a6102000-0000-4000-8000-000000000102','seq',20,
 'literal','claim.reratified','payload','{"urgency":"critical"}'::jsonb));
EXECUTE visibility_queue(:'tenant'::uuid,ARRAY['claim.ratified','claim.reratified'],10)
\gset queue_
INSERT INTO visibility_assertions VALUES ('publication clears queue deferral',
 :'queue_result'::jsonb=jsonb_build_object('cards',jsonb_build_array(:'card'),'unclaimed',0,'deferred',0));
COMMIT;
SELECT 'PASS: exact-origin publication';

-- 2: a first-only pending act is still unclaimed, never invented from staging.
\set tenant 'a6100000-0000-4000-8000-000000000002'
\set card 'a6101000-0000-4000-8000-000000000201'
BEGIN;
SET LOCAL app.tenant_id=:'tenant';
SET LOCAL app.tenant_transaction='a610ffff-0000-4000-8000-000000000002';
SELECT spine.enter_case_security_admission(:'tenant'::uuid);
INSERT INTO spine.cards(tenant_id,card_id,base) VALUES (:'tenant',:'card','triaged');
INSERT INTO spine.event_staging(staging_id,tenant_id,card_id,literal,payload)
VALUES ('a6103000-0000-4000-8000-000000000201',:'tenant',:'card','claim.ratified','{}');
COMMIT;
BEGIN;
SET LOCAL ROLE ratified_visibility_candidate;
SET LOCAL app.tenant_id=:'tenant';
EXECUTE visibility_claims(:'tenant'::uuid,:'card'::uuid,ARRAY['claim.ratified','claim.reratified'])
\gset claim_
INSERT INTO visibility_assertions VALUES ('first-only pending has no invented payload',
 :'claim_result'::jsonb='{"deferred":true,"event_id":null,"seq":null,"literal":null,"payload":null}'::jsonb);
EXECUTE visibility_queue(:'tenant'::uuid,ARRAY['claim.ratified','claim.reratified'],10)
\gset queue_
INSERT INTO visibility_assertions VALUES ('first-only pending stays unclaimed',
 :'queue_result'::jsonb='{"cards":[],"unclaimed":1,"deferred":0}'::jsonb);
COMMIT;
SELECT 'PASS: first-only pending';

-- 3: retained completed quarantine remains nonpublication, even after reconcile
-- or quarantine-row deletion. No raw quarantine access is granted to the probe.
\set tenant 'a6100000-0000-4000-8000-000000000003'
\set card 'a6101000-0000-4000-8000-000000000301'
BEGIN;
SET LOCAL app.tenant_id=:'tenant';
SET LOCAL app.tenant_transaction='a610ffff-0000-4000-8000-000000000003';
SELECT spine.enter_case_security_admission(:'tenant'::uuid);
INSERT INTO spine.cards(tenant_id,card_id,base) VALUES (:'tenant',:'card','triaged');
INSERT INTO spine.events(event_id,tenant_id,seq,card_id,literal,actor_type,actor_ref,payload,canonical_bytes,row_hash)
VALUES ('a6102000-0000-4000-8000-000000000301',:'tenant',10,:'card','claim.ratified','human',
 'a6109000-0000-4000-8000-000000000001','{}',convert_to('fictional-query-fixture','UTF8'),decode(repeat('ab',32),'hex'));
INSERT INTO spine.event_staging(staging_id,tenant_id,card_id,literal,payload)
VALUES ('a6103000-0000-4000-8000-000000000301',:'tenant',:'card','claim.reratified','{}');
INSERT INTO spine.staging_quarantine(quarantine_id,tenant_id,staging_row,reason,fold_staging_id)
SELECT 'a6104000-0000-4000-8000-000000000301',tenant_id,
 jsonb_build_object('staging_id',staging_id::text,'card_id',card_id::text,'literal',literal,'payload',payload),
 'fictional structural query quarantine',staging_id
FROM spine.event_staging WHERE staging_id='a6103000-0000-4000-8000-000000000301';
UPDATE spine.event_staging SET folded=true WHERE staging_id='a6103000-0000-4000-8000-000000000301';
COMMIT;
BEGIN;
SET LOCAL ROLE ratified_visibility_candidate;
SET LOCAL app.tenant_id=:'tenant';
EXECUTE visibility_claims(:'tenant'::uuid,:'card'::uuid,ARRAY['claim.ratified','claim.reratified'])
\gset claim_
INSERT INTO visibility_assertions VALUES ('completed quarantine defers',
 :'claim_result'::jsonb='{"deferred":true,"event_id":null,"seq":null,"literal":null,"payload":null}'::jsonb);
COMMIT;
BEGIN;
SET LOCAL app.tenant_id=:'tenant';
-- 0101 requires all three attribution fields together. This is fictional
-- metadata setup, not a human re-admission or withdrawal-authority claim.
UPDATE spine.staging_quarantine SET reconciled_at=clock_timestamp(),
 reconciled_by='a6109000-0000-4000-8000-000000000001',
 reconciled_reason='Fictional query fixture; no withdrawal authority'
 WHERE quarantine_id='a6104000-0000-4000-8000-000000000301';
COMMIT;
BEGIN;
SET LOCAL ROLE ratified_visibility_candidate;
SET LOCAL app.tenant_id=:'tenant';
EXECUTE visibility_queue(:'tenant'::uuid,ARRAY['claim.ratified','claim.reratified'],10)
\gset queue_
INSERT INTO visibility_assertions VALUES ('reconciled quarantine is not withdrawal',
 :'queue_result'::jsonb='{"cards":[],"unclaimed":0,"deferred":1}'::jsonb);
COMMIT;
BEGIN;
SET LOCAL app.tenant_id=:'tenant';
DELETE FROM spine.staging_quarantine WHERE quarantine_id='a6104000-0000-4000-8000-000000000301';
DO $$ BEGIN
  BEGIN
    DELETE FROM spine.event_staging_outcomes WHERE tenant_id='a6100000-0000-4000-8000-000000000003'
      AND staging_id='a6103000-0000-4000-8000-000000000301';
    RAISE EXCEPTION 'Expected immutable outcome refusal was absent' USING ERRCODE='ZX001';
  EXCEPTION WHEN SQLSTATE 'P0001' THEN
    IF SQLERRM <> 'Fold outcomes are immutable' THEN RAISE; END IF;
  END;
END $$;
COMMIT;
BEGIN;
SET LOCAL ROLE ratified_visibility_candidate;
SET LOCAL app.tenant_id=:'tenant';
INSERT INTO visibility_assertions VALUES ('quarantine outcome retained after refused deletion',EXISTS(
 SELECT 1 FROM spine.event_staging_outcomes WHERE tenant_id=:'tenant'::uuid
 AND staging_id='a6103000-0000-4000-8000-000000000301' AND event_id IS NULL));
EXECUTE visibility_claims(:'tenant'::uuid,:'card'::uuid,ARRAY['claim.ratified','claim.reratified'])
\gset claim_
INSERT INTO visibility_assertions VALUES ('deleted quarantine still defers retained staging',
 :'claim_result'::jsonb='{"deferred":true,"event_id":null,"seq":null,"literal":null,"payload":null}'::jsonb);
COMMIT;
SELECT 'PASS: retained quarantine is nonpublication';

-- Disclosed bound, not a safety assertion: once raw staging is removed, the
-- predicate cannot reconstruct its card/literal from the retained outcome.
BEGIN;
SET LOCAL app.tenant_id=:'tenant';
DELETE FROM spine.event_staging WHERE staging_id='a6103000-0000-4000-8000-000000000301';
COMMIT;
BEGIN;
SET LOCAL ROLE ratified_visibility_candidate;
SET LOCAL app.tenant_id=:'tenant';
EXECUTE visibility_claims(:'tenant'::uuid,:'card'::uuid,ARRAY['claim.ratified','claim.reratified'])
\gset claim_
INSERT INTO visibility_assertions VALUES ('raw removal demonstrates discoverability limit',
 :'claim_result'::jsonb=jsonb_build_object('deferred',false,
 'event_id','a6102000-0000-4000-8000-000000000301','seq',10,'literal','claim.ratified','payload','{}'::jsonb));
COMMIT;
SELECT 'PASS: raw retention limitation observed';

-- 4: completed-without-outcome and an apparently matching NULL-origin legacy
-- event both defer. Content similarity is not an exact fold-source binding.
\set tenant 'a6100000-0000-4000-8000-000000000004'
BEGIN;
SET LOCAL app.tenant_id=:'tenant';
SET LOCAL app.tenant_transaction='a610ffff-0000-4000-8000-000000000004';
SELECT spine.enter_case_security_admission(:'tenant'::uuid);
INSERT INTO spine.cards(tenant_id,card_id,base)
VALUES (:'tenant','a6101000-0000-4000-8000-000000000401','triaged'),
       (:'tenant','a6101000-0000-4000-8000-000000000402','triaged');
INSERT INTO spine.events(event_id,tenant_id,seq,card_id,literal,actor_type,actor_ref,payload,canonical_bytes,row_hash)
VALUES ('a6102000-0000-4000-8000-000000000401',:'tenant',10,'a6101000-0000-4000-8000-000000000401',
 'claim.ratified','human','a6109000-0000-4000-8000-000000000001','{}',
 convert_to('fictional-query-fixture','UTF8'),decode(repeat('ab',32),'hex')),
 ('a6102000-0000-4000-8000-000000000402',:'tenant',20,'a6101000-0000-4000-8000-000000000402',
 'claim.reratified','human','a6109000-0000-4000-8000-000000000001','{"urgency":"critical"}',
 convert_to('fictional-query-fixture','UTF8'),decode(repeat('ab',32),'hex'));
INSERT INTO spine.event_staging(staging_id,tenant_id,card_id,literal,payload,folded)
VALUES ('a6103000-0000-4000-8000-000000000401',:'tenant','a6101000-0000-4000-8000-000000000401',
 'claim.reratified','{}',true),
 ('a6103000-0000-4000-8000-000000000402',:'tenant','a6101000-0000-4000-8000-000000000402',
 'claim.reratified','{"urgency":"critical","_actor":{"type":"human","ref":"a6109000-0000-4000-8000-000000000001"}}',true);
COMMIT;
BEGIN;
SET LOCAL ROLE ratified_visibility_candidate;
SET LOCAL app.tenant_id=:'tenant';
EXECUTE visibility_claims(:'tenant'::uuid,'a6101000-0000-4000-8000-000000000401',ARRAY['claim.ratified','claim.reratified'])
\gset claim_
INSERT INTO visibility_assertions VALUES ('completed missing outcome defers',
 :'claim_result'::jsonb='{"deferred":true,"event_id":null,"seq":null,"literal":null,"payload":null}'::jsonb);
EXECUTE visibility_claims(:'tenant'::uuid,'a6101000-0000-4000-8000-000000000402',ARRAY['claim.ratified','claim.reratified'])
\gset claim_
INSERT INTO visibility_assertions VALUES ('matching legacy event is not a fold binding',
 :'claim_result'::jsonb='{"deferred":true,"event_id":null,"seq":null,"literal":null,"payload":null}'::jsonb);
EXECUTE visibility_queue(:'tenant'::uuid,ARRAY['claim.ratified','claim.reratified'],10)
\gset queue_
INSERT INTO visibility_assertions VALUES ('both retained unbound cards counted once',
 :'queue_result'::jsonb='{"cards":[],"unclaimed":0,"deferred":2}'::jsonb);
COMMIT;
SELECT 'PASS: missing and legacy bindings';

-- 5: keep_fold_source permits these post-completion metadata changes. The
-- query must not treat the immutable outcome ID alone as a current match.
\set tenant 'a6100000-0000-4000-8000-000000000005'
BEGIN;
SET LOCAL app.tenant_id=:'tenant';
SET LOCAL app.tenant_transaction='a610ffff-0000-4000-8000-000000000005';
SELECT spine.enter_case_security_admission(:'tenant'::uuid);
INSERT INTO spine.cards(tenant_id,card_id,base)
SELECT :'tenant'::uuid,('a6101000-0000-4000-8000-'||lpad(n::text,12,'0'))::uuid,'triaged'
FROM generate_series(501,503) n;
INSERT INTO spine.event_staging(staging_id,tenant_id,card_id,literal,payload)
SELECT ('a6103000-0000-4000-8000-'||lpad(n::text,12,'0'))::uuid,:'tenant'::uuid,
 ('a6101000-0000-4000-8000-'||lpad(n::text,12,'0'))::uuid,'claim.ratified',
 '{"_actor":{"type":"human","ref":"a6109000-0000-4000-8000-000000000001"}}'::jsonb
FROM generate_series(501,502) n;
INSERT INTO spine.events(event_id,tenant_id,seq,card_id,literal,actor_type,actor_ref,payload,
 canonical_bytes,row_hash,fold_staging_id)
SELECT ('a6102000-0000-4000-8000-'||right(staging_id::text,12))::uuid,tenant_id,
 right(staging_id::text,12)::bigint,card_id,literal,payload->'_actor'->>'type',
 payload->'_actor'->>'ref',payload-'_actor',convert_to('fictional-query-fixture','UTF8'),
 decode(repeat('ab',32),'hex'),staging_id
FROM spine.event_staging WHERE tenant_id=:'tenant'::uuid;
UPDATE spine.event_staging SET folded=true WHERE tenant_id=:'tenant'::uuid;
INSERT INTO spine.events(event_id,tenant_id,seq,card_id,literal,actor_type,actor_ref,payload,canonical_bytes,row_hash)
VALUES ('a6102000-0000-4000-8000-000000000503',:'tenant',503,'a6101000-0000-4000-8000-000000000503',
 'claim.ratified','human','a6109000-0000-4000-8000-000000000001','{}',
 convert_to('fictional-query-fixture','UTF8'),decode(repeat('ab',32),'hex'));
COMMIT;
BEGIN;
SET LOCAL app.tenant_id=:'tenant';
UPDATE spine.event_staging SET literal='claim.reratified'
 WHERE staging_id='a6103000-0000-4000-8000-000000000501';
UPDATE spine.event_staging SET card_id='a6101000-0000-4000-8000-000000000503'
 WHERE staging_id='a6103000-0000-4000-8000-000000000502';
COMMIT;
BEGIN;
SET LOCAL ROLE ratified_visibility_candidate;
SET LOCAL app.tenant_id=:'tenant';
EXECUTE visibility_claims(:'tenant'::uuid,'a6101000-0000-4000-8000-000000000501',ARRAY['claim.ratified','claim.reratified'])
\gset claim_
INSERT INTO visibility_assertions VALUES ('bound event with wrong current literal defers',
 :'claim_result'::jsonb='{"deferred":true,"event_id":null,"seq":null,"literal":null,"payload":null}'::jsonb);
EXECUTE visibility_claims(:'tenant'::uuid,'a6101000-0000-4000-8000-000000000503',ARRAY['claim.ratified','claim.reratified'])
\gset claim_
INSERT INTO visibility_assertions VALUES ('bound event on different current card defers',
 :'claim_result'::jsonb='{"deferred":true,"event_id":null,"seq":null,"literal":null,"payload":null}'::jsonb);
EXECUTE visibility_queue(:'tenant'::uuid,ARRAY['claim.ratified','claim.reratified'],10)
\gset queue_
INSERT INTO visibility_assertions VALUES ('metadata mismatch queue and reclassification bound',
 :'queue_result'::jsonb=jsonb_build_object('cards',jsonb_build_array('a6101000-0000-4000-8000-000000000502'),
 'unclaimed',0,'deferred',2));
COMMIT;
SELECT 'PASS: exact card and literal binding';

-- 6: twelve older deferred cards cannot occupy the ten ready slots. Twelve
-- ready cards deliberately tie on created_at to check candidate02's ID tiebreak.
\set tenant 'a6100000-0000-4000-8000-000000000006'
BEGIN;
SET LOCAL app.tenant_id=:'tenant';
SET LOCAL app.tenant_transaction='a610ffff-0000-4000-8000-000000000006';
SELECT spine.enter_case_security_admission(:'tenant'::uuid);
INSERT INTO spine.cards(tenant_id,card_id,base,created_at)
SELECT :'tenant'::uuid,('a6101000-0000-4000-8000-'||lpad(n::text,12,'0'))::uuid,'triaged',
 CASE WHEN n<=612 THEN '2026-01-01T00:00:00Z'::timestamptz ELSE '2026-02-01T00:00:00Z'::timestamptz END
FROM generate_series(601,624) n;
INSERT INTO spine.events(event_id,tenant_id,seq,card_id,literal,actor_type,actor_ref,payload,canonical_bytes,row_hash)
SELECT ('a6102000-0000-4000-8000-'||lpad(n::text,12,'0'))::uuid,:'tenant'::uuid,n,
 ('a6101000-0000-4000-8000-'||lpad(n::text,12,'0'))::uuid,'claim.ratified','human',
 'a6109000-0000-4000-8000-000000000001','{}'::jsonb,
 convert_to('fictional-query-fixture','UTF8'),decode(repeat('ab',32),'hex')
FROM generate_series(601,624) n;
INSERT INTO spine.event_staging(staging_id,tenant_id,card_id,literal,payload)
SELECT ('a6103000-0000-4000-8000-'||lpad(n::text,12,'0'))::uuid,:'tenant'::uuid,
 ('a6101000-0000-4000-8000-'||lpad(n::text,12,'0'))::uuid,'claim.reratified','{}'::jsonb
FROM generate_series(601,612) n;
COMMIT;
BEGIN;
SET LOCAL ROLE ratified_visibility_candidate;
SET LOCAL app.tenant_id=:'tenant';
EXECUTE visibility_queue(:'tenant'::uuid,ARRAY['claim.ratified','claim.reratified'],10)
\gset queue_
INSERT INTO visibility_assertions VALUES ('deferred filtered before limit and backlog uncapped',
 :'queue_result'::jsonb=jsonb_build_object('cards',
 (SELECT jsonb_agg('a6101000-0000-4000-8000-'||lpad(n::text,12,'0') ORDER BY n)
  FROM generate_series(613,622) n),'unclaimed',0,'deferred',12));
EXECUTE visibility_claims(:'tenant'::uuid,'a6101000-0000-4000-8000-000000000613',ARRAY['claim.ratified','claim.reratified'])
\gset claim_
INSERT INTO visibility_assertions VALUES ('ready queue member agrees with owned-read SQL',
 :'claim_result'::jsonb=jsonb_build_object('deferred',false,
 'event_id','a6102000-0000-4000-8000-000000000613','seq',613,'literal','claim.ratified','payload','{}'::jsonb));
COMMIT;
SELECT 'PASS: deferred backlog does not fill ready window';

-- A serial source change between queue and later selection, not a concurrency
-- or source-X test: the second actual statement must notice the new pending row.
BEGIN;
SET LOCAL app.tenant_id=:'tenant';
INSERT INTO spine.event_staging(staging_id,tenant_id,card_id,literal,payload)
VALUES ('a6103000-0000-4000-8000-000000000613',:'tenant','a6101000-0000-4000-8000-000000000613','claim.reratified','{}');
COMMIT;
BEGIN;
SET LOCAL ROLE ratified_visibility_candidate;
SET LOCAL app.tenant_id=:'tenant';
EXECUTE visibility_claims(:'tenant'::uuid,'a6101000-0000-4000-8000-000000000613',ARRAY['claim.ratified','claim.reratified'])
\gset claim_
INSERT INTO visibility_assertions VALUES ('later statement rechecks queue candidate',
 :'claim_result'::jsonb='{"deferred":true,"event_id":null,"seq":null,"literal":null,"payload":null}'::jsonb);
COMMIT;
SELECT 'PASS: later read observes newly pending candidate';

-- 7: newest means greatest chain seq, not event UUID, insertion order or time.
-- Both new events use real exact-origin INSERT triggers and completion at commit.
\set tenant 'a6100000-0000-4000-8000-000000000007'
\set card 'a6101000-0000-4000-8000-000000000701'
BEGIN;
SET LOCAL app.tenant_id=:'tenant';
SET LOCAL app.tenant_transaction='a610ffff-0000-4000-8000-000000000007';
SELECT spine.enter_case_security_admission(:'tenant'::uuid);
INSERT INTO spine.cards(tenant_id,card_id,base) VALUES (:'tenant',:'card','triaged');
INSERT INTO spine.event_staging(staging_id,tenant_id,card_id,literal,payload,created_at)
VALUES ('a6103000-0000-4000-8000-000000000701',:'tenant',:'card','claim.reratified',
 '{"urgency":"critical","_actor":{"type":"human","ref":"a6109000-0000-4000-8000-000000000001"}}','2026-01-01'),
 ('a6103000-0000-4000-8000-000000000702',:'tenant',:'card','claim.reratified',
 '{"urgency":"routine","_actor":{"type":"human","ref":"a6109000-0000-4000-8000-000000000001"}}','2026-02-01');
INSERT INTO spine.events(event_id,tenant_id,seq,card_id,literal,actor_type,actor_ref,payload,
 canonical_bytes,row_hash,fold_staging_id,recorded_at)
SELECT 'a6102000-0000-4000-8000-000000000701',tenant_id,30,card_id,literal,
 payload->'_actor'->>'type',payload->'_actor'->>'ref',payload-'_actor',
 convert_to('fictional-query-fixture','UTF8'),decode(repeat('ab',32),'hex'),staging_id,'2026-01-01'
FROM spine.event_staging WHERE staging_id='a6103000-0000-4000-8000-000000000701';
INSERT INTO spine.events(event_id,tenant_id,seq,card_id,literal,actor_type,actor_ref,payload,
 canonical_bytes,row_hash,fold_staging_id,recorded_at)
SELECT 'a6102000-0000-4000-8000-000000000702',tenant_id,20,card_id,literal,
 payload->'_actor'->>'type',payload->'_actor'->>'ref',payload-'_actor',
 convert_to('fictional-query-fixture','UTF8'),decode(repeat('ab',32),'hex'),staging_id,'2026-02-01'
FROM spine.event_staging WHERE staging_id='a6103000-0000-4000-8000-000000000702';
UPDATE spine.event_staging SET folded=true WHERE tenant_id=:'tenant'::uuid;
COMMIT;
BEGIN;
SET LOCAL ROLE ratified_visibility_candidate;
SET LOCAL app.tenant_id=:'tenant';
EXECUTE visibility_claims(:'tenant'::uuid,:'card'::uuid,ARRAY['claim.ratified','claim.reratified'])
\gset claim_
INSERT INTO visibility_assertions VALUES ('greatest seq identity and payload preserved',
 :'claim_result'::jsonb=jsonb_build_object('deferred',false,
 'event_id','a6102000-0000-4000-8000-000000000701','seq',30,
 'literal','claim.reratified','payload','{"urgency":"critical"}'::jsonb));
COMMIT;
SELECT 'PASS: newest sequence identity';

-- 8: distinct ordinary RLS contexts. Requesting the other tenant in SQL cannot
-- override current_tenant; this is not authentication of who may set that GUC.
\set tenant 'a6100000-0000-4000-8000-000000000008'
\set card 'a6101000-0000-4000-8000-000000000801'
BEGIN;
SET LOCAL app.tenant_id=:'tenant';
SET LOCAL app.tenant_transaction='a610ffff-0000-4000-8000-000000000008';
SELECT spine.enter_case_security_admission(:'tenant'::uuid);
INSERT INTO spine.cards(tenant_id,card_id,base) VALUES (:'tenant',:'card','triaged');
INSERT INTO spine.events(event_id,tenant_id,seq,card_id,literal,actor_type,actor_ref,payload,canonical_bytes,row_hash)
VALUES ('a6102000-0000-4000-8000-000000000801',:'tenant',10,:'card','claim.ratified','human',
 'a6109000-0000-4000-8000-000000000001','{}',convert_to('fictional-query-fixture','UTF8'),decode(repeat('ab',32),'hex'));
COMMIT;
\set other_tenant 'a6100000-0000-4000-8000-000000000009'
\set other_card 'a6101000-0000-4000-8000-000000000901'
BEGIN;
SET LOCAL app.tenant_id=:'other_tenant';
SET LOCAL app.tenant_transaction='a610ffff-0000-4000-8000-000000000009';
SELECT spine.enter_case_security_admission(:'other_tenant'::uuid);
INSERT INTO spine.cards(tenant_id,card_id,base) VALUES (:'other_tenant',:'other_card','triaged');
INSERT INTO spine.events(event_id,tenant_id,seq,card_id,literal,actor_type,actor_ref,payload,canonical_bytes,row_hash)
VALUES ('a6102000-0000-4000-8000-000000000901',:'other_tenant',10,:'other_card','claim.ratified','human',
 'a6109000-0000-4000-8000-000000000001','{}',convert_to('fictional-query-fixture','UTF8'),decode(repeat('ab',32),'hex'));
INSERT INTO spine.event_staging(staging_id,tenant_id,card_id,literal,payload)
VALUES ('a6103000-0000-4000-8000-000000000901',:'other_tenant',:'other_card','claim.reratified','{}');
COMMIT;
BEGIN;
SET LOCAL ROLE ratified_visibility_candidate;
SET LOCAL app.tenant_id=:'tenant';
EXECUTE visibility_queue(:'tenant'::uuid,ARRAY['claim.ratified','claim.reratified'],10)
\gset queue_
INSERT INTO visibility_assertions VALUES ('own tenant ready despite foreign pending',
 :'queue_result'::jsonb=jsonb_build_object('cards',jsonb_build_array(:'card'),'unclaimed',0,'deferred',0));
EXECUTE visibility_queue(:'other_tenant'::uuid,ARRAY['claim.ratified','claim.reratified'],10)
\gset queue_
INSERT INTO visibility_assertions VALUES ('explicit foreign queue cannot bypass RLS',
 :'queue_result'::jsonb='{"cards":[],"unclaimed":0,"deferred":0}'::jsonb);
EXECUTE visibility_claims(:'other_tenant'::uuid,:'other_card'::uuid,ARRAY['claim.ratified','claim.reratified'])
\gset claim_
INSERT INTO visibility_assertions VALUES ('explicit foreign claim and deferral hidden',
 :'claim_result'::jsonb='{"deferred":false,"event_id":null,"seq":null,"literal":null,"payload":null}'::jsonb);
COMMIT;
BEGIN;
SET LOCAL ROLE ratified_visibility_candidate;
SET LOCAL app.tenant_id=:'other_tenant';
EXECUTE visibility_queue(:'other_tenant'::uuid,ARRAY['claim.ratified','claim.reratified'],10)
\gset queue_
INSERT INTO visibility_assertions VALUES ('foreign pending fixture exists in its proper context',
 :'queue_result'::jsonb='{"cards":[],"unclaimed":0,"deferred":1}'::jsonb);
COMMIT;
SELECT 'PASS: ordinary tenant isolation';

-- Final count prevents a missing assertion block from being reported as a full
-- fixture pass. Root additionally binds the ordered PASS markers in its runner.
INSERT INTO visibility_assertions VALUES ('all expected assertions reached',
 (SELECT count(*)=27 FROM visibility_assertions));
SELECT 'PASS: complete assertion inventory';
DEALLOCATE visibility_claims;
DEALLOCATE visibility_queue;
