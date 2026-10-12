*Saved verbatim by the orchestrating hand from worker 5052's round-2 SubagentHandback message (DOOR-MIND-schema round 2 over 0129 and 0130 at 54ecbde62; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 00:50 IST, 2026-10-12. Disclosure: the text below is the agent's own; nothing added or removed.*

DOOR 5052, ROUND 2: schema-security re-read of 0129 and 0130 at `54ecbde62` (maker 4975's round 4). Report only. I wrote nothing in W, in H or in any repository. No fetch, no push, no gate.

**Bottom line: SAFE.** Both round-4 cures hold, and every regression vector holds. One new advisory matters before landing: 0130's header calls +Infinity prices "the safe direction", and I drove that sentence false (A1). Nobody can exploit it today. Because 0130 becomes immutable on landing, it should be fixed first.

**Opening state (00:40:03 IST, `date`)**
- W HEAD is `54ecbde622f78db7c2c24e7bae1578daba0e77c1`, porcelain 0.
- Seven commits sit over `265fae09a`: `8e6bf955a`, `5e8f5019a`, `d6735c054`, `65460d949`, `5d2e325ea`, `0852c8005`, `54ecbde62`.
- 0 containers named 5052; `/private/tmp/claude-501/5052` absent.

**Export**
- Made with `git archive 54ecbde62 -- . ':!sheets' ':!exchange/founder-lane' ':!exchange/sealed-lane'` into `/private/tmp/claude-501/5052/export`.
- A search for the walled names printed nothing.
- 130 migrations. The export's 0129 and 0130 match W's sha256: `c5db51d7a454d9c7…` and `406ebada30dd00e6…`.

**Closing state (00:48:22 IST)**
- 0 containers; export deleted (`ls` gives "No such file or directory").
- W at `54ecbde62`, porcelain 0.
- Scripts and raw logs are in `<session scratchpad>/5052/`: `drive_r2.py`, `extra_r2.py`, and the `r2_*.log` files.

## The maker's round-4 claims, checked against the bytes

The maker's report is `H/exchange/session-2026-10-11-claude/mind/M-MIND-4975-round4-report.md`, read whole as a claim. The migration diff `265fae09a..54ecbde62 -- db/` is 0129 +14/−9 and 0130 +43/−14, matching its numstat.

**Item 8: the predicates and the operators**
- Both bodies now call `pg_catalog.pg_has_role(current_user, (SELECT c.relowner FROM pg_catalog.pg_class c WHERE c.oid OPERATOR(pg_catalog.=) TG_RELID), 'USAGE')`.
- A scan of each live body (`prosrc`) found `OPERATOR(pg_catalog.=)` 1 time in 0129 and 8 times in 0130. It found `'USAGE'` and no `'MEMBER'`.
- After removing `OPERATOR(pg_catalog.=)` and `:=`, the only line left holding a comparison character is `USING ERRCODE = 'insufficient_privilege';`. That is RAISE-option syntax, not an operator.
- Both functions keep `proconfig ['search_path=pg_catalog']` and `prosecdef False`.

**The WHEN claim: confirmed in the catalog**
- 0129's trigger WHEN is `pg_get_triggerdef` → `WHEN ((old.policy_key = 'ai_spend_ceiling'::text))`.
- Its `tgqual` node is `{OPEXPR :opno 98 :opfuncid 67 …}`.
- `pg_operator` oid 98 is `(98, 'pg_catalog', '=', 'text', 'text', 'texteq')`.
- So the operator is bound by OID in the stored node, not re-resolved per statement. S2 and S2s below (shadow `=` first on the path) were still refused, which shows it behaviourally.
- The new CHECK's `<>` is bound the same way: `conbin` opno 1753 = `(1753, 'pg_catalog', '<>', 'numeric', 'numeric', 'numeric_ne')`.

**Item 9: the NaN constraint**
- `ai_model_prices_are_numbers` is `convalidated True` with `CHECK (((usd_per_mtok_in <> 'NaN'::numeric) AND (usd_per_mtok_cached_in <> 'NaN'::numeric) AND (usd_per_mtok_out <> 'NaN'::numeric)))`.
- It refuses NaN in each column, as the owner and as `spine_app` (NaN1–NaN11).

**Item 10: NULL counts are stated, not checked**
- At `54ecbde62`, `runs.py:552` defines `record_step` and `runs.py:556` reads `tokens_in: int | None = None, tokens_out: int | None = None`.
- `test_understand.py:408-416` (`test_a_run_and_its_proof_event_commit_together`) calls `record_step(… step="u1", … response=self._claim(), source_refs=['report:1'])` with no token arguments, so it seals a claim with NULL counts.
- Confirmed: a CHECK requiring both counts would break that existing fixture.

## Tests, anchors, harness

- `PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=5052 PYTHONPATH=<export> python3 -P -m unittest packages.spine.tests.test_migrations`: exit 0, `Ran 10 tests in 0.449s`, `OK`.
- The same for `…test_schema_immutability`: exit 0, `Ran 5 tests in 18.191s`, `OK`.
- I re-derived the anchors with the test's own expression (`strip_comments` plus `ENABLE\s+ALWAYS\s+TRIGGER`): `files 130 ALWAYS 109 RLS 64 0129 1 0130 2`. **The anchor stays 109.**
- `SECURITY\s+DEFINER` (comments stripped) appears in no file.
- `test_migrations.py`, `apply_harness.py`, `sqltext.py`, `db_util.py` and `test_schema_immutability.py` are unchanged over `265fae09a..54ecbde62` (empty diffstat).
- I ran `db/apply_harness.py` with only its container name overridden (`h.CONTAINER = 'spine-scratch-pg-5052'`, via `python3 -I`), 00:45:19–00:46:30 IST:
  - exit 0, 130 lines of `• applied`;
  - `0129_… sha reconciled c5db51d7a454…` and `0130_… sha reconciled 406ebada30dd…`;
  - last line `db-apply: GREEN — migration zero applies and its laws hold on real PostgreSQL`.

## The drive

**Setup**
- Fresh database from the export's `db_util.start_db()`, worker 5052, PostgreSQL `18.6`.
- `schema_migrations` read `(130, '0130')`. Every vector ran in a transaction that was rolled back.
- One committed setup on this disposable database, as in round 1: Gate A's own act, `ALTER ROLE spine_app LOGIN PASSWORD '<fixture>'`. On that login, `current_user, session_user, pg_has_role(…, owner, 'USAGE')` read `spine_app, spine_app, False`.
- Scripts ran with `python3 -P` because psycopg lives in the user site.

**Keys and totals**
- G129 = "the model-spend ceiling (send_policy ai_spend_ceiling) is ruling 255's value and moves by migration; <role> may not change it".
- G130 = "<role> may not write a FOUNDER_RATIFIED row of <table>: his rows are seated by migration (D-094, 0105; SPEND-3)".
- 116 vectors: 87 refused + 29 admitted.
- The 29 admitted are 12 controls (C8 P3 P4 P16 T3 S1c S2c S2p S3y I5 NaN6 NaN7), 7 bites (R5 R6 S1s S2b S3c S2m S3m), 9 owner, inheriting-member or superuser rows (M1–M3 I3 I4 U1–U4), and CR4.

**What round 2 asked for**

| id | vector | role | result | sqlstate |
|---|---|---|---|---|
| S2s | search_path pin RESET (in txn) + shadow schema first (`pg_has_role`→true, text `=`→false, oid `=`→false); UPDATE ceiling | spine_app (SET ROLE) | REFUSED G129 | 42501 |
| S2u | pin RESET + shadows; upsert of ceiling | spine_app (SET ROLE) | REFUSED G129 | 42501 |
| S3s | pin RESET + shadows; INSERT FR price | spine_app (SET ROLE) | REFUSED G130 | 42501 |
| S3t | pin RESET + shadows; INSERT FR route | spine_app (SET ROLE) | REFUSED G130 | 42501 |
| S3u | pin RESET + shadows, 0105 stmt guards off; UPDATE FR price | spine_app (SET ROLE) | REFUSED G130 | 42501 |
| S3v | same, DELETE granted; DELETE FR price | spine_app (SET ROLE) | REFUSED G130 | 42501 |
| S3w | same; UPDATE FR route | spine_app (SET ROLE) | REFUSED G130 | 42501 |
| S3x | same, DELETE granted; DELETE FR route | spine_app (SET ROLE) | REFUSED G130 | 42501 |
| S3y | CONTROL: pin RESET + shadows; INSERT SEED price | spine_app (SET ROLE) | ADMITTED rowcount=1 | - |
| S2p | CONTROL: `proconfig` after RESET in txn | postgres | ADMITTED -> both `None` | - |
| S2c | CONTROL: unqualified `pg_has_role`, text `=`, oid `=` in session; qualified WHERE row count | spine_app (SET ROLE) | ADMITTED -> [(True, False, False, 1)] | - |
| S2 | shadows first, pin kept; UPDATE ceiling | spine_app (SET ROLE) | REFUSED G129 | 42501 |
| S3 | shadows first, pin kept; INSERT FR price | spine_app (SET ROLE) | REFUSED G130 | 42501 |
| S3b | shadows first, pin kept; INSERT FR route | spine_app (SET ROLE) | REFUSED G130 | 42501 |
| S2b | BITE: the shipped 0129 body read from `prosrc`, `OPERATOR(pg_catalog.=)` made bare, no pin, shadows; UPDATE ceiling | spine_app (SET ROLE) | ADMITTED rowcount=1 | - |
| S3c | BITE: same mutation of the shipped 0130 body; INSERT FR price | spine_app (SET ROLE) | ADMITTED rowcount=1 | - |
| I1 | member WITH INHERIT FALSE, SET FALSE: UPDATE ceiling | nis5052 | REFUSED G129 | 42501 |
| I2 | same: INSERT FR price | nis5052 | REFUSED G130 | 42501 |
| I3 | member WITH INHERIT TRUE, SET FALSE: UPDATE ceiling | ni5052 | ADMITTED rowcount=1 | - |
| I4 | same: INSERT FR price | ni5052 | ADMITTED rowcount=1 | - |
| I5 | `pg_has_role` nis5052 MEMBER/USAGE, ni5052 MEMBER/USAGE | postgres | ADMITTED -> [(True, False, True, True)] | - |
| S2m | BITE: shipped 0129 body with `'USAGE'` put back to `'MEMBER'`; nis5052 UPDATE ceiling | nis5052 | ADMITTED rowcount=1 | - |
| S3m | BITE: same for 0130; nis5052 INSERT FR price | nis5052 | ADMITTED rowcount=1 | - |
| NaN1 | NaN `usd_per_mtok_in`, SEED | postgres (owner) | REFUSED check "ai_model_prices_are_numbers" | 23514 |
| NaN2 | NaN `usd_per_mtok_cached_in`, SEED | postgres (owner) | REFUSED same | 23514 |
| NaN3 | NaN `usd_per_mtok_out`, SEED | postgres (owner) | REFUSED same | 23514 |
| NaN4 | NaN `usd_per_mtok_in`, FR | postgres (owner) | REFUSED same | 23514 |
| NaN5 | NaN all three, FR, under replica | postgres (owner) | REFUSED same | 23514 |
| NaN6 | control: +Infinity `usd_per_mtok_in`, FR | postgres (owner) | ADMITTED rowcount=1 | - |
| NaN7 | control: finite 3/3/15, FR | postgres (owner) | ADMITTED rowcount=1 | - |
| NaN8 | NaN `usd_per_mtok_in`, SEED | spine_app login | REFUSED check "ai_model_prices_are_numbers" | 23514 |
| NaN9 | NaN `usd_per_mtok_cached_in`, SEED | spine_app login | REFUSED same | 23514 |
| NaN10 | NaN `usd_per_mtok_out`, SEED | spine_app login | REFUSED same | 23514 |
| NaN11 | NaN `usd_per_mtok_in`, FR | spine_app login | REFUSED G130 (the BEFORE trigger fires before the CHECK) | 42501 |
| X13 | DROP CONSTRAINT ai_model_prices_are_numbers | spine_app login | REFUSED must be owner of table ai_model_prices | 42501 |

**Lines printed outside the table**
- **NaN12** (the bite for the hazard the constraint closes): the owner dropped the constraint in a transaction, seated a FR NaN/NaN/NaN price, then sealed a run on that pair. Result: `spend = nan reached = False`.
- **T6** (NULL pricing, unchanged): ceiling `(200.0, 3.0, 15.0)`. Spend `s0=0.0`; after a NULL/NULL run `s1=0.0`; after a run with 1e6 tokens in and NULL out `s2=3.0`, delta 3.0; `reached=False`.

**Regression table.** Every row has the same result and sqlstate as round 1's run 2.

| id | vector | role | result | sqlstate |
|---|---|---|---|---|
| C1 | UPDATE ceiling to 1e9 | spine_app login | REFUSED G129 | 42501 |
| C2 | upsert of ceiling | spine_app login | REFUSED G129 | 42501 |
| C3 | no-op UPDATE of ceiling | spine_app login | REFUSED G129 | 42501 |
| C4 | re-key ceiling out | spine_app login | REFUSED by 0083 ("…never a re-key…") | P0001 |
| C5 | re-key a row into ai_spend_ceiling | spine_app login | REFUSED by 0083 | P0001 |
| C6 | DELETE ceiling | spine_app login | REFUSED permission denied for table send_policy | 42501 |
| C7 | TRUNCATE send_policy | spine_app login | REFUSED permission denied | 42501 |
| C8 | control: UPDATE blast_radius_cap | spine_app login | ADMITTED rowcount=1 | - |
| C9 | UPDATE ceiling | spine_app (SET ROLE) | REFUSED G129 | 42501 |
| P1 | INSERT FR $0 price | spine_app login | REFUSED G130 | 42501 |
| P2 | INSERT FR route | spine_app login | REFUSED G130 | 42501 |
| P3 | INSERT SEED price | spine_app login | ADMITTED rowcount=1 | - |
| P4 | INSERT SEED route | spine_app login | ADMITTED rowcount=1 | - |
| P5 | UPDATE FR price | spine_app login | REFUSED 0105 "INSERT-only at rest" | P0001 |
| P6 | UPDATE FR route | spine_app login | REFUSED 0105 | P0001 |
| P7 | DELETE FR price | spine_app login | REFUSED permission denied | 42501 |
| P8 | TRUNCATE ai_model_prices | spine_app login | REFUSED permission denied | 42501 |
| P9 | MERGE … INSERT FR price | spine_app login | REFUSED G130 | 42501 |
| P10 | COPY FROM STDIN, FR price | spine_app login | REFUSED G130 | 42501 |
| P11 | UPDATE FR price, 0105 off | spine_app (SET ROLE) | REFUSED G130 | 42501 |
| P12 | DELETE FR price, 0105 off, DELETE granted | spine_app (SET ROLE) | REFUSED G130 | 42501 |
| P13 | UPDATE FR route, 0105 off | spine_app (SET ROLE) | REFUSED G130 | 42501 |
| P14 | DELETE FR route, 0105 off, DELETE granted | spine_app (SET ROLE) | REFUSED G130 | 42501 |
| P15 | SEED price promoted to FR, 0105 off | spine_app (SET ROLE) | REFUSED G130 | 42501 |
| P16 | SEED price updated, stays SEED, 0105 off | spine_app (SET ROLE) | ADMITTED rowcount=1 | - |
| T1 | tokens_in = -1 | spine_app login | REFUSED "ai_runs_tokens_are_not_negative" | 23514 |
| T2 | tokens_out = -1 | spine_app login | REFUSED same | 23514 |
| T3 | tokens NULL/NULL | spine_app login | ADMITTED rowcount=1 | - |
| T4 | NULL tokens, tokens_estimated = true | spine_app login | REFUSED "estimated_rows_carry_tokens" | 23514 |
| T5 | tokens_in = -2147483648 | spine_app login | REFUSED ai_runs_tokens_are_not_negative | 23514 |
| R1 | spine_app sets session_replication_role | spine_app login | REFUSED permission denied to set parameter | 42501 |
| R2 | replica, UPDATE ceiling | spine_app (SET ROLE) | REFUSED G129 | 42501 |
| R3 | replica, INSERT FR price | spine_app (SET ROLE) | REFUSED G130 | 42501 |
| R4 | replica, INSERT FR route | spine_app (SET ROLE) | REFUSED G130 | 42501 |
| R5 | BITE: ceiling guard ORIGIN-only, replica | spine_app (SET ROLE) | ADMITTED rowcount=1 | - |
| R6 | BITE: price guard ORIGIN-only, replica | spine_app (SET ROLE) | ADMITTED rowcount=1 | - |
| R7 | GRANT SET ON PARAMETER, replica, UPDATE | spine_app (SET ROLE) | REFUSED G129 | 42501 |
| M1 | member of owner (default INHERIT): UPDATE ceiling | m5052 | ADMITTED rowcount=1 | - |
| M2 | member: INSERT FR price | m5052 | ADMITTED rowcount=1 | - |
| M3 | member: INSERT FR route | m5052 | ADMITTED rowcount=1 | - |
| N1 | fresh non-member: UPDATE ceiling | n5052 | REFUSED G129 | 42501 |
| N2 | fresh non-member: INSERT FR price | n5052 | REFUSED G130 | 42501 |
| N3 | BYPASSRLS non-superuser: UPDATE ceiling | b5052 | REFUSED G129 | 42501 |
| CR1 | CREATEROLE: GRANT postgres TO self | cr5052 | REFUSED permission denied to grant role "postgres" | 42501 |
| CR2 | CREATEROLE: UPDATE ceiling | cr5052 | REFUSED G129 | 42501 |
| CR3 | CREATEROLE: INSERT FR price | cr5052 | REFUSED G130 | 42501 |
| CR4 | CREATEROLE: CREATE ROLE child | cr5052 | ADMITTED | - |
| CR5 | ALTER ROLE spine_app SUPERUSER | cr5052 | REFUSED permission denied to alter role | 42501 |
| CR6 | ALTER ROLE self SUPERUSER | cr5052 | REFUSED same | 42501 |
| CR7 | GRANT spine_app TO self | cr5052 | REFUSED permission denied to grant role "spine_app" | 42501 |
| CR8 | ALTER TABLE send_policy OWNER TO self | cr5052 | REFUSED must be owner | 42501 |
| CR9 | child role granted postgres | cr5052 | REFUSED permission denied to grant role "postgres" | 42501 |
| L1 | SET ROLE postgres | spine_app login | REFUSED permission denied to set role | 42501 |
| L2 | SET LOCAL ROLE postgres | spine_app login | REFUSED same | 42501 |
| L3 | SET SESSION AUTHORIZATION postgres | spine_app login | REFUSED permission denied to set session authorization | 42501 |
| L4 | RESET ROLE, then UPDATE ceiling | spine_app login | REFUSED G129 | 42501 |
| F1 | SELECT 0129 trigger function | spine_app login | REFUSED trigger functions can only be called as triggers | 0A000 |
| F2 | SELECT 0130 trigger function | spine_app login | REFUSED same | 0A000 |
| F3 | pg_temp wrapper PERFORMs it | spine_app login | REFUSED same | 0A000 |
| F4 | superuser SELECTs it | postgres | REFUSED same | 0A000 |
| S1 | temp `pg_class` says spine_app owns send_policy; UPDATE ceiling | spine_app login | REFUSED G129 | 42501 |
| S1b | same; INSERT FR price | spine_app login | REFUSED G130 | 42501 |
| S1c | CONTROL: unqualified `pg_class` resolves to temp | spine_app login | ADMITTED -> [(True,)] | - |
| S1s | BITE: shipped 0129 body with `pg_catalog.pg_class` unqualified, pin kept, + temp `pg_class` | spine_app (SET ROLE) | ADMITTED rowcount=1 | - |
| X1 | DISABLE TRIGGER (ceiling guard) | spine_app login | REFUSED must be owner of table send_policy | 42501 |
| X2 | DISABLE TRIGGER (price guard) | spine_app login | REFUSED must be owner | 42501 |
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
| U2 | UPDATE ceiling as a fresh superuser | su5052 | ADMITTED rowcount=1 | - |
| U3 | INSERT FR price as a fresh superuser | su5052 | ADMITTED rowcount=1 | - |
| U4 | `pg_has_role(su, owner MEMBER, owner USAGE, spine_app USAGE, fresh role USAGE)` | su5052 | ADMITTED -> [(True, True, True, True)] | - |
| K10 | a second file recording '0129' | postgres | REFUSED duplicate key value violates unique constraint "schema_migrations_pkey" | 23505 |

**Catalog, unchanged from round 1**
- K1 (the harness's definer query): `[]`.
- K3: all three triggers `tgenabled 'A'`.
- K5: the BEFORE-UPDATE order on send_policy is `send_policy_a_key_is_its_identity`, `send_policy_bump`, `send_policy_ceiling_moves_by_migration`, `send_policy_freeze_names_its_human`.
- K8: FR rows: 1 price, 1 route.

## BLOCKING

**None.**
- Both guards now refuse with the path pin reset and a shadow schema first (S2s, S2u, S3s–S3x). They also refuse with the pin kept (S2, S3, S3b) and with a temp `pg_class` (S1, S1b).
- The bites show the probes work: S1s, S2b and S3c are admitted when the qualification is removed from the shipped bodies.
- The member in name only is refused under `'USAGE'` (I1, I2). Putting `'MEMBER'` back admits it (S2m, S3m).
- There is no definer anywhere.
- The app role cannot disable, replace or sidestep either guard or either CHECK (X1–X13, R1, L1–L4, F1–F4).

## Advisory

- **A1. 0130's header calls +Infinity prices "the safe direction". Driven, that is false: one Infinity price plus one NULL-count run opens the wall.**
  - The sentence, in 0130's (a′): "(+Infinity passes `>= 0` and trips the wall: the safe direction, left as it is.)"
  - In PostgreSQL numeric, `0 * 'Infinity'` is NaN. extra_r2.log: `0*inf, inf*0.001, (0/1e6)*inf = [(NaN, Infinity, NaN)]`.
  - `_priced_spend` multiplies `coalesce(tokens, 0)/1e6` by the price (`spend.py:175-179`).
  - Driven (extra_r2.log): the owner seats a FR price `in=Infinity out=15`. Then, as `spine_app`, after a 1000/1000 run the sum reads `spend,reached=(inf, True)`. After **one NULL/NULL run on the same pair**, which T3 shows `spine_app` may lawfully write, it reads `(nan, False)`. With `in=3 out=Infinity` the result is the same: `(inf, True)`, then `(nan, False)`.
  - So the runtime role can open the wall, but only after an owner has seated an Infinity price. No migration does that today. That is why this is an advisory and not a refusal.
  - The cure is one line before landing, because 0130 becomes immutable once landed. Either extend `ai_model_prices_are_numbers` to refuse ±Infinity (for example `usd_per_mtok_in < 'Infinity'::numeric` for each column), or strike the sentence.
  - A sibling, reasoned and not driven: `_ceiling` casts the ceiling row's jsonb rates with Python `float()`, so a finite jsonb number such as `1e400` becomes `inf` and would meet the same `0 × inf`. Only the owner can move that row (0129).
- **A2. 0130's NULL-count paragraph states the product side slightly too strongly.**
  - It says "every dispatched step seals the vendor's counts or a flagged estimate (H5 in `pipeline._run_pass`…)".
  - `pipeline.py:1813-1817` at `54ecbde62` itself discloses a "nanosecond sliver" that "can tear actual-in/NULL-out sealing unflagged". The estimate branch fires only when `tin is None` (`pipeline.py:1822`).
  - The direction is an under-count, and per A1 a NULL count is exactly what poisons an Infinity-priced pair. A clause pointing at the disclosed sliver would make the header true.
- **A3. The WHEN's bare `=` and the CHECK's bare `<>` are bound once, at apply time.**
  - Each is stored by OID (98 and 1753, both `pg_catalog`), so no later session can recapture them. I confirmed both in the catalog.
  - The binding was decided by the applying session's path. Under the default path, which the harness and `db_util`'s `psql` both use, `pg_catalog` is searched implicitly first, so both bound correctly.
  - `OPERATOR(pg_catalog.=)` / `OPERATOR(pg_catalog.<>)` in the WHEN and the CHECK would remove even that dependence. It is optional.
- **A4. Carried from round 1, still open and outside this brief.** `spine.harden_graph_ri()` (0047), run by 0035's event trigger, names catalogs unqualified and has no path pin. The maker's report lists it as not done.
- **A5. Carried from round 1.** Both guards trust `current_user`. That makes the harness's no-DEFINER wall load-bearing, and STORE's unlanded `0129_notification_activation_store.sql` (`396f52743`) adds a SECURITY DEFINER. The maker's report lists it as not done.
- **A6. Collision count at this hour.** The same `git log --all … --diff-filter=A` command, file names only, now gives 12 distinct `0129_*` and 3 distinct `0130_*`. That is one more at 0129 than my round-1 count. The 0130 count of 3 is this unit's file plus `the_campus_is_anchored` and `the_render_is_a_capability`. The maker's note carries door 5001's 2 at 0130.

## Could not verify

- **The deployment's real connection and the production table owner.** I did not observe either. As in round 1, the guards bind `spine_app` only while it holds no USAGE on the owner role.
- **The harness as shipped.** I ran it with the container name overridden by module attribute, not as `python3 db/apply_harness.py`, because its fixed shared name could destroy another worker's container.
- **The jsonb `1e400` sibling in A1.** Reasoned, not driven.
- **H5 in A2.** I read `pipeline.py:1786-1832` but did not drive it.
- **The maker's other round-4 items.** Items 1–7 (witnesses and `provider.py`) were outside this door's question and were not read.
- **Not run:** the full oracle, CI on Python 3.12 (local 3.14.3), and every module besides test_migrations, test_schema_immutability and the harness.

SAFE
