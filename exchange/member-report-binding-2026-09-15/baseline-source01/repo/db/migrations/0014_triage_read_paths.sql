-- 0014_triage_read_paths.sql — 0013 indexed the wrong table for half of
-- its own query, and its header committed a number measured against a
-- table with one row in it (G-14 piece 4's door).
--
-- **THE CORRECTION, plainly.** 0013's header states that
-- `spine.event_staging` never deletes, so every seq scan over it is
-- O(all events ever sealed) — and then does not apply that doctrine to
-- `spine.reports`, which never deletes either, which 0013 was ALREADY
-- altering, and which the same statement reads through a SECOND
-- correlated subquery. `reports_admission_window` is
-- `(tenant_id, source_channel, verification_tier, received_at)` and does
-- not serve it; the composite FK to `spine.cards` creates no index on
-- the referencing side. The tier subquery therefore runs once per card
-- against an unindexed, ever-growing table.
--
-- Re-measured on PG18, `jit = off`, at the shape the system actually
-- produces (ONE CARD PER REPORT, 51 of them sitting in triage_review) —
-- the first attempt at this measurement put all 50 000 reports on a
-- single card, which is not a shape intake can create and showed no
-- gain at all:
--
--     50 000 reports / 50 000 cards / 51 queued
--         as shipped            94.440 ms
--         + reports_by_card      2.445 ms      38.6x
--
-- **0013's committed `0.255 ms` is withdrawn.** It was measured with
-- essentially one report in the table, so it described the staging
-- probe alone and said nothing about the read as a whole. The number
-- was right about the wrong table. 0013's other correction — "the
-- planner does not re-scan per card" — is true ONLY of the degraded
-- probe, which the planner hashes; the TIER subquery does run once per
-- card, and it is the half that dominates. And 0013's `106x` for the
-- fold is the EMPTY-BACKLOG case; against a genuinely large unfolded
-- backlog the same index gains about 2.7x. All three are corrected here
-- rather than left standing.
--
-- `intake_priority` also goes NOT NULL. 0013 made it nullable and had
-- `triage_order` read NULL as `normal` — which is the UNSAFE direction
-- for an anti-starvation floor, and indistinguishable from a report
-- genuinely judged ordinary (this repo's own guard is
-- *presumed ≠ confirmed*). At T0 there are no legacy rows, so the
-- constraint is free today and never will be again. If this statement
-- ever fails, that is a real signal and not a nuisance: it means a row
-- exists whose tier nobody recorded, and defaulting it to `normal`
-- would silently sort a report nobody judged to the back of the queue.

BEGIN;

-- Serves the triage floor's per-card tier lookup — and, identically,
-- `envelope.shred_envelope`'s scrub, which is the same unindexed
-- (tenant_id, card_id) lookup on the same never-deleting table.
CREATE INDEX reports_by_card ON spine.reports (tenant_id, card_id);

ALTER TABLE spine.reports ALTER COLUMN intake_priority SET NOT NULL;

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0014', '(computed by the apply harness at apply time)');

COMMIT;
