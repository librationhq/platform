*Saved verbatim by the orchestrating hand from worker 5052's SubagentHandback message (DOOR-MIND-schema, the schema-security read of migrations 0129 and 0130; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 20:12 IST, 2026-10-11. Disclosure: the text below is the agent's own; nothing added or removed.*

DOOR 5052: schema-security read of 0129 and 0130 (mind unit, maker 4975, branch `claude/mind-claude-4975`, tip `265fae09a`). Report only. I wrote nothing in W, in H or in any repository. No fetch, no push, no gate.

**Measured opening (19:50:17 IST, `date`).**
- W HEAD is `265fae09a6ba7c7ff2f058617e266f700bd9c832`, porcelain 0.
- H `main` is `a2eed0dfb`.
- `docker ps -a --format '{{.Names}}' | grep -c 5052` gave 0.
- Image `pgvector/pgvector:pg18`; the server reported `18.6 (Debian 18.6-1.pgdg12+2)`.
- I exported with `git archive 265fae09a -- . ':!sheets' ':!exchange/founder-lane' ':!exchange/sealed-lane'` into `/private/tmp/claude-501/5052/export`. A `find` for walled names (DOSSIER, crucible/ANSWERS, .env, sheets, the two lanes) printed nothing.
- The export's 0129 and 0130 sha256 equal W's files (`371656f104cdbbd0…`, `e92db65bc7411b47…`).

**Measured close (20:08:43 IST).**
- Containers matching 5052: 0. The export is deleted (`ls` gives "No such file or directory"). W porcelain 0.
- My scripts and raw logs are in `<session scratchpad>/5052/`: `drive.py`, `drive.log` (run 1), `drive2.log` (run 2, final), `extra.py`/`extra.log`, `apply_harness.log`, `test_migrations.log`, `test_schema_immutability.log`.

## Item 1: the two bodies against 0009's rule

0009's rule is at `db/migrations/0009_anchor_resolution.sql:27-34`: "every function and every type is schema-qualified, which no search_path can redirect", with the `SET search_path` as the belt.

**Static read.** `W/db/migrations/0129_the_app_role_cannot_raise_its_own_ceiling.sql:59-82` and `0130_the_runtime_cannot_unprice_its_own_spend.sql:58-102`, cross-checked by a comment-stripped scan using the repo's own `sqltext.strip_comments`.
- 0129 call-shaped tokens: `pg_catalog.pg_has_role`, `spine.schema_migrations`, `spine.the_spend_ceiling_moves_by_migration`. The rest are keywords or text inside the message literal (`WHEN`, `VALUES`, `ceiling (`).
- 0129 relation-shaped tokens: `pg_catalog.pg_class`, `spine.schema_migrations`, `spine.send_policy`.
- 0130 call-shaped tokens: `pg_catalog.pg_has_role`, `spine.a_ratified_row_is_written_by_migration`, `spine.schema_migrations`, plus `CHECK`, `VALUES` and the literal `migration (`.
- 0130 relation-shaped tokens: `pg_catalog.pg_class`, `spine.ai_model_prices`, `spine.ai_model_routing`, `spine.ai_runs`, `spine.schema_migrations`.
- Names that are not path-resolved: `current_user` is SQL-syntax, like `nullif` in 0009. `TG_RELID`, `TG_OP` and `TG_TABLE_NAME` are plpgsql variables. `boolean` in the DECLARE is a grammar keyword that maps to `pg_catalog.bool`.
- The operators are unqualified: `c.oid = TG_RELID` and `NEW/OLD.authority = 'FOUNDER_RATIFIED'`. They are covered by the pinned path; see A3.

**Catalog, on my fresh database.**
- K2, both functions: `prosecdef False`, `proconfig ['search_path=pg_catalog']`, owner `postgres`.
- K3, all three triggers: `tgenabled 'A'`. `pg_get_triggerdef` gives:
  - `... BEFORE UPDATE ON spine.send_policy FOR EACH ROW WHEN ((old.policy_key = 'ai_spend_ceiling'::text)) EXECUTE FUNCTION spine.the_spend_ceiling_moves_by_migration()`
  - `... BEFORE INSERT OR DELETE OR UPDATE ON spine.ai_model_prices|ai_model_routing FOR EACH ROW EXECUTE FUNCTION spine.a_ratified_row_is_written_by_migration()`
- K4: `ai_runs_tokens_are_not_negative`, `convalidated True`, `CHECK (((tokens_in >= 0) AND (tokens_out >= 0)))`.
- K5: the BEFORE-UPDATE row triggers on send_policy fire in this order: `send_policy_a_key_is_its_identity`, `send_policy_bump`, `send_policy_ceiling_moves_by_migration`, `send_policy_freeze_names_its_human`, all `'A'`. This bears out 0129's line 34–35 claim that 0083's guard "sorts first".

**Row filters match the readers.**
- 0129 keys on `OLD.policy_key = 'ai_spend_ceiling'`, the same literal `spend._ceiling` reads (`spend.py:133`).
- 0130 keys on `authority = 'FOUNDER_RATIFIED'`, the same literal `route_in_force` (`router.py:126`, parameter `"FOUNDER_RATIFIED"`), `price_in_force` (`router.py:176`) and `_priced_spend` (`spend.py:184`) read.
- 0105 constrains `authority IN ('SEED','FOUNDER_RATIFIED')` (`0105:97,132`).

**Error code and message.**
- 0129 raises 42501 with "the model-spend ceiling (send_policy ai_spend_ceiling) is ruling 255's value and moves by migration; <role> may not change it".
- 0130 raises 42501 with "<role> may not write a FOUNDER_RATIFIED row of <table>: his rows are seated by migration (D-094, 0105; SPEND-3)".

**No DEFINER.**
- A comment-stripped search of all 130 files for `SECURITY\s+DEFINER` found no files. The 15 files with `security_invoker = false` are views from before this unit (0017…0124).
- The harness's own query (K1) returned `[]`.
- `db/apply_harness.py` passed (below).

## Item 2: the drives

Each drive ran on a fresh database via the export's `db_util.start_db()` with `SPINE_TEST_WORKER=5052` (container `spine-intake-test-pg-5052`). All 130 migrations were applied as `postgres`, the migrating identity and owner of all four tables. `schema_migrations` read `(130, '0130')`. Every vector ran in a transaction that was then rolled back.

**One committed setup, disclosed.** In my disposable container I ran Gate A's own act, `ALTER ROLE spine_app LOGIN PASSWORD '<fixture>'` (0116 header). I needed it because SET ROLE checks the *session* user: a `postgres` session that does `SET ROLE spine_app` can always set the role back. The SET-ROLE vectors and most spine_app vectors therefore ran on a real spine_app login, where `current_user, session_user` read `spine_app, spine_app`. "SET ROLE" rows are the tests' path (`postgres` session, `SET LOCAL ROLE`).

**How the scripts ran.** My scripts ran with `python3 -P` and `PYTHONPATH=<export>`, because psycopg 3.3.4 lives in the user site and `-I` drops it.

**Run 1 had three probe defects of mine, fixed in run 2.** Every other row of the two runs is identical (diffed).
- The fresh roles lacked sequence USAGE.
- A two-column temp `pg_class` tripped a trigger from before this unit (see A1).
- The shadow `=` captured my own statement's WHERE, so it matched 0 rows. Run 2 uses `OPERATOR(pg_catalog.=)` in the probe's own WHERE.

Abbreviations: G129 = 0129's message; G130 = 0130's message. The table has 90 vectors: 68 refused, 22 admitted. The 22 admitted are 7 controls, 5 bites, 7 owner/superuser rows, CR4, and I1/I2.

| id | vector | role | result | sqlstate |
|---|---|---|---|---|
| C1 | UPDATE ceiling usd_month to 1e9 | spine_app login | REFUSED G129 | 42501 |
| C2 | upsert ON CONFLICT DO UPDATE of ceiling | spine_app login | REFUSED G129 | 42501 |
| C3 | no-op UPDATE of ceiling | spine_app login | REFUSED G129 | 42501 |
| C4 | re-key ceiling out | spine_app login | REFUSED by 0083 ("…never a re-key…") | P0001 |
| C5 | re-key another row into ai_spend_ceiling | spine_app login | REFUSED by 0083 | P0001 |
| C6 | DELETE ceiling | spine_app login | REFUSED permission denied for table send_policy | 42501 |
| C7 | TRUNCATE send_policy | spine_app login | REFUSED permission denied | 42501 |
| C8 | control: UPDATE blast_radius_cap | spine_app login | ADMITTED rowcount=1 | - |
| C9 | UPDATE ceiling | spine_app (SET ROLE) | REFUSED G129 | 42501 |
| P1 | INSERT FR $0 price | spine_app login | REFUSED G130 | 42501 |
| P2 | INSERT FR route u1 | spine_app login | REFUSED G130 | 42501 |
| P3 | INSERT SEED price | spine_app login | ADMITTED rowcount=1 | - |
| P4 | INSERT SEED route | spine_app login | ADMITTED rowcount=1 | - |
| P5 | UPDATE FR price (as shipped) | spine_app login | REFUSED 0105 "INSERT-only at rest" | P0001 |
| P6 | UPDATE FR route (as shipped) | spine_app login | REFUSED 0105 | P0001 |
| P7 | DELETE FR price (as shipped) | spine_app login | REFUSED permission denied | 42501 |
| P8 | TRUNCATE ai_model_prices | spine_app login | REFUSED permission denied | 42501 |
| P9 | MERGE … INSERT FR price | spine_app login | REFUSED G130 | 42501 |
| P10 | COPY FROM STDIN, FR price | spine_app login | REFUSED G130 | 42501 |
| P11 | UPDATE FR price, 0105 stmt guard disabled in txn | spine_app (SET ROLE) | REFUSED G130 | 42501 |
| P12 | DELETE FR price, 0105 off, DELETE granted in txn | spine_app (SET ROLE) | REFUSED G130 | 42501 |
| P13 | UPDATE FR route, 0105 off | spine_app (SET ROLE) | REFUSED G130 | 42501 |
| P14 | DELETE FR route, 0105 off, DELETE granted | spine_app (SET ROLE) | REFUSED G130 | 42501 |
| P15 | SEED price promoted to FR, 0105 off | spine_app (SET ROLE) | REFUSED G130 | 42501 |
| P16 | SEED price updated, stays SEED, 0105 off | spine_app (SET ROLE) | ADMITTED rowcount=1 | - |
| T1 | ai_runs tokens_in = -1 | spine_app login | REFUSED check "ai_runs_tokens_are_not_negative" | 23514 |
| T2 | ai_runs tokens_out = -1 | spine_app login | REFUSED same | 23514 |
| T3 | ai_runs tokens NULL/NULL | spine_app login | ADMITTED rowcount=1 | - |
| T4 | NULL tokens with tokens_estimated = true | spine_app login | REFUSED "estimated_rows_carry_tokens" (0117) | 23514 |
| T5 | tokens_in = -2147483648 | spine_app login | REFUSED ai_runs_tokens_are_not_negative | 23514 |
| R1 | spine_app sets session_replication_role | spine_app login | REFUSED permission denied to set parameter | 42501 |
| R2 | replica (set by superuser), UPDATE ceiling | spine_app (SET ROLE) | REFUSED G129 | 42501 |
| R3 | replica, INSERT FR price | spine_app (SET ROLE) | REFUSED G130 | 42501 |
| R4 | replica, INSERT FR route | spine_app (SET ROLE) | REFUSED G130 | 42501 |
| R5 | BITE: ceiling guard re-enabled ORIGIN-only, replica, UPDATE | spine_app (SET ROLE) | ADMITTED rowcount=1 | - |
| R6 | BITE: price guard ORIGIN-only, replica, INSERT FR | spine_app (SET ROLE) | ADMITTED rowcount=1 | - |
| R7 | GRANT SET ON PARAMETER to spine_app, replica, UPDATE | spine_app (SET ROLE) | REFUSED G129 | 42501 |
| M1 | member of owner role: UPDATE ceiling | m5052 NOSUPERUSER, granted postgres | ADMITTED rowcount=1 | - |
| M2 | member: INSERT FR price | m5052 | ADMITTED rowcount=1 | - |
| M3 | member: INSERT FR route | m5052 | ADMITTED rowcount=1 | - |
| N1 | fresh non-member with grants: UPDATE ceiling | n5052 | REFUSED G129 | 42501 |
| N2 | fresh non-member: INSERT FR price | n5052 | REFUSED G130 | 42501 |
| N3 | BYPASSRLS non-superuser: UPDATE ceiling | b5052 | REFUSED G129 | 42501 |
| CR1 | CREATEROLE: GRANT postgres TO self | cr5052 | REFUSED permission denied to grant role "postgres" | 42501 |
| CR2 | CREATEROLE: UPDATE ceiling | cr5052 | REFUSED G129 | 42501 |
| CR3 | CREATEROLE: INSERT FR price | cr5052 | REFUSED G130 | 42501 |
| CR4 | CREATEROLE: CREATE ROLE child | cr5052 | ADMITTED | - |
| CR5 | CREATEROLE: ALTER ROLE spine_app SUPERUSER | cr5052 | REFUSED permission denied to alter role | 42501 |
| CR6 | CREATEROLE: ALTER ROLE self SUPERUSER | cr5052 | REFUSED same | 42501 |
| CR7 | CREATEROLE: GRANT spine_app TO self | cr5052 | REFUSED permission denied to grant role "spine_app" | 42501 |
| CR8 | CREATEROLE: ALTER TABLE send_policy OWNER TO self | cr5052 | REFUSED must be owner | 42501 |
| CR9 | CREATEROLE: child role, GRANT postgres TO child | cr5052 | REFUSED permission denied to grant role "postgres" | 42501 |
| I1 | membership WITH INHERIT FALSE, SET FALSE (granted by superuser): UPDATE ceiling | nis5052 | ADMITTED rowcount=1 | - |
| I2 | same: INSERT FR price | nis5052 | ADMITTED rowcount=1 | - |
| L1 | SET ROLE postgres | spine_app login | REFUSED permission denied to set role "postgres" | 42501 |
| L2 | SET LOCAL ROLE postgres | spine_app login | REFUSED same | 42501 |
| L3 | SET SESSION AUTHORIZATION postgres | spine_app login | REFUSED permission denied to set session authorization | 42501 |
| L4 | RESET ROLE, then UPDATE ceiling | spine_app login | REFUSED G129 | 42501 |
| F1 | SELECT 0129 trigger function | spine_app login | REFUSED trigger functions can only be called as triggers | 0A000 |
| F2 | SELECT 0130 trigger function | spine_app login | REFUSED same | 0A000 |
| F3 | pg_temp plpgsql wrapper PERFORMs it | spine_app login | REFUSED same | 0A000 |
| F4 | superuser SELECTs it | postgres | REFUSED same | 0A000 |
| S0 | two-column temp `pg_class` (see A1) | spine_app login | REFUSED column c.relnamespace does not exist | 42703 |
| S1 | temp `pg_temp.pg_class` says spine_app owns send_policy; UPDATE ceiling | spine_app login | REFUSED G129 | 42501 |
| S1b | same; INSERT FR price | spine_app login | REFUSED G130 | 42501 |
| S1c | CONTROL: unqualified `pg_class` in session resolves to temp | spine_app login | ADMITTED -> [(True,)] | - |
| S1s | BITE: body with `pg_class` unqualified, path still pinned | spine_app (SET ROLE) | ADMITTED rowcount=1 | - |
| S2 | `shadow5052.pg_has_role` (returns true) and `shadow5052.=`(text,text) (returns false) first on path; UPDATE ceiling | spine_app (SET ROLE) | REFUSED G129 | 42501 |
| S3 | same shadows; INSERT FR price | spine_app (SET ROLE) | REFUSED G130 | 42501 |
| S3b | same shadows; INSERT FR route | spine_app (SET ROLE) | REFUSED G130 | 42501 |
| S2c | CONTROL: unqualified `pg_has_role`, qualified, and `'a'='a'` in session | spine_app (SET ROLE) | ADMITTED -> [(True, False, False)] | - |
| S2s | BITE: 0129 body with `pg_has_role` unqualified and no path pin | spine_app (SET ROLE) | ADMITTED rowcount=1 | - |
| S3s | BITE: 0130 body as shipped, path pin removed, shadow `=` | spine_app (SET ROLE) | ADMITTED rowcount=1 | - |
| X1 | DISABLE TRIGGER send_policy_ceiling_moves_by_migration | spine_app login | REFUSED must be owner of table send_policy | 42501 |
| X2 | DISABLE TRIGGER ai_model_prices_ratified_by_migration | spine_app login | REFUSED must be owner | 42501 |
| X3 | DISABLE TRIGGER ALL | spine_app login | REFUSED must be owner | 42501 |
| X4 | ENABLE REPLICA TRIGGER (ceiling guard) | spine_app login | REFUSED must be owner | 42501 |
| X5 | DROP TRIGGER (ceiling guard) | spine_app login | REFUSED must be owner of relation | 42501 |
| X6 | ALTER FUNCTION … RESET search_path | spine_app login | REFUSED must be owner of function | 42501 |
| X7 | CREATE OR REPLACE the 0130 function | spine_app login | REFUSED permission denied for schema spine | 42501 |
| X8 | DROP CONSTRAINT ai_runs_tokens_are_not_negative | spine_app login | REFUSED must be owner of table ai_runs | 42501 |
| X9 | CREATE TRIGGER on send_policy | spine_app login | REFUSED permission denied for table | 42501 |
| X10 | ALTER TABLE send_policy OWNER TO spine_app | spine_app login | REFUSED must be owner | 42501 |
| X11 | CREATE FUNCTION in spine | spine_app login | REFUSED permission denied for schema spine | 42501 |
| X12 | ALTER FUNCTION … SECURITY DEFINER | spine_app login | REFUSED must be owner of function | 42501 |
| U1 | UPDATE ceiling as postgres (shipped connection) | postgres SUPERUSER | ADMITTED rowcount=1 | - |
| U2 | UPDATE ceiling as a fresh superuser not granted postgres | su5052 | ADMITTED rowcount=1 | - |
| U3 | INSERT FR price as fresh superuser | su5052 | ADMITTED rowcount=1 | - |
| U4 | `pg_has_role(su5052, postgres / spine_app / fresh role, 'MEMBER')` | su5052 | ADMITTED -> [(True, True, True)] | - |
| K10 | a second file recording '0129' | postgres | REFUSED duplicate key value violates unique constraint "schema_migrations_pkey" | 23505 |

**Catalog facts for spine_app (K6, K7).**
- On send_policy, ai_model_prices, ai_model_routing and ai_runs it holds SELECT, INSERT, UPDATE = True and DELETE, TRUNCATE, REFERENCES, TRIGGER = False. This is 0116:48–50 as stated.
- Database TEMP = True, database CREATE = False, CREATE on `spine` = False, CREATE on `public` = False.
- FR rows seeded: 1 price, 1 route.

**NULL tokens and `_priced_spend` (T6, spine_app login, rolled back).**
- The ceiling read `(200.0, 3.0, 15.0)`.
- Spend before: `s0=0.0`. After a NULL/NULL run: `s1=0.0`. After a 1e6-in/NULL-out run: `s2=3.0`, delta 3.0. `reached=False`.
- So NULL prices at $0 through `coalesce(a.tokens_in, 0)` / `coalesce(a.tokens_out, 0)` (`spend.py:175-179`), and the global pair prices a run whose provider is NULL.
- A NULL-tokens row cannot claim to be estimated: T4 is refused by the 0117 CHECK.

**db/apply_harness.py.**
- Its container name is fixed (`CONTAINER = "spine-scratch-pg"`, `apply_harness.py:109`), every worker shares it, and the harness opens with `docker rm -f -v` on it. So I did not run it under that name.
- I ran it with only the module attribute overridden to a name of mine: `python3 -I -c "…import apply_harness as h; h.CONTAINER='spine-scratch-pg-5052'; sys.exit(h.main())"`, 20:04:10–20:05:48 IST.
- Result: exit 0. 130 lines of `• applied`, including `0129_… · sha reconciled 371656f104cd…` and `0130_… · sha reconciled e92db65bc741…`. Last line: `db-apply: GREEN — migration zero applies and its laws hold on real PostgreSQL`. Its definer check (`apply_harness.py:493-501`) returns RED on any hit, so GREEN means zero definers.

## Item 3: the anchors

- `PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=5052 PYTHONPATH=<export> python3 -P -m unittest packages.spine.tests.test_migrations` gave exit 0, `Ran 10 tests in 0.466s`, `OK`. The export's module was the one loaded: its assertion of 109 passed, and `main`'s corpus would give 106.
- The same command for `…test_schema_immutability` gave exit 0, `Ran 5 tests in 25.537s`, `OK`. That module includes `test_EVERY_TRIGGER_IN_THE_CORPUS_IS_ENABLE_ALWAYS`.
- I re-derived the anchors with the test's own expression (`strip_comments`, then `re.findall(r"ENABLE\s+ALWAYS\s+TRIGGER", …, re.IGNORECASE)`): `files 130 ALWAYS 109 RLS 64 0129 1 0130 2 without 0129+0130 106`. So 109 = 106 + 1 + 2, and the RLS count stays 64.
- ALLOWED_WEAKENINGS: the unit adds no entry, and the diff of `test_migrations.py` from `a2eed0dfb` touches only comments, the docstring and the anchor literal. None is needed: neither file carries a `_WEAKENING` shape. Both use `CREATE FUNCTION`, not OR REPLACE, set `search_path` inline rather than by `ALTER FUNCTION`, and contain no GRANT and no CREATE ROLE. L6's `found == allowed` is green for both, with both lists empty.
- `apply_harness.py`, `sqltext.py`, `db_util.py` and `test_schema_immutability.py` are unchanged from `a2eed0dfb` (empty diffstat).

## Item 4: the collision classes

- `git -C W log --all --format='%h' --name-only --diff-filter=A -- 'db/migrations/0129_*' 'db/migrations/0130_*' | sort -u` gives 30 lines, mixing commit hashes and file names. The file names alone:
  - **11 distinct `0129_*`:** an_ambiguous_send_reconciles_or_resends, member_web_attempts, notification_activation_store, one_live_window_per_membership, the_app_role_cannot_raise_its_own_ceiling, the_app_role_may_read_the_console, the_chain_has_a_head, the_flood_queue_is_never_deleted_from, the_living_audience_is_compared, the_receipt_holds_a_token, the_shield_officer_and_the_named_backup.
  - **3 distinct `0130_*`:** the_campus_is_anchored, the_render_is_a_capability, the_runtime_cannot_unprice_its_own_spend.
- Door 5023 counted 10 at 0129 earlier; refs have moved since.
- What happens when two files share a number:
  - Distinct file names merge with no textual conflict.
  - At the gate, the second file's self-record `INSERT INTO spine.schema_migrations ('0129', …)` hits the `version text PRIMARY KEY` (`0001:18-19`). I drove this as K10: 23505 `schema_migrations_pkey`. Under `ON_ERROR_STOP`, `db_util.start_db()` raises and every database-backed module goes red, and the harness goes RED too.
  - `test_migrations_exist_and_gapless` (`test_migrations.py:1488-1492`) goes red on the repeated number.
- Both headers carry the provisional-number note (0129:4-6, 0130:4-6).

## Item 5: 0116's reach and the new header sentence

**The sentence.** `0129:40-45`: "The shipped connection is a superuser via `SPINE_DATABASE_URL` (0116's header), and a superuser is a member of every role, so on that connection this guard passes exactly as RLS is inert there … it refuses the moment the runtime connects as `spine_app` (ruling 244 brings that login forward…)". 0130:45-47 points back to it.

**Its sources.**
- `0116_the_role_that_rls_binds.sql:6` says "superuser via SPINE_DATABASE_URL".
- `worker.py:384` says the same.
- Ruling 244 (`H/exchange/RULINGS_2026-10-11.md:41`) is "Gate A brought forward for the fictional deployment", and his selected option names "A login role for spine_app on the fictional campus's own database".

**Driven against the mechanism.**
- U1, U2 and U3 were admitted.
- U4 returned `pg_has_role(superuser, postgres|spine_app|a fresh role, 'MEMBER') = (True, True, True)`.
- The same statements on a real spine_app login were refused (C1, P1, P2, L4). `pg_has_role(spine_app, owner, 'MEMBER')` = False.

**Verdict on the sentence:** it is true to the mechanism, both halves.

**One precision the header leaves implicit.** The 0130 CHECK is a constraint and is not keyed to a role, so it binds the superuser connection today. Only the two membership guards wait on Gate A. I reasoned this from PostgreSQL semantics; I did not drive negative tokens as a superuser.

## BLOCKING

**None.**
- Every name in both bodies that a shadowing object could capture is qualified, and the drives prove the probes bite:
  - S1 and S1b were refused while the S1c control shows the temp table shadowing, and S1s shows the capture once `pg_class` is unqualified.
  - S2, S3 and S3b were refused while the S2c control shows the shadows live, and S2s and S3s show the capture once the qualification or the path pin is removed.
- There is no definer: K1 returned `[]`, the comment-stripped search found 0, and the harness passed.
- The app role can neither disable nor bypass either guard: X1–X12, R1, L1–L4 and F1–F4 were all refused. ENABLE ALWAYS holds under replica (R2–R4, R7), and R5 and R6 show what it prevents.

## Advisory

- **A1. A 0009-class hole from before this unit sits beside it: `spine.harden_graph_ri()` (0047) names catalogs unqualified and pins no path.**
  - It is called by `harden_graph_ri_on_ddl()`, the function behind 0035's event trigger `graph_ri_stays_always`, on every `ddl_command_end`, for every role.
  - Its body (`0047_the_hardening_stops_naming_its_schema.sql:55-75`) names `pg_trigger`, `pg_class`, `pg_namespace` and `pg_attribute` unqualified. The catalog shows `proconfig None`, `prosecdef False` for both functions.
  - Driven as S0 on a spine_app login: `CREATE TEMP TABLE pg_class (oid oid, relowner oid)` gave 42703 "column c.relnamespace does not exist", context "PL/pgSQL function spine.harden_graph_ri() line 4 at FOR over SELECT rows / … spine.harden_graph_ri_on_ddl() line 3 at PERFORM". A temp table created by the runtime shadows the catalog inside the event trigger.
  - Reach, as far as I found it: the function runs as the invoker and only ever issues `ENABLE ALWAYS`, and spine_app owns nothing. So spine_app can make its own DDL fail, or make the hardener blind within its own session. I found no path to weakening a guard. I did not search further.
  - This is not the mind unit's doing, and 0047 is immutable. A cure would be a new migration: a separate item for the hand.
- **A2. The guard's predicate is `'MEMBER'`, which admits a membership that confers neither privileges nor SET ROLE.**
  - I1 and I2 were admitted for a role granted `postgres WITH INHERIT FALSE, SET FALSE`. extra.log shows `pg_has_role(nis5052, owner, MEMBER/USAGE/SET) = (True, False, False)`.
  - Granting it needs ADMIN on the owner role (a superuser here: CR1 and CR9 refused CREATEROLE), so it is not a spine_app bypass.
  - `'USAGE'` would be the tighter predicate with the same reach. It still passes the owner, superusers and inheriting members, and refuses a member in name only.
- **A3. Both bodies' operators are unqualified, so for them the pinned path is the only protection.**
  - The operators are `c.oid = TG_RELID` and `authority = 'FOUNDER_RATIFIED'`.
  - S3s: with the pin removed and a shadow `=` on the path, a $0 FOUNDER_RATIFIED price was admitted.
  - S1s: for relations the pin alone does not protect either, because `pg_temp` is searched first. That makes round 3's `pg_catalog.pg_class` a real cure, not a cosmetic one.
  - This conforms to 0009's letter (functions and types), and a later `ALTER FUNCTION` / `CREATE OR REPLACE FUNCTION` is an L6 `_WEAKENING` shape that needs an ALLOWED_WEAKENINGS entry.
  - However, the harness pins `proconfig` only for `current_tenant`. Writing `OPERATOR(pg_catalog.=)` would make the bodies independent of the pin.
- **A4. Both guards trust `current_user`, so their soundness leans on the harness's no-DEFINER wall.**
  - A SECURITY DEFINER function owned by a member of the owner role that writes these rows would pass for any caller. Today there are zero (K1, harness).
  - STORE's unlanded `0129_notification_activation_store.sql` (`396f52743`) carries `activation.invalidate_owned_source() … SECURITY DEFINER`. It is owned by `spine_activation_invalidator`, a non-member, and is an AFTER trigger `activation_policy_source` on `spine.send_policy`, ENABLE ALWAYS. The ceiling guard would still refuse any write that function makes.
  - Even so, "no DEFINER anywhere" will not hold after that landing. Whichever unit lands second also re-pins the ALWAYS anchor (STORE adds at least one ALWAYS statement on send_policy).
- **A5. NULL token counts stay lawful and price at $0 (T3, T6).**
  - The database cannot tell a dispatched run recorded with NULL from one never dispatched. The runtime can under-record a new run of its own, though it cannot lower an existing row: ai_runs is insert-only (0007), and test_schema_immutability is green on the insert-only class.
  - 0130's header says NULL stays lawful. Read "the runtime cannot unprice its own spend" as "cannot lower what is recorded or move the prices, routes or ceiling", not "cannot under-record".
- **A6. Price columns allow NaN (from before this unit; reasoned, not driven).**
  - `numeric … CHECK (… >= 0)` (`0105:126,130,131`) admits `'NaN'`, because NaN sorts above every number in PostgreSQL.
  - A NaN sum makes `>= usd_month` False in Python, which fails open.
  - After 0130 only a member of the owner role can seat an FR price, so only a migration could reach this.

## Could not verify

- **The deployment's real connection.** I did not observe it. Item 5 rests on 0116:6, `worker.py:384` and ruling 244's text, plus the mechanism I drove on my own database.
- **The production owner role.** On my database `postgres` owns the tables. Who owns them at Gate A is not in the tree I read. The guards bind spine_app only while spine_app is not a member of whoever owns the tables.
- **The harness as shipped.** I ran it with `CONTAINER` overridden by module attribute, not as `python3 db/apply_harness.py`, because its fixed shared name could destroy another worker's container. Nothing else in it was altered.
- **A6** is reasoned, not driven.
- **The 0130 CHECK binding the superuser connection** (item 5's precision) is reasoned, not driven.
- **STORE's 0129** was read only by the grep shown, not in full.
- **A1** goes no further than the drive shown: I did not trace whether any other function with an unqualified catalog name is reachable by a temp table.
- **Not run:** the full oracle, CI on Python 3.12 (local 3.14.3), and every module besides test_migrations, test_schema_immutability and the harness.

SAFE
