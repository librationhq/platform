-- 0111 - A NODE ID IS A PLACE OR A THING, NEVER A WAY TO REACH A PERSON:
--        the graph gets the law the routing seam was assuming it already had.
--
-- **THE DEFECT, LIVE ON MAIN UNTIL THIS FILE** (the re-door's WAVE-3 finding
-- b47667c F1, 2026-08-21; hand-graded P1). `understand/pipeline.py`'s
-- `_an_identifier_must_be_on_the_list` carried an ABSOLUTE in its own
-- docstring - *"an address or a telephone number is refused by the membership
-- test alone, neither is on any campus list"* - and ran its person-SHAPE test
-- only over the ids that had ALREADY failed membership. The absolute was
-- false. `graph_nodes.node_id`'s only law was `^[!-~]{1,64}$` (0045, widening
-- 0043), which admits every printable ASCII byte:
--
--     mallory.witness@example.edu        LAWFUL node id
--     +1-555-0142                        LAWFUL node id
--     tel:5550142                        LAWFUL node id
--
-- Releases are DOCUMENT-DERIVED - 0032's own provenance is a facilities-plan
-- PDF - so an id like that arriving in a release is an import defect, not a
-- fantasy. Seeded in the release in force, it renders into the U3 slot and the
-- U8 campus list, the model echoes it back as rank 1, **membership PASSES**,
-- the shape half never looks at it, the pass seals `route='continue'`, and
-- `route_card` receives a way to reach a person as a CLAIM - in `ai_runs`,
-- which forbids repair. §5.1's *"a claim for the deterministic engine, never a
-- recipient list"* breached through the one field that is one step from
-- deciding who gets reached.
--
-- == THE CURE IS IN BOTH PLACES, BECAUSE ONE OF THEM CANNOT SEE THE OTHER ==
-- `pipeline.py` now runs the shape test over EVERY ref the model returned and
-- refuses `entity_addresses_a_person` even when the id IS on the list -
-- membership may not launder a person. That is the law where the MODEL'S
-- ANSWER arrives. This file is the law at the SOURCE: the graph refuses to
-- hold the shapes named below at all, so they cannot render into a prompt in
-- the first place and no later reader has to remember the rule. The seam is
-- not made redundant by this file and does not rely on it: this CHECK is a
-- regex family and `pii.addresses_a_person` is the wider reading, so the seam
-- stays the law at the answer for anything a regex here misses.
--
-- **THE APPLY IS THE SCAN.** `ALTER TABLE ... ADD CONSTRAINT ... CHECK`
-- validates every existing row, so a stored node id that violates this law
-- fails the migration LOUDLY and by name rather than being grandfathered in
-- behind a `NOT VALID`. That is deliberate: the whole point is that no such id
-- may sit in a release the prompts read from, and a campus that already has
-- one needs a human, not a silent pass.
--
-- == WHAT THE SHAPES ARE, AND WHY THEY ARE THESE ==========================
-- The regexes are `packages/spine/pii.py`'s, translated to POSIX:
--   * `@` anywhere - the EMAIL shape, tested as a plain character because a
--     node id has no lawful use for one.
--   * `PHONE`'s NANP branches (optional +CC or long-distance 1, area code
--     bare or parenthesised, then 3-4 with a separator), its bare-ten-digit
--     branch starting [2-9] (the founder's Q-39 NANP tightening), and its
--     space-grouped international branch.
--   * `ALLOWED_PHONE`'s own `555-01xx` seven-digit form. **The fictional
--     register is NOT exempted here**, for the reason `pii.addresses_a_person`
--     gives: `@example.edu` and `555-01xx` are the only person-shapes this
--     system may hold, so a check that exempted them could never fire on this
--     tree.
--   * `DIALLING_URI`'s schemes - `tel:` `sms:` `mailto:` `callto:`, matched
--     case-insensitively. A scheme is a way to reach a person whatever
--     follows it, and the digits are not the point: `sms:08001111` carries no
--     NANP shape at all. Added at the door (its D2), which measured these
--     four ADMITTED by the four classes above while
--     `pii.addresses_a_person` refused them - the store and the guard
--     disagreeing about the same id.
--
-- **A SECOND CEILING, DECLARED (the door's N9).** The scheme leg carries no
-- word boundary where `pii.DIALLING_URI` carries `\b`, so a node id that
-- ends a word in one of the four scheme names immediately before a colon -
-- `bldg-hotel:north` - is refused here and admitted by the function. No node
-- id in this tree carries a colon, and over-refusal on a name field is the
-- safe direction; it is written down rather than tightened because a regex
-- change costs more risk here than the case is worth.
--
-- **THE CEILING, DECLARED.** `pii.PHONE` carries HEX BOUNDARIES so it cannot
-- match inside a sha256 digest or a UUID; those are lookbehind assertions and
-- are not reproduced here. The cost is over-refusal: a 64-character hex node
-- id containing a ten-digit run that starts 2-9 would be refused. Node ids are
-- NAMES (`bldg-aspen`, `asset-elev-aspen-3`, `zone-north`) - nothing in this
-- tree is digest-shaped - and over-refusal on a name field fails in the safe
-- direction: a campus that wants such an id asks a human, and nobody's
-- telephone number ever became a routing target.
--
-- ALSO INSERT-ONLY AT REST (0031's trigger), so there is no UPDATE path to
-- smuggle one in after the INSERT passed.

BEGIN;

ALTER TABLE spine.graph_nodes
    ADD CONSTRAINT graph_nodes_node_id_is_not_a_way_to_reach_a_person
        CHECK (
            position('@' in node_id) = 0
            AND node_id !~ '(\+\d{1,3}[ .-]?|1[ .-])?(\(\d{3}\)[ .]?|\d{3}[ .-])\d{3}[ .-]\d{4}'
            AND node_id !~ '[2-9]\d{9}'
            AND node_id !~ '\+\d{1,3}([ .-]\d{2,4}){2,4}'
            AND node_id !~ '555[ .-]?01\d{2}'
            -- THE DIALLING SCHEMES, ADDED AT THE DOOR (its D2). Without
            -- this leg `sms:08001111`, `tel:0142`, `callto:operator-42`
            -- and `mailto:ops` were LAWFUL node ids that
            -- `pii.addresses_a_person` refuses - so the file's own
            -- sentence ("nothing can render one into a prompt in the
            -- first place") and the seam's ("the two laws agree") were
            -- false for exactly the shapes the same pass had just taught
            -- the seam to catch. A scheme is a way to reach a person
            -- whatever follows it; the digits are not the point.
            AND node_id !~* '(tel|sms|mailto|callto):'
        );

COMMENT ON CONSTRAINT graph_nodes_node_id_is_not_a_way_to_reach_a_person
    ON spine.graph_nodes IS
    'A NODE ID IS A PLACE OR A THING (0111, the re-door WAVE-3 b47667c F1, '
    '2026-08-21). 0045 left `^[!-~]{1,64}$` as the only law, so '
    '`mallory.witness@example.edu` and `+1-555-0142` were LAWFUL node ids - '
    'and releases are document-derived (0032: a facilities-plan PDF). Seeded '
    'in the release in force, such an id renders into the U3/U8 prompts, the '
    'model echoes it back, `_an_identifier_must_be_on_the_list` PASSES it on '
    'membership, its person-shape half runs only over ids membership already '
    'refused, and a way to reach a person reaches `route_card` as a sealed '
    'claim in a table that forbids repair - §5.1''s "never a recipient list" '
    'breached through `entity_ref`. The shapes are `packages/spine/pii.py`''s '
    '(EMAIL''s `@`, PHONE''s NANP + bare-ten + international branches, the '
    'register''s own 555-01xx form, and DIALLING_URI''s `tel:` `sms:` '
    '`mailto:` `callto:` schemes, case-insensitive), and the register is NOT '
    'exempted because those are the only person-shapes this system may hold. '
    'The pipeline carries the same law where the model''s answer arrives; '
    'this is the law at the source, so no prompt can ever paste one. '
    'CEILING: pii.PHONE''s hex boundaries are lookbehinds and are not '
    'reproduced, so a digest-shaped node id containing a ten-digit run could '
    'be over-refused - node ids are names, and over-refusal on a name field '
    'is the safe direction.';

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0111', '(computed by the apply harness at apply time)');

COMMIT;
