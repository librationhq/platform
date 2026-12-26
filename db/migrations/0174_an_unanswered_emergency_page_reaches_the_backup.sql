-- 0174: the stale seal of an emergency page may name the campus's backup.
--
-- 0127's spine.eh_page_fact, one line changed: the seal's cascade is `backup`
-- or `none_configured`, and any other value is still refused. Whether `backup`
-- is true is the code's to know (paging._cascade), as for every other page:
-- zz_eh_page_complete asks this function again when the page is answered, and
-- the roster may have changed by then.
--
-- UNDO is a new migration that restates 0127's function, never an edit here,
-- and not before every emergency page sealed `backup` has been answered:
-- under 0127's text the answer to such a page is refused.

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
   expected:=expected||jsonb_build_object('cascade',CASE WHEN j->>'cascade'='backup' THEN 'backup' ELSE 'none_configured' END);
  END IF;
  RETURN (j-'ack_deadline')=expected AND deadline=p.ack_deadline;
 END IF;
 RETURN false;
END $$;

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0174', '(computed by the apply harness at apply time)');

COMMIT;
