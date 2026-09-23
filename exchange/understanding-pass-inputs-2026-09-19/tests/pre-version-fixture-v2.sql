-- Fictional legacy source, after origin/receipt/fence schemas and BEFORE the
-- unchanged source-version schema. No trigger is disabled or witness deleted.
BEGIN;
SET LOCAL app.tenant_id='71000000-0000-4000-8000-000000000001';
SET LOCAL app.tenant_transaction='71000000-0000-4000-8000-000000000002';
INSERT INTO spine.tenants(tenant_id,slug,display_name,synthetic)
VALUES('71000000-0000-4000-8000-000000000001','capture-legacy-fixture',
       'Fictional legacy capture campus',true);
INSERT INTO spine.case_security_fences(tenant_id)
VALUES('71000000-0000-4000-8000-000000000001');
SELECT spine.enter_case_source_write('71000000-0000-4000-8000-000000000001');
INSERT INTO spine.cards(card_id,tenant_id)
VALUES('71000000-0000-4000-8000-000000000003','71000000-0000-4000-8000-000000000001');
INSERT INTO spine.reports(report_id,tenant_id,card_id,source_channel,
                          verification_tier,intake_priority,content_text,provenance)
VALUES('71000000-0000-4000-8000-000000000004','71000000-0000-4000-8000-000000000001',
       '71000000-0000-4000-8000-000000000003','member_web','unverified','normal',
       'Fictional report predating source witnesses','{"fixture":"capture-legacy"}');
COMMIT;
