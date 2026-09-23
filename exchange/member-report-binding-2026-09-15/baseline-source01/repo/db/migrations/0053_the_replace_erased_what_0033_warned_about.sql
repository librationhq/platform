-- 0053_the_replace_erased_what_0033_warned_about.sql
--
-- `0033`'s own comment, written after G-15 paid for it: *"`CREATE OR
-- REPLACE VIEW` PRESERVES the comment and **ERASES reloptions** —
-- measured on PG 18.4 during G-15 and true again here. **Both
-- re-issued.**"*
--
-- `0052` re-issued neither. A door measured the live catalog after all
-- 52 migrations:
--
--     graph.edge_expansion  reloptions = NULL
--     graph.edges           reloptions = {security_invoker=false, …}
--     graph.nodes           reloptions = {security_invoker=false, …}
--     graph.releases        reloptions = {security_invoker=false, …}
--
-- **No live hole**: `security_invoker` defaults to false, so the view
-- stayed DEFINER. But an explicitly declared security property was
-- reverted to an implicit default, silently, by the exact mechanism this
-- repo already knew about — in the migration whose L6 entry enumerates
-- what changed and does not mention it. **A property that holds by
-- default is not the same as one that is declared: the next hand that
-- flips a cluster default, or copies this view as a template, inherits
-- nothing.**
--
-- And the reason nothing went red: `test_graph_release`'s reloptions
-- witness loops over `("nodes", "edges")` — a LITERAL LIST of the two
-- views that existed when it was written. **The witness is derived over
-- every view in the `graph` schema now**, so the next view added there
-- is covered the day it exists.

BEGIN;

ALTER VIEW graph.edge_expansion SET (security_invoker = false);

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0053', '(computed by the apply harness at apply time)');

COMMIT;
