-- Fictional legacy identities and cross-tenant references, before0131.
BEGIN;
INSERT INTO spine.tenants(tenant_id,slug,display_name,synthetic)
VALUES('00000000-0000-4000-8000-00000000a132','second-origin-legacy','Second Legacy Campus',true);
INSERT INTO spine.cards(tenant_id,card_id)
VALUES('00000000-0000-4000-8000-00000000a132','00000000-0000-4000-8000-00000000b132');
INSERT INTO spine.reports(tenant_id,report_id,card_id,source_channel,verification_tier,
                         content_text,provenance,intake_priority)
VALUES('00000000-0000-4000-8000-00000000a132','00000000-0000-4000-8000-00000000c132',
       '00000000-0000-4000-8000-00000000b132','member_web','unverified',
       'fictional second legacy source','{}','normal');
INSERT INTO spine.ai_runs(tenant_id,card_id,step,model_id,model_version,prompt_hash,
                         input_refs,output,source_refs)
VALUES('00000000-0000-4000-8000-00000000a132','00000000-0000-4000-8000-00000000b132',
       'u1','fixture','fixture','\x01','[]','{}',
       '["report:00000000-0000-4000-8000-00000000c131", "report:00000000-0000-4000-8000-00000000c132", "report:00000000-0000-4000-8000-00000000d131", "report:00000000-0000-4000-8000-00000000d132", "report:invalid", null]');
COMMIT;
