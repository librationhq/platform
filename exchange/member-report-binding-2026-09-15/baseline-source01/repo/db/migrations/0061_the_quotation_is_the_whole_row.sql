-- 0061_the_quotation_is_the_whole_row.sql
--
-- **`0060`'s SUBJECT WAS QUOTATION ACCURACY ABOUT GROUNDWORK §7d, AND
-- IT MIS-QUOTED ONE OF THE THREE ROWS IT QUOTED.** A door checked all
-- three character by character. Rows 6 and 9 are verbatim. Row 10 reads
--
--     | 10 | Dependency-edge depth bound | 4 hops (truncation sealed +
--     clocked) | §5.5 |
--
-- and `0060` rendered it as *"Dependency-edge depth bound | 4 hops |
-- §5.5"* — dropping "(truncation sealed + clocked)" while keeping the
-- same quoted pipe-delimited form as the two rows that ARE verbatim.
--
-- The value is right and nothing downstream is wrong because of it. It
-- is corrected anyway, for two reasons. **The dropped clause is not
-- decoration** — "truncation sealed + clocked" is the ratified
-- requirement that hitting the bound be a VISIBLE narrowing, which is
-- the whole reason `Expansion` carries `truncated_at_depth` beside its
-- result. A reader who inherits the abridged quote inherits a depth
-- bound with no obligation attached. **And a silent abridgement inside
-- quotation marks, in a migration about quoting this table correctly,
-- is the failure it was written to correct** — one register quieter.
--
-- This is why the correction runs forward again rather than editing
-- `0060`: a migration is never rewritten after it applies.

BEGIN;

COMMENT ON COLUMN spine.impact_snapshots.threshold_versions IS
    'Every threshold the computation CONSUMED, plus an explicit '
    'declared ABSENCE for every threshold §5.6 names that it did not — '
    'each absence citing the RATIFIED value it is not consuming '
    '(GROUNDWORK §7d, the Registry seed table ratified wholesale in '
    'D-048: row 6 "Living-audience magnitude guard | > 5 % or > 25 '
    'members parks | §5.5/B-2", row 9 "Doubt-expansion ceiling '
    '(fraction of tenant population) | 10 % | §5.6", row 10 '
    '"Dependency-edge depth bound | 4 hops (truncation sealed + '
    'clocked) | §5.5" — row 10 quoted WHOLE here because 0060 dropped '
    'its parenthetical, and that clause is the ratified obligation '
    'that hitting the bound be a visible narrowing). 0059 said no such '
    'registry existed; that was false. Corrections run forward because '
    'a migration is never edited after it applies. depth_bound and '
    'doubt_expansion are recorded by the step that consumed them; the '
    'Registry-side thresholds are supplied by the caller. EVERY value '
    'here — from either channel — must be a number or a self-describing '
    'declared absence: 0060 said "validated here" when the law ran over '
    'one of the two channels and checked key names rather than content. '
    'The seal REFUSES rather than seal a row missing any of the three, '
    'because this table is INSERT-only. NOT covered by '
    'memberships_digest: §5.6 makes that a COMPONENT and the composite '
    'this whole row, so the ApprovalToken must hash all four columns, '
    'and must hash a canonical form it defines — jsonb normalizes key '
    'order LENGTH-first then bytewise, not lexicographically.';

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0061', '(computed by the apply harness at apply time)');

COMMIT;
