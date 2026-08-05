-- 0060_the_ratified_thresholds_are_named_not_denied.sql
--
-- **`0059` SEALED A FALSE STATEMENT AS PERMANENT GUIDANCE, AND A DOOR
-- MEASURED IT.** It said "there is no magnitude-seed registry anywhere
-- in this repo — the >5%/>25 bands appear only in prose". That is not
-- true. `GROUNDWORK.md` §7d is THE REGISTRY SEED TABLE, ratified
-- wholesale by the founder in D-048, and its own header says these are
-- *"LIVING values: changes are sealed, versioned, founder-signed, and —
-- where a value guards a floor — re-touch the approval machinery per
-- W3-5"*. W3-5 is the exact cure §5.6's threshold sentence cites.
--
--   * row 6 — *"Living-audience magnitude guard | > 5 % or > 25 members
--     parks | §5.5/B-2"*
--   * row 9 — *"Doubt-expansion ceiling (fraction of tenant population)
--     | 10 % | §5.6"*
--   * row 10 — *"Dependency-edge depth bound | 4 hops | §5.5"*
--
-- `0059` cannot be edited — it has applied, and a migration is never
-- rewritten after it applies — so this corrects it forward. **The
-- operative half of what the seal records was true** (this computation
-- consumes no magnitude seeds); **the JUSTIFICATION was false**, and
-- that is the half a reader inherits. Denying a ratified table exists
-- would have steered the ApprovalToken's builder — the one reader
-- `0059`'s comment addresses — away from the very table D-048 binds to
-- W3-5. A declared absence now CITES the ratified value it is not
-- consuming.
--
-- **AND A SECOND CORRECTION, ON A NAME.** `0059` described
-- `doubt_expansion_ceiling` as though the engine recorded §5.6's
-- ceiling. It recorded the doubt SWITCH and the relation filter — real
-- bounds, but not that ceiling, which is row 9's fraction of tenant
-- population and which nothing in this engine measures (§5.5 step 2,
-- which would, is unbuilt). Filed under the law's name it also made the
-- seal's own referee DEAD CODE for that key, because the switch dict is
-- never empty: the one threshold that most needed refusing as absent
-- was the one silently satisfied. The switch is now `doubt_expansion`,
-- and the ratified ceiling rides as a declared absence like the
-- magnitude seeds.
--
-- The residual `0059` recorded still stands and is repeated here so it
-- is not lost behind a correction: these thresholds are NOT inside
-- `memberships_digest` — §5.6 makes that digest a COMPONENT and the
-- composite this whole row — so **the ApprovalToken must hash all four
-- columns**, and must hash a canonical form it defines itself, because
-- `jsonb` normalizes key order LENGTH-first then bytewise.

BEGIN;

COMMENT ON COLUMN spine.impact_snapshots.threshold_versions IS
    'Every threshold the computation CONSUMED, plus an explicit '
    'declared ABSENCE for every threshold §5.6 names that it did not — '
    'each absence citing the RATIFIED value it is not consuming '
    '(GROUNDWORK §7d, the Registry seed table ratified wholesale in '
    'D-048: row 6 the magnitude guard, row 9 the doubt-expansion '
    'ceiling, row 10 the depth bound). 0059 said no such registry '
    'existed; that was false, and this corrects it forward because a '
    'migration is never edited after it applies. depth_bound and '
    'doubt_expansion are recorded by the step that consumed them; the '
    'Registry-side thresholds are supplied by the caller and validated '
    'here. The seal REFUSES rather than seal a row missing any of the '
    'three, because this table is INSERT-only. NOT covered by '
    'memberships_digest: §5.6 makes that a COMPONENT and the composite '
    'this whole row, so the ApprovalToken must hash all four columns, '
    'and must hash a canonical form it defines — jsonb normalizes key '
    'order LENGTH-first then bytewise, not lexicographically.';

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0060', '(computed by the apply harness at apply time)');

COMMIT;
