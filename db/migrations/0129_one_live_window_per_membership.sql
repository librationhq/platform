-- 0129_one_live_window_per_membership.sql — AC-9's 23P01 LEG: two live
-- beliefs that one member held one relation to one place, from one source,
-- over overlapping valid windows, cannot both stand.
--
-- WHOSE, AND UNDER WHAT. ARCHITECTURE §6.6 (the bitemporal law): valid time
-- is kept by `WITHOUT OVERLAPS` keys "where applicable", and temporal
-- violations "surface as exclusion-constraint errors (SQLSTATE 23P01)". The
-- table and the constraint are the as-of plan's unit U2 (investigator 4693,
-- PLAN-V5 §4). Door 4701 refused plan v4 in its round 4 and named the cure
-- plan v5 carries (`exchange/PRESUMED_RULINGS.md`, PR-183); it signed v5
-- SAFE in its round 5 (`exchange/session-prepared-2026-09-25/doors/
-- as-of-valid-time-PLAN-DOOR-4701/RECHECK-4-REPORT.md` at records commit
-- e884b36e9, which also holds PLAN-V5 and is not an ancestor of main at
-- a2eed0dfb). The extension is the founder's ruling 133 of 2026-09-30,
-- asked of exactly this constraint ("the
-- constraint that makes two live overlapping beliefs fail loudly needs a
-- second database extension") and answered "Take it". The SQL below is that
-- plan's, unchanged but for the comment. Written by maker 5024; none of these
-- sentences is the founder's.
--
-- WHY THIS TABLE. `spine.memberships` (0050/0051) carries both a valid
-- window (`valid_from`/`valid_to`) and a belief history (`superseded_at`),
-- and it is what the criteria engine reads to decide who is affected: two
-- live overlapping beliefs there are a lie that reaches people. Ruling 133
-- was asked of this constraint. The graph's releases carry no valid range
-- (0031, 0039: a ratification date), so an exclusion over them needs a
-- design decision canon does not make. (0127's emergency-handoff artifacts
-- carry a window, `valid_from`/`expires_at`; whether two of their revisions
-- may overlap is that unit's question, not this file's.)
--
-- WHAT IT REFUSES AND WHAT IT DOES NOT. Only rows live NOW (superseded_at IS
-- NULL) are compared, so the writer contract is "supersede first, then
-- insert" — the plan's door measured supersede-then-insert landing and
-- insert-then-supersede refused 23P01. The range is half-open '[)', so a
-- window ending at b and the next starting at b do not overlap. An identical
-- row still meets 0051's natural key (23505) first.
--
-- NO PRODUCT WRITER EXISTS. No module under packages/ outside its tests,
-- and nothing in tools/ or db/apply_harness.py, writes this table (grep, at
-- a2eed0dfb); the first writer — an SIS adapter — owes the catch
-- that turns 23P01 into a refusal naming this constraint. No PERIOD foreign
-- key exists, so §6.6's adjacent-parent-windows FK case is not this file's.
--
-- THE NUMBER'S COLLISION CLASS. 0129 is the next number after main's last
-- (0128) at a2eed0dfb. Other unlanded units also plan a migration at the
-- next number (the as-of plan's U1; send-crash recovery), and two files at
-- one number collide on `spine.schema_migrations`' primary key at apply
-- time: the number is taken at integration (SR-3) and renumbered if another
-- lands first.
--
-- COST. The plan's door measured 162–305 ms on an empty table and 6.76 s over
-- 120,000 rows, under ACCESS EXCLUSIVE; no trigger and no RLS anchor moves.

BEGIN;

CREATE EXTENSION IF NOT EXISTS btree_gist;

ALTER TABLE spine.memberships
    ADD CONSTRAINT memberships_one_live_window_per_source
    EXCLUDE USING gist (tenant_id WITH =, member_ref WITH =, entity_ref WITH =,
        relation WITH =, source WITH =,
        tstzrange(valid_from, valid_to, '[)') WITH &&)
    WHERE (superseded_at IS NULL);

COMMENT ON CONSTRAINT memberships_one_live_window_per_source
    ON spine.memberships IS
    'Two live beliefs of one source about one member''s one relation to one '
    'place may not overlap in valid time: one of them is false. Refused as '
    'SQLSTATE 23P01 naming this constraint. Supersede the old belief first, '
    'then mirror the new window. Ruling 133; ARCHITECTURE section 6.6.';

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0129', '(computed by the apply harness at apply time)');

COMMIT;
