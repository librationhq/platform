-- 0102 — THE RE-ADMISSION GETS ITS WORD.
--
-- **THE AUTHORITY IS THE FOUNDER'S RULING C5-7 (THE FIFTH COUNCIL,
-- 2026-08-14), verbatim:** *"MINT `quarantine.readmitted` — a named human's
-- reversal of the machine's destruction belongs in the sealed chain, not
-- only on the row."*
--
-- 0101 built the row's half and named this exact hole in its own §(3),
-- refusing to fill it: *"C4-3 says no such thing… If the founder wants that
-- act in the chain it needs a literal (`quarantine.readmitted` is the
-- obvious shape, card-scoped against the card the re-entry mints,
-- `restore_reach.*`'s precedent), and minting it is his act, not this
-- migration's."* He has said it. This is that act, in the shape 0101
-- predicted, because the prediction was the measurement.
--
-- ── (1) WHAT THE CHAIN SAYS TODAY, AND WHY IT IS NOT ENOUGH ───────────
-- A re-admission seals exactly one event: `report.received`, staged by
-- `intake/intake.py::intake_report` when the payload lands, whose `_actor`
-- is `{type: human, ref: reporter_ref or 'anonymous'}` — **THE REPORTER**.
-- That row is true and ratified and it says the report arrived. It does
-- not say, and cannot be read to say, that the machine had already
-- DESTROYED this report and a named operator overruled that. Read the
-- chain alone and a re-admitted report is indistinguishable from an
-- ordinary arrival; the human's judgment lives only on
-- `spine.staging_quarantine.reconciled_by` (0101), which no verifier
-- reads and no export carries.
--
-- That gap is the graver direction of the two. `reconciled_by` is a column
-- on a mutable table; the chain is the part of this system that cannot be
-- rewritten. An operator putting a destroyed safety report back is the
-- single most consequential act this surface offers, and it was the only
-- act in the console with no permanent record of who made it.
--
-- ── (2) THE NAMESPACE IS NEW, AND IT IS CARD-SCOPED BY 0002's OWN CHECK ─
-- `quarantine.*` is a new namespace, spelled as the founder spelled it.
-- 0002's `card_scope` CHECK admits a card-free seal for exactly four
-- namespaces — `degrade`/`restore`/`anchor`/`access` — and
-- `split_part('quarantine.readmitted','.',1)` is none of them, so every
-- seal MUST carry a card. It carries **the card the re-entry mints**:
-- `intake_report`'s own `card_id`, born in the same transaction, the card
-- `report.received` seals against. So the reversal and the arrival it
-- produced sit on ONE card's chain, and a reader of that card meets both
-- rows without a join — the human's act beside the reporter's.
--
-- **DELIBERATELY NOT `report.*` AND NOT `card.*`.** `report.received`
-- already means "a report arrived" and widening it to also mean "a human
-- undid a destruction" would make one word carry two acts. `card.*` is
-- card LIFECYCLE (merged / reopened / reterminalized / proof_finalized) —
-- this is not the card's life, it is what happened to a payload BEFORE
-- the card existed. The quarantine is its own subject and gets its own
-- namespace, the way `restore_reach.*` did rather than borrowing
-- `restore.*`.
--
-- ── (3) THE PAYLOAD, AND WHAT IT MAY NOT CARRY ───────────────────────
-- `{quarantine_id, quarantined_at, reason, readmitted_by,
--   readmitted_reason, report_id}` and `_actor = {human, <handle>}`.
--
-- `reason` is THE MACHINE'S OWN RECORDED SENTENCE, carried through
-- unchanged — 0095's own move (*"the chain reads 'opened because X, closed
-- by Y because Z' without a join"*), and it matters more here: the P1's
-- whole shape was a reason that was FALSE about the payload it filed, and
-- the chain must hold what the machine CLAIMED beside the human's
-- overruling of it. `quarantined_at` is the quarantine row's `created_at`
-- — when the machine destroyed it, an UPPER bound on when the person
-- reported (`console/quarantine_read.py` argues that bound at length; the
-- enqueue moment is not in the record at all).
--
-- **NO PERSON-DATA, AND THE ENVELOPE LAW IS WHY (§5.7, D-022): person-data
-- by REF only.** Not the reporter's contact and not their words — the same
-- refusal `console/quarantine_read.py` makes on the read, made again here
-- where it would be permanent. The words are read into `readmit_
-- quarantined`'s process (`submit_report` needs them) and never enter this
-- payload. `readmitted_reason` is the operator's free text, the
-- `restore_reach.resolved::resolved_reason` precedent exactly.
--
-- ── (4) THE HONEST LIMIT, MEASURED AND DECLARED RATHER THAN DISCOVERED ─
-- **A RE-ADMISSION THAT OVERFLOWS SEALS NOTHING, AND THAT IS A FLAG, NOT
-- A DESIGN.** `submit_report` answers `admitted` (a card, a report, a
-- `report.received`) or `overflowed` (a row in `spine.intake_overflow`
-- and **no card at all** — the card is minted later, by whichever drain
-- lands it). C4-3 ruled that branch lawful on purpose: the cap decides
-- again and a re-admitted report does not jump the queue.
--
-- So on the overflow branch this literal has no card to scope against,
-- and 0002's `card_scope` refuses a card-free `quarantine.*` seal. Staging
-- one anyway would be worse than silence: the fold would refuse it and
-- quarantine the seal — a dead-letter row about a dead-letter row, and the
-- re-admission's own record destroyed by the machinery it was recording.
-- `notify/restore_reach.py` met the same wall and made the same choice
-- (*"Sealing card-free would be refused at the fold and quarantined"*).
--
-- The act therefore seals when the re-entry LANDS, and the human's act on
-- an overflowed re-entry stays on the row (0101) exactly as it did before
-- this migration — no worse than today, and not yet what C5-7 asks for on
-- that branch. **⚑ HIS, AND NAMED HERE RATHER THAN DECIDED:** either
-- `quarantine` joins 0002's four card-free namespaces (a CHECK widening —
-- C5-10's new discipline says a vocabulary widening owes an explicit
-- justification, and this one's is that the act is real before its card
-- is), or the seal rides the DRAIN that mints the card, which means
-- carrying the re-admission through `spine.intake_overflow.payload` and
-- sealing a human's act inside a worker's transaction minutes later. Both
-- are rulings. Neither is invented here.
--
-- ── (5) THE THREE HOMES MOVE IN THIS SAME ACT ────────────────────────
-- A literal lands in the migration, in `statespec/model.py`'s
-- `CLOSED_LITERALS` mirror, and in ARCHITECTURE §5.7's authoritative
-- table, or the drift guards go RED — `test_assignment_words.py` holds
-- the mirror and the canon EQUAL to this table, both ways. All three move
-- with this commit. `web/src/console/lexicon.ts` gains the fourth home the
-- R8 arc added: the word enters the map as `null`, so the ledger renders
-- it RAW rather than in a sentence nobody ratified, and DESIGN.md §11-A35
-- carries it onto his sheet.

BEGIN;

-- ── the minted word ──────────────────────────────────────────────────
INSERT INTO spine.event_literals (literal, namespace, added_version, note)
VALUES ('quarantine.readmitted', 'quarantine', 'v1-c5-7',
        'C5-7 ratified 2026-08-14 (the fifth council): a NAMED HUMAN '
        'REVERSED THE MACHINE''S DESTRUCTION — an operator judged that a '
        'report in spine.staging_quarantine should never have been '
        'dead-lettered and put it back through the real intake path. '
        'Sealed by intake/damper.py::readmit_quarantined in the SAME '
        'transaction as the CAS on the quarantine row and the re-entry it '
        'performs, one seal per row actually re-admitted (a second attempt '
        'moves nothing, lands nothing and seals nothing — it is refused '
        'naming the first human). Card-scoped: the seal carries THE CARD '
        'THE RE-ENTRY MINTS, the same card report.received seals against, '
        'so the reversal and the arrival stand on one chain. Payload: '
        'quarantine_id, quarantined_at, reason (the MACHINE''S own '
        'recorded sentence, carried through unchanged — it can be FALSE '
        'about the payload it filed, and that is what the human is '
        'overruling), readmitted_by, readmitted_reason, report_id. No '
        'person-data: not the reporter''s contact, not their words. It '
        'records a HUMAN''S JUDGMENT about a record, never anything about '
        'the person — what a person is TOLD about a report that was '
        'destroyed and then restored is the T1 question C4-3 reserved, '
        'and this word answers it in neither direction. LIMIT, DECLARED: '
        'a re-entry the cap OVERFLOWS mints no card, 0002''s card_scope '
        'refuses a card-free quarantine.* seal, and that branch is '
        'therefore recorded on the row alone — flagged to the founder in '
        'this migration''s header, not designed around.');

COMMENT ON COLUMN spine.staging_quarantine.reconciled_by IS
    'THE NAMED HUMAN WHO PUT A DESTROYED REPORT BACK (0101, founder '
    'ruling C4-3 2026-08-14). The session-witnessed operator handle from '
    'spine.operators (0092), fed by the acting route from the signed '
    'cookie — never a string a client supplied. NULL exactly while the '
    'row is open; staging_quarantine_reconciled_together refuses a '
    'reconciliation signed by nobody, because a report that re-enters '
    'intake on nobody''s authority is the machine quietly undoing its own '
    'destruction with no one accountable for the judgment. TEXT and not '
    'an FK, the owner_ref/approver_ref/resolved_by precedent: no operator '
    'FK exists anywhere in this schema. SEALED SINCE 0102 (founder ruling '
    'C5-7, the fifth council 2026-08-14): the same handle is staged as '
    'quarantine.readmitted''s actor in the same transaction, so the '
    'reversal lives in the chain and not only in this column — 0101''s own '
    'flag, answered. It stays here because the CHECK is what refuses an '
    'unsigned reconciliation at every writer, and because a re-entry the '
    'cap OVERFLOWS mints no card to seal against (0102 §4).';

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0102', '(computed by the apply harness at apply time)');

COMMIT;
