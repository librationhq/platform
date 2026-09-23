-- Owned fictional fixture inserted AFTER historical128 and BEFORE candidate0131.
-- These are genuinely pre-origin rows, not rows manufactured by disabling guards.
BEGIN;
INSERT INTO spine.tenants(tenant_id,slug,display_name,synthetic)
VALUES('00000000-0000-4000-8000-00000000a131','origin-legacy','Legacy Origin Campus',true);
INSERT INTO spine.cards(tenant_id,card_id)
VALUES('00000000-0000-4000-8000-00000000a131','00000000-0000-4000-8000-00000000b131');
INSERT INTO spine.reports(tenant_id,report_id,card_id,source_channel,verification_tier,
                         content_text,provenance,intake_priority)
VALUES('00000000-0000-4000-8000-00000000a131','00000000-0000-4000-8000-00000000c131',
       '00000000-0000-4000-8000-00000000b131','member_web','unverified',
       'fictional legacy source','{}','normal');
INSERT INTO spine.ai_runs(tenant_id,card_id,step,model_id,model_version,prompt_hash,
                         input_refs,output,source_refs)
VALUES('00000000-0000-4000-8000-00000000a131','00000000-0000-4000-8000-00000000b131',
       'u1','fixture','fixture','\x01','[]','{"paraphrase":"fictional legacy copy"}',
       '["report:00000000-0000-4000-8000-00000000c131"]'),
      ('00000000-0000-4000-8000-00000000a131','00000000-0000-4000-8000-00000000b131',
       'u2','fixture','fixture','\x01','[]','{}',
       '["report:{00000000-0000-4000-8000-00000000D131}","report:invalid",null]'),
      ('00000000-0000-4000-8000-00000000a131','00000000-0000-4000-8000-00000000b131',
       'u3','fixture','fixture','\x01','[]','{}','{"not":"an array"}');
COMMIT;
