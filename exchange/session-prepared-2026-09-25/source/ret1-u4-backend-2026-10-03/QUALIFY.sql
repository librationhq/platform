-- SOURCE ONLY: isolated fictional database, native installer, after exact image
-- and complete migration/roles/consumer artifacts are independently bound.
-- Run using psql -X -v ON_ERROR_STOP=1. Never run on an existing database.
BEGIN;
CREATE EXTENSION IF NOT EXISTS plpython3u;
CREATE FUNCTION pg_temp.ret1_backend_facts() RETURNS text
LANGUAGE plpython3u SECURITY INVOKER VOLATILE PARALLEL UNSAFE AS $fixed$
import sys
import hashlib
import json
import _json
modules = (json, json.encoder, json.decoder, json.scanner, _json)
facts = {
    "version": sys.version,
    "prefix": sys.prefix,
    "base_prefix": sys.base_prefix,
    "executable": sys.executable,
    "path": list(sys.path),
    "flags": {name: getattr(sys.flags, name) for name in
              ("isolated", "no_site", "no_user_site", "safe_path", "dont_write_bytecode", "utf8_mode")},
    "modules": [{"name": m.__name__, "file": m.__file__,
                 "sha256": hashlib.sha256(open(m.__file__, "rb").read()).hexdigest()}
                for m in modules],
}
return json.dumps(facts, ensure_ascii=True, sort_keys=True)
$fixed$;
SELECT pg_temp.ret1_backend_facts();
SELECT lanname, lanpltrusted, lanowner::regrole, lanacl
FROM pg_language WHERE lanname = 'plpython3u';
SELECT n.nspname, p.proname, pg_get_function_identity_arguments(p.oid),
       p.proowner::regrole, p.prosecdef, p.provolatile, p.proparallel, p.proleakproof,
       p.proconfig, p.proacl, md5(p.prosrc)
FROM pg_proc p JOIN pg_namespace n ON n.oid=p.pronamespace
WHERE p.prolang=(SELECT oid FROM pg_language WHERE lanname='plpython3u')
ORDER BY n.nspname, p.proname, p.oid;
ROLLBACK;
-- Native psql captures/catalog MD5 are inventory evidence, not source SHA acceptance.
-- Obtain exact canonicalizer body SHA256 through the reviewed installer artifact.
-- This temporary diagnostic is rolled back, never installed as a public capability.
