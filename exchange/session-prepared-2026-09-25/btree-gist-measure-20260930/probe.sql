\set ON_ERROR_STOP off
\set VERBOSITY verbose
\echo === 1 server
SELECT version();
\echo === 2 the extensions as this image offers them
SELECT name, version, installed, superuser, trusted FROM pg_available_extension_versions WHERE name IN ('btree_gist','pgcrypto') ORDER BY name, version;
\echo === 3 WITHOUT OVERLAPS with a text column, no extension
CREATE TABLE t3 (a text, r tstzrange, UNIQUE (a, r WITHOUT OVERLAPS));
\echo === 4 the extension, then the same table
CREATE EXTENSION btree_gist;
CREATE TABLE t4 (a text, r tstzrange, UNIQUE (a, r WITHOUT OVERLAPS));
\echo === 5 can WITHOUT OVERLAPS be partial or take an expression
CREATE TABLE t5 (a text, f timestamptz, u timestamptz, dead timestamptz);
ALTER TABLE t5 ADD CONSTRAINT t5_x UNIQUE (a, tstzrange(f,u,'[)') WITHOUT OVERLAPS);
ALTER TABLE t5 ADD CONSTRAINT t5_y UNIQUE (a, f WITHOUT OVERLAPS) WHERE (dead IS NULL);
CREATE UNIQUE INDEX t5_z ON t5 (a, f WITHOUT OVERLAPS);
\echo === 6 the partial exclusion constraint of the plan's shape
CREATE TABLE m (tenant_id uuid, member_ref text, entity_ref text, relation text, source text,
  valid_from timestamptz NOT NULL, valid_to timestamptz, superseded_at timestamptz,
  CONSTRAINT m_natural UNIQUE (tenant_id, member_ref, entity_ref, relation, valid_from, source));
ALTER TABLE m ADD CONSTRAINT m_one_live_window EXCLUDE USING gist (
  tenant_id WITH =, member_ref WITH =, entity_ref WITH =, relation WITH =, source WITH =,
  tstzrange(valid_from, valid_to, '[)') WITH &&) WHERE (superseded_at IS NULL);
INSERT INTO m VALUES ('00000000-0000-0000-0000-000000000001','fictional-member','space-hall','residence','sis','2026-01-01Z',NULL,NULL);
\echo --- 6a a live overlap with a NEW valid_from
INSERT INTO m VALUES ('00000000-0000-0000-0000-000000000001','fictional-member','space-hall','residence','sis','2026-02-01Z',NULL,NULL);
\echo --- 6b an IDENTICAL row (which constraint answers first)
INSERT INTO m VALUES ('00000000-0000-0000-0000-000000000001','fictional-member','space-hall','residence','sis','2026-01-01Z',NULL,NULL);
\echo --- 6c a different source, same window (must land)
INSERT INTO m VALUES ('00000000-0000-0000-0000-000000000001','fictional-member','space-hall','residence','declared','2026-02-01Z',NULL,NULL);
\echo --- 6d supersede, then a correction over the superseded window (must land)
UPDATE m SET superseded_at = now() WHERE source='sis';
INSERT INTO m VALUES ('00000000-0000-0000-0000-000000000001','fictional-member','space-hall','residence','sis','2026-01-15Z',NULL,NULL);
\echo --- 6e adjacent half-open terms (must both land)
INSERT INTO m VALUES ('00000000-0000-0000-0000-000000000001','fictional-term','space-hall','residence','sis','2026-01-01Z','2026-03-01Z',NULL);
INSERT INTO m VALUES ('00000000-0000-0000-0000-000000000001','fictional-term','space-hall','residence','sis','2026-03-01Z',NULL,NULL);
SELECT count(*) AS rows_in_m, count(*) FILTER (WHERE superseded_at IS NULL) AS live FROM m;
\echo === 7 does the extension bring any SECURITY DEFINER function
SELECT count(*) AS secdef_functions_of_btree_gist FROM pg_proc p JOIN pg_depend d ON d.objid = p.oid AND d.classid = 'pg_proc'::regclass
  JOIN pg_extension e ON d.refobjid = e.oid AND d.refclassid = 'pg_extension'::regclass WHERE e.extname = 'btree_gist' AND p.prosecdef;
\echo === 8 can a non-superuser who owns the database create it (trusted)
CREATE ROLE fictional_owner LOGIN PASSWORD 'fictional' NOSUPERUSER CREATEDB;
CREATE DATABASE fictional_db OWNER fictional_owner;
\c fictional_db fictional_owner
CREATE EXTENSION btree_gist;
SELECT current_user, extname FROM pg_extension WHERE extname='btree_gist';
\echo === PROBE COMPLETE
