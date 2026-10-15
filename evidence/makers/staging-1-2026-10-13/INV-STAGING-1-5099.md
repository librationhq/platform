*Saved verbatim by the orchestrating hand from investigator 5099's SubagentHandback message (INV-STAGING-1: how writable the event staging area is before and after the fold, what rests on it, the witnesses, the reach, the cure shapes — measured on main at `a2eed0dfb`, every write rolled back; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 13:06 IST, 2026-10-12. Disclosure: the text below is the agent's own; nothing added or removed.*

INVESTIGATOR 5099 — STAGING-1: how writable the event staging area is before the fold, what rests on it, and what would close it. Report-only. Measured on `main` at `a2eed0dfb`.

(The harness refuses report-file writes, so this text is the report. The hand saves it verbatim.)

## Opening and close (measured)

**Clock.** I read the local machine clock (IST) with `date`.
- Opening: `Mon Oct 12 12:40:09 IST 2026` (07:10:09 UTC).
- Close: `Mon Oct 12 13:02:24 IST 2026`.

**H, at both opening and close.**
- `git -C "<H>" rev-parse HEAD` = `a2eed0dfb42a3416b5ef437168285d245d555c81` (equal to `main`).
- `status --porcelain` showed the hand's five entries, unchanged: ` M session/HANDOFF_LOG.md`, `?? exchange/FLOOR-ENUMERATIONS.md`, `?? exchange/RULINGS_2026-10-11.md`, `?? exchange/digests/cost-ledger-2026-10-11.md`, `?? exchange/session-2026-10-11-claude/`.

**Containers.**
- At opening, other workers' containers were present (5097, 5098, 5040, 5041 running; 1019 and 732 exited). None was named 5099, and I touched none of them.
- I created one container, `spine-intake-test-pg-5099`, through the export's own `db_util.start_db()` with `SPINE_TEST_WORKER=5099`. I removed it with `docker rm -f -v` (exit 0).
- At close, `docker ps -a | grep -c 5099` = `0`.

**The export.**
- Made with `git archive a2eed0dfb -- . ':!sheets' ':!exchange/founder-lane' ':!exchange/sealed-lane' | tar -x`, exit 0. All three walled directories were absent ("No such file or directory"). A `find` for `*DOSSIER*`, `ANSWERS*` and `.env` returned `0`.
- The export is deleted. What remains under `scratchpad/5099/` is `tools/probe1.py`, `tools/probe2.py`, `tools/probe3.py`, their captures `out/probe{1,2,3}.txt`, and `out/ac10_0129.sql`, a read-only `git show` of AC-10's 0129.

**Every write was rolled back.**
- Each probed write ran inside a savepoint that is always rolled back, and each probe ran inside an outer transaction that is also rolled back.
- probe1 ended with `after: staging rows=0 events=0 tenants=1 (all writes rolled back)`.
- probe2 ended with `after: (0, 0, 0, 0, 'postgres')`: staging, events and quarantine rows; the temporary role's count; and the table owner.
- probe3 ended with `after: (0, 0)`.

**Tools.** python3 3.14.3, psycopg 3.3.4, image `pgvector/pgvector:pg18`. Migrations were applied the way the tests apply them (`db_util.py:74–78`: psql in order).

## The facts the hand listed, re-measured

- **The table.** `spine.event_staging` is created at `db/migrations/0002_sealed_store.sql:156–164`. Its RLS is at `:166–169`: one policy, `tenant_isolation`, `ALL`, `USING (tenant_id = spine.current_tenant())`, and `with_check` is null (pg_policies). `staging_seq` was added by `0096:95–96`.
  - Live columns: `staging_id, tenant_id, card_id, literal, payload, created_at, folded, staging_seq`.
  - Constraints: NOT NULLs, the PK, and FKs on `literal` and `tenant_id`. **There is no CHECK.**
  - **The actor is not a column.** It is `payload->'_actor'`, read by the fold at `store/fold.py:390–392`.
  - A resend seal's `delivery_id` is a payload key, not a column.
- **The grant.** `0116_the_role_that_rls_binds.sql:50` reads `GRANT SELECT, INSERT, UPDATE ON ALL TABLES IN SCHEMA spine TO spine_app;`. No later migration grants or revokes anything for `spine_app`: a `grep` of every `GRANT|REVOKE` line in `db/migrations/*.sql` outside 0116 returned none naming it.
- **What `spine_app` holds**, measured with `has_table_privilege` on a fresh database:
  - `event_staging`: SELECT, INSERT, UPDATE true; DELETE false; TRUNCATE false.
  - `events`: SELECT, INSERT, UPDATE true; DELETE false; TRUNCATE false.
  - `chain_state`: SELECT, INSERT, UPDATE true; DELETE false; TRUNCATE false.
  - `staging_quarantine`: SELECT, INSERT, UPDATE true; DELETE false; TRUNCATE false.
- **Roles.** `postgres` is `rolsuper=true`, `rolbypassrls=true`. `spine_app` is false and false. The owner of all four tables is `postgres`, and all four are `relrowsecurity` and `relforcerowsecurity` true.
- **Triggers on `event_staging`** (pg_trigger, not internal): `eh_existing_fact_mirror A 5`, `eh_staging_guard A 31`, `eh_staging_no_truncate A 34`.
- **Triggers on `spine.events`:** `eh_event_shape A 7`, `events_insert_only A 58`.
- **The 68 test files.** `grep -rln 'event_staging' packages/spine/tests | wc -l` = `68`. Confirmed.
- **The fold** is `fold_staging` at `store/fold.py:208`. It selects `"AND folded = false ORDER BY created_at, staging_seq"` at `:346–350`. Both confirmed.

## Item 1 — the attack surface, measured live

T1 is the seeded tenant `…0001`. T2 is a second fictional tenant inserted inside the probe and rolled back. Actors are `operator-a@example.edu` and `operator-b@example.edu`. "owner" is `postgres`, the superuser and table owner in this tree. Results are quoted from `out/probe1.txt`, `out/probe2.txt` and `out/probe3.txt`.

**Before any fold — an ordinary staged row (`notice.approved`):**

| # | write | role | result | refused by |
|---|---|---|---|---|
| 1 | UPDATE literal notice.approved → notice.rejected | spine_app | ADMITTED 1 | — |
| 2 | UPDATE a payload body field | spine_app | ADMITTED 1 | — |
| 3 | UPDATE payload._actor (operator-a → operator-b) | spine_app | ADMITTED 1 | — |
| 4 | UPDATE payload._actor → system_job (drop the human) | spine_app | ADMITTED 1 | — |
| 5 | UPDATE card_id | spine_app | ADMITTED 1 | — |
| 6 | UPDATE created_at to 2020-01-01 | spine_app | ADMITTED 1 | — |
| 7 | UPDATE staging_seq to 1 | spine_app | ADMITTED 1 | — |
| 8 | UPDATE staging_id | spine_app | ADMITTED 1 | — |
| 9 | UPDATE folded false → true | spine_app | ADMITTED 1 | — |
| 10 | UPDATE tenant_id T1 → T2 (T1 set) | spine_app | REFUSED 42501 | RLS — "new row violates row-level security policy for table "event_staging"" |
| 11 | DELETE the staged row | spine_app | REFUSED 42501 | privilege — "permission denied for table event_staging" |
| 12 | TRUNCATE spine.event_staging | spine_app | REFUSED 42501 | privilege |
| 13 | INSERT a forged `_actor` with created_at 2020 and explicit staging_seq 1 (`claim.ratified`) | spine_app | ADMITTED 1 | — |
| 14 | INSERT a row already marked folded = true | spine_app | ADMITTED 1 | — |
| 15 | INSERT a T2 row while T1 is set | spine_app | REFUSED 42501 | RLS |
| 16 | UPDATE T2's staged row while T1 is set | spine_app | ADMITTED 0 | RLS hides the row |
| 17 | `set_config('app.tenant_id', T2)` by the role itself, then UPDATE T2's row | spine_app | **ADMITTED 1** | — |
| 18 | UPDATE an ordinary row's literal INTO `emergency_handoff.artifact_ratified` | spine_app | REFUSED 23514 | `eh_proof_immutable` (0127) |
| 19 | UPDATE an ordinary row INTO `page.sent` with subject_kind=emergency_handoff | spine_app | REFUSED 23514 | `eh_proof_immutable` |
| 20 | UPDATE literal | owner | ADMITTED 1 | — |
| 21 | UPDATE payload._actor | owner | ADMITTED 1 | — |
| 22 | DELETE the staged row | owner | ADMITTED 1 | — |
| 23 | TRUNCATE (no 0127 rows staged) | owner | ADMITTED -1 | — |

**A 0127-guarded row** (`page.sent`, subject_kind `emergency_handoff`). I seated it with the guard disabled, re-enabled `ENABLE ALWAYS`, and then probed:

| # | write | role | result | refused by |
|---|---|---|---|---|
| 24 | UPDATE payload | spine_app | REFUSED 23514 | `eh_proof_immutable` |
| 25 | UPDATE literal | spine_app | REFUSED 23514 | `eh_proof_immutable` |
| 26 | UPDATE created_at | spine_app | REFUSED 23514 | `eh_proof_immutable` |
| 27 | DELETE | spine_app | REFUSED 42501 | privilege |
| 28 | UPDATE folded false → true | spine_app | **ADMITTED 1** | — (0127 admits the flip, `0127:1686`) |
| p2-1 | folded false → true, then true → false | spine_app | REFUSED 23514 | `eh_proof_immutable` |
| 30 | DELETE | owner | REFUSED 23514 | `eh_proof_immutable` |
| 31 | TRUNCATE with a 0127 row staged | owner (superuser) | REFUSED 23514 | `eh_proof_immutable` |

(Row 29 in probe1, "true → false", was a no-op false → false, because row 28's savepoint rolls back. The real test is p2-1.)

**What the fold does after each tamper.** In each case `fold_staging` was run as `spine_app`:

| # | case | result (verbatim) |
|---|---|---|
| 32 | control, no tamper | `fold={'sealed': 1, 'quarantined': 0} events=[('notice.approved', 'operator-a@example.edu', 'orig')]` |
| 33 | folded flipped to true before the fold | `fold={'sealed': 0, 'quarantined': 0} events=[]` — **the event never reaches the chain, and nothing counts or pages it** |
| 34 | `_actor` rewritten from a to b | `events=[('notice.approved', 'operator-b@example.edu', 'orig')]` — **the chain seals the forged attribution** |
| 35 | payload rewritten | `events=[('notice.approved', 'operator-a@example.edu', 'changed')]` |
| 36 | fold, flip folded true → false, fold again | `fold1={'sealed': 1…} unflip_rowcount=1 fold2={'sealed': 1…} events=[(1, 'notice.approved'), (2, 'notice.approved')]` — **one staged fact sealed twice** |
| 37 | a later INSERT with created_at 2020 | `events=[(1, 'n-o2', 'operator-b@example.edu', '2026-10-12'), (2, 'n-o1', …)]` — the backdated row seals first. `recorded_at` is the fold time, and `created_at` is not in the canonical bytes (`0096:36–39`), so a backdate moves only the order. |

**After the fold — the staged copy is still writable** (probe3, a `route.resolved` row): `spine_app UPDATE folded row payload.reached: rowcount=1`, `…literal: rowcount=1`.
- Staging now reads `('route.exception', ['space-elsewhere'], True)`.
- `spine.events` still reads `[('route.resolved', ['space-north-hall'])]`.

**After the fold — `spine.events` itself:**

| # | write | role | result | refused by |
|---|---|---|---|---|
| 38 | UPDATE payload | spine_app | REFUSED P0001 | trigger `events_insert_only` ("spine.events is INSERT-only (corrections are new events, never edits — ARCHITECTURE §5.7)") |
| 39 | DELETE | spine_app | REFUSED 42501 | privilege |
| 40 | TRUNCATE | spine_app | REFUSED 42501 | privilege |
| 41–43 | UPDATE / DELETE / TRUNCATE | owner | REFUSED P0001 | `events_insert_only` |
| 44 | UPDATE under `session_replication_role=replica` | owner | REFUSED P0001 | `events_insert_only` (ENABLE ALWAYS, `0002:153`) |
| 47 | INSERT a hash-correct event straight into `spine.events`, then advance `chain_state` | spine_app | **ADMITTED [1, 1]** | — |

**Adjacent tables** (probe2):

| # | write | role | result | refused by |
|---|---|---|---|---|
| p2-3 | `staging_quarantine` UPDATE reason and staging_row of a row the fold preserved | spine_app | **ADMITTED 1** | — |
| p2-4 | `staging_quarantine` set reconciled_at alone | spine_app | REFUSED 23514 | CHECK `staging_quarantine_reconciled_together` |
| p2-5 | `staging_quarantine` DELETE | spine_app | REFUSED 42501 | privilege |

**Door 5075's A2, re-driven on main against 0127's guard.** The table was handed to the role `probe5099_owner NOSUPERUSER NOBYPASSRLS` inside the probe and rolled back:

| # | write | role | result |
|---|---|---|---|
| p2-6 | TRUNCATE with a T1 0127 row staged, T1 set | non-superuser owner | REFUSED 23514 `eh_proof_immutable` |
| p2-7 | the same, **T2 set** | non-superuser owner | **ADMITTED -1** |
| p2-8 | the same, **no tenant set** | non-superuser owner | **ADMITTED -1** |
| p2-9 | `ALTER TABLE … DISABLE TRIGGER eh_staging_guard` | non-superuser owner | ADMITTED |
| p2-10 | the same | spine_app | REFUSED 42501 ("must be owner of table event_staging") |

**What refuses what, in sum:**
- **Before the fold**, `spine_app` can change every column of an ordinary staged row except `tenant_id`. RLS refuses the relabel only because a USING-only ALL policy doubles as WITH CHECK.
- `spine_app` can also hide a row (row 33), duplicate one (36), forge its actor (34, 13) and move its order (37).
- What refuses `spine_app`: no DELETE or TRUNCATE privilege, RLS on `tenant_id`, and 0127's `eh_staging_guard` on its own literals (and on relabels into them). There is no CHECK.
- 0127 admits the folded flip (row 28) and refuses the un-flip (p2-1).
- **After the fold**, `spine.events` refuses UPDATE, DELETE and TRUNCATE for both roles, by `events_insert_only` (with the missing privilege answering first for `spine_app`'s DELETE and TRUNCATE).
- **But the staged copy stays writable after the fold**, and `spine_app` can INSERT into `spine.events` and UPDATE `chain_state` directly.

The door's sentence — "Before the fold, any writer with UPDATE can change any staged event except 0127's guarded literals; 0127 admits the same flip" — is confirmed for `spine_app` and for the owner.

## Item 2 — what rests on it

**Sentences that promise immutability, with their scope:**
- `3_Engineering.md:198–200`, E5.4: "Everything proof-bearing is event-sourced and append-only … Check: proof-bearing writes are appends; replays and retries cannot double-act. Why: "prove, afterward, that it was handled" requires history that cannot be quietly rewritten. (Vision §II; Gate 5.)"
  - This is the strongest hook. **Whether a staged row is "proof-bearing" is the open question.**
- `ARCHITECTURE.md:888–895`: "Every event: … on the sealed store: INSERT-only by privilege + trigger guard; THE ATOMICITY LAW (cures X-9): a domain-state mutation and its proof-event staging row commit in ONE PostgreSQL transaction … so no crash schedule can advance a card, notice, or projection without its foldable event, or seal an event for a transition the domain never committed."
  - It calls the staged row a "proof-event staging row". The INSERT-only promise is made of "the sealed store". The atomicity law is scoped to a "crash schedule" (`DECISIONS.md:2587–2589` says the same: "domain mutation + proof staging in ONE Postgres transaction").
- `ARCHITECTURE.md:939–944`: an unfoldable staging row is "quarantined to a dead-letter table and paged … never silently dropped. **Actor is never nullable** — every event answers "who"".
  - This is about the fold's poison path. Row 33's flip is a silent drop the fold never sees.
- `0002_sealed_store.sql:6–7`: "events are INSERT-only — privilege-revoked AND trigger-guarded". This is about `spine.events`.
- `0116:28–31`: "NO DELETE: the stores are INSERT-only by trigger".
- `0013:31–33` and `:70–72`: "it NEVER DELETES … nothing is ever deleted from this table".
- `1_Vision.md:36`: "… and proves, afterward, that it was handled."
- `GROUNDWORK.md:243`, AC-10: "no drops, duplicates-over-drops" — under worker kills, a crash leg.
- `GROUNDWORK.md:245` and `MERGED_FLOORS_PROPOSAL.md:64`, AC-12: "the verifier detects tampering" — "A withheld card, or a substituted content blob behind an intact chain … undetected is red". Its families are tampers of the sealed export.
- `GROUNDWORK.md:242`, AC-9: the as-recorded answer. Its reader `console/ledger.py:92,284` reads `spine.events`, not staging.

**What I searched and found silent:**
- `exchange/RULINGS_*.md` (12 files): no sentence on staged-row immutability. Hits were only rulings 96, 173 and 174, and the 160/174 scrubs of other tables.
- `exchange/STANDING_AUTHORITY.md`, `exchange/CHECKER_CHANGES.md` and `exchange/MERGED_FLOORS_PROPOSAL.md`: nothing on it.

**The record already adjudicated the fact (§3.6).** I did not find it; it was already there:
- `packages/spine/tests/test_criteria_expand.py:505–523` (2026-08-21, the doubt-margin pass F3): "the old wording said … the staged event are INSERT-only … and neither half held … `spine.event_staging` carries NO insert-only trigger … **Permanence begins at the FOLD, not at the staging INSERT.**"
- The same is in `fix_plan.md:6423–6425`.

**Whose promise it is.** Every immutability promise is made of `spine.events` / "the sealed store". Only E5.4's phrase "proof-bearing", read together with ARCHITECTURE's "proof-event staging row", reaches the staged row.
- The design's own fold rewrites the staged row (`fold.py:480`, `:506`, `SET folded = true`). That is evidence for the narrower reading: the spine is the sealed store.
- The wider reading would make the fold itself a breach of E5.4.

**No ratified floor or ruling would be broken by a pre-fold tamper in its literal terms.**
- AC-10's legs are crash schedules.
- AC-12's verifier families are tampers of the sealed artifact, and a hash chain cannot see what never entered it.
- **So, on the record as it stands, STAGING-1 is a hardening, not a breach.** Which reading of E5.4 binds is the hand's to decide, not mine.

**What does rest on the staged rows — wider than "before the fold":** they are the product's live read model, folded or not.
- 17 SQL read lines in 11 production modules, besides the fold's own: `api/app.py:458,557`; `assign/store.py:479`; `console/disposition_read.py:151`; `escalation.py:280`; `notify/correction.py:383`; `ride_back.py:327`; `triage/handoff.py:374,646,681`; `triage/ratify.py:280`; `verification.py:226,257`; `worker.py:498,924`; `workorder/store.py:49,502`.
  - Method: `grep -n 'FROM spine.event_staging\|spine.event_staging s\b'` over the modules that a wrap-safe count found (18 `FROM spine.event_staging` occurrences in non-test `packages/`, one being `fold.py:348`).
- Plus the SQL views in migrations 0018, 0022, 0025, 0026, 0038 and 0113 (the triage signals and queue). `db/apply_harness.py:2304–2330` asserts 0113's triage floor from staged rows.
- Examples: the work order's route is read from staging (`workorder/store.py:49`). The ride-back's place label is read from `payload->'reached'` in staging (`ride_back.py:327`). Neither filters on `folded`.
- probe3 shows the two copies can diverge after the fold.

## Item 3 — the witnesses

Existing tests that assert a staged row cannot be changed or hidden:

| witness | role | what it covers |
|---|---|---|
| `test_governed_handoff.py:1245–1262` (`test_progress_payload_corruption_and_outer_rollback_are_observable`, UPDATE at `:1255`) | owner (`self.conn` = postgres DSN; no SET ROLE in that test) | 0127 refuses a staged `redirect.handoff_progress` payload UPDATE under `eh_progress_binding` |
| `test_human_act_actor.py:528–535` | owner | Not an assertion: a comment and a narrowed DELETE that works around 0127's `eh_proof_immutable` |
| `test_rls_probe.py:1–36` (derived from `pg_class` at run time, so it covers `event_staging`) | **spine_app** | **Cross-tenant only**: B cannot insert A's row, relabel to A, or reach A's row. Not within-tenant immutability. |
| `test_schema_immutability.py:270, 339, 378, 446` | owner | `spine.events` (and the other insert-only and kept-forever classes, `:125–132`) refuse UPDATE, DELETE and TRUNCATE, including in replica mode. `event_staging` is in neither class tuple. |
| `db/apply_harness.py:830–843` | INSERT as spine_app; UPDATE/DELETE as postgres | `spine.events` teeth, named "INSERT-only" |
| AC-10 branch only (`b53f41209`): `test_ac10_crash_replay` and its harness probes | spine_app and owner | `resend_seal_immutable` (`0129:271–321`) on resend seals. Not on main. |

**What no witness on main covers:**
- A within-tenant UPDATE of any column of an ordinary staged row: rows 1–9.
- The hide by the folded flip (33). This also holds for 0127's rows (28).
- The duplicate re-seal by the un-flip (36).
- A forged-actor or backdated INSERT (13, 37).
- A post-fold rewrite of the staged copy (probe3).
- Direct `spine_app` INSERT into `spine.events` plus a `chain_state` advance (47). The harness depends on the INSERT half succeeding (`apply_harness.py:830–835`).
- A `staging_quarantine` rewrite (p2-3).
- 0127's TRUNCATE under a non-superuser owner (p2-7, p2-8).
- **Nothing staging-related runs as `spine_app` except `test_rls_probe` (cross-tenant) and 53 `spine_app` lines in `test_governed_handoff.py`** (`grep -c`). Those are about the handoff tables, not staging writes.

## Item 4 — the reach

- **Who connects.** One env contract, `spine_env_secrets` (`infra/secrets.tf:62–69`), is "used verbatim by BOTH runtimes".
  - App Runner, for the API: `apprunner.tf:42`. `api/app.py:146`, `api/console_api.py:347` and `api/session.py:227` all read `SPINE_DATABASE_URL`.
  - The Fargate beat worker: `fargate.tf:56`, `python3 -m packages.spine.worker`. It folds at `worker.py:1257` on the same connection, every `BEAT_SECONDS = 30` (`worker.py:344`).
  - So the API, the console API and the worker, including the fold, all run as the one role the secret names.
  - The design names that role as `0116`'s `spine_app` (`rds.tf:63–74`; `migrate.sh:24–34`; `worker.py:383–392`). The role name rides inside the secret value "(his hand, §II.3)".
- **No browser path.** The browser speaks HTTP to the API and never holds a database connection. The console reader roles get column SELECTs only (`0015:92–97`, `0018:128–131`).
  - A wrap-safe scan of every `*.py` and `db/*.sql` found exactly two production statements that UPDATE `event_staging`: `fold.py:480` and `:506`, both `SET folded = true WHERE tenant_id AND staging_id`.
  - It found no production DELETE or TRUNCATE.
- **So a pre-fold tamper needs one of:** code executing inside the application process (a compromised dependency, an RCE, or a buggy or malicious producer); SQL access with the app DSN; or the owner's credential. Never a browser alone.
- **RLS is not a boundary against such code.** Row 17: `spine_app` sets `app.tenant_id` itself (`spine.current_tenant()` reads that GUC, `0009:46–49`) and then writes any tenant's rows.
- **The same code can write the chain directly** (row 47). The row hash is keyless (`fold.py:470`, `row_hash = sha256(prev + canonical)`; `proof/verify.py:26`), and the anchor runs in the same beat right after the fold (`worker.py:1257–1271`).

## Item 5 — cure shapes, with costs

Migration number: main's newest is `0128`. HARDENER-1 (`0a8bbce92`, `0129_the_hardener_names_its_catalogs.sql`) and AC-10 (`b53f41209`, `0129_an_ambiguous_send_reconciles_or_resends.sql`) both claim 0129, and the second to land renumbers to 0130. So STAGING-1 takes **0131** if both land first and **0130** if only one does.

The ENABLE ALWAYS anchor on main is **106**, measured with the test's own `strip_comments` over 128 migrations and asserted at `test_migrations.py:1729–1731`. AC-10's tip reads 109 (door 5075).

L6's `_WEAKENING` (`test_migrations.py:1321–1328`) matches `GRANT\s` and `CREATE OR REPLACE FUNCTION`. It does not match `REVOKE`, a plain `CREATE FUNCTION`, `SECURITY DEFINER`, or `ALTER TABLE … ADD COLUMN` (measured with the regex).

**Ruling 123.** None of the 14 bound files (`tools/stranger_sources.json`) writes `event_staging` or names `spine_app` (per-file `grep -c`: 0 writes, 0 `spine_app`). `proof/export.py:92–94` selects named `spine.events` columns. So by reading, no shape below forces a bound file to change. Each must still re-run journeys 1–5, the living loop and the third-party verifier green.

**Lawful writes today.**
- Production: only the fold's two flips.
- Tests: 7 owner-run DELETE sites in 6 modules:
  - `test_console.py:2141`
  - `test_console_quarantine.py:155`
  - `test_console_quarantine.py:180`
  - `test_damper.py:70`
  - `test_human_act_actor.py:533`
  - `test_drain_worker.py:50–52` (a loop)
  - `test_api.py:43–45` (a loop)
  - This matches the "six test modules" of `test_criteria_expand.py:513–517`.
- **Correction to the brief's premise:** "the console quarantine, the damper" are test fixture cleanups. The product modules `intake/damper.py` and `console/quarantine_read.py` write `event_staging` only by INSERT (`damper.py:1365`).
- Lawful UPDATEs of `staging_quarantine` do exist: `damper.py:1272` (reconcile) and ruling 174's scrub (`RULINGS_2026-09-30.md:382–384`).

**(a) A guard on every staged row** (0127's and AC-10's shape, generalised).
- Schema: one `CREATE FUNCTION`, a BEFORE UPDATE OR DELETE row trigger and a BEFORE TRUNCATE statement trigger, both ENABLE ALWAYS. It refuses any UPDATE except folded false → true, and refuses DELETE and TRUNCATE.
- **It should refuse on folded rows too.** Folded rows are the read model (probe3), so "refuse while unfolded" alone would leave the post-fold rewrite open.
- Trigger name: sort it after `eh_staging_guard` and `resend_seal_immutable`, so 0127's and AC-10's refusals keep their names (row triggers fire alphabetically, per door 5075). `test_governed_handoff.py:1255` expects `eh_progress_binding`.
- Closes: rewrites, deletes, truncates and the replay. It **does not close the hide** (the fold's own write is the hider's write), forged or backdated INSERTs, direct chain writes, or the owner (DISABLE TRIGGER, p2-9; the RLS-blind TRUNCATE, p2-7 and p2-8, unless the TRUNCATE check reads through a definer).
- Closing the hide needs a link: `spine.events.staging_id`, kept out of the canonical bytes. The guard then admits the flip only when an events row or a quarantine row (`staging_row->>'staging_id'`, `fold.py:500–503`) names it.
- Checkers that move:
  - The anchor, +2.
  - New apply-harness named probes as `spine_app` and as owner.
  - Its own witness, or extending `test_schema_immutability`'s class tuples (`:125–132`).
  - The 7 test cleanup sites.
  - Each is registered under rulings 64(b)/89/235.
  - `ALLOWED_WEAKENINGS` is needed only if it drops or replaces 0127's or AC-10's triggers.
- Cost: one migration of roughly 40 lines, plus fixture edits in 6 modules — the cheapest uniform closure, with two precedents in the tree.

**(b) Privilege.**
- Narrow form: `REVOKE UPDATE ON spine.event_staging FROM spine_app` plus `GRANT UPDATE (folded)`. The GRANT trips L6 and needs an `ALLOWED_WEAKENINGS` entry. A trigger is still needed for true → false, and the hide stays open without the link.
- A full revoke reddens `test_rls_probe`. By its docstring (`:30–36`), a table `spine_app` can update no column of is "named not probed, a red". I did not run it.
- Wide form: the fold runs under its own role or a SECURITY DEFINER, and `spine_app` also loses INSERT on `spine.events` and INSERT/UPDATE on `chain_state`. The only production writers of those are `fold.py:246,472,515`. This is the **only shape that changes the insider ceiling** (row 47).
- The wide form moves `apply_harness.py:830–835`, which inserts into `spine.events` as `spine_app`.
- It needs either the canonical bytes in SQL (0127's `spine.eh_canonical` at `0127:40` is a precedent) or a second role and DSN for the fold. The latter means a new secret and a deployment change — his hand, §II.3.
- Forged INSERTs into staging remain, because producers need INSERT. The owner remains.
- Cost: the largest, and the only one that touches deployment.

**(c) The fold selects every row and treats a writer's folded = true as a tamper.**
- It needs the same `events.staging_id` link: there is no way today to tell a fold-made flip from a writer-made one. That link is an `ALTER TABLE spine.events ADD COLUMN` (not in L6), plus an index and a per-beat reconciliation over a table that never deletes.
- Detected rows are quarantined and paged.
- Closes: the hide and the replay, detected at the next beat (30 s by default). Not rewrites, forged INSERTs or direct chain writes.
- The export is unaffected by reading (`export.py:92–94`).
- Checkers that move: the fold's witnesses (`test_human_act_actor` and its family). The anchor is unchanged.
- Cost: moderate. It is dominated by (a) plus the link, which closes the same and more.

**(d) A documented ceiling only.**
- One dated paragraph by the hand, in `ARCHITECTURE.md` §5.7 or in the register: permanence begins at the fold; the staged copy is the read model and is mutable by the app role; `spine_app` can append to `spine.events`; the owner and superuser ceilings.
- It largely restates `test_criteria_expand.py:505–523`.
- No schema change, no checker moves, no journey.
- Cost: minutes. Every gap stays open, by name.

**Order, by the reasoning (not a decision):**
1. **(a)** — it closes the most likely failure, a producer bug writing a staged row, uniformly and cheaply, on two precedents.
2. **(b, wide)** — it alone removes the app role's ability to write the chain at all, at the highest cost.
3. **(c)** — it is narrower than (a) and needs the same link.
4. **(d)** — it belongs beside whichever is chosen, as the record of what none of them closes: forged INSERTs, the owner and the superuser.

Ordered instead by what is closed against an insider with app-role code, (b, wide) comes first. I stop here.

## Findings (graded under THE LAWS' bar)

- **No P0 or P1 is established.** I looked for a canon, floor or ruling sentence that makes the staged row immutable or that a committed verdict rests on; item 2 lists where. None was found beyond the contested reading of E5.4, which is for the hand.
- **F1 · P2 — Staged events are writable by `spine_app` in every column but `tenant_id`, except 0127's rows; and the fold seals whatever it finds.**
  - Measured: rows 1–9, 13, 14, 17, 28.
  - Consequences measured: hide (33), forged actor (34), rewritten content (35), duplicate seal (36), reordering (37).
  - The record already holds the fact (`test_criteria_expand.py:505–523`; `fix_plan.md:6423–6425`).
  - Hardening, not breach, on the record as it stands.
- **F2 · P2 — The staged copy is the product's read model and stays writable after the fold.**
  - 17 production read lines plus six migrations' views. probe3 showed staging and `spine.events` diverging.
  - STAGING-1 is therefore wider than "before the fold". A shape keyed on unfolded rows alone leaves it open.
- **F3 · P2 — `spine_app` can append a hash-correct event straight to `spine.events` and advance `chain_state`.**
  - Row 47, admitted. The apply harness relies on the INSERT half (`apply_harness.py:830–835`).
  - This bounds what any staging-only shape buys against an insider.
- **F4 · P2 — Door 5075's A2, confirmed on main for 0127, and widened.**
  - A non-superuser owner truncates with a 0127 row staged when another tenant **or no tenant** is set (p2-7, p2-8). That owner can also DISABLE the guard (p2-9).
  - AWS documents the RDS master as `CREATE ROLE postgres WITH LOGIN NOSUPERUSER …`, with no BYPASSRLS in the statement. This tree names the master `spine_master` (`rds.tf:35`).
  - Every trigger-based shape inherits this, including AC-10's `resend_seal_no_truncate`, which has the same EXISTS-under-RLS read (`0129:286–287`).
- **F5 · P3 — The fold's "PRESERVED whole" quarantine copy is rewritable by `spine_app`.**
  - p2-3: `reason` and `staging_row` were rewritten.
  - DELETE is refused by privilege (p2-5), and a bare reconcile is refused by CHECK (p2-4).
  - Lawful UPDATEs exist (`damper.py:1272`; ruling 174), so any guard here must admit them.
- **F6 · P3 — Migration headers broader than the bytes.**
  - `0116:29–31`, "the stores are INSERT-only by trigger".
  - `0013:31–33` and `:70–72`, "NEVER DELETES … nothing is ever deleted". The owner's DELETE is admitted (row 22), and six test modules delete.
  - Migrations are immutable, so the cure would be dated corrections elsewhere. (0096's "carries none" was already corrected at `fold.py:325–338`.)
- **F7 · P3 — A correction to the brief's premise.** The "console quarantine, the damper" lines are test fixture cleanups, not product paths. The only production non-INSERT writes to staging are `fold.py:480` and `:506`.

## Could not verify

- Which role the deployed `SPINE_DATABASE_URL` names (a secret value, his hand), whether Gate A has run, and whether any service runs today.
- Which role will own the tables on RDS. The migrate DSN is "OPEN" (`migrate.sh:32–34`). The master's lack of BYPASSRLS was read from AWS's documented `CREATE ROLE` statement, not measured on an instance.
- That the published verifier accepts an export carrying row 47's forged event. I did not run it; by reading, the chain check is keyless.
- SQL injection, or any API route that passes client-shaped SQL. I measured only the absence of production UPDATE, DELETE or TRUNCATE statements on staging.
- `test_rls_probe` under a full UPDATE revoke (read from its docstring, not run). I ran no test module at all.
- The hide of a 0127-guarded row, end to end through the fold. Row 28 (flip admitted) plus `fold.py:349` (the select) by mechanism; not driven.
- AC-10's `resend_seal_immutable`: read at `b53f41209` from git objects, not re-measured (door 5075 measured it).
- Every cost and every checker movement in item 5 is by reading. Nothing was built or run.
- The PostgreSQL minor version (the image tag `pg18` floats) and CI's Python 3.12. Everything here ran on local 3.14.3.

## Disclosures

- **No walled path was opened.** All greps ran on the export, which excludes `sheets/`, `exchange/founder-lane/` and `exchange/sealed-lane/`. Their absence, and zero DOSSIER, ANSWERS or `.env` files, was checked.
- `git -C "<H>"` was used read-only: `rev-parse`, `status`, `ls-tree`, `show b53f41209:…0129…`, `ls-tree 0a8bbce92`.
- Nothing was written in any repository or worktree.
- **One convention slip:** a read-only scan of my scratch export ran as `cd "$E" && python3 -I - <<…`. That is the `cd`-in-a-chain shape of E-3. It touched only the scratch export and had no consequence. Every other call used absolute paths.
- I used WebSearch and WebFetch for the AWS page. No `gh`, push or fetch. No agents were spawned. Fictional data only.

Sources:
- [Understanding the rds_superuser role — Amazon RDS](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/Appendix.PostgreSQL.CommonDBATasks.Roles.rds_superuser.html)
- [Understanding the rds_superuser role — Amazon Aurora](https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/Appendix.PostgreSQL.CommonDBATasks.Roles.rds_superuser.html)

Evidence on disk (the probes and their captures; the export is deleted):
- /private/tmp/claude-501/-Users-deepankerseth-Work-Libration-AI-Platform--claude-worktrees-libration-phase-1-784211/aa26989d-8186-45a9-ad0a-25bf7602d819/scratchpad/5099/tools/probe1.py
- /private/tmp/claude-501/-Users-deepankerseth-Work-Libration-AI-Platform--claude-worktrees-libration-phase-1-784211/aa26989d-8186-45a9-ad0a-25bf7602d819/scratchpad/5099/tools/probe2.py
- /private/tmp/claude-501/-Users-deepankerseth-Work-Libration-AI-Platform--claude-worktrees-libration-phase-1-784211/aa26989d-8186-45a9-ad0a-25bf7602d819/scratchpad/5099/tools/probe3.py
- /private/tmp/claude-501/-Users-deepankerseth-Work-Libration-AI-Platform--claude-worktrees-libration-phase-1-784211/aa26989d-8186-45a9-ad0a-25bf7602d819/scratchpad/5099/out/probe1.txt
- /private/tmp/claude-501/-Users-deepankerseth-Work-Libration-AI-Platform--claude-worktrees-libration-phase-1-784211/aa26989d-8186-45a9-ad0a-25bf7602d819/scratchpad/5099/out/probe2.txt
- /private/tmp/claude-501/-Users-deepankerseth-Work-Libration-AI-Platform--claude-worktrees-libration-phase-1-784211/aa26989d-8186-45a9-ad0a-25bf7602d819/scratchpad/5099/out/probe3.txt
- /private/tmp/claude-501/-Users-deepankerseth-Work-Libration-AI-Platform--claude-worktrees-libration-phase-1-784211/aa26989d-8186-45a9-ad0a-25bf7602d819/scratchpad/5099/out/ac10_0129.sql
