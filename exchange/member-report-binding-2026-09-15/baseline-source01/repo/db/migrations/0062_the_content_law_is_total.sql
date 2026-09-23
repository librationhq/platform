-- 0062_the_content_law_is_total.sql
--
-- **`0061` STATED A LAW THE CODE DID NOT IMPLEMENT, AND IT WAS FALSE ON
-- THE HAPPY PATH.** It said *"EVERY value here — from either channel —
-- must be a number or a self-describing declared absence"*. A door
-- sealed a row through the engine's own passing fixture and classified
-- every value in it: THREE of the seven the engine writes ITSELF are
-- neither — `doubt_expansion` (a dict), `ontology_release` (a string)
-- and `rules_applied` (a list). No hostile caller was required. The
-- sentence was false in the base case, in permanent guidance, on a
-- table that cannot be corrected — the same class of defect that made
-- the first door refuse this piece, recurring at step three of a
-- correction chain whose whole subject is the accuracy of the step
-- before it.
--
-- **AND THE GUARD BEHIND IT HAD BEEN NARROWED TWICE.** Round one
-- guarded one channel; round two guarded three key NAMES. A door named
-- the pattern: *"the guard was widened to cover the case I demonstrated
-- and stopped at exactly the boundary of my demonstration."* It proved
-- a bypass on `magnitude_seeds`, so the fix covered `magnitude_seeds`
-- and its two siblings — leaving every other key open, including three
-- the engine writes itself, and including registry keys that the
-- version already REFUSED had checked. That narrowing was a regression.
--
-- So the law is now TOTAL and recursive, and this states what it is:
--
--   Every leaf of every value, under every key, from either channel, is
--   a number, a boolean, null, or a NAME-SHAPED token (`[!-~]{1,64}` —
--   the same alphabet `criteria_version` is held to in this same
--   INSERT, and an alphabet that cannot hold a sentence). Keys are
--   held to it too. Nesting is bounded.
--
--   THE ONE EXCEPTION is a declared absence's `ratified_value` and
--   `why`, which are prose because a CITATION HAS TO BE READABLE. They
--   are capped at 500 characters. **This is a named residual, not a
--   closed hole:** a caller could write person-data there, in a row
--   that can never shred. It is not closable without giving up
--   citations, there is no caller today, and it is stated here rather
--   than left for a reader to discover.
--
-- Corrections run forward again; a migration is never edited after it
-- applies. `0059` said no registry existed (false) · `0060` mis-quoted
-- GROUNDWORK row 10 · `0061` claimed a law the code lacked · this one
-- states the law the code has, and the engine's own output is now
-- witnessed against it — because a law that refuses the engine's own
-- values would be the defect it guards against.

BEGIN;

COMMENT ON COLUMN spine.impact_snapshots.threshold_versions IS
    'Every threshold the computation CONSUMED, plus an explicit '
    'declared ABSENCE for every threshold §5.6 names that it did not — '
    'each absence citing the RATIFIED value it is not consuming '
    '(GROUNDWORK §7d, ratified wholesale in D-048: row 6 '
    '"Living-audience magnitude guard | > 5 % or > 25 members parks | '
    '§5.5/B-2", row 9 "Doubt-expansion ceiling (fraction of tenant '
    'population) | 10 % | §5.6", row 10 "Dependency-edge depth bound | '
    '4 hops (truncation sealed + clocked) | §5.5"). CONTENT LAW, total '
    'and recursive over every key and value from either channel: each '
    'leaf is a number, a boolean, null, or a name-shaped token '
    '([!-~]{1,64}, the alphabet criteria_version is held to in this '
    'same INSERT), keys included, nesting bounded. THE ONE EXCEPTION, '
    'named as a residual rather than hidden: a declared absence''s '
    'ratified_value and why are prose so a citation can be read, capped '
    'at 500 chars — a caller could put person-data there and this row '
    'can never shred (D-023.1). The seal REFUSES rather than seal a row '
    'missing any of §5.6''s three, because this table is INSERT-only. '
    'NOT covered by memberships_digest: §5.6 makes that a COMPONENT and '
    'the composite this whole row, so the ApprovalToken must hash all '
    'four columns, and must hash a canonical form it defines — jsonb '
    'normalizes key order LENGTH-first then bytewise.';

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0062', '(computed by the apply harness at apply time)');

COMMIT;
