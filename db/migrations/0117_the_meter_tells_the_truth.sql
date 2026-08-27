-- 0117_the_meter_tells_the_truth.sql — H5 + the ceiling's fresh word
-- (THE THIRTEENTH COUNCIL, Movement 4, 2026-08-27).
--
-- THE GAP (the reckoning's H5): every call the runner or client TERMINATED
-- — first-progress abort, hard timeout, truncation, mid-stream provider
-- error — billed the vendor for its input tokens and everything generated
-- up to the cut, and sealed tokens NULL, which the spend SUM priced as
-- $0.00. The one dollar guard undercounted in exactly the storm hours it
-- exists for; the measured proof is in the tree (the-62 fire2: 15 of 17
-- rows NULL while the wires were mid-reasoning when cut). The founder's
-- second-round ruling ② chose ONE METER, ESTIMATES FLAGGED: every
-- terminated call now seals best-available tokens — the vendor's actual
-- count where a usage frame arrived, an input+received-output estimate
-- where the socket was cut — and the flag below is what keeps the ledger
-- honest: "estimated" is a truth; NULL-priced-as-$0 was a lie.
--
-- The estimate's residual, named: a call cut before its first token still
-- billed the vendor for server-side reasoning nobody saw. That quantity is
-- unknowable from this side of the wire; the estimate under-counts it, and
-- the flag is what tells an auditor which rows carry measurement and which
-- carry arithmetic.
BEGIN;

ALTER TABLE spine.ai_runs
    ADD COLUMN tokens_estimated boolean NOT NULL DEFAULT false,
    -- an estimated row must actually carry the estimate: flagged-with-NULL
    -- would be the old lie wearing the new label.
    ADD CONSTRAINT estimated_rows_carry_tokens CHECK (
        NOT tokens_estimated OR
        (tokens_in IS NOT NULL AND tokens_out IS NOT NULL));

-- ── the ceiling's fresh word (second-round ruling ①) ─────────────────────
-- THE CLIFF, IN THE RECORD AT LAST: at the ratified route (7 dispatched
-- calls on K3 at $3/$15 per MTok) a card costs ~$0.039 measured (the 62:
-- $2.28/59) · ~$0.084 healthy-complete · $0.249 at the hard cap. At the
-- record's own 200-reports/day campus anchor that is ~$232-500/month —
-- the mind goes dark mid-month at $200. His ruling: $200 stands NOW
-- (ample for T0/Gate A; the 62 cost $2.28) with a MANDATORY
-- re-ratification at Gate B, when real volume data exists — and H5 above
-- makes the meter TRUE, so if the darkness comes it is at least honest.
-- (Reconciliation: 0080's header called the $200 a seed awaiting
-- ratification; spend.py records it as HIS since card 7, 2026-08-08.
-- This row's word supersedes both: $200 is his TWICE over, and the
-- Gate-B re-ratification is now part of the ruling itself.)
-- The value is UNCHANGED; `send_policy_bump` (0068, ENABLE ALWAYS) moves
-- the version on any UPDATE, so this fresh word arrives as VERSION 3
-- (0080 seeded v1; 0082 — card 7's ratification — bumped to v2; a first
-- draft of this header said "version 2" and the M4 door caught the false
-- word in a file titled the-meter-tells-the-truth) without touching the
-- number the ledger prices by.
UPDATE spine.send_policy SET
    ratified_by = 'founder RULED 2026-08-27 (THE THIRTEENTH COUNCIL, '
        'second round ①): $200/mo stands — his at card 7 (2026-08-08) and '
        're-affirmed now with the cliff arithmetic in 0117''s header — '
        'WITH a MANDATORY re-ratification row at Gate B, when real volume '
        'data exists. H5 (this migration) makes the meter true.',
    ratified_at = '2026-08-27'
WHERE policy_key = 'ai_spend_ceiling';

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0117', '(computed by the apply harness at apply time)');

COMMIT;
