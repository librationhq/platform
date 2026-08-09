-- 0085 — Q-20 seeded as ruled: the six send classes are NAMED.
--
-- **THE AUTHORITY IS THE FOUNDER'S RULING (card 9, 2026-08-09).** AC-2's
-- ratified floor names a "6-send-class × 3-lock matrix", but the six were
-- never enumerated anywhere — the floor was unclosable by anyone until a
-- founder named them. He ruled this list AS THE WORKING SEED, final
-- confirmation reserved for the pilot; each row says exactly that.
--
-- HONEST SCOPE: these six enumerate the AUDIENCE-NOTICE class dimension
-- the matrix needs. Canon separately names OPERATIONAL lock-bearing
-- classes (U6's clarify sends — reporter-only, template-bound; BP-6's
-- governed broadcast asks; the class that must survive a handoff) —
-- those are locks carried where they live, not rows here, and this
-- table does not restate them.
--
-- GLOBAL table (like send_policy): platform reference rows, no tenant
-- rows and no person data, ever. Registered in both global censuses.

BEGIN;

CREATE TABLE spine.send_classes (
    class      text PRIMARY KEY CHECK (class ~ '^[a-z_]{3,40}$'),
    summary    text NOT NULL CHECK (length(summary) BETWEEN 10 AND 300),
    ratified_by text NOT NULL,
    ratified_at date NOT NULL
);

INSERT INTO spine.send_classes (class, summary, ratified_by, ratified_at) VALUES
 ('emergency_alert',
  'imminent danger to life or safety; the class that overrides holds',
  'founder-seeded (card 9, Q-20): ruled as the working seed; final ratification at the pilot', '2026-08-09'),
 ('safety_notice',
  'a safety condition needing awareness, not evacuation',
  'founder-seeded (card 9, Q-20): ruled as the working seed; final ratification at the pilot', '2026-08-09'),
 ('service_disruption',
  'utilities, facilities, transit — continuity of daily service',
  'founder-seeded (card 9, Q-20): ruled as the working seed; final ratification at the pilot', '2026-08-09'),
 ('health_advisory',
  'public-health guidance to a defined campus audience',
  'founder-seeded (card 9, Q-20): ruled as the working seed; final ratification at the pilot', '2026-08-09'),
 ('administrative_required',
  'action a member must take with an institutional deadline',
  'founder-seeded (card 9, Q-20): ruled as the working seed; final ratification at the pilot', '2026-08-09'),
 ('community_notice',
  'the routine voice — events, closures, the ordinary campus day',
  'founder-seeded (card 9, Q-20): ruled as the working seed; final ratification at the pilot', '2026-08-09');

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0085', '(computed by the apply harness at apply time)');

COMMIT;
