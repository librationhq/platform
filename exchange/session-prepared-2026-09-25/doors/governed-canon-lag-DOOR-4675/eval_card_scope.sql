-- Door 4675: evaluate the LIVE card_scope expression (read from pg_constraint) over test rows; no writes.
DO $$
DECLARE expr text; r record; ok boolean;
BEGIN
  SELECT regexp_replace(pg_get_constraintdef(oid), '^CHECK ', '') INTO expr
    FROM pg_constraint WHERE conrelid='spine.events'::regclass AND conname='card_scope';
  FOR r IN SELECT * FROM (VALUES
    ('degrade.x',           false, true ),
    ('degrade.x',           true,  false),
    ('restore.x',           true,  false),
    ('anchor.x',            true,  false),
    ('anchor.x',            false, false),
    ('restore_reach.x',     false, true ),
    ('access.member_view',  false, true ),
    ('access.member_view',  true,  false),
    ('access.other',        false, true ),
    ('appeal.answered',     true,  false),
    ('appeal.other',        false, true ),
    ('page.sent',           false, true ),
    ('page.sent',           true,  false),
    ('emergency_handoff.artifact_ratified', false, true ),
    ('emergency_handoff.artifact_ratified', true,  false),
    ('emergency_handoff.artifact_ratified', false, false),
    ('redirect.handoff_progress', false, true ),
    ('redirect.handoff_progress', true,  false)
  ) v(literal, has_card, has_scope) LOOP
    EXECUTE format('SELECT %s FROM (SELECT %L::uuid AS card_id, %L::text AS literal, %L::jsonb AS payload) s', expr,
      CASE WHEN r.has_card THEN '00000000-0000-4000-8000-000000000001' END, r.literal,
      CASE WHEN r.has_scope THEN '{"scope":"system"}' ELSE '{}' END) INTO ok;
    RAISE NOTICE '% card=% scope=% -> card_scope %', rpad(r.literal,38), r.has_card, r.has_scope, CASE WHEN ok THEN 'ADMITS' ELSE 'REFUSES' END;
  END LOOP;
END $$;
