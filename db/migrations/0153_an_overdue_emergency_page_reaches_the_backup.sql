-- 0153_an_overdue_emergency_page_reaches_the_backup.sql — issue #1550: an
-- overdue emergency_handoff page escalates to the campus's named backup seat
-- on call when the roster names one, under ruling 302 and ruling 15. The
-- number is provisional for local application only, not reserved; the lander
-- re-keys it (and its ledger file) at landing if a concurrent migration
-- takes 0153 first.
--
-- WHAT THIS DOES: replaces `spine.eh_page_fact(spine.pages, text, jsonb)`
-- whole (NOT SECURITY DEFINER; runs as the caller, and `spine_app` already
-- holds SELECT on `spine.oncall_roster` via 0116). Byte-identical to
-- 0127:1467-1486 except line 1467 (`CREATE OR REPLACE FUNCTION`) and line
-- 1481, so `page.stale_escalated` admits `cascade` `'none_configured'`, or
-- `'backup'` when `EXISTS (SELECT 1 FROM spine.oncall_roster r WHERE
-- r.tenant_id = p.tenant_id AND r.slot = 'backup')`. Because
-- `spine.oncall_roster` is insert-only (0134), any `backup` seal admitted
-- at escalation stays admitted on every later re-check by
-- `zz_eh_page_complete`, including acknowledgment after later roster moves.
-- Missing keys, extra keys, any other `cascade` value, and `'backup'` on a
-- campus that has never named a backup remain refused as `eh_page_binding`.
--
-- WHAT THIS SUPERSEDES IN WORDS (a landed row and a landed file are never
-- edited): 0127:1481, which pinned `eh_page_fact`'s `cascade` check to
-- `'none_configured'`; `packages/spine/triage/handoff.py:1535-1536` and
-- `:1548`, which hardcoded `'none_configured'` before PG-2 (0136); and
-- 0120's header and registry note (`0120:15-17`, `55-58`) as 0136:15-21
-- already read them.

BEGIN;

CREATE OR REPLACE FUNCTION spine.eh_page_fact(p spine.pages,l text,j jsonb) RETURNS boolean LANGUAGE plpgsql AS $$
DECLARE expected jsonb; deadline timestamptz;
BEGIN
 expected:=jsonb_build_object('page_id',p.page_id,'subject_kind','emergency_handoff','subject_id',p.subject_id);
 IF l='page.acknowledged' THEN
  RETURN p.acked_at IS NOT NULL AND j=expected||jsonb_build_object('_actor',jsonb_build_object('type','human','ref',p.acked_by));
 ELSIF l IN ('page.sent','page.stale_escalated') THEN
  IF jsonb_typeof(j->'ack_deadline') IS DISTINCT FROM 'string' THEN RETURN false; END IF;
  BEGIN deadline:=(j->>'ack_deadline')::timestamptz;
  EXCEPTION WHEN invalid_datetime_format OR datetime_field_overflow THEN RETURN false; END;
  expected:=expected||jsonb_build_object('_actor',jsonb_build_object('type','system_job','ref','paging.sweep'));
  IF l='page.sent' THEN expected:=expected||jsonb_build_object('contact',p.contact_ref,'channel',p.channel);
  ELSE
   IF p.stale_sealed_at IS NULL THEN RETURN false; END IF;
   expected:=expected||jsonb_build_object('cascade',CASE WHEN j->>'cascade'='backup' AND EXISTS(SELECT 1 FROM spine.oncall_roster r WHERE r.tenant_id=p.tenant_id AND r.slot='backup') THEN 'backup' ELSE 'none_configured' END);
  END IF;
  RETURN (j-'ack_deadline')=expected AND deadline=p.ack_deadline;
 END IF;
 RETURN false;
END $$;

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0153', '(computed by the apply harness at apply time)');

COMMIT;
