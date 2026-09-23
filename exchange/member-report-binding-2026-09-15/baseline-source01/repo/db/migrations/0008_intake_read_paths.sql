-- 0008_intake_read_paths.sql — the flood damper's own reads, indexed
-- (G-13; the round-1 door's docketed F12). Migration zero closed at
-- 0007; this is the first FORWARD migration.
--
-- WHY IT COULD NOT WAIT: §5.0 step 4's rate limit is a DENIAL-OF-SERVICE
-- defence, and until this file every read it makes was a sequential
-- scan. The admission check counted the tenant's recent `unverified`
-- reports by reading EVERY report ever written — on the arrival path,
-- twice per submission — and the drain sorted the tenant's whole queue
-- to claim one row. A defence whose own cost grows with the attack it
-- damps is not a defence; it is a second target. This is the one open
-- item that got worse with every report the system accepted.
--
-- THIS FILE ADDS INDEXES AND NOTHING ELSE. It creates no table, alters
-- no type, drops no constraint, and changes no domain. That is a
-- deliberate correction: the first version of 0008 converted `priority`
-- into an ENUM so the law's claim order would live in the type, and the
-- door refused it on two grounds worth recording here, because the next
-- forward migration will face the same temptation.
--
--   (1) The stated justification was false. It claimed "no btree can
--       serve an ORDER BY on a function of a bound parameter, so the
--       index alone would be an ornament." Literally true, materially
--       false — the priority list was a bound PARAMETER only by an
--       earlier arbitrary choice. It is a CONSTANT OF THE LAW, not
--       caller input. `array_position` is IMMUTABLE, so writing the
--       law's list where it belongs (inline, in the statement) makes
--       the ordering indexable by an ordinary expression index, with
--       the column left alone.
--   (2) A type change is not expand-contract (E12.3, E5.6). New code
--       against the old schema sorted `priority` ALPHABETICALLY —
--       which puts `tripwire_lexicon` LAST, behind every ordinary
--       report — and did so SILENTLY, returning success while the
--       queue drained emergencies last. Keeping the law in the
--       STATEMENT means a schema skew can only ever make the claim
--       SLOW, never WRONG. That asymmetry is the whole argument.
--
-- FOUR READS ON THE ARRIVAL PATH, THREE INDEXES. All four are named
-- here, because the first version of this file named one ceiling as
-- unfixable while leaving a second unnamed — three of the four live on
-- `spine.intake_overflow`, one on `spine.reports`:
--   · the CLAIM     (queue) — tenant → the law's order → oldest first;
--   · the AGE       (queue) — min(enqueued_at), which is leg 4's
--     queue-age alarm reading. It cannot ride the claim index
--     (`enqueued_at` sits third there, behind an unconstrained
--     `priority`, so no MIN optimization is possible), and an alarm that
--     slows down as the queue it watches grows is an alarm that fails
--     when it is needed;
--   · the BACKLOG   (queue) — the pressure count. It gets no index OF
--     ITS OWN because `intake_overflow_age`'s `(tenant_id, …)` prefix
--     already serves it; the `LIMIT cap` added in `damper.py` then caps
--     the rows RETURNED. Both halves are load-bearing and neither
--     substitutes for the other: a LIMIT alone stops after `cap`
--     MATCHING rows, so for a tenant that is sparse in a shared queue it
--     still reads the whole table first (measured: 207 buffers vs 3).
--     That dependency is witnessed by a plan test, not assumed;
--   · the ADMISSION window count on `spine.reports`.
--
-- DEFERRED, WITH ITS TRIGGER NAMED (door P2-6): `CREATE INDEX` without
-- CONCURRENTLY takes a ShareLock and blocks writes for its duration —
-- on the very tables a DoS defence protects. That costs nothing today
-- (T0, no live traffic, no rows) and the atomicity of one transactional
-- file is worth more than a lock nobody is waiting on. **From the first
-- migration applied to a database carrying live traffic, index creation
-- goes CONCURRENTLY in its own non-transactional file** — accepting
-- that such a file is not atomic and can leave an INVALID index to be
-- reaped. Written here because this is where the next author looks.

BEGIN;

-- ── the drain's claim: tenant → the LAW's order → oldest first.
--    The expression matches `damper._CLAIM_SQL` exactly; if they ever
--    drift the index is silently not used, which is why
--    `test_drain_claim_is_indexed_at_flood_scale` asserts this index BY
--    NAME and `test_claim_order_matches_the_law` pins the list itself. ──
CREATE INDEX intake_overflow_claim ON spine.intake_overflow (
    tenant_id,
    array_position(
        ARRAY['tripwire_lexicon','lep_low_confidence','normal']::text[],
        priority),
    enqueued_at);

-- ── leg 4's queue-age reading (W14-2) ──────────────────────────────────────
CREATE INDEX intake_overflow_age
    ON spine.intake_overflow (tenant_id, enqueued_at);

-- ── the admission window count (tenant × channel × tier × window — the
--    limiter's own structural axis, and never a person) ──────────────────────
CREATE INDEX reports_admission_window
    ON spine.reports (tenant_id, source_channel, verification_tier, received_at);

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0008', '(computed by the apply harness at apply time)');

COMMIT;
