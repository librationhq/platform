-- 0065_the_token_inherits_postgres_rendering.sql
--
-- **`0059` SAID "hash a CANONICAL form THE TOKEN DEFINES. Do not
-- inherit one." THE TOKEN NOW INHERITS ONE, AND I ANNOUNCED THAT IN A
-- DOCSTRING INSTEAD OF HERE.** A door caught it: this repo's own
-- convention — demonstrated twice in this very chain, `0060`
-- superseding `0059` and `0062` superseding `0061` — is that sealed
-- guidance is corrected FORWARD BY A MIGRATION, never overridden by a
-- comment somewhere else. The submission shipped a migration (`0064`)
-- and did not do it, so `\d+ spine.impact_snapshots` handed the next
-- reader an instruction the shipped token disobeys.
--
-- **WHY THE INVERSION, stated so it can be argued with.** Defining our
-- own form meant re-encoding the PARSED value, and that re-encoding WAS
-- a measured collision: psycopg loads `jsonb` numerics through
-- `json.loads` into float64, so `{"magnitude_seed": 0.05}` and
-- `{"magnitude_seed": 0.05000000000000000001}` — which Postgres itself
-- calls UNEQUAL — collapsed into one Python value and committed
-- identically. Asking for `threshold_versions::text` keeps the numeric
-- text Postgres holds and closes that.
--
-- **AND THE COST, WHICH `0059` WAS RIGHT ABOUT.** `jsonb::text` is a
-- RENDERING, not jsonb's equality form, so it is stricter than equality
-- in a way a verifier must reproduce exactly — space after the colon,
-- scale preserved. Measured: `'{"a":0.05}'::jsonb = '{"a":0.050}'::jsonb`
-- is TRUE while their renderings differ, so two values Postgres calls
-- equal commit differently. **The direction is FAIL-CLOSED** (a false
-- mismatch, never a false match), which is why it is tolerable — but an
-- off-Postgres verifier must reimplement PostgreSQL's numeric rendering,
-- and that is a real dependency `0059` was warning against.
--
-- **THIS IS THE FORK, NOT A RULING.** Either the ApprovalToken defines
-- its own canonical form over the PARSED value — and then it must not
-- go through float64 — or it inherits Postgres's rendering and the
-- verifier inherits that dependency. The token today does the second.
-- Whoever builds the verifier should read both sentences before
-- choosing, rather than discovering the choice in a docstring.

BEGIN;

COMMENT ON COLUMN spine.impact_snapshots.threshold_versions IS
    'Every threshold the computation CONSUMED, plus an explicit '
    'declared ABSENCE for every threshold §5.6 names that it did not — '
    'each absence citing the RATIFIED value it is not consuming '
    '(GROUNDWORK §7d, D-048: row 6 the magnitude guard, row 9 the '
    'doubt-expansion ceiling, row 10 "Dependency-edge depth bound | 4 '
    'hops (truncation sealed + clocked) | §5.5"). CONTENT LAW, total '
    'and recursive over every key and value from either channel: each '
    'leaf is a number, null, a nested boolean, or a name-shaped token '
    '([!-~]{1,64}); a bare boolean is refused; nesting and the ROW are '
    'bounded (32 keys, 4000 chars of citation prose, 16000 serialized '
    '— INVENTED engineering limits, not ratified Registry values). '
    'WHAT THE ALPHABET DOES NOT DO: it admits joined text and admits a '
    'name-shaped person reference (AB1234 is the shape of a '
    'member_ref); this column has NO reference indirection, so nothing '
    'here shreds (D-023.1) or revokes (E10.6) and what keeps '
    'person-content out is CALLER DISCIPLINE. HASHING, superseding '
    '0059/0060/0062: the ApprovalToken must hash all four columns, and '
    'it INHERITS PostgreSQL''s jsonb rendering (::text) rather than '
    'defining its own — 0059 said not to, and the reason for the '
    'inversion is that re-encoding the parsed value went through '
    'float64 and collided on values Postgres calls unequal. The cost '
    '0059 was right about: ::text is a rendering, not the equality '
    'form, so an off-Postgres verifier must reproduce it exactly. '
    'Fail-closed either way — a false mismatch, never a false match.';

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0065', '(computed by the apply harness at apply time)');

COMMIT;
