*Saved by the orchestrator from door 4701's own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 3 of 3 in that transcript.*

## Basis

- **Product checkout (W2)** is at `8e9a12daa1a1e827421a13e04ec698b807828b31` (`git rev-parse HEAD`); `git status --short` is empty.
  - Since `0425c9f9`, `git log --oneline 0425c9f9..HEAD` shows five commits.
  - `git diff --stat 0425c9f9 HEAD` names four files: `test_governed_handoff.py`, `test_overlay_release.py`, `triage/handoff.py`, `tools/stranger_sources.json`.
  - **The planner's claim holds:** `git diff --name-only 0425c9f9 HEAD -- packages/spine/criteria db packages/spine/tests/test_criteria_people.py packages/spine/tests/test_memberships.py packages/spine/tests/test_migrations.py ARCHITECTURE_MAP.md tools/session.py` prints nothing.
  - The re-binding changed one digest only, `test_living_loop.py`'s (`04402b91…` → `2ad86c75…`). The bound set is still **14** files (json parse, `len(files)`).
- **Records checkout (C)** is at `128b05cd`. I read, whole:
  - rulings 132 and 133 with the hand's readings (`RULINGS_2026-09-30.md:75–86`);
  - the probe (`btree-gist-measure-20260930/`);
  - E-27's measurement report (`REPORT.md:1–60`);
  - the ride-back plan v2's anchor line (`investigations/ride-back-PLAN-INV-4685/PLAN-V2.md:412`).
- **The plan:** `S/4693/PLAN-V3.md`, whole (703 lines).
- **Effort:** extra-high, as my definition pins; the founder asked for high. I ran as defined.
- **My container.** My first brief said "start no container". This re-judgment offered one under my worker id, and I used exactly that: `spine-intake-test-pg-4701`, port 6202, image `pgvector/pgvector:pg18`.
  - The W2 corpus was applied read-only, the same way `db_util.start_db` does it: "applied 127 migrations … in 12.4s", `setup.out`.
  - I removed and recreated it once, under the same name, for the apply-cost run (`rm1.out`, `setup2.out`). There were never two at once.
  - Finally removed with its volume: `docker rm -f -v` exit 0 (`rm2.out`), and `docker ps -a --filter name=spine-intake-test-pg-4701` prints nothing.
  - I touched no other container.
- **Scripts and outputs**, all under `…/scratchpad/4701/`:
  - the plan's two drafts extracted verbatim, with `<NNNN>` set to 0128/0129: `u1_draft.sql` and `u2_draft.sql`;
  - `setup.py`, `phaseA.py` … `phaseF.py`, `startdb_count.py`, `stamps.py`, `shards.py`;
  - their `.out` files.
- **Slips, disclosed:**
  - The first setup command piped through `tee`, so the pipeline's status was tee's. The script prints its own result, which I read.
  - `phaseD.py` failed because roles are cluster-global and the corpus cannot be applied twice in one cluster. The half-built database was dropped (`DROP DATABASE`), and the measurement was redone in one rolled-back transaction (`phaseD2.py`).
  - The trigger listing and `hashtext` value first came from inline `docker exec` output. The settings are re-captured in `phaseF.out`.
- **Walls:** no walled path opened, no network, no `gh`, nothing edited in any tree. Every repo-wide search carried the walled exclusions or was scoped to named directories.

## 1. Ruling 132, clause by clause

**"Two database-stamped columns … beside the source's own stamps": met.**
- `recorded_at` and `supersession_recorded_at` are added; `mirrored_at` and `superseded_at` are untouched.
- The trigger overwrites every writer value on every path I tried (§2 below).

**"The read is built on them from the start": met.**
- The predicate is on `recorded_at`/`supersession_recorded_at` (§3, statement 2).
- W1's sabotage row "the predicate on `mirrored_at`" reddens q1.

**"No later write can change a past answer": broken, measured.**
- **Case B4** (`phaseB.out`):
  - A writer inserted a belief (stamp 23:32:21.986Z) and stayed open.
  - A reader took K = `clock_timestamp()`, 1.008 s after that stamp, with K ≤ the database clock (refusal (a) admits it). Asked with the plan's statement-2 predicate at K, it got **0** rows.
  - The writer committed. The same K asked again returned **1**.
  - `answer at K while the writer is open: 0` / `answer at the SAME K after the writer commits: 1 -> the past answer changed: True`.
- **What a reader can be told at K that later becomes untrue:**
  - that nobody was believed at a place;
  - symmetrically, that a person was still believed there, when a retraction stamped at or before K commits afterwards.
- **How wide the window is.** From a writer's stamp to its commit, for as long as that transaction stays open. On the image `idle_in_transaction_session_timeout = 0` and `statement_timeout = 0` (`phaseF.out`). No product writer of the mirror exists to bound it.
- **The window is widest for the commonest question.** Refusal (a) admits K up to the database clock, so any question about "now" asked while a mirror batch is open sits inside it.
- **Where the plan says it.** Only in §2 ("What no clock closes: commit-time visibility… Only `track_commit_timestamp`… Not proposed") and in one docstring bullet ("Commit-time visibility is not established"). W7 is labelled with the ruling's sentence. Nothing tells a reader of the function that an answer it received can later change.
- **The plan's "only `track_commit_timestamp` could close it" is WRONG.** The design's own per-key advisory lock is held from before the stamp until commit, which makes every in-flight writer visible to a reader.
  - Measured (`phaseF.out`): a reader's `pg_locks` query for the belief lock class (`classid = hashtext('spine.memberships')` as oid, `objsubid = 2`) found the open writer.
  - The holder's `xact_start` was at or before its stamp: `in-flight belief locks seen by a reader: 1 | oldest holder's xact_start <= its stamp: True`.
  - So the read can refuse or flag any K at or after the oldest in-flight belief writer's transaction start. This is **B1**.

**Other ways a later write changes a past answer** (A1–A3):
- a table owner or superuser who disables the trigger, TRUNCATEs or rewrites;
- a server clock stepped backwards;
- retention, which canon says ages superseded rows out (`ARCHITECTURE.md:1816–1817`).

**No path open to the application role.**
- `spine_app` holds only `INSERT, SELECT, UPDATE` on the mirror (`information_schema.role_table_grants`, measured). It has no DELETE, TRUNCATE or TRIGGER.
- 0051 refuses DELETE and rewrites.

**"The source's claim is kept":** kept in the design, but half unwitnessed (A4).

**"Test histories are written in real time order and read their times back": met** (§5's `_write`/RETURNING idiom).

**"The read can be asked at a sealed assessment's own moment": met as asking.** Its exactness claim is wrong (§4, A5).

## 2. The trigger

**It overwrites every writer-supplied value in both columns, on every path measured** (`phaseB.out` B3, all `True`):
- (a) a planted INSERT;
- (b) UPDATE of `recorded_at`, and of `supersession_recorded_at` on a live row;
- (c) a supersession planting NULL — stamped anyway, so **a superseding UPDATE cannot be written to stamp nothing**;
- (d) a born-superseded INSERT → `recorded_at == supersession_recorded_at`;
- (e) a multi-row INSERT of one key → both stamped, distinct, increasing, with no self-deadlock (xact advisory locks are re-entrant);
- (f) `COPY … FROM STDIN` with planted values → overwritten;
- (g) `INSERT … ON CONFLICT DO UPDATE SET superseded_at…, supersession_recorded_at='2001…', recorded_at='2001…'` → `recorded_at` kept, retraction stamped;
- (h) `MERGE … WHEN MATCHED THEN UPDATE` → the same;
- (i) `INSERT … SELECT` → overwritten.

**Key space.** I read every advisory lock in the corpus and the code:
- `damper.py:784` and `intake/worker.py:165` use the one-key form, `pg_advisory_xact_lock(hashtext(…))`.
- `confession.py:1120` and `understand/pipeline.py:1267` use `hashtextextended(…, 0)`, also one key.
- Only `infra/migrate.py:24,199` uses the two-int form, `LOCK = '1279873618, 1296648018'`.
- The plan's first key is `hashtext('spine.memberships')` = **−1815469165** (measured). So there is **no collision** with the release runner's lock.
- The plan's "following the `damper.py:784` idiom, in the two-int key space" is loose: damper's idiom is the one-key space.

**Deadlock.**
- **Same-key deadlock, reachable and loud** (B5): one transaction inserts a key-k row, then supersedes a key-k row. Another transaction concurrently supersedes that row; it holds the row's tuple lock and waits on the advisory lock.
  - Measured: `S2 40P01 deadlock detected` after `deadlock_timeout` 1 s.
- The writer contract (supersede first) avoids this. No incumbent test does insert-then-supersede against a concurrent superseder:
  - the two concurrent shapes at `test_living_candidate.py:318–383` are supersede-first and single-key-uncommitted;
  - the plan's §2 names only the opposite-order multi-key deadlock (A6).

## 3. Trigger order and 0051: measured

- **Name order: CONFIRMED** (`phaseB.out` B1).
  - With another session holding the key's advisory lock, an INSERT with a future `as_of` was refused by 0051 (P0001) in **0.001 s**.
  - A re-supersession UPDATE was likewise refused by 0051 in 0.001 s.
  - Control: a lawful INSERT under the same held lock waited, then failed with `55P03 after 2.002s`. So the stamping trigger does take the lock, and 0051 runs before it.
- **The tuple lock is taken before the BEFORE-UPDATE trigger: CONFIRMED** (B2).
  - While Y's UPDATE waited on the advisory lock inside the trigger, `SELECT … FOR UPDATE NOWAIT` on that row returned `55P03 could not obtain lock on row`.
- **Supersede-then-insert in one transaction under the partial EXCLUDE: SETTLED, it lands** (`phaseC.out` C1).
  - Run on the real table with 0051's trigger, U1's trigger and U2's draft.
  - The correction's `recorded_at` was ≥ the retraction stamp, with a 755 µs gap.
  - Insert-then-supersede is refused, `23P01 memberships_one_live_window_per_source` (C2).
  - An identical row still meets `23505 memberships_one_assertion_per_source_and_window` first (C3).
  - `extversion` is 1.8.
  - **U2-B's "first act" is answered, and `DEFERRABLE` is not needed.**
- **A STABLE default on `ADD COLUMN` over a non-empty table: CONFIRMED** (`phaseA.out` A1).
  - `filenode unchanged: True`, `ctid/xmin unchanged: True`, `recorded_at == migration's transaction_timestamp(): True`.
  - No rewrite, no UPDATE, no trigger.
- **CHECK validation is not filtered by RLS: CONFIRMED** (A3).
  - A NOSUPERUSER owner under FORCE RLS with the GUC unset sees 0 rows.
  - The migration is still refused, `23514`.
- **The E-27 lesson holds** (B6, W6's construction on the real table).
  - B waited on the belief lock; R2's `recorded_at` was ≥ R's `supersession_recorded_at`.
  - B's transaction began **before** A's retraction (`True`), so a `transaction_timestamp()` stamp would have inverted them.

## 4. The read

- **Predicate and refusals.** Both clocks are half-open, and refusal (b) uses the campus minimum of `recorded_at`. These are consistent with the measured stamps.
- **D12** ("the row as the database held it at K"): sound. The returned row omits both retraction fields.
- **Session guard (my first-round B1): witnessed by W4(b), unchanged and true.**
  - `people.py:248–249` is untouched at `8e9a12da`.
  - On the superuser connection nothing else refuses.
- **Does the answer at K_seal equal what the sealed assessment used?** In W1's sequential history, yes. The four residents were recorded at `setUpClass`, the T2 row is excluded by the tenant predicate, and tam's retraction is stamped after the seal.
- **The plan's "if and only if" (§3 "Exactness") is WRONG.** Beyond "no belief recorded, and no recording transaction open, between that read and that seal", equality also needs:
  - every row valid anywhere in the assessment's window, `[now−1d, now+7d]` (`notify/draft.py:258–259`), to be valid at the single `valid_at` the asker chooses. The window "reaches no seal" (`:251–257`). A term starting tomorrow is in the assessment and not in the answer at T = now, with no write at all;
  - no retention deletion since;
  - `assess_and_draft` not running inside an outer transaction. If it did, `created_at` would be the outer start, before the read. I read the product callers `worker.py:664` and `:1065` and found no wrapping `transaction()` around them (A5).
- **E-30 does not bear on this unit's claim.**
  - `impact_snapshots.created_at` is the seal transaction's start (`people.py:1190`). On the same connection that is after `resolve_people`'s read (`draft.py:260`).
  - Beliefs stamped during the seal's own waits fall after K_seal and are correctly excluded: the assessment read before them.
  - Nothing here orders by `seq` or reads `events.recorded_at`.
  - The hazard at K_seal is instead B1's: a writer open at the assessment's read, stamped before K_seal and committing after it, puts a belief into the answer at K_seal that the assessment never saw.

## 5. The migration on a non-empty table

- **"Fails loudly": CONFIRMED.** `U1 draft REFUSED: 23514 memberships_retraction_is_recorded_with_it` whenever a superseded row exists, as `postgres` (A2) and as a NOSUPERUSER owner (A3).
- **"Already-superseded rows cannot be backfilled honestly": WRONG, measured** (`phaseD2.out`, one rolled-back transaction over 11 live and 7 superseded rows). This sequence applied under 0051's trigger:
  1. add both columns with the STABLE default;
  2. `UPDATE … SET supersession_recorded_at = NULL WHERE superseded_at IS NULL` — live rows; the column is not in 0051's list;
  3. drop the defaults;
  4. add both CHECKs.
- **Result:**
  - live rows are recorded at the migration with no retraction;
  - superseded rows are recorded = retracted = the migration's moment. That is "never held on the database's clock", the plan's own born-superseded meaning, and an honest statement.
- **Is it a trap for the first real campus?** Not as the corpus stands: Gate A applies the whole corpus to an empty database, and no deployment exists (`infra/rds.tf:2`).
  - It would be a trap for any deployment that runs a mirror with retractions before this migration lands. The release runner applies the pending suffix in order and stops at a failure, so every later migration would wait behind it.
- **What the record should tell the founder:** this migration must land before any campus's mirror holds a retraction. Otherwise it refuses at upgrade, and a measured honest backfill exists. The database's belief history starts at the migration: every K before it is refused campus-wide (A7).

## 6. The witnesses, by test id

**W1** (`…test_a_SEALED_ASSESSMENT_is_answered_at_its_OWN_MOMENT_and_later_beliefs_by_their_DATABASE_STAMPS`)
- **First red:** `_fn()`'s FAIL after ①, the T2 write and ②. All of those are incumbent and name no new column.
- **Every σ in its table changes rows**, so each is an `assertEqual` FAIL. The refusal-edge σs go through `_ask` and FAIL.
- **q5 at `tam_retracted`** holds neither tam belief. The measured 755 µs gap means the correction is recorded after the retraction; the reference must model this, and the plan says so.
- **U2's σs** FAIL through `_write`, except `member_ref`, which is named (H of my re-check; E\* journeys 1 and 2 refuse it).

**W2, W3, W4, W5** (`…KNOWN_AT_the_database_has_not_reached_is_REFUSED`, `…could_only_be_EMPTY_is_REFUSED_never_NOBODY`, `…only_for_THIS_campus_SESSION_and_ITS_ACTIVE_card`, `…NAIVE_instant_is_REFUSED_by_the_guard_not_by_arithmetic`)
- Each σ is "delete the branch", which gives `assertRaises` not raised: a FAIL.
- **One ordering trap** (A8): W2's positive control and W3(a) compute K by reading `recorded_at`. On the unbuilt tree that SELECT raises `UndefinedColumn`, an **ERROR**, unless it comes after `_fn()` or goes through `_write`. The plan's done-condition ("zero ERRORs") would catch it at the witness maker's red run.

**W6** (`…BELIEF_waiting_on_another_is_STAMPED_AFTER_it_never_before`)
- **First red:** 42703 at step 1 through `_write`, a FAIL.
- **Its three σs bite** (construction measured, B6):
  - clock before lock → step 8;
  - `transaction_timestamp()` → step 8, since B's transaction began first;
  - no lock → step 5.
- **It cannot pass without the race:** step 5 requires B observed waiting on a non-granted advisory lock.
- **Two gaps** (A9):
  - the poll should filter to the belief lock's class;
  - step 8 must first assert the thread ended and the box holds a row. An empty box indexed after a 10 s join would be an ERROR.

**W7** (`…WRITER_cannot_PLANT_or_MOVE_a_database_belief_stamp`)
- **First red:** 42703, a FAIL.
- **Semantics:** (a)–(d) behave exactly as measured in B3.
- **Its σs FAIL,** either by assertion or through a CHECK surfaced by `_write`.

**Clauses of ruling 132 with no witness:**
- **"No later write can change a past answer"** across a commit gap — no witness, and not true (B1).
- **"The source's claim is kept"** for `superseded_at`.
  - The trigger could overwrite `NEW.superseded_at`: 0051 compares only its listed columns (`0051:111–117`), which exclude `superseded_at`.
  - D12 excludes it from the returned rows, and no witness reads it back.
  - `mirrored_at` is witnessed through W1's tuples (A4).

## 7. Instruments, bound and sealed files

- **Anchors.**
  - The ride-back plan v2 moves ALWAYS by +2 and ENABLE RLS by +1 (`PLAN-V2.md:412`).
  - U1 adds one `ENABLE ALWAYS TRIGGER` statement: 104 → 105, or 106 → **107** after the ride-back.
  - ENABLE RLS is unmoved by U1: 63, or **64** after the ride-back. The plan's "ENABLE RLS stays 63" (§7) is true only if U1 lands first (A10).
- **An unnamed instrument: `test_schema_immutability`.** It requires every user trigger to be `A` and the live set to equal the set the migrations declare ALWAYS (`test_schema_immutability.py:403–440`).
  - U1 is unmoved: the draft declares ENABLE ALWAYS, and measured `tgenabled` is `A` for both triggers.
  - It also refuses the "ENABLE ALWAYS dropped" σ that the plan says only the anchor refuses (A10).
- **The column pin** (`test_memberships.py:311–320`) gains two names at attnum 12–13, in `ADD COLUMN` order.
- **`test_rls_probe`** is unmoved:
  - FILL covers `timestamp with time zone`;
  - its `update[0]` is `tenant_id` (`:151–157`);
  - its `DISABLE TRIGGER USER` is inside a rolled-back probe.
- **Bound files: none changes.**
  - Four bound files write the mirror: `stamps.py` prints `bound among stamping: [journey 1, journey 2, test_living_loop, test_third_party_verifier]`.
  - None reads the mirror: `git grep` for `FROM spine.memberships` over the eight bound tests prints nothing, and `proof/`, `tools/stranger.py` and `verifier/` never name it.
- **Sealed files:** none on any list (`tools/session.py` is unchanged since `0425c9f9`).
- **Walls in the plan.** It names `sheets/DEPLOY_RUNBOOK.md` §IV-A step 3 by path only, quotes the in-repo copy (`infra/README.md:71–73`), and proposes a line for the founder to place. It asks no one to open a walled file. I cannot see the planner's commands; its Basis lists no walled read.

## 8. Runtime and apply cost

- **Apply cost, measured on this machine the way `start_db` applies a file** (one `docker exec -i … psql` each; `phaseE.out`):
  - round-trip baseline 61–63 ms;
  - U1 **68 ms** (≈6 ms of work plus one round trip);
  - U2 **305 ms** (`CREATE EXTENSION btree_gist` dominates).
- **`start_db` call sites per shard** (`startdb_count.out`, AST count of call sites, not runtime invocations): 31 / 24 / 21 / 20 / 19 / 37.
- **Added apply time per shard**, about 0.07 s per site for U1 and 0.31 s per site for U2:

| Shard | Last oracle (s) | U1 (s) | U2 (s) | After both, approx. (s) |
|---|---|---|---|---|
| 1 | 904.1 | 2.2 | 9.6 | 916 |
| 6 | 1,214.5 | 2.6 | 11.5 | 1,229 |
| 4 | 553.0 | — | — | 553 + ≈7.5 + the new class's projected 16–31 → ≈577–592 |

- **Every shard stays under the sealed 1,800 s.** Caveat: Docker Desktop on aarch64 is not CI, and call sites are not invocations. Provisional.
- **Shard placement at the tip:** `test_criteria_people` 4 and `test_memberships` 6 (`shards-8e9a12da.out`), 153 modules, 26/26/26/25/25/25.

## BLOCKING

**B1. The read breaks ruling 132's "No later write can change a past answer" across the commit gap, and the plan neither closes it nor says so where a reader of the function would look.**
- **Measured** (`phaseB.out` B4): an answer at K, with K 1.008 s after a writer's stamp and at or before the database clock, changed from 0 rows to 1 when that writer committed.
- **The window lasts as long as any stamping transaction stays open.** Nothing bounds it on the image (`idle_in_transaction_session_timeout = 0`, `statement_timeout = 0`, `phaseF.out`). It covers every question about "now" asked while a mirror write is open.
- **What the plan says instead:**
  - it labels W7 with the ruling's sentence;
  - it states in §2 that only `track_commit_timestamp` could close the gap — which is wrong;
  - its docstring says only "Commit-time visibility is not established".
- **The design already holds what a cure needs.** The per-key advisory lock is held from before the stamp to commit. Measured (`phaseF.out`): a reader sees each in-flight writer in `pg_locks`, with a transaction start at or before its stamp.
- **Two lawful cures:**
  - **(a) Recommended.** The read refuses — or marks provisional — any K at or after the oldest in-flight belief writer's transaction start on the campus, and a two-connection witness shows it. The witness: a writer stamps and stays open; K at or after the stamp is refused; after the commit the same K answers with the row.
    - Scoping to the campus may need the tenant in the lock's first key.
    - How `pg_stat_activity` behaves for a NOSUPERUSER reader is **not measured**; that is the planner's to measure before choosing.
  - **(b)** Keep the window. The docstring's opening lines must say plainly that an answer for a K later than the start of a still-open writing transaction can still grow or shrink when it commits, and becomes final once no such transaction remains. Because this narrows what the founder was offered, the narrowing is his to accept, not the orchestrator's.

## Advisory

- **A1. Scope the promise to the application role.** A table owner or superuser can disable the stamping trigger, TRUNCATE or rewrite. `spine_app` holds only INSERT, SELECT and UPDATE (measured grants).
  - The docstring should say "no later write by the application role", as the repo's other at-rest guards do (`RESEARCH.md` T3: "a superuser can DISABLE TRIGGER").
- **A2. Disclose that the guarantee rests on the server clock not stepping backwards.** A later write stamped at or before K changes a past answer. W1's non-decreasing assertion guards only its own history.
  - The ordering CHECK will refuse a lawful supersession after a backward step past the recording.
- **A3. Retention will change past answers.** Canon ages superseded rows out (`ARCHITECTURE.md:1816–1817`). Deleting them changes answers for past K.
  - The docstring should say so, and the collision with ruling 132 goes to the founder when retention is designed.
- **A4. Witness "the source's claim is kept" for `superseded_at`.**
  - W7(c) and (d) should RETURN `superseded_at` and assert it equals the value written. Today no σ that overwrites `NEW.superseded_at` in the stamping trigger reddens anything.
- **A5. Correct §3's "if and only if".**
  - Equality with the sealed refs also needs every row valid anywhere in the assessment's unsealed window, `[now−1d, now+7d]` (`draft.py:258–259`), to be valid at the chosen T.
  - It also needs no retention deletion since, and no outer transaction around `assess_and_draft`.
  - Call it "equal in W1's sequential, open-ended fixture", not an iff.
- **A6. Name the same-key deadlock** (insert-then-supersede against a concurrent superseder, measured `40P01`) in §2 beside the multi-key one, and tie it to the writer contract "supersede first".
  - Correct "following the `damper.py:784` idiom": damper uses the one-key space. The two-int space is shared only with `infra/migrate.py:24`'s lock, whose first key differs (−1815469165 ≠ 1279873618).
- **A7. §1: strike "cannot be backfilled honestly."** The measured backfill in §5 is honest and admitted by 0051.
  - Record for the founder that the migration assumes a mirror with no retractions, that it would otherwise refuse at upgrade and hold every later migration behind it, and that the alternative exists.
- **A8. Ordering rule for the witnesses.** Every read of `recorded_at`/`supersession_recorded_at` in W1–W5 must come after `_fn()` or go through `_write`. Computing K in W2 or W3(a) before `_fn()` errors on the unbuilt tree.
- **A9. W6's poll and join.**
  - Filter the poll to the belief lock (`locktype='advisory' AND objsubid=2 AND classid = hashtext('spine.memberships')` as oid).
  - Before step 8, assert the thread is not alive and the box holds a row, not an exception.
- **A10. The anchors and an extra instrument.**
  - ENABLE RLS is "unmoved by this unit (63, or 64 after the ride-back)", not "stays 63".
  - Name `test_schema_immutability`'s ALWAYS census (`:403–440`) among the instruments. It is unmoved, and it also refuses a dropped ENABLE ALWAYS.
- **A11. Update §9 and "Could not verify" with the measured facts:**
  - apply cost U1 ≈ 68 ms and U2 ≈ 305 ms per `start_db` on this machine;
  - name-order firing, tuple lock before the trigger, fast default, RLS-free validation, and one-transaction supersede-then-insert under EXCLUDE, now measured;
  - `max_locks_per_transaction` = 64 with `max_connections` = 150 in the tests' container.

## On the orchestrator's decisions

- **D1 (U1-W now, U1-B after the ride-back's integration): agree.**
  - U1-W touches only `test_criteria_people.py`.
  - The anchor arithmetic is 104 → 106 → 107 for ALWAYS, and 63 → 64 for RLS by the ride-back alone.
- **D2 (the anchor and pin edits under ruling 64): agree.** The pin is in a privacy carve-out witness, so the conservative reading is right.
- **D3 (a lock per belief key): agree.**
  - The key space collides with nothing (measured `hashtext`).
  - Its one new failure is the loud same-key deadlock (A6).
  - The per-campus alternative would also serialize readers under cure (a) of B1 if done by locking. The visibility check needs no lock.
- **D4 (keep both CHECKs): agree with the decision; the stated reason is wrong.**
  - Deleting either CHECK reddens nothing. With the trigger intact neither ever fires. With the trigger sabotaged, W7 reddens through its own assertions whether or not the CHECK exists — the CHECK changes *how* W7 goes red, not *whether*.
  - They are unwitnessed belts, as the plan itself says.
  - The pairing CHECK's one exercised role is the loud migration refusal (measured). The ordering CHECK would refuse a lawful retraction after a backward clock step.
  - Record them as belts, not as code W7 reddens.
- **E-30:** it does not bear on this unit's claim (§4). The related hazard at K_seal is B1's commit gap.

## Could not verify

- **Nothing of the unit itself was run:**
  - the witnesses' first reds;
  - the beat drafting once;
  - one snapshot per card;
  - q1 equalling the snapshot's refs after the intersection.
- **Visibility of `pg_stat_activity.xact_start` to a NOSUPERUSER reader of another role** — not measured. This bears on the shape of B1's cure (a).
- **RDS**, the deploy role's privileges, and CI-hardware apply times.
- **Exhaustiveness of the no-outer-transaction reading of `assess_and_draft`** — I read only the two product callers.
- **The plan's `store/fold.py:229–236` observation behind E-30** — I did not re-read it; it is not this unit's.
- **Which in-flight units beyond the integrated SMS unit touch this plan's paths** — not re-checked.
- **The absence of live same-key overlaps across the 60 fixture sites** — still a reading. U2 applied cleanly only over my own probe rows.

## Closure

- The trigger, the migration's fast path, trigger order, the tuple lock and U2's one-transaction correction are measured sound.
- The session guard is witnessed. The bound and sealed files are untouched. Every shard stays well under 1,800 s.
- **One behaviour finding blocks:** ruling 132's "No later write can change a past answer" is measured false across the stamp-to-commit window. The plan claims the sentence (W7's label) without closing or plainly bounding that window.
- The cure is either a refusal in the read, with its witness, or the founder's acceptance of a narrower sentence.
- Eleven advisories follow.

REFUSED
