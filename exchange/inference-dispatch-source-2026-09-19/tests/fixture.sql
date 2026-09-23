-- Disposable source-withdrawal mechanics only; no live retention authority.
BEGIN;
CREATE ROLE dispatch_source_eraser LOGIN PASSWORD 'fictional-dispatch-source-eraser'
    NOSUPERUSER NOCREATEDB NOCREATEROLE NOREPLICATION NOBYPASSRLS INHERIT;
GRANT spine_app TO dispatch_source_eraser;
-- These three ordinary deletion capabilities are fixture-only. Existing
-- identity/ancestry/source-fence/FK triggers remain enabled and binding.
GRANT DELETE ON spine.reports,spine.dek_registry,spine.cards TO dispatch_source_eraser;
COMMIT;
