-- 0085 — Q-20 seeded as ruled: the six send classes are NAMED.
--
-- **THE AUTHORITY IS THE FOUNDER'S RULING (card 9, 2026-08-09; axis
-- re-ruled ORTHOGONAL the same day after a door caught the briefing's
-- scoping error).** THE HONEST RECORD: AC-2's "6-send-class × 3-lock
-- matrix" refers to the LIFECYCLE axis, which was already enumerated in
-- exchange/sealed-lane/DIRECTED_FLOORS.md:31 (initial notice · update ·
-- correction · clarify · reporter ride-back · affected-sample ask) —
-- the door's Q-20 briefing had scoped its search too narrowly and told
-- the founder no list existed; he ruled on that false premise, the
-- vocabulary door caught it, and he RE-RULED: the two axes are
-- ORTHOGONAL and both stand. THIS table is his TOPIC/SEVERITY axis for
-- audience notices. It does not close AC-2 and claims nothing about it.
--
-- HONEST SCOPE: canon's lock-bearing classes carry their own locks
-- where they live (U6's clarify sends — reporter-only, template-bound; BP-6's
-- ride-back and affected-sample asks — reporter/sample-scoped,
-- template-bound; the life-safety handoff — the one class that must
-- survive zero-send). This table does not restate them.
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
  'SEED AWAITING RATIFICATION (Q-20 topic axis; founder-seeded card 9 + orthogonal re-rule 2026-08-09)', '2026-08-09'),
 ('safety_notice',
  'a safety condition needing awareness, not evacuation',
  'SEED AWAITING RATIFICATION (Q-20 topic axis; founder-seeded card 9 + orthogonal re-rule 2026-08-09)', '2026-08-09'),
 ('service_disruption',
  'utilities, facilities, transit — continuity of daily service',
  'SEED AWAITING RATIFICATION (Q-20 topic axis; founder-seeded card 9 + orthogonal re-rule 2026-08-09)', '2026-08-09'),
 ('health_advisory',
  'public-health guidance to a defined campus audience',
  'SEED AWAITING RATIFICATION (Q-20 topic axis; founder-seeded card 9 + orthogonal re-rule 2026-08-09)', '2026-08-09'),
 ('administrative_required',
  'action a member must take with an institutional deadline',
  'SEED AWAITING RATIFICATION (Q-20 topic axis; founder-seeded card 9 + orthogonal re-rule 2026-08-09)', '2026-08-09'),
 ('community_notice',
  'the routine voice — events, closures, the ordinary campus day',
  'SEED AWAITING RATIFICATION (Q-20 topic axis; founder-seeded card 9 + orthogonal re-rule 2026-08-09)', '2026-08-09');

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0085', '(computed by the apply harness at apply time)');

COMMIT;
