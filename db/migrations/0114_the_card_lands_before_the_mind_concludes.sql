-- 0114_the_card_lands_before_the_mind_concludes.sql — the two-phase
-- landing's event word (D-137 ruling 1).
--
-- THE ROOT CAUSE, MEASURED TWICE (D-137): Kimi K3 always reasons before
-- answering (first reasoning delta 1.6s, first ANSWER token 9.9s on a
-- real u1-shaped call; the router's TTFT itself swings 1.6s→23s between
-- minutes). A judgment that lawfully takes 3–25s cannot fit a 4.5s card
-- promise, and concluding the pass at the card clock graded the WIRE,
-- not the mind. The cure: the card LANDS at the deadline (AC-5's 5s kept
-- forever) and the pass runs on to its own budgets; the conclusion seals
-- the mind's verdict on the already-landed card.
--
-- This migration adds the landing's OWN literal. `understand.
-- pipeline_degraded` is the CONCLUSION's word and stays untouched — a
-- landing is not a degradation; it is the promise being kept while the
-- mind is still thinking. The payload carries `cause: "card_deadline"`
-- (the founder-minted tenth word finds its true home — the EVENT, not a
-- per-step abstention).
--
-- The §5.1a(iv) floor views (0018/0022/0113) key on the CONCLUSION
-- literal and are deliberately not widened here: a landed-but-healthy
-- card sorts by tier/arrival like any card an operator can already see;
-- flooring it would put every slow-thinking pass above real outage
-- victims.

BEGIN;

INSERT INTO spine.event_literals (literal, namespace, added_version, note)
VALUES ('understand.card_landed', 'understand', '0114',
        'D-137 two-phase landing: the card became operator-visible at '
        'the card deadline while the pass continued; payload carries '
        'cause card_deadline and the deadline seconds.');

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0114', '(computed by the apply harness at apply time)');

COMMIT;
