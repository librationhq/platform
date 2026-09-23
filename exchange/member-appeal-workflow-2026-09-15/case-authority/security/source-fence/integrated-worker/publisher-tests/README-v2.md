# V2: observe the query within PostgreSQL's actual capture limit

2026-09-19 · T0/off-cliff fixture correction. The original publisher test,
PREPARATION.json, README and root's original launcher remain unchanged and
unexecuted. No product, schema, runtime or server setting changes. No target
import, test, SQL or Docker execution occurred.

Independent review found that `blocked_by_one_of` required `FOR SHARE` in
pg_stat_activity.query. The exact selected ratifier statement is 3360 UTF-8
bytes; that phrase starts at zero-based byte1103, beyond ordinary 1024-byte
activity capture. This could make a valid intended lock schedule fail in the
instrument before the product behavior was reached.

Only that observation assertion changes. It now checks the whitespace-normalized
leading `WITH pending AS MATERIALIZED ( SELECT s.staging_id, CASE WHEN
jsonb_typeof(s.payload->'_actor') = 'object'` prefix, which occurs entirely within
the first1023 bytes. The complete exact source statement remains hash-bound in
the manifest. The test does not claim to observe its uncaptured suffix. It still
requires the real PostgreSQL Lock state and original-holder/preceding-waiter PID,
and the separate actual B-lock probe still proves the ratifier holds B before A
is released. No sleep-only prerequisite, database error acceptance or xfail is
added. Actual deadlock remains RED; truthful no-act snapshot refusal remains
separately checked with a later fresh producer.

`test_publisher_integration_v2.py` preserves all seven method bodies and every
other helper/import/global. Only `blocked_by_one_of` differs in AST. The existing
fixture, candidate03, exact v2 publisher,61 product modules plus helper/test,
138SQL inputs, port9855, credentials, runtime and all previous scope/cleanup
limits remain unchanged. PREPARATION-v2 points to this successor and binds the
preserved original packet plus the exact selected SQL source/statement. The
original README describes the suite; this note supersedes only its demand to
observe trailing FOR SHARE text. Source review and successor launcher readiness
are still required. Nothing here proves any method passed or resolves the
opposing source-lock order.
