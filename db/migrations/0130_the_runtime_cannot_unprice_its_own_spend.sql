-- 0130_the_runtime_cannot_unprice_its_own_spend.sql — SPEND-3: the inputs
-- the spend ceiling multiplies cannot be bent by the runtime role.
--
-- **THE NUMBER IS PROVISIONAL — THE SAME COLLISION CLASS AS 0129.** Other
-- unlanded units claim the numbers around it; whichever lands second
-- renumbers, and its own witnesses re-pin.
--
-- **THE HOLE, DRIVEN BY DOOR 5001 (its A1 and A2, 2026-10-11), as
-- `spine_app`:** t6, one `spine.ai_runs` row with `tokens_in = -100000000`
-- → accepted, and the month's spend read $-299.83, `reached = False`; t7, a
-- $0 `FOUNDER_RATIFIED` row of `spine.ai_model_prices` → accepted,
-- `reached = False`; t8, a `FOUNDER_RATIFIED` route u1 → claude-fable-5-1 in
-- `spine.ai_model_routing` → accepted, and `route_in_force('u1')` answered
-- it. All three predate this unit: `spine_app` holds INSERT on every `spine`
-- table (0116, "GRANT SELECT, INSERT, UPDATE ON ALL TABLES IN SCHEMA spine
-- TO spine_app"), the token columns carry no CHECK (0004), and a price may be
-- 0 (0105). 0129 guarded the ceiling's ROW; these are the numbers the
-- ceiling is compared against.
--
-- **WHAT `spend._priced_spend` MULTIPLIES, read before writing:**
-- `ai_runs.tokens_in` and `ai_runs.tokens_out` (no CHECK until here), by
-- either the FOUNDER_RATIFIED `ai_model_prices` row for the run's pair
-- (`usd_per_mtok_in`/`_out`, each `CHECK (… >= 0)` since 0105) or the
-- ceiling row's own pair (`send_policy_value_is_typed` holds both `>= 0`;
-- the row itself is 0129's). So:
--   (a) the two token counts may not be negative (NULL stays lawful: it is
--       the never-dispatched step, and the reader prices it at 0);
--   (a′) a price is a finite number: `numeric … CHECK (… >= 0)` (0105)
--       admits 'NaN', which sorts above every number, and one NaN price
--       makes the month's sum NaN, never `>=` the ceiling — the wall fails
--       open (door 5052's A6). It admits 'Infinity' too, and that fails the
--       same way: in numeric `0 * 'Infinity'` is NaN, and the product seals
--       NULL-count rows on every pass (u5, the ceiling's abstentions, the
--       breaker's skips), which `_priced_spend` prices as `0 × price` — so
--       one Infinity price turns the month's sum NaN after the first pass
--       and the wall never trips again (door 5023's B1, door 5052's A1,
--       driven: `(spend, reached) = (nan, False)`). ~~"+Infinity passes
--       `>= 0` and trips the wall: the safe direction"~~ was false and is
--       struck. The three price columns refuse NaN and 'Infinity', to every
--       role, the owner included; '-Infinity' already fails `>= 0`.
--   (b) a FOUNDER_RATIFIED row of either authority table — his price, his
--       route — is written only by a role holding the table owner's
--       privileges (`pg_has_role(…, 'USAGE')`, as 0129 asks): the migrating
--       identity that seated 0105's rows. A SEED stays writable:
--       it is refused for dispatch (`route_in_force`) and priced nowhere
--       (`price_in_force`, `_priced_spend` read FOUNDER_RATIFIED only).
--
-- (b) covers INSERT, UPDATE and DELETE. UPDATE and DELETE are already refused
-- to everyone by 0105's statement-level insert-only triggers, which fire
-- first; this row guard is the belt on them and the only refusal of an
-- INSERT.
--
-- **0009's HOUSE RULE:** every function, catalog relation and operator in
-- the body is `pg_catalog.`-qualified (`OPERATOR(pg_catalog.=)`), the table is
-- the firing one (`TG_RELID`), and the function pins
-- `search_path = pg_catalog` as the belt (door 5052's A3; its S3s bite).
-- The two CHECKs' operators are qualified as well: they are bound by OID
-- once, at apply time, and the qualification removes even the applying
-- session's path from that choice (door 5052's round-2 A3). `ENABLE ALWAYS` on both, like
-- every guard on these tables (0105): they survive
-- `session_replication_role = replica`.
--
-- **IT BINDS THE RUNTIME ONCE GATE A SWAPS THE CONNECTION** (0129's header):
-- on the shipped superuser connection a membership test passes, as RLS is
-- inert there.
--
-- **WHAT THIS DOES NOT DO:** the sum stays per tenant (the hand's decision of
-- 17:22 IST, 2026-10-11: per tenant while one tenant runs; the insert-only
-- ledger SPEND-2 before a second), and paid reviews stay uncounted by code
-- (ruling 255; the founder's item 27 is pending). The runtime may still
-- INSERT a non-negative `ai_runs` row of its own: that can only raise the
-- sum, the fail-safe direction.
--
-- **A NULL COUNT STAYS LAWFUL: A STATED CEILING, NOT A CHECK** (door 5052's
-- A5, round 4). The database cannot tell a dispatched run sealed with NULL
-- counts from a step never dispatched, and the bytes refuse the narrower
-- rule ("a claim carries both counts or is flagged estimated"):
-- `runs.record_step` defaults both counts to NULL, and an existing fixture
-- seals a claim through that default (`test_understand.py`,
-- `test_a_run_and_its_proof_event_commit_together`). The product does not:
-- every dispatched step seals the vendor's counts or a flagged estimate
-- (H5 in `pipeline._run_pass`; 0117's `estimated_rows_carry_tokens` holds an
-- estimate to both counts) — save the sliver that function discloses for
-- itself, where "an expired-but-alive thread completing between these two
-- attribute reads can tear actual-in/NULL-out sealing unflagged" (door
-- 5052's A2): an under-count, and, with no Infinity price admissible
-- (above), not a NaN. So the runtime can UNDER-RECORD a new run of its
-- own — `_priced_spend` prices a NULL count at 0 — as it could by sealing
-- nothing; it cannot lower what is recorded (0007, insert-only) or move a
-- price, a route or the ceiling. "Cannot unprice" means that, and not
-- "cannot under-record".

BEGIN;

ALTER TABLE spine.ai_runs
    ADD CONSTRAINT ai_runs_tokens_are_not_negative
    CHECK (tokens_in OPERATOR(pg_catalog.>=) 0
           AND tokens_out OPERATOR(pg_catalog.>=) 0);

ALTER TABLE spine.ai_model_prices
    ADD CONSTRAINT ai_model_prices_are_numbers
    CHECK (usd_per_mtok_in OPERATOR(pg_catalog.<>) 'NaN'::numeric
           AND usd_per_mtok_in OPERATOR(pg_catalog.<>) 'Infinity'::numeric
           AND usd_per_mtok_cached_in OPERATOR(pg_catalog.<>) 'NaN'::numeric
           AND usd_per_mtok_cached_in OPERATOR(pg_catalog.<>) 'Infinity'::numeric
           AND usd_per_mtok_out OPERATOR(pg_catalog.<>) 'NaN'::numeric
           AND usd_per_mtok_out OPERATOR(pg_catalog.<>) 'Infinity'::numeric);

CREATE FUNCTION spine.a_ratified_row_is_written_by_migration()
RETURNS trigger LANGUAGE plpgsql SET search_path = pg_catalog AS $$
DECLARE
    ratified boolean;
BEGIN
    IF TG_OP OPERATOR(pg_catalog.=) 'INSERT' THEN
        ratified := NEW.authority OPERATOR(pg_catalog.=) 'FOUNDER_RATIFIED';
    ELSIF TG_OP OPERATOR(pg_catalog.=) 'DELETE' THEN
        ratified := OLD.authority OPERATOR(pg_catalog.=) 'FOUNDER_RATIFIED';
    ELSE
        ratified := NEW.authority OPERATOR(pg_catalog.=) 'FOUNDER_RATIFIED'
                    OR OLD.authority OPERATOR(pg_catalog.=) 'FOUNDER_RATIFIED';
    END IF;
    IF ratified AND NOT pg_catalog.pg_has_role(
               current_user,
               (SELECT c.relowner FROM pg_catalog.pg_class c
                WHERE c.oid OPERATOR(pg_catalog.=) TG_RELID),
               'USAGE') THEN
        RAISE EXCEPTION
            '% may not write a FOUNDER_RATIFIED row of %: his rows are seated '
            'by migration (D-094, 0105; SPEND-3)', current_user, TG_TABLE_NAME
            USING ERRCODE = 'insufficient_privilege';
    END IF;
    IF TG_OP OPERATOR(pg_catalog.=) 'DELETE' THEN
        RETURN OLD;
    END IF;
    RETURN NEW;
END;
$$;

CREATE TRIGGER ai_model_routing_ratified_by_migration
    BEFORE INSERT OR UPDATE OR DELETE ON spine.ai_model_routing
    FOR EACH ROW EXECUTE FUNCTION spine.a_ratified_row_is_written_by_migration();
ALTER TABLE spine.ai_model_routing
    ENABLE ALWAYS TRIGGER ai_model_routing_ratified_by_migration;

CREATE TRIGGER ai_model_prices_ratified_by_migration
    BEFORE INSERT OR UPDATE OR DELETE ON spine.ai_model_prices
    FOR EACH ROW EXECUTE FUNCTION spine.a_ratified_row_is_written_by_migration();
ALTER TABLE spine.ai_model_prices
    ENABLE ALWAYS TRIGGER ai_model_prices_ratified_by_migration;

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0130', '(computed by the apply harness at apply time)');

COMMIT;
