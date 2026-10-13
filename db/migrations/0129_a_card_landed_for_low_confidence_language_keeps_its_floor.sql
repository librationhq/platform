-- 0129_a_card_landed_for_low_confidence_language_keeps_its_floor.sql —
-- the founder's ruling 264 of 2026-10-13: AC-5's ordering clause.
--
-- **A PROVISIONAL NUMBER.** Main ends at 0128 as this is written, and
-- HARDENER-1, AC-10, STAGING-1 and REG-1 each carry their own 0129 on
-- their branches. The corpus must stay contiguous — never skip a number
-- (`test_migrations`' `test_migrations_exist_and_gapless`; the release
-- runner refuses a gap before it connects, witnessed by
-- `test_migration_release`) — so the landing re-keys whichever of them
-- lands later to the next free number, its self-record below with it.
--
-- **0114 ANSWERED, 2026-10-13.** 0114's header kept the §5.1a(iv) floor
-- views (0018/0022/0113) on the CONCLUSION literal: "a landed-but-healthy
-- card sorts by tier/arrival like any card an operator can already see;
-- flooring it would put every slow-thinking pass above real outage
-- victims." Maker 5025's AC-5 campaign measured what that cost
-- (`exchange/session-2026-10-11-claude/floors/M-AC5-5025-report.md` §4,
-- mechanism 2): every low-confidence-language card that landed on its card
-- deadline was inverted — 32 of 32 in the graded run — because until its
-- pass sealed `understand.pipeline_degraded` it sat behind an earlier
-- ordinary card. The ratified floor (`exchange/MERGED_FLOORS_PROPOSAL.md`,
-- AC-5) says "zero ordering inversion of tripwire/LEP priority". The
-- founder's ruling 264 (`exchange/RULINGS_2026-10-13.md`), as selected:
-- "Widen 0114's signal for LEP landings" — "A card landed for
-- low-confidence language feeds the degraded signal, so the person who may
-- not read the notice's language gets the priority the floor promised. The
-- floor's words stand; the campaign re-measures."
--
-- **WHAT "LANDED FOR LOW-CONFIDENCE LANGUAGE" READS — two facts, both in
-- the record the moment the card lands, neither waiting on the
-- conclusion.** (1) The landing's own event, `understand.card_landed`
-- (0114), staged in the same transaction that makes the card
-- operator-visible (`pipeline._land_the_card`). (2) A report on the card
-- tiered `lep_low_confidence` — `spine.reports.intake_priority`, set at
-- intake by the damper's model-free `priority_of` and durable thereafter
-- (`test_triage`'s `test_an_ADMITTED_report_carries_its_tier`). The
-- understanding pass has no language-confidence step of its own: the LEP
-- tier is the intake's, which is why §5.1a(iv) calls it model-free, and
-- it is the same column `tier_rank` already reads. The landing's payload
-- carries no tier, and needs none.
--
-- **WHY EVERY OTHER LANDING STILL SORTS AS BEFORE.** The new arm is
-- AND-guarded on that tier, so 0114's reasoning stands for every landing
-- but an LEP one: its landing does not floor an ordinary card, which
-- sorts by arrival (`spine.triage_rank` gives it rank 3 either way); a
-- landed tripwire card already sorts first by its tier.
-- A landed LEP card floors to rank 2, the LEP lane — the rank a real LEP
-- outage victim holds, beside whom it sorts by arrival, and above an
-- ordinary outage victim, which is the cost 0114 named, accepted by ruling
-- 264 for LEP landings only.
--
-- **READ FROM THE RECORD, LIKE EVERY ARM OF THIS VIEW.** The landing event
-- stays in `spine.event_staging` (`order.py`: "staging carries every event
-- forever"), so a landed LEP card keeps the floor after its pass
-- concludes, healthy or not — the ruling's words, taken literally.
-- ponytail: the floor does not lift when the pass concludes outside
-- §5.1a(iv)'s outage set. 0114's header: "A judgment that lawfully takes
-- 3–25s cannot fit a 4.5s card promise" — so a healthy pass can land, and
-- its LEP card then keeps rank 2. If he rules the floor lifts at a healthy
-- conclusion, the arm gains `AND NOT EXISTS` a later
-- `understand.pipeline_completed` (or a non-outage `pipeline_degraded`) —
-- at the price of re-sorting an operator's queue under them.
--
-- 0113's view text is re-stated whole with the one addition; shipped
-- migrations are never edited (0018/0022/0113/0114 stand as history).

BEGIN;

CREATE OR REPLACE VIEW spine.card_triage_signals AS
SELECT
    c.tenant_id,
    c.card_id,
    c.base,
    c.created_at,
    coalesce(
        (SELECT min(array_position(
                     ARRAY['tripwire_lexicon','lep_low_confidence',
                           'normal']::text[],
                     coalesce(r.intake_priority, 'normal')))
         FROM spine.reports r
         WHERE r.tenant_id = c.tenant_id AND r.card_id = c.card_id),
        3) AS tier_rank,
    (EXISTS (SELECT 1 FROM spine.event_staging s
             WHERE s.tenant_id = c.tenant_id AND s.card_id = c.card_id
               AND s.literal = 'understand.pipeline_degraded'
               AND (s.payload->'cause' @> '"breaker_open"'
                    OR ((s.payload->'cause' @> '"transport_error"'
                         OR s.payload->'cause' @> '"first_progress"'
                         OR s.payload->'cause' @> '"hard_timeout"'
                         OR s.payload->'cause' @> '"not_dispatched"'
                         OR s.payload->'cause' @> '"card_deadline"')
                        AND (s.payload->>'gated_at_u1' = 'true'
                             OR jsonb_array_length(
                                    s.payload->'steps_degraded') >= 4))))
     -- RULING 264: a card landed for low-confidence language.
     -- To whoever adds a second producer of `understand.card_landed`
     -- (a manual landing, say): this arm keys on the LITERAL, never on
     -- `cause` — today the only producer is `pipeline._land_the_card`,
     -- whose cause is the constant `card_deadline` — so your landing
     -- floors an LEP card too unless you narrow the arm here (door
     -- 5112's A4, 2026-10-13).
     OR (EXISTS (SELECT 1 FROM spine.event_staging s3
                 WHERE s3.tenant_id = c.tenant_id
                   AND s3.card_id = c.card_id
                   AND s3.literal = 'understand.card_landed')
         AND EXISTS (SELECT 1 FROM spine.reports r3
                     WHERE r3.tenant_id = c.tenant_id
                       AND r3.card_id = c.card_id
                       AND r3.intake_priority = 'lep_low_confidence'))
    ) AS degraded,
    EXISTS (SELECT 1 FROM spine.event_staging s2
            WHERE s2.tenant_id = c.tenant_id AND s2.card_id = c.card_id
              AND s2.literal = 'understand.pipeline_degraded'
              AND s2.payload->'cause' @> '"refusal"') AS refused
FROM spine.cards c
-- THE CARD MUST CARRY A REPORT (0022's phantom law, unchanged).
WHERE EXISTS (SELECT 1 FROM spine.reports r2
              WHERE r2.tenant_id = c.tenant_id AND r2.card_id = c.card_id);

ALTER VIEW spine.card_triage_signals OWNER TO spine_console_owner;

COMMENT ON VIEW spine.card_triage_signals IS
    'THE ONE ANSWER to "which card matters most", and the only place the '
    '§5.1a floor is implemented. `order.py` and `console.queue` are both '
    'consumers; a third copy of this rule is a third truth. Cards with no '
    'reports are excluded, because the console cannot show one and a '
    'phantom in a safety queue wastes the attention the floor directs. '
    'Since 0113, `card_deadline` (D-135''s founder-minted tenth cause) '
    'floors under the same gated/half-DAG guard as its timeout siblings. '
    'Since 0129 (ruling 264), a card landed for low-confidence language '
    '(`understand.card_landed` on a card carrying a `lep_low_confidence` '
    'report) floors too; every other landing does not.';

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0129', '(computed by the apply harness at apply time)');

COMMIT;
