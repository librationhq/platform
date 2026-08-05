-- 0059_the_threshold_set_and_what_the_digest_does_not_cover.sql
--
-- `0057` commented three columns of `spine.impact_snapshots` and skipped
-- this one, and a door found why that mattered: `threshold_versions`
-- held a freshness threshold, an ontology release and the fired rules —
-- and **none of the three thresholds §5.6 actually names.**
--
-- §5.6, verbatim: the approval commits to *"the full Registry-threshold
-- version set the computation consumed (depth bound, doubt-expansion
-- ceiling, magnitude seeds — cures W3-5: **a threshold retuned between
-- approval and replay must break the digest, or byte-reproducibility is
-- a fiction**)"*.
--
-- The depth bound and the doubt-expansion ceiling were unreachable
-- rather than forgotten: `expand()` took `max_depth`, `doubt` and
-- `doubt_relations` as PARAMETERS and never put them in its RESULT, so
-- a depth bound retuned from 3 to 2 would replay as a smaller audience
-- with nothing in the sealed row to say a threshold had moved. The step
-- that consumes a threshold now records it, so the seal never has to
-- enumerate what the steps knew.
--
-- **MAGNITUDE SEEDS ARE RECORDED AS ABSENT, NOT INVENTED.** There is no
-- magnitude-seed registry anywhere in this repo — the >5%/>25 bands
-- appear only in prose, and the guard that would consume them is §5.6
-- approval-side machinery that is unbuilt. The seal requires its caller
-- to say so explicitly, so the immutable row distinguishes "this
-- computation consumed none, and here is why" from "we forgot to write
-- it". A fabricated seed set would be worse than an empty one: it would
-- let a replay verify against a threshold no computation ever used.
--
-- ⚠ **THE RESIDUAL, FOR WHOEVER BUILDS THE ApprovalToken.** These
-- thresholds are NOT inside `memberships_digest`, and that is §5.6's
-- own decomposition, not an omission: the section defines *"the
-- impact.assessed snapshot digest — criteria version + graph release +
-- a memberships-as-of digest, AND the full Registry-threshold version
-- set"*, so the memberships digest is a COMPONENT and the composite is
-- this whole row. **The token must therefore hash all four columns.**
-- A verifier that compares only the column named `..._digest` would
-- match a snapshot whose thresholds had been retuned — which is exactly
-- the fiction §5.6 names. The token does not exist yet (it is the next
-- ruled item), so this comment is where that requirement waits for it.
-- When hashing `threshold_versions`, hash a CANONICAL form THE TOKEN
-- DEFINES. Do not inherit one: `jsonb` normalizes key order itself, and
-- MEASURED, that order is LENGTH-first then bytewise — `{"z","a","mm"}`
-- stores as `a, z, mm`, which is neither insertion nor lexicographic
-- order. A writer that "sorts keys" in Python changes nothing here; a
-- reader that assumes either ordering will hash something other than
-- what it thinks it hashed.

BEGIN;

COMMENT ON COLUMN spine.impact_snapshots.threshold_versions IS
    'Every threshold the computation CONSUMED, in §5.6''s vocabulary: '
    'depth_bound, doubt_expansion_ceiling (both halves — whether the '
    'margin was expanded at all, and which ratified relations it was '
    'narrowed to, since an unrestricted margin is a materially wider '
    'audience than a named list), and magnitude_seeds — recorded as an '
    'explicit declared ABSENCE while no magnitude-seed registry exists. '
    'The seal REFUSES rather than seal a row missing any of the three, '
    'because the row is INSERT-only and cannot be corrected. NOT '
    'covered by memberships_digest: §5.6 makes that digest a COMPONENT '
    'and the composite the whole row, so the ApprovalToken must hash '
    'all four columns — a verifier comparing only the column named '
    '"digest" would match a snapshot whose thresholds were retuned. '
    'Hash a canonical form the verifier defines: jsonb normalizes key '
    'order itself, and that order is LENGTH-first then bytewise, not '
    'lexicographic and not insertion order.';

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0059', '(computed by the apply harness at apply time)');

COMMIT;
