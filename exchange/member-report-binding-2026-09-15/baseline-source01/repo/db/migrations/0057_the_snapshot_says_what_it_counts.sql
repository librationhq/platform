-- 0057_the_snapshot_says_what_it_counts.sql — G-19 step 6's precondition.
--
-- `0006` created `spine.impact_snapshots` with `recipient_count integer
-- NOT NULL` and **no comment saying what it counts**. §5.5's
-- magnitude-anomaly guard parks a delta *"> 5% of the audience or > 25
-- MEMBERS"* — **members, i.e. PEOPLE** — and the criteria engine
-- produces two different numbers that could fill this column:
-- `len(recipients)`, which is one row per REASON, and
-- `len(people)`, which is one entry per PERSON after §5.5 step 5's
-- dedupe. A door had already pinned that the same member reached by a
-- membership AND by their own declaration was two recipients.
--
-- **The column is sealed IMMUTABLE** (`0006`'s `impact_snapshots_
-- insert_only`, `BEFORE UPDATE OR DELETE OR TRUNCATE`, `ENABLE
-- ALWAYS`), so a wrong count is not correctable — it is the number an
-- operator is asked to ratify, forever. The comment lands in the
-- migration that starts WRITING the column, which is this slice.

BEGIN;

COMMENT ON COLUMN spine.impact_snapshots.recipient_count IS
    'PEOPLE, not rows. §5.5''s magnitude-anomaly guard parks a delta '
    '">5% of the audience or >25 MEMBERS", so this is the count AFTER '
    'step 5''s dedupe — one entry per person, however many reasons '
    'reached them. The same member reached by a membership AND by their '
    'own declaration is ONE. Sealed immutable, so a wrong count is not '
    'correctable.';

COMMENT ON COLUMN spine.impact_snapshots.memberships_digest IS
    'A commitment to the MEMBERSHIP evidence this assessment used — '
    '§5.5''s "memberships-as-of". Digests the membership-sourced '
    'reasons only, which is what the column name says. **Declared '
    'dependencies are deliberately NOT in it**: they live in another '
    'table whose history 0055 makes whole (revoked never deleted, the '
    'declaration itself not rewritable), so they are reproducible by '
    'IMMUTABILITY rather than by digest. The residual, stated: this '
    'digest cannot DETECT a declaration change — 0055 prevents one '
    'instead.';

COMMENT ON COLUMN spine.impact_snapshots.criteria_version IS
    'The criteria ruleset this assessment ran under. **No ratified '
    'criteria-version registry exists anywhere in this repo** '
    '(measured), so the caller supplies it and the engine validates its '
    'shape — the same posture as the doubt relations and the freshness '
    'threshold. Inventing a versioning scheme here would be a '
    'vocabulary nobody ratified.';

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0057', '(computed by the apply harness at apply time)');

COMMIT;
