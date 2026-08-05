-- 0063_what_the_alphabet_does_and_what_it_does_not.sql
--
-- **`0062` SAID THE NAME ALPHABET "CANNOT HOLD A SENTENCE". IT CAN, AND
-- THIS REPO ALREADY WROTE THAT DOWN.** `is_name_shaped`'s own docstring
-- (`packages/spine/workorder/contract.py`) says: *"Deliberately NOT the
-- shield: shape cannot tell a node id from a sentence in the same
-- alphabet."* A door measured mine against the live predicate:
--
--     is_name_shaped('shape_cannot_tell_a_node_id_from_a_sentence')  True
--     is_name_shaped('we.notified.everyone.in.the.building.at.2am')  True
--     is_name_shaped('AB1234')                                       True
--
-- `[!-~]{1,64}` refuses WHITESPACE and bounds LENGTH. That refuses free
-- prose and the obvious paste. It does not refuse joined text, and it
-- does not refuse a person reference — `AB1234` is the shape of a
-- `member_ref`. **The claim was the sole load-bearing argument for
-- calling the citation fields "THE ONE EXCEPTION", so its falsehood
-- made a reader conclude the shred concern was closed everywhere else.**
-- Third false sentence in this chain, and the same class each time.
--
-- **SO EVERY RESIDUAL IS NAMED HERE, NOT ONE.** `threshold_versions`
-- has no reference indirection: D-023.1's shred clock cannot reach it,
-- and E10.6 revocation cannot remove anything sealed into it.
--
--   ① **Citation prose.** A declared absence's `ratified_value`/`why`
--      are readable text by necessity. Bounded per field (500 chars)
--      AND now per ROW (32 keys, 4,000 characters of citation total —
--      a door sealed 48,522 characters across 50 lawful declarations,
--      every field inside its own cap).
--   ② **Name-shaped person references.** `AB1234`,
--      `ab1234@example.edu`, `555-0143` all pass the alphabet. Nothing
--      here distinguishes a threshold token from a member reference.
--   ③ **Joined prose.** Underscore- or dot-joined text passes, 64
--      characters at a time, unbounded in count across keys except by
--      ① 's row bound.
--
-- **WHAT ACTUALLY KEEPS PERSON-CONTENT OUT IS CALLER DISCIPLINE, NOT
-- CONSTRUCTION.** That is not closable while citations must be readable
-- and identifiers must be recordable; the honest control is that it is
-- written where the next reader meets it. There is no caller today.
--
-- **AND A LOCKOUT, WHICH IS THE COST OF THE BOUND.** `[!-~]` is ASCII
-- only, so a ratified value carrying non-ASCII has no lawful shape
-- here — including GROUNDWORK §7d row 13's own `22:00–07:00`, whose
-- EN-DASH the alphabet refuses, while Registry seed 25 commits to
-- "campus top-3 languages minimum". Widening the shared predicate is a
-- change with four other call sites and belongs to its own review, not
-- to this column's comment.
--
-- Also corrected: a bare `bool` is no longer a lawful threshold.
-- Admitting `bool` as a universal leaf (`doubt_expansion` nests one)
-- re-opened `magnitude_seeds: true` — an absence saying nothing about
-- itself — which `0062`'s predecessor refused. A threshold is a
-- QUANTITY or a DECLARATION, never a bare flag.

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
    'leaf is a number, null, a nested boolean, or a name-shaped token '
    '([!-~]{1,64}); a bare boolean is refused because a threshold is a '
    'quantity or a declaration; nesting is bounded, and so is the ROW '
    '(32 keys, 4000 chars of citation prose). WHAT THAT ALPHABET DOES: '
    'it refuses whitespace and bounds length, so it refuses free prose. '
    'WHAT IT DOES NOT DO — 0062 claimed it "cannot hold a sentence" and '
    'that is FALSE, as is_name_shaped''s own docstring says: it admits '
    'joined text and admits a name-shaped person reference (AB1234 is '
    'the shape of a member_ref). This column has NO reference '
    'indirection, so nothing sealed here can shred (D-023.1) or be '
    'revoked (E10.6): what keeps person-content out is CALLER '
    'DISCIPLINE, not construction. Cost of the bound: [!-~] is ASCII '
    'only, so a non-ASCII ratified value has no lawful shape here — '
    'including row 13''s own "22:00–07:00". The seal REFUSES rather '
    'than seal a row missing any of §5.6''s three. NOT covered by '
    'memberships_digest: §5.6 makes that a COMPONENT and the composite '
    'this whole row, so the ApprovalToken must hash all four columns, '
    'canonicalizing itself — jsonb orders keys LENGTH-first.';

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0063', '(computed by the apply harness at apply time)');

COMMIT;
