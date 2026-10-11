-- 0129_the_app_role_may_read_the_console.sql — Q-12 decided: the reduced
-- console reader's grantee is the app role (the founder's ruling 244 of
-- 2026-10-11, which brings Gate A forward for the fictional deployment).
--
-- THE NUMBER IS PROVISIONAL. Six other `0129_*` names stand on local refs
-- (OV-1's `0129_the_flood_queue_is_never_deleted_from.sql` among them;
-- `git ls-tree` over refs/heads and refs/remotes, 2026-10-11); which of
-- them land is not established here. The landing order renumbers, and
-- this file's self-record moves with it.
--
-- WHY. 0015 grants `spine_console_reader` TO CURRENT_USER: whoever applied
-- the migrations. While the fake connected as the superuser that grant was
-- never exercised. Ruling 244 puts the fake on 0116's `spine_app`, through
-- a LOGIN the founder places (its password on the activation sheet, ruling
-- 256), and there `SET LOCAL ROLE spine_console_reader` in
-- `console/queue.py` is refused with 42501, so the console's queue and
-- evidence reads raise in front of an operator. INV-L measured it, and the
-- witness `packages/spine/tests/test_the_fake_on_the_app_login.py` is red
-- on both reads without this file and green with it.
--
-- WHAT THIS GRANTS, AND ONLY THIS: the app role may become the reader. No
-- table, column, schema or function privilege moves. `SET ROLE` replaces
-- the privilege set, so under the reader the app sees exactly the reader's
-- three console views and no base table (`test_console`'s reader-reach pin);
-- and the membership is granted WITH INHERIT FALSE, SET TRUE (the spelling
-- ruling 240 chose for FD1c's cleanup role, applied here by analogy; door
-- 4990's A2), so the app role may SET ROLE to the reader and inherits
-- none of its privileges:
-- a later grant to the reader cannot flow to the app role. (Today the
-- reader holds nothing the app role does not already hold by 0116, SELECT
-- on every console relation, so neither spelling widens anything now.)
-- No DELETE, no LOGIN and no
-- password here: the LOGIN and its password are the founder's act on the
-- activation sheet (0116's `ALTER ROLE spine_app LOGIN PASSWORD …`), never
-- a migration's.
--
-- WHAT THIS DOES NOT CURE. The intake damper's overflow drain DELETEs from
-- `spine.intake_overflow`, and `spine_app` holds no DELETE in spine (0116),
-- so a report queued past the cap cannot drain on the login (INV-L's P2;
-- the ledger's R-S1.overflow-delete). That cure is unit OV-1's, not a
-- grant here.

BEGIN;

GRANT spine_console_reader TO spine_app WITH INHERIT FALSE, SET TRUE;

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0129', '(computed by the apply harness at apply time)');

COMMIT;
