-- 0130_the_campus_is_anchored.sql — CHAIN-1: a leaf may be the CAMPUS's.
--
-- PROVISIONAL NUMBER. Several unlanded units claim 0129 and 0130; whichever
-- lands second renumbers (this file's name and the version it records).
--
-- WHY. 0002 made `spine.card_merkle.card_id` NOT NULL inside the primary key,
-- so a leaf could only be a card's, and an event sealed with no card — the
-- standing artifact's proof `emergency_handoff.artifact_ratified` (0127's
-- eh_artifact_event_shape refuses it a card), a fold-quarantine `page.sent`,
-- an un-anchored appeal — could never be anchored. The terminal organ exports
-- the tenant's whole chain and the verifier's coverage floor refuses any
-- event no verified checkpoint covers, so every card on such a campus held
-- at `coverage` and none could reach `resolved` (maker 5006's F2, AC-4).
-- The cure: the campus is the tenant's NULL card. Its leaves are rows with
-- `card_id` NULL, built by the same `store/anchor.py::checkpoint_card` and
-- signed into the same `spine.checkpoints`; the verifiers cover a card-less
-- event only by such a leaf under a verified campus checkpoint.
--
-- THE KEY. A primary key cannot hold a NULL, so (tenant_id, card_id,
-- event_id) becomes (tenant_id, event_id): an event has ONE leaf, forever —
-- the law `checkpoint_card` already states ("a card's event → one leaf,
-- forever"), now held by the schema; the old key admitted one event under
-- two cards. The name `card_merkle_pkey` is kept (a witness CLUSTERs by it).
--
-- No trigger, no function, no SECURITY DEFINER. 0007's insert-only trigger
-- is statement-level on UPDATE, DELETE and TRUNCATE, and DDL fires none.

BEGIN;

ALTER TABLE spine.card_merkle DROP CONSTRAINT card_merkle_pkey;
ALTER TABLE spine.card_merkle ALTER COLUMN card_id DROP NOT NULL;
ALTER TABLE spine.card_merkle
    ADD CONSTRAINT card_merkle_pkey PRIMARY KEY (tenant_id, event_id);

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0130', '(computed by the apply harness at apply time)');

COMMIT;
