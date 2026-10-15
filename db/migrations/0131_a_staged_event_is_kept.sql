-- 0131_a_staged_event_is_kept.sql — STAGING-1: EVERY STAGED EVENT IS KEPT,
-- FOR EVERY WRITER. No staged event is rewritten, deleted or truncated; the
-- one write a staged row admits is the fold's flip of `folded`, false to
-- true, with every other column byte-equal.
--
-- **THE NUMBER IS 0131, KEYED FOR THE LANDING ORDER.** The corpus must be
-- contiguous from 0001 — `test_migrations`' L3
-- (`test_migrations_exist_and_gapless`) and `infra/migrate.py`'s `capture`
-- ("migration versions must be contiguous from 0001"), which journey 4 and
-- `test_migration_release` drive. `main` took 0129 for HARDENER-1 (#327,
-- `659efeedd`, `0129_the_hardener_names_its_catalogs.sql`) and AC-10 is
-- re-keyed to 0130 (`0130_an_ambiguous_send_reconciles_or_resends.sql`)
-- and lands before this unit, so STAGING-1 takes 0131. On its own branch
-- (based on `a2eed0dfb`) 0129 and 0130 are absent and the contiguity laws
-- are red by construction; merged after both, they are green. History: a
-- first cut took 0131 on the hand's brief and the gap reddened all three
-- checks above; renumbered 0129 on 2026-10-13 (round 2), as each sibling
-- then carried; re-keyed 0131 on 2026-10-13 (round 5), the order now fixed
-- (`exchange/CHECKER_CHANGES.md`, entry 32). A collision is LOUD:
-- `spine.schema_migrations.version` is the primary key (0001).
--
-- WHOSE, AND UNDER WHAT. Investigator 5099's report of 2026-10-12
-- (`exchange/session-2026-10-11-claude/INV-STAGING-1-5099.md`, items 1 and
-- 5, shape (a)), and the hand's batch item 52 of 2026-10-12
-- (`exchange/session-2026-10-11-claude/FOUNDER-BATCH-2026-10-11.md`), which
-- records shape (a) and this record as the hand's ordinary engineering and
-- three decisions as the founder's. Written by maker 5100 (Claude Opus
-- 5.5); none of these sentences is the founder's.
--
-- WHAT WAS OPEN (measured on main at `a2eed0dfb`, every write rolled back).
-- `spine_app` holds SELECT, INSERT and UPDATE on every spine table (0116)
-- and nothing kept a staged row but 0127's `eh_staging_guard`, which keeps
-- only its own literals. So before the fold the app role could rewrite
-- every column of an ordinary staged event but `tenant_id` — the literal,
-- the payload, the `_actor` inside it, the card, the clock, the sequence —
-- and the fold sealed the rewrite (5099's rows 1-8, 34, 35); it could
-- un-flip `folded` and seal one fact twice (row 36); after the fold the
-- staged copy stayed writable while it is the product's read model (F2:
-- seventeen production read lines and six migrations' views, most not
-- filtering on `folded` — `worker.py`'s `_LIVE_RATIFICATION` (its closing
-- `NOT s.folded` clause), `notify/correction.py`'s `correction_holds`
-- (`AND NOT folded`) and `triage/ratify.py`'s `ratify` (its staged count,
-- `AND folded = false`) do, and `triage/handoff.py` reads `folded` and
-- branches on it (`_proof_status`; `_source_read`, whose rows
-- `_source_stage` branches on); outside that population, 0127's SQL
-- functions also branch on `s.folded` (`0127`:308-309, :349-350);
-- corrected 2026-10-13, door 5101's A1 in its four rounds, cited by symbol
-- so that no line number can rot); and the owner could DELETE and TRUNCATE
-- (rows 22, 23).
--
-- WHAT THIS HOLDS, FOR `spine_app` AND THE OWNER ALIKE, ON FOLDED AND
-- UNFOLDED ROWS ALIKE (the staged copy is the read model, so a guard keyed
-- on unfolded rows would leave the post-fold rewrite open):
--   * UPDATE is refused BY NAME, `staging_rows_are_kept`, unless it is
--     exactly `folded` false → true with every other column unchanged. The
--     two rows are compared WHOLE, as the text of `to_jsonb(row) - 'folded'`
--     on both sides, so a respelling jsonb's own `=` calls equal (`1.0` →
--     `1.00`) is refused beside the flip. A no-op UPDATE is refused too:
--     nothing lawful writes one — the fold flips each row once, under its
--     tenant's `chain_state` lock (`store/fold.py`'s `fold_staging`), and
--     `fold.py`'s two `SET folded = true` are the only production UPDATEs
--     of this table (5099, item 4).
--   * DELETE is refused BY NAME, `staging_rows_are_kept`. (`spine_app` holds
--     no DELETE, 0116, so its DELETE dies by privilege, 42501, first.)
--   * TRUNCATE is refused BY NAME, `staging_never_truncated`,
--     UNCONDITIONALLY. There is no lawful TRUNCATE of this table in
--     production, and an unconditional refusal reads no row — so it has no
--     EXISTS read under the invoker's FORCE RLS for another tenant's
--     setting, or no setting, to blind (door 5075's A2, 5099's F4, p2-7 and
--     p2-8). That answers item 52's decision 3 for TRUNCATE without a
--     SECURITY DEFINER.
-- Each refusal is ERRCODE 23514 with CONSTRAINT set to the refusing
-- trigger's own name (0127's convention, AC-10's shape).
--
-- THE ORDER IS PART OF THE LAW. Row triggers of one event fire in name
-- order, so `staging_…` fires after 0127's `eh_staging_guard` /
-- `eh_staging_no_truncate` and after AC-10's `resend_seal_immutable` /
-- `resend_seal_no_truncate`: their refusals keep their names when they
-- fire first (`test_governed_handoff` expects `eh_progress_binding`; AC-10's
-- harness expects `resend_seal_immutable`). Neither of those names is a
-- substring of this migration's two, so a `named=` probe cannot be
-- answered by the wrong guard. One exception to "they keep their names"
-- (door 5101's A4, 2026-10-13): a NO-OP rewrite of a 0127 row is refused
-- under this migration's name, because 0127 admits a no-op and this guard
-- refuses one.
--
-- THE RECORD (5099's shape (d), the 2026-08-21 adjudication carried
-- forward). `packages/spine/tests/test_criteria_expand.py`'s F3 (the
-- doubt-margin pass, 2026-08-21; `fix_plan.md`'s same day) measured that
-- this table carried no keeper and ruled "Permanence begins at the FOLD,
-- not at the staging INSERT." That stood for the chain: `spine.events` is
-- insert-only (0002, ENABLE ALWAYS). From this migration (0131, keyed
-- for the landing order) the staged copy —
-- the read model — is kept too, from its INSERT, for every writer short of
-- the ceilings below, and the one move it admits is the fold's. Item 52's
-- decision 1 (whether E5.4's "proof-bearing" reaches a staged row) is
-- RULED: ruling 262 of 2026-10-13 (`exchange/RULINGS_2026-10-13.md`), the
-- option he selected, "Confirm, land the guard, commit shape b wide" —
-- "The record's reading stands": permanence begins at the fold, and this
-- guard is the hardening above it.
-- The dated corrections to 0116's and 0013's over-broad headers (5099's
-- F6) are in `exchange/CHECKER_CHANGES.md`'s entry for this unit, because
-- a migration is immutable.
--
-- CEILINGS, NAMED — what this does NOT close:
-- ponytail: the HIDE — a writer's own `folded` flip before the fold is the
--   same bytes as the fold's, so it is admitted and the fold then never
--   seals that row (5099's row 33). Upgrade: an `events.staging_id` link,
--   kept out of the canonical bytes, and this guard admitting the flip only
--   when a `spine.events` row or a `staging_quarantine` row names the
--   staging_id — a later unit. AND MID-FOLD (door 5101's A3, 2026-10-13): a
--   writer's flip that commits after `fold_staging`'s SELECT and before its
--   seal makes the fold's own flip a re-flip — `store/fold.py`'s
--   `fold_staging` seal flip (the `UPDATE … SET folded = true` after its
--   `spine.events` INSERT) re-reads the committed row, OLD.folded is true,
--   and this guard refuses it; its poison path's flip (the same UPDATE after
--   the `staging_quarantine` INSERT) is refused the same way, so the
--   exception leaves `fold_staging` and that tenant's whole batch rolls
--   back. `worker.py`'s `beat` records it as a named error in its per-organ
--   `except Exception as exc:  # noqa: BLE001 — one organ, never the beat`,
--   and the batch re-folds next beat, without the raced row: driven by the
--   door, "RAISED 23514 staging_rows_are_kept", then "next fold (clean
--   beat) {'sealed': 0, 'quarantined': 0}". Before 0131 the race sealed
--   the raced row. The same upgrade closes both.
-- ponytail: a FORGED or BACKDATED INSERT — producers need INSERT, so a
--   staged row carrying a false `_actor` or an old `created_at` is admitted
--   (rows 13, 37). Upgrade: the producer's attribution checked at the
--   boundary that stages it; not a table guard.
-- ponytail: `spine_app`'s DIRECT write of the chain — an INSERT into
--   `spine.events` and an UPDATE of `chain_state` (row 47), which no
--   staging guard can see. Upgrade, RULED: ruling 262 commits shape (b
--   wide) — the fold under its own role, the chain closed to the app role
--   — as "a committed hardening before the first real campus, built when
--   your deployment hand is available" (item 52, decision 2). The hand's
--   docket carries it as FOLD-ROLE-1 (the hand's state notes,
--   `exchange/session-2026-10-11-claude/STATE-2026-10-11.md`): ruling
--   262's three closures before any real campus — the fold under its own
--   role, the chain closed to `spine_app`, DISABLE TRIGGER refused to
--   non-superusers — plus, added by the hand, the `spine.tenants.synthetic`
--   flip guard (REG-1's doors measured the app role can flip that flag).
-- ponytail: the table OWNER's `ALTER TABLE … DISABLE TRIGGER` (any owner,
--   superuser or not; p2-9) and a superuser. Upgrade, RULED: ruling 262
--   commits "the owner's DISABLE TRIGGER refused" to non-superusers in the
--   same hardening (item 52, decision 3; Q-7's posture — migrations and the
--   app under roles that own nothing); the hand's docket carries it in
--   FOLD-ROLE-1 (above). A superuser stays outside any schema guard (the
--   apply harness's own honest scope).

BEGIN;

CREATE FUNCTION spine.a_staged_event_is_kept() RETURNS trigger
LANGUAGE plpgsql AS $$
BEGIN
    IF TG_OP = 'UPDATE' THEN
        IF NOT OLD.folded AND NEW.folded
           AND (to_jsonb(OLD) - 'folded')::text
               = (to_jsonb(NEW) - 'folded')::text THEN
            RETURN NEW;
        END IF;
    END IF;
    RAISE EXCEPTION USING ERRCODE = '23514', CONSTRAINT = TG_NAME,
        MESSAGE = TG_NAME || ': a staged event is kept as it was staged — '
            'never rewritten, deleted or truncated; the one write it admits '
            'is the fold''s flip of folded from false to true';
END $$;

CREATE TRIGGER staging_rows_are_kept
    BEFORE UPDATE OR DELETE ON spine.event_staging
    FOR EACH ROW EXECUTE FUNCTION spine.a_staged_event_is_kept();
ALTER TABLE spine.event_staging
    ENABLE ALWAYS TRIGGER staging_rows_are_kept;
CREATE TRIGGER staging_never_truncated
    BEFORE TRUNCATE ON spine.event_staging
    FOR EACH STATEMENT EXECUTE FUNCTION spine.a_staged_event_is_kept();
ALTER TABLE spine.event_staging
    ENABLE ALWAYS TRIGGER staging_never_truncated;

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0131', '(computed by the apply harness at apply time)');

COMMIT;
