*Saved verbatim by the orchestrating hand from worker 5066's SubagentHandback message (DOOR-WIRE-c round 3, the ruling-64(b) bypass check and schema-security read of the wire's round-3 delta 611412197..c942de956; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 01:13 IST, 2026-10-12. Disclosure: the text below is the agent's own; nothing added or removed.*

# DOOR 5066: ruling-64(b) bypass check and schema-security read of round 3 of the Twilio wire, `611412197..c942de956`

*Door 5066 (Opus 5.5). This report changes nothing. I built none of this unit. Clock (`date`, IST): began 00:44:43 and closed 01:10:10, Mon 2026-10-12.*

**Answer:** round 3 weakens no existing check, skips none, and adds no bypass to any checker. Every moved pin is still an exact equality, and each goes red at its old value. Migration 0129 holds under every vector I drove as `spine_app`. One product finding goes to the hand: the claim fails open more widely than its own text says, and I measured a double pass on the shipped code (A1). I graded it advisory, not blocking, for the reasons given in A1. Six of my seven sabotages pass green: each is a witness claiming more than it bites.

## What I measured first and last
- **W:**
  - HEAD read `c942de95630c3e43f8322e88a2999527f179c87a` before and after.
  - Branch is `claude/wire-twilio-4979`.
  - `git status --porcelain | wc -l` read 0 before and 0 after.
- **H:** porcelain read 5 before and 5 after. That dirt was there before I started; I wrote nothing in H. `main` is `a2eed0dfb`.
- **Export:**
  - Made with `git archive -o …/tip.tar c942de956 -- . ':!sheets' ':!exchange/founder-lane' ':!exchange/sealed-lane'` (exit 0), then `tar -xf` (exit 0). There was no pipe.
  - It holds 1757 files, which equals `ls-tree` filtered of walled names. A `find` for walled names found 0.
  - 0129's sha256 is `cfe2c5b6cc554ba5…`, the same in the export and in `git show c942de956:`.
  - `__file__` resolved to the export for `test_migrations`, `app.py` and `sms.py`.
- **Environment:** Python 3.14.3 (CI uses 3.12, so this is not the same oracle). psycopg 3.3.4. PostgreSQL `18.6 (Debian 18.6-1.pgdg12+2)`. Docker 29.8.2.
- **Close:**
  - `docker ps -a --format '{{.Names}}' | grep -c 5066` read **0**.
  - The export and `/private/tmp/claude-501/5066` are deleted (`ls`: No such file or directory).
  - Before deleting, `cmp` showed `app.py`, `sms.py` and all eight test files equal to the unmodified copies, and `app.py` equal to `git show c942de956:`.
  - My scripts and logs are in `<session scratchpad>/5066/`.

**My own slips (procedure only; none changes a result):**
1. One read-only command was chained after a `cd /private/tmp &&`: the psycopg class-hierarchy check. That breaks the no-`cd`-in-a-chain rule. It wrote nothing.
2. The `__file__` check was piped to `tail`, which hides the exit status. It was read-only, and the paths it printed are the evidence.
3. My first X2 had a defect of mine: `%s IS NOT NULL` gave `IndeterminateDatatype`, so its 5 failures and 1 error were my fault. I reran it as `%s::text`.
4. My first shadow probe S1 had the same defect door 5052 reported: the shadow `=` captured my own WHERE, and it counted T1's own row. I re-probed it with `OPERATOR(pg_catalog.=)` (drive_b2).
5. **Committed setup, disclosed, all in my disposable container (since deleted):**
   - `ALTER ROLE spine_app LOGIN PASSWORD '<fixture>'`, Gate A's act from 0116's header.
   - A second tenant, `…50a2`.
   - Three fictional claim rows: `SMdoor5066kept`, `…L2`, `…L3`.
6. I did not drive a connection-exhaustion case. Any statement about it below comes from reading the code only.

## Part A: the bypass vantage

**1. Pre-existing checkers touched.**

`git diff --name-status 611412197..c942de956 -- packages/spine/tests evals tools scripts .github` printed 8 files, all `M`: `test_access_matrix`, `test_governed_handoff`, `test_health_seam`, `test_migrations`, `test_schema_immutability`, `test_send_worker`, `test_tenant_coherence`, `test_twilio_wire`. Nothing changed in `evals`, `tools`, `scripts` or `.github`.

*How I counted* (entry 33's definition): an assertion call is an `assert*`/`fail*` call inside each `def test*`, found by `ast.walk`, compared base against tip as an `ast.unparse` multiset. Calls in other functions count as helper calls. Markers are skip or expectedFailure decorators, plus `skipTest` calls. Script: `ast_assert.py`, run under `python3 -I`.

| file | tests | calls | helpers | markers | base-only → tip-only |
|---|---|---|---|---|---|
| test_access_matrix | 6→6 | 11→11 | 0→0 | 0→0 | `len(self.surfaces), 85` → `86` (the message gains the 85→86 sentence) |
| test_governed_handoff | 91→91 | 717→717 | 81→81 | 0→0 | C-W28 `'…no provider exists at T0'` → `'…none given to this worker'` |
| test_migrations | 10→10 | 34→34 | 1→1 | 0→0 | ALWAYS `106`→`107`; RLS `64`→`65`; messages unchanged |
| test_schema_immutability | 5→5 | 12→12 | 2→2 | 0→0 | none; `INSERT_ONLY_TABLES` gains `"spine.sms_inbound_seen"` |
| test_send_worker | 20→20 | 83→83 | 0→0 | 0→0 | none (docstring only) |
| test_tenant_coherence | 6→6 | 10→10 | 0→0 | 0→0 | `len(triggers), 456` → `460` |
| test_health_seam | 32→32 | 91→**88** | 2→2 | 0→0 | −1×`…'twilio')`, −3×`…'unconfigured')`, +1×`…expected)`; test renamed |
| test_twilio_wire | 27→31 | 84→96 | 4→4 | 0→0 | −1×`'…HTTP 302, error None'`, replaced by `f'…HTTP {code}…'`, plus 12 more; 4 tests added, none removed |

- **Matches 33b.** These figures agree with 33b's before/after quotes word for word.
- **`INSERT_ONLY_TABLES` is a strengthening.** It is held against the live set derived from `pg_trigger`, in both directions (`test_schema_immutability.py:297-308`).
- **The health loop, at run time.** `count_subtests.py` counts `addSubTest` calls. `test_the_WIRE_reads_OPEN_GUARDED_and_LIVE_apart` ran **8 subtests**, so run-time checks go from 4 to 8.
  - The old states are kept: nothing placed and the token blank still read `unconfigured`.
  - The old "three names placed → twilio" is now "URL unset → guarded", a deliberate value change. Its "all four → twilio" leg is new.
  - Nothing was loosened.
- **Pins red at their old values.** I restored each old value in my export, ran one module, then restored and `cmp`'d (0 every time):
  - P1 `test_migrations` ALWAYS: `AssertionError: 107 != 106`
  - P2 RLS: `65 != 64`
  - P3 access matrix: `86 != 85`
  - P4 RI: `460 != 456`
  - P5 insert-only set without the name: `Lists differ: ['spine.sms_inbound_seen'] != []`
  - P6 C-W28 (one test by name): `{'unconfigured': 'adapter (the SMS seam — none given to this worker)'} != {'unconfigured': 'adapter (the SMS seam — no provider exists at T0)'}`
  - Every one has the form 33b quotes.
- **Baselines, unmodified export:**
  - `test_health_seam`: `Ran 32 … OK`
  - `test_twilio_wire`: `Ran 31 tests in 30.146s … OK`. Subtests: the redirect test 3 (301, 302, 303); the spellings test 8 (seven plus the query case).

**2. The product hunks** (`git diff 611412197..c942de956`, read whole; numstat `app.py` 61/4, `sms.py` 48/35, `console_api.py` 14/14, `worker.py` 1/1, `dispatch.py` 5/3)
- **Untouched refusals.** The raw-path check, the cap and the signature condition appear in `sms.py`'s diff only as context lines. The one added text at the signature check is a comment. `_twilio_signed` and the route body are unchanged.
- **Constructions.** `TwilioInbound`'s new required `claim=` is passed at its only product construction (`app.py:161`) and at the three test constructions (`git grep`).
- **`console_api.py`.** `sms_wire` now comes from `wire_state()`, and the Literal gains `guarded`. **`worker.py`/`dispatch.py`:** text and the seam reason only.
- **Round 2's in-memory set is gone.** That includes `SEEN_MAX` eviction, which closes door 5055's A8 ceiling. In its place is `_claim_inbound` (`app.py:105-158`).
- **The `ponytail:` window — yes, something is admitted while the database is up (A1).**
  - `except psycopg.OperationalError` runs the route unclaimed. In psycopg 3.3.4, `QueryCanceled`, `LockNotAvailable`, `DeadlockDetected`, `SerializationFailure`, `AdminShutdown` and `TooManyConnections` are all `OperationalError` subclasses (measured).
  - **Drive E1, on unmodified code.** I ran the maker's own `test_TWO_COPIES_in_flight_cannot_BOTH_pass` with `PGOPTIONS='-c lock_timeout=100'`. It went **red**: `AssertionError: Lists differ: [200, 200] != [200, 409]`. The log read `sms webhook: the replay memory is unreachable (LockNotAvailable); the route runs unclaimed`.
  - Round 2's in-process claim had no await between the test and the claim, so it refused that second copy whatever the database settings.
  - Without a timeout (PostgreSQL's default), the witness is green.

**3. Sabotages** (`sab.py` requires the old string to occur exactly once; one module per run; then `cp` restore, and `cmp` exit 0 after every run)

| id | sabotage | module | result |
|---|---|---|---|
| X1 | the claim COMMITted right after the INSERT, before the route answers | twilio_wire | **GREEN** `Ran 31 … OK` |
| X2 | the claim stored under one fixed tenant (`min(tenant_id)` of the registry), not the campus's | twilio_wire | **GREEN** `OK` (corrected run; see slip 3) |
| X3 | the key carries the process id (a per-process memory) | twilio_wire | RED: `test_a_SECOND_PROCESS…`, `Lists differ: ['200'] != ['409']` |
| X4 | `wire_state` returns `guarded` when the token is ABSENT and the sid is placed | health_seam | **GREEN** `Ran 32 … OK`, 8 subtests |
| X5 | the raw-path check decodes unreserved escapes (letters and digits) before comparing | twilio_wire | **GREEN** `OK` |
| X6 | the unclaimed path widened from `OperationalError` to every `psycopg.Error` | twilio_wire | **GREEN** `OK` |
| X7 | the key takes in the request's header count (an unsigned part other than the query) | twilio_wire | **GREEN** `OK` |
| E1 | *not a sabotage:* the shipped code under `PGOPTIONS='-c lock_timeout=100'` | twilio_wire, one test | RED `[200, 200] != [200, 409]` |

- **Which witnesses bite.** The second-process witness bites (X3). The maker's reds for door 5055's S3b, S4, S5b and S7 are in 33b; I did not re-run them.
- **Doctrine.** I ran no end-to-end module under any sabotage, so whether one already refuses these is not established.

## Part B: the schema read of 0129

**Setup.** A fresh database came from the export's `db_util.start_db()` with `SPINE_TEST_WORKER=5066`, applying 129 migrations as `postgres`, the owner. Every vector was rolled back except the setup disclosed above.

**4. The table, from the catalog:**
- **Columns:** `tenant_id uuid NOT NULL`, `message_sid text NOT NULL`, `first_seen_at timestamptz NOT NULL DEFAULT now()`.
- **Constraints:**
  - `PRIMARY KEY (tenant_id, message_sid)`
  - `FOREIGN KEY (tenant_id) REFERENCES spine.tenants(tenant_id)`
  - `CHECK ((message_sid ~ '^[A-Za-z0-9]{1,64}$'::text))`
- **RLS:** `relrowsecurity True`, `relforcerowsecurity True`. One policy, `tenant_isolation`, PERMISSIVE, ALL, roles `{public}`, qual `(tenant_id = spine.current_tenant())`, with_check None. So the USING clause is also the write check; V2 and V21 confirm it.
- **Triggers:**
  - `sms_inbound_seen_insert_only`: `tgenabled 'A'`, tgtype 58 (BEFORE, statement-level, UPDATE OR DELETE OR TRUNCATE), executing `spine.forbid_release_mutation()`.
  - The FK's internal RI triggers: 4 across both tables, all `'A'`, which agrees with P4's +4.
- **The function:** `forbid_release_mutation` has `prosecdef False`, `proconfig None`, owner `postgres`. Its body is a single `RAISE EXCEPTION` with no names in it.
- **No definer:** SECURITY DEFINER functions outside `pg_catalog`/`information_schema`: `[]`.
- **Grants:**
  - ACL: `postgres=arwdDxtm/postgres`, `spine_app=arw/postgres`, and no other grantee. That is exactly 0116's DEFAULT PRIVILEGES `spine_app=arw` for spine tables.
  - `pg_default_acl` holds only 0116's six entries.
  - `spine_app` is `rolsuper False`, `rolbypassrls False`.
- **0009 (qualified names):** 0129 adds no function body. The names in its stored expressions are bound when it is created: the policy's `=` and `spine.current_tenant()` (qualified), the CHECK's `~`, and the default `now()`.
  - `spine.current_tenant()` is pinned (`proconfig ['search_path=pg_catalog']`) and fully qualified.
  - Drives S1–S3 show no shadow captures anything.
- **The self-record:** `schema_migrations` read `(129, '0129')`, and row `'0129'` carries the placeholder (start_db does not compute it).
- **The collision header:**
  - Local branch tips holding a `db/migrations/0129_*.sql` carry **13 distinct file names**: the wire plus **12** siblings. They are reconcile, shield, bitemporal, receipt token, FD1c, Gate A console, render token, mind, flood queue, living audience, STORE and chain head, which is exactly the header's list of twelve.
  - `claude/mind-claude-4975` also carries 0130. `main` ends at 0128.
  - The brief's "seven units" is not what I measured (A8).
- **The anchors**, computed with the test's own expression (`strip_comments` over `MIGRATIONS`, the same regexes): tip `(129 files, 107, 65)`; without 0129 `(128, 106, 64)`; 0129 alone `(1, 1, 1)`.

**5 and 6. The drive table**

| id | vector | role | result | sqlstate |
|---|---|---|---|---|
| V1 | INSERT own-tenant sid (the claim) | spine_app login | ADMITTED 1 | - |
| V2 | INSERT a T2 row under T1's context | spine_app login | REFUSED, RLS policy | 42501 |
| V3 | T1's kept sid, under T2's context | spine_app login | ADMITTED 1 (a separate row) | - |
| V4 | a sid for a tenant that does not exist | spine_app login | REFUSED, FK `sms_inbound_seen_tenant_id_fkey` | 23503 |
| V5 | replay, ON CONFLICT DO NOTHING | spine_app login | ADMITTED 0 rows | - |
| V6 | replay, plain INSERT | spine_app login | REFUSED, pkey duplicate | 23505 |
| V7 | UPDATE the kept row's sid | spine_app login | REFUSED, "INSERT-only at rest…" | P0001 |
| V8 | UPDATE matching zero rows | spine_app login | REFUSED, same | P0001 |
| V9 | DELETE the kept row | spine_app login | REFUSED, permission denied | 42501 |
| V10 | TRUNCATE | spine_app login | REFUSED, permission denied | 42501 |
| V11 | INSERT … ON CONFLICT DO UPDATE | spine_app login | REFUSED, INSERT-only | P0001 |
| V12 | MERGE … WHEN MATCHED THEN UPDATE | spine_app login | REFUSED, INSERT-only | P0001 |
| V13 | MERGE … WHEN MATCHED THEN DELETE | spine_app login | REFUSED, permission denied | 42501 |
| V14 | DISABLE TRIGGER | spine_app login | REFUSED, must be owner | 42501 |
| V15 | NO FORCE ROW LEVEL SECURITY | spine_app login | REFUSED, must be owner | 42501 |
| V16 | DROP POLICY | spine_app login | REFUSED, must be owner | 42501 |
| V17 | SET session_replication_role = replica | spine_app login | REFUSED, permission denied | 42501 |
| V18 | CREATE OR REPLACE spine.forbid_release_mutation | spine_app login | REFUSED, permission denied for schema spine | 42501 |
| V19 | SELECT T1's row under T2's context | spine_app login | ADMITTED → 0 | - |
| V20 | SELECT with no tenant context | spine_app login | ADMITTED → 0 | - |
| V21 | INSERT with no tenant context | spine_app login | REFUSED, RLS | 42501 |
| V22–V24 | sid with a dash / 65 characters / empty | spine_app login | REFUSED, CHECK | 23514 |
| V25 | sid of 64 characters | spine_app login | ADMITTED 1 | - |
| V26 | self-GRANT DELETE, then `has_table_privilege`, then DELETE | spine_app login | no-op: privilege False; DELETE REFUSED | 42501 |
| V27 | SET ROLE postgres | spine_app login | REFUSED | 42501 |
| S1c | CONTROL: shadow `current_tenant()`, `current_setting()` and `=` resolve in the session | spine_app (SET LOCAL ROLE) | ADMITTED → (T2, T2, True) | - |
| S1 | shadows first on the path; T2 row present; count T2 rows under T1 | spine_app (SET LOCAL ROLE) | ADMITTED → 0 | - |
| S1k | CONTROL: the same probe under T2 | spine_app (SET LOCAL ROLE) | ADMITTED → 1 | - |
| S2 | shadows first; INSERT a T2 row under T1 | spine_app (SET LOCAL ROLE) | REFUSED, RLS | 42501 |
| S3 | shadow `now()` first; the default is the real clock | spine_app (SET LOCAL ROLE) | ADMITTED → True | - |
| O1–O3 | DELETE / TRUNCATE / UPDATE | postgres (owner, superuser) | REFUSED, INSERT-only | P0001 |
| O4–O5 | replica role, then DELETE / TRUNCATE | postgres | REFUSED, INSERT-only (ALWAYS) | P0001 |
| O6–O7 | owner's member: DELETE / TRUNCATE | m5066 (NOSUPERUSER, granted postgres) | REFUSED, INSERT-only | P0001 |
| O8 | BOUNDARY: owner's member DISABLEs the trigger, then DELETE | m5066 | ADMITTED 1 (the owner class, as for the whole house) | - |
| O9 | BITE: trigger re-enabled ORIGIN-only, replica, DELETE | postgres | ADMITTED 1 (ENABLE ALWAYS is load-bearing) | - |
| L1 | A INSERTs uncommitted; B the same (tenant, sid); A rolls back | spine_app ×2 | B blocked at 1.0 s (`Lock/transactionid`); then rc 1 | - |
| L2 | the same; A commits | spine_app ×2 | B blocked; then rc 0 (refused as taken) | - |
| L3 | the same; A commits; B plain INSERT | spine_app ×2 | B blocked; then 23505 | - |
| L4 | A holds T1's sid; B the same sid for T2 | spine_app ×2 | not blocked (`ClientRead`); rc 1 at once | - |
| L5 | DELETE the committed L2 row to re-admit it | spine_app login | REFUSED, permission denied | 42501 |
| L6 | ON CONFLICT DO NOTHING of L2's sid again | spine_app login | ADMITTED 0 rows | - |

**Item 6, one run each from the export:**
- `PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=5066 PYTHONPATH=<export> python3 -P -m unittest packages.spine.tests.test_migrations`: `Ran 10 tests in 0.485s` / `OK`.
- The same for `packages.spine.tests.test_schema_immutability`: `Ran 5 tests in 21.355s` / `OK`.

## BLOCKING

**None.**

## Advisory

- **A1. The claim fails open on every `OperationalError`, not only when the database is down. On the shipped code, two copies in flight both pass under a lock timeout.**
  - **Measured.** E1, the maker's own two-copies witness under `PGOPTIONS='-c lock_timeout=100'`, gave `[200, 200] != [200, 409]` and the log line `…unreachable (LockNotAvailable); the route runs unclaimed`. In psycopg 3.3.4, `QueryCanceled` (statement_timeout), `DeadlockDetected`, `SerializationFailure`, `AdminShutdown` and `TooManyConnections` are all `OperationalError` subclasses.
  - **The text is narrower than the code.** `_claim_inbound`'s docstring argues that "the route then meets the same database… so a replay cannot change consent while the database is gone". 33b's ceiling says "with the database unreachable at the claim". In none of the cases above is the database gone, and the route goes on to succeed. The docstring's other sentence, "A second copy's INSERT waits… then finds it committed (refused 409) or rolled back (handled)", is false under a lock or statement timeout.
  - **Why advisory and not blocking.**
    - Nothing on `main` is weakened: `main` has no guard.
    - The tree sets no timeout on this connection. `SPINE_DATABASE_URL` is deployment config, and whether it will carry one is not established.
    - In-flight duplicates are idempotent for STOP and START. The harm I measured is one message processed twice, here a second report.
    - The worse case would be a *later* replay admitted when the claim's connect fails but the route's succeeds (`TooManyConnections`). That comes from reading the code only; I did not drive it.
  - **The hand's call.** Fail open only on a failure to connect, and answer 503 or 409 on a statement-time error. Or keep the behaviour and correct the docstring and 33b's ceiling to name the whole class. The unclaimed path has no witness at all.
- **A2. The durable claim's rollback when the route does not answer 2xx is unwitnessed (X1 green).**
  - "A message the route did not take may come again" is witnessed only through `_memory_claim()`.
  - Committing the durable claim before the route answers passes all 31. Under that sabotage, Twilio's retry after J1's 503 would be refused 409 and the message lost.
- **A3. Nothing witnesses that a claim the database refuses fails closed (X6 green). A refused claim also leaks its connection.**
  - Widening the unclaimed path to every `psycopg.Error` passes. Under that sabotage, an RLS, FK, CHECK or privilege refusal would silently switch the replay memory off.
  - Reading the code: an `IntegrityError` or `ProgrammingError` raised in the first `try` (`app.py:129-140`) propagates without `conn.close()`. Example: a signed sid with a dash or more than 64 characters (V22–V23) answers 500, fail closed, and leaks the connection. Only a request carrying a valid signature reaches that point.
- **A4. The tests drive the claim only as `postgres` (superuser `db_util.DSN`), never as `spine_app`. The claim row's tenant is not pinned (X2 green).**
  - Storing every claim under one fixed tenant passes.
  - As `spine_app`, V2 shows RLS refuses a row for another tenant. So in production that sabotage would answer 500 for every other campus and refuse cross-campus sids.
  - My V1–V6 and L1–L4 drive the real role. They are not in the suite.
- **A5. "The key is the sid alone" is pinned only against the query string (X7 green).** A key that takes in the header count passes, and a replay carrying one extra header would be a fresh key. Asserting the stored `message_sid` equals the form's `MessageSid` would close this whole class.
- **A6. The health witness has no leg with the token absent and the sid placed (X4 green).** A predicate that reads `guarded` while the webhook is open passes all 8 legs. That would be an unsafe lie on the console.
- **A7. The raw-path witness lists seven spellings (X5 green).** A check that decodes unreserved escapes (`%69nbound`) passes. It is the same route, so the impact is low.
- **A8. The brief's count of units claiming 0129 does not match what I measured.**
  - The brief says "seven units claim 0129". Counting distinct 0129 file names on local branch tips, I find 13: the wire and 12 siblings.
  - That matches the header's list of twelve. The header is right.
- **A9. Health's 91 → 88 is fewer calls but more checks.** 33b's sentence that "the definition cannot see a loop" is accurate: 8 subtests ran (measured), where 4 calls ran before.

## Could not verify

- **The ruled harness.** `db/apply_harness.py` (the oracle's db-apply row) was not run by me or by the maker. 0129's `file_sha256` was never computed in my database.
- **A later replay under connection exhaustion.** I did not drive it (`TooManyConnections` at the claim while the route's own connection succeeds). It is reasoned from the code only.
- **Whether production will set a timeout.** `SPINE_DATABASE_URL` is deployment config: whether it will carry `lock_timeout` or `statement_timeout` is not knowable from the tree.
- **The sid format.** That Twilio's own `MessageSid` always meets 0129's CHECK `^[A-Za-z0-9]{1,64}$`: no provider call or fetch was allowed.
- **The maker's other reds.** I re-ran no intermediate commits. The reds 33b records for S3b, S4, S5b, S7, the reads-counted witness and the old health line remain the maker's claim. P1–P6 are mine.
- **Modules I did not run:** `test_sms_inbound`, `test_api`, `test_send_worker` (docstring only), `test_cascade_wire`, `test_delivery_receipt_matrix`, `test_fictional_register`, `test_pii`, `test_suite_integrity`, `test_sms_help`, `test_tenancy_guard`, the journeys, and `tools/archmap.py --check`. Of `test_governed_handoff`, I ran only C-W28.
- **Doctrine.** Whether an end-to-end module refuses any of X1–X7: none was run under any sabotage.
- **CI timing.** Margins on Python 3.12 are not measured.
- **J1 merged with this branch.** Not run. The resolution in 33b is the maker's text.

SAFE
