*Saved by the orchestrator from door 4701 (the as-of plan v4, round 4)'s own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 4 of 4 in that transcript.*

## Basis

- **Judged at the r17 integration tip** `8255e63d9639cc98abae8853d6a7fb926fc97ed4`, as instructed.
  - I read it through my own detached worktree, `…/scratchpad/4701/wt-8255e63d`, created from W2's object store with `git worktree add --detach`.
  - I removed it at the end: `git worktree remove` exit 0, and `git worktree list | grep -c wt-8255e63d` returns 0. Before removal, `git status --short --ignored` in it printed nothing.
  - I never ran anything from W2. W2's own checkout is at `5d5a58eb` on another line (`git merge-base --is-ancestor 8255e63d 5d5a58eb` exit 1). I did not judge it.
- **Other tips.**
  - `origin/main` is `aec4670b` (`git rev-parse origin/main`).
  - The records checkout C is at `bc045753`.
  - I read, whole: PR-145, PR-147, PR-153 (`exchange/PRESUMED_RULINGS.md:1565–1638`), rulings 132 and 133, and `PLAN-V4.md` (672 lines).
- **Effort:** extra-high as my definition pins; the founder asked for high. I ran as defined.
- **My container.** `spine-intake-test-pg-4701`, port 6202, image `pgvector/pgvector:pg18`, `-c max_connections=150` as in `db_util`.
  - The r17 corpus came from my worktree: "applied 128 migrations, last 0128_the_reporter_is_asked.sql in 14.9s" (`r17_setup.out`).
  - I recreated it once, sequentially, under the same name, with `max_prepared_transactions=10`, for the two-phase case only (`r17_setup_prepared.out`). That setting differs from the image default, which is 0.
  - Removed with its volume each time (`r17_rm1.out`, `r17_rm2.out`, exit 0). `docker ps -a --filter name=spine-intake-test-pg-4701` prints nothing.
  - I touched no other container. The oracle's `-1`…`-6` and `spine-scratch-pg` were left alone.
- **The drafts.** Extracted verbatim from `PLAN-V4.md` §1 (lines 76–132) and §4 (lines 299–309), with `<NNNN>` set to 0129/0130: `u1_v4_draft.sql` and `u2_v4_draft.sql`.
- **Slips, disclosed.** Four of my scripts failed on my own errors before measuring anything: a `%` placeholder, a TCP password, patching a read-only cursor attribute, and `SET TRANSACTION` issued after a query. Each was rerun as a continuation, and the partial outputs are kept (`r17_d5_part1.out`, `r17_cure_part1.out`, `r17_cure_c6_part.out`, `r17_prepared_run1.out`).
- **Walls.** No walled path, no network, no `gh`, no `cd`, and no pipe on any exit status I relied on.

## 1. The cure, re-driven by me

The reader was `SET ROLE spine_app` (NOSUPERUSER, NOBYPASSRLS). The writer was `fictional_writer` (NOSUPERUSER, NOBYPASSRLS). The read issued §3's statements 0–3 in the plan's order.

**RECHECK-2's refused case is cured** (`r17_cure_part1.out`, C1):
- The writer was open with its stamp at `11:36:21.762946`, its start at `.752503`, and f = `11:36:21`, so `f <= writer start <= stamp: True`.
- K = stamp + 0.5 s (K ≤ clock, `True`) → `REFUSED 'not yet final'`.
- K = f exactly → `REFUSED`.
- K0 = before − 1 s → `ANSWER []`.
- After the writer committed: K → `ANSWER` with the row. K0 → `ANSWER []`, unchanged: `True`.

**The other cases:**
- **Another campus** is not refused while a T1 writer is open (C2: `ANSWER`).
- **A second writer of the same campus**, on another key, landed in **10.3 ms** without waiting (C3).
- **A writer whose transaction began before the read but took its lock after it:** the first read answered `[]`. The writer's stamp was > K (`True`), and after commit the same K stays `[]`, unchanged: `True` (C4). Safe.
  - The key's second comes from the transaction start, so it only widens the refusal. A writer not yet holding the lock stamps after the reader's clock.
- **A lock taken by a role the reader "cannot see":** `pg_locks` shows every backend's lock to every role. It was seen in all three pairs I drove (fictional_reader/postgres, spine_app/fictional_writer, fictional_reader/fictional_writer), while the writer's `xact_start` was invisible in all three (C5).
- **A prepared (two-phase) transaction** (`r17_prepared.out`): `PREPARE TRANSACTION` with the belief locks held succeeds.
  - Its locks stay in `pg_locks` with pid NULL, granted: `[(None, True, 'ExclusiveLock'), (None, True, 'ShareLock')]`.
  - While prepared: K → `REFUSED 'not yet final'`, and the earlier K0 → `ANSWER []`.
  - After `COMMIT PREPARED`, K answers with the row and K0 is unchanged: `True`. Safe.
- **A REPEATABLE READ writer:** refused while open, answered with the row after commit (C6). Safe.
- **A REPEATABLE READ or SERIALIZABLE reader whose snapshot predates a commit: BROKEN.** This is **B1** (`r17_cure_c6.out`).
  - The reader's transaction took its snapshot (`SELECT 1`); then a writer inserted and committed.
  - The reader asked at K = its clock, with K > the stamp.
  - No belief lock was in flight, so there was no refusal, and the old snapshot answered **without** the row.
  - A fresh reader re-asked the same K afterwards and got the row. `the answer CHANGED: True` for both `REPEATABLE READ` and `SERIALIZABLE`.
  - The repository's own reads use exactly this isolation: `notify/living_candidate.py:468` sets `REPEATABLE READ, READ ONLY` and then calls `resolve_people` at `:481`. So do `console/disposition_read.py:98` and `console/queue.py:351`, `:450`.
- **Statements 0 and 1 in the plan's order vs swapped, with a writer interposed right after statement 1, deterministically** (`r17_cure_c9.out`):
  - Plan order: the interposed stamp ≤ K is `False`; answered `[]`, re-asked `[]`, not changed.
  - Swapped: the interposed stamp ≤ K is `True`; answered `[]`, re-asked with the row, **CHANGED**.
  - The order is load-bearing, and the plan's claim that this σ is "not witnessed: a timing race" is WRONG. The read takes a cursor, so a witness can pass a proxy cursor that runs a writer between the two statements (A3).

## 2. D5, the generated-column-then-drop-expression migration

- **Populated table:** 120,000 rows (18,353 superseded) over two campuses, 47 MB (`r17_d5_part1.out`).
- **What rewrites** (per step, rolled back, as `postgres`):

| Step | Time | Table rewritten | Indexes rebuilt |
|---|---|---|---|
| ADD `recorded_at` DEFAULT + ADD `supersession_recorded_at` GENERATED STORED | 663 ms | True | True |
| `DROP EXPRESSION` | 1 ms | False | False |
| `DROP DEFAULT` | 1 ms | False | False |
| The two CHECKs | 10 ms | no rewrite | no rewrite |

  - The whole migration holds ACCESS EXCLUSIVE on the mirror until COMMIT.
- **The v3-decided UPDATE backfill** as a NOSUPERUSER, NOBYPASSRLS owner with `app.tenant_id=''` is **REFUSED**, `23514 memberships_retraction_is_recorded_with_it` (`r17_d5b.out`). This reproduces the planner.
- **The v4 text in the release runner's shape, applied: rc 0 in 0.8 s**, as the same owner. The shape reproduces `infra/migrate.py:186–232`:
  - `SET app.tenant_id = ''` and `SET search_path = public`;
  - the release lock `(1279873618, 1296648018)`;
  - the source up to COMMIT;
  - `SET LOCAL app.tenant_id = ''`;
  - the self-record UPDATE;
  - COMMIT.
  - The ADD statement took 637 ms, and table and indexes were rewritten.
  - Per row: live rows (101,647) share one `recorded_at` with retraction NULL; superseded rows (18,353) have retraction = recorded.
  - `supersession_recorded_at` has `attgenerated ''`; `recorded_at` has no default; both triggers are `A`; the ledger row self-recorded.
- **What `test_migrations` says**, run in memory: its corpus class over the 128 r17 files plus the draft as 0129, with no file added to any tree (`r17_scanners.out`):
  - `ran 10, failures 1`. The one failure is the anchor: `107 != 106 : the ENABLE ALWAYS TRIGGER anchor moved`, in `test_ENABLE_REPLICA_TRIGGER_IS_AN_ENUMERATED_WEAKENING`.
  - `_WEAKENING` finds nothing in U1 or U2, so no `ALLOWED_WEAKENINGS` entry is owed.
  - L1 and L2 (`test_rls_law_every_table`: tenant_id, ENABLE/FORCE RLS, policy per CREATE TABLE) are silent, because no table is created.
  - L3, L4/L5, L7 and the counting tripwire pass.
  - The same holds with U2 added as 0130.
  - `test_schema_immutability`'s declared-ALWAYS parser reads the new pair `('spine.memberships', 'memberships_belief_is_stamped_by_the_database')`, and the live census shows all 102 non-internal triggers as `A` (`r17_u2_census.out`).
- **U2 over the same populated table:** rc 0 in **6.76 s** (`r17_u2_census.out`). The plan lists this as not measured.

## 3. Every advisory-lock key collision

- **Two campuses in 32 bits.** Two of 400,000 random campus ids share a campus key (`-1895017671`) (`r17_collide.out`).
  - With campus A's writer open, campus B's earliest-in-flight is A's second, so B's "now" is **refused**. After A's writer ends, B's is NULL.
  - Collisions only widen. At a few hundred campuses the chance is about n²/2³³ (≈10⁻⁵).
- **Any other holder of a campus key's two-int class.** Here that is either a per-key lock whose first key happened to equal a campus key, or anything else in the space.
  - An impostor `pg_advisory_xact_lock(campus_key, 5)` drove A's earliest-in-flight to `2000-01-01 00:00:05`, so every K is refused while it is held. That only lowers the minimum.
  - The only other two-int user in code or corpus at r17 is `infra/migrate.py:24,199`: `hashtext('spine.memberships')` = −1815469165 against the runner's 1279873618 (`r17_collide.out` (c)). `git grep pg_advisory` at r17 found no new user.
  - `earliest_belief_in_flight` does not filter `pg_locks.database`, so locks from another database in the same cluster also only widen.
- **The overflow, read and measured.**
  - `belief_second('2068-01-19 03:14:07Z')` → 2147483647; `…:08Z` → `22003 integer out of range`.
  - The trigger evaluates it on the writer's `transaction_timestamp()`. So every stamping write whose transaction starts at or after that second fails with 22003. That is loud, and it is a total stop of mirror writes, not a degraded mode. Readers are unaffected.
  - A server clock before 2000 gives a negative second, which `pg_locks` shows as 4294967295 (year ~2136): that writer would be invisible. This is irrelevant in practice (A8).

## 4. The refusal as a person meets it

**Nobody meets it today.**
- `memberships_believed_at`, `MembershipBelief` and `earliest_belief_in_flight` have no reference in `packages`, `web/src`, `db`, `verifier` or `tools` at r17 (grep, empty).
- The only as-of surface is `GET /api/console/cards/{card_id}/ledger/as-recorded` (`console_api.py:944`, `Ledger.tsx:302`). It reads `spine.events` through `console/ledger.py`, never the mirror.
  - It maps only its own timestamp `ValueError` to 422 and `LookupError` to 404; any other `ValueError` would be a 500.
- The proof export never reads the mirror.
- So no caller shows a wrong answer, a 500, or nothing from this unit.
- §5.5 forbids a person-location route. The first code caller must treat "not yet final" as retryable, which a plain `ValueError` cannot express (A6).

## 5. Every anchor, at 8255e63d

**Moved:**
- `test_migrations`' anchors are now at `:1730–1731` (ALWAYS **106**) and `:1737` (RLS **64**), not `:1716`/`:1722`. U1 makes 106 → **107** and leaves RLS at 64 (measured, §2).
- `store/fold.py`'s transaction opens at `:243` and its `FOR UPDATE` is at `:249–250`, not `:229`/`:234–236`.
- `worker.py`'s `assess_and_draft` callers are at `:665` and `:1087`, not `:664`/`:1065`.
- Journey 1 (bound, re-bound twice) has its fixture insert loop at `:298–305` (not `:280–287`), the reuse idiom at `:247–249` (not `:229–231`), and the beat shape at `:494` (not `:476–477`).

**Unchanged and true** — `git diff --name-only 8e9a12da 8255e63d` over the cited paths touches none of them:
- `0050`, `0051`, `0116:50`, `0002:121`, `0006:143`, `0092:38`;
- `people.py` (223, 248–249, 426–433, 583, 1059–1063, 1190);
- `tenancy.py:78`, `:104`, `:118–119`;
- `test_criteria_people.py` (25, 50–55, 296–306, 688);
- `test_memberships.py:311–322`;
- `test_living_loop.py` (107, 404, 420–422, 452–460, 487–491, 513, 558, 702);
- `test_rls_probe`;
- `test_schema_immutability:403–440`;
- `test_tenancy_guard:581–582`;
- `test_ledger_as_recorded.py:171–187` (the `SET ROLE spine_app` idiom, read);
- `infra/migrate.py:24`, `:199`;
- `damper.py:784`, `intake/worker.py:165`, `confession.py:1120`, `pipeline.py:1267`;
- `tools/archmap.py:117–118`;
- journey 2 `:284–291`.

**Shards at r17** (`r17_shards.out`): 153 modules; `test_criteria_people` in 4, `test_memberships` in 6.
- `start_db` sites per shard: 31/24/22/20/19/37. Shard 3 is +1, from the ride-back.

## 6. The instruments

- **Census moves.**
  - Only the ALWAYS anchor moves, 106 → 107.
  - RLS stays 64, governed FKs 53 and RI triggers 456: U1 adds no table and no FK.
  - Surfaces stay 85: `test_access_matrix` counts `relkind IN ('r','v','m','p')` (`:165`, `:254`), and U1 adds only functions.
- **The column pin** (`test_memberships.py:311–322`) gains two names.
- **The register entry an instrument change owes** under PR-145 D2 is a bypass door, a register entry in `exchange/CHECKER_CHANGES.md`, and a revert path. The plan's §7 names only the bypass door (A2).
- **The fourteen bound files** (ruling 123): none is on U1's or U2's paths.
  - The four that write the mirror name no new column: `test_living_loop`, journey 1, journey 2, `test_third_party_verifier`.
  - No re-binding is owed.
- **Sealed files:** none.

## 7. E-30

- **v4's basis does not depend on it.**
  - The read and both triggers never read `spine.events`.
  - K_seal is `impact_snapshots.created_at` (`0006:143`), sealed on the same connection after `resolve_people`'s read.
  - The campus lock's second is used only as a lower bound (C4).
- **I did not measure E-30.** Doing so needs two real folds interleaved between `fold.py:246` and `:249`, outside this unit; residual E-30 has its own agent.

## BLOCKING

**B1. "Every answer the read gives is final" is false for a caller in REPEATABLE READ or SERIALIZABLE, and the plan neither guards nor witnesses it.**
- **Measured** (`r17_cure_c6.out`): a `spine_app` reader took its snapshot, then a writer committed a belief stamped before K. At K (K ≤ clock) nothing was in flight, so there was no refusal, and the reader's old snapshot answered **without** the row. The same K asked afterwards answered **with** it: `the answer CHANGED: True`, for both isolation levels.
- **Why the design cannot see it.** Its argument needs statement 3's snapshot to be taken after statement 1. That holds only under READ COMMITTED.
- **Why it matters.** The read uses "the caller's cursor, no transaction of its own", and the repository's own consistent reads run REPEATABLE READ — `living_candidate.py:468` even calls `resolve_people` inside one at `:481`.
- **The cure is one guard and one witness case.**
  - Before statement 0, refuse unless `current_setting('transaction_isolation') = 'read committed'`, with a fixed sentence, for example "a snapshot older than this question could omit a belief committed before it; ask under READ COMMITTED".
  - Add a W8 case: a REPEATABLE READ reader whose snapshot predates a writer's commit is refused. σ: delete the guard → the answer changes after the commit → FAIL.

## Advisory

- **A1. Re-anchor the plan to r17** (§5 above).
  - `test_migrations` is at `:1731`/`:1737` with values 106/64, and the failing test is `test_ENABLE_REPLICA_TRIGGER_IS_AN_ENUMERATED_WEAKENING`.
  - `fold.py` is at `:243`/`:249–250`.
  - `worker.py` is at `:665`/`:1087`.
  - Journey 1 is at `:298–305`, `:247–249` and `:494` — the `member_ref` σ note cites it.
- **A2. Carry PR-145 D2 whole into U1-B's done.** That means the bypass-question door, **a register entry**, and **a revert path** for the anchor and pin edits.
- **A3. Witness the statement order.** W8 should pass a proxy cursor that runs a writer between statement 1 and statement 0, then assert the answer is unchanged after that writer commits.
  - σ: swap statements 0 and 1 → CHANGED. Measured deterministic (`r17_cure_c9.out`), so it is not a timing race.
- **A4. Record D5's and U2's populated-table costs** (§2).
  - U1: the table and every index rewritten, about 0.64 s per 120,000 rows under ACCESS EXCLUSIVE; the whole runner-shaped migration took 0.8 s.
  - U2: 6.76 s over the same table.
  - Replace "unmeasured on a populated one".
- **A5. Name what collisions do, in the code comment beside the keys.** Measured (§3):
  - a campus-key collision refuses the other campus's "now" while a writer is open;
  - any holder of a campus key's class drives the minimum toward 2000;
  - `pg_locks.database` is not filtered.
  - All of these only widen.
- **A6. D6 holds while no caller exists.** Nobody meets the refusal today (§4). Record that the first caller must be able to tell "not yet final" (retry) from other `ValueError`s, which is D6's subclass. The incumbent as-recorded route shows how a stray `ValueError` becomes a 500.
- **A7. A prepared transaction is handled** (measured). But an abandoned one holds the campus lock, and so refuses that campus's "now", until it is resolved.
  - `max_prepared_transactions` is 0 on the image. Name it in the promise's scope beside the idle-in-transaction bound.
- **A8. The grain's range.** Say in the code that from `2068-01-19 03:14:08Z` every stamping write fails with 22003, a full stop of mirror writes (measured).
  - Say that a pre-2000 server clock wraps the second and hides the writer. Or add a `>= 0` guard.
- **A9. A reader that wrote beliefs in its own open transaction** is refused for K at or after its own start second: its lock is in `pg_locks`, and the function does not exclude `pg_backend_pid()`. Say so in the docstring. It is consistent: its own uncommitted rows would otherwise be visible to it.
- **A10. Scope told to the founder.** The scope in PR-153 stands. Add two lines: prepared transactions (A7) and campus-key collisions (A5). The isolation case is B1's guard, not scope.

## On the orchestrator's decisions

- **D5 (generated column then `DROP EXPRESSION`; PR-147 A7 withdrawn): agree.** Measured to apply in the release runner's shape as a NOSUPERUSER, NOBYPASSRLS owner, where the UPDATE backfill is refused. Its cost is now measured (A4).
- **D6 (plain `ValueError` with the fixed sentence): agree while no caller exists** (§4). The first caller brings the subclass (A6).
- **The grain's range, named in code: agree.** "Loudly" is true: 22003 at every stamping write.
- **The scope told to the founder: agree,** with A7's and A5's lines added.
- **Built on r17 in the queue after send-crash recovery, numbered at integration: agree.**
  - U1 shares the ALWAYS anchor, which moves 106 → 107.
  - Nothing else moves: RLS 64, governed FKs 53, RI triggers 456 and surfaces 85 are all unmoved.

## Could not verify

- **Nothing of the unit itself was run.** The witnesses' first reds, W1's beat and snapshot, and every σ outcome as written are predictions.
- **Measured only sequentially:** that PostgreSQL makes a commit visible before it releases the committer's locks. The prepared case follows the same order.
- **Not measured:**
  - E-30;
  - RDS;
  - the deploy role's privileges (Q8);
  - CI apply times;
  - rewrite cost beyond 120,000 rows;
  - concurrent exclusion waits.
- **Readings, not runs:**
  - no live same-key overlaps across the 60 fixture sites;
  - no outer transaction wraps `assess_and_draft`.

## Closure

- **Sound, as measured on the suite's image at r17 with non-bypass roles:**
  - the not-final refusal closes RECHECK-2's case, and an earlier answer is unchanged;
  - it stays sound for a writer that began before its lock, for any role pair, for a prepared transaction and for a REPEATABLE READ writer;
  - it never makes a second writer wait;
  - D5 applies in the release runner's shape as a non-bypass owner.
- **The instruments:** only the ALWAYS anchor moves. No bound or sealed file changes.
- **One behaviour finding blocks:** a REPEATABLE READ or SERIALIZABLE reader — the repository's own consistent-read idiom — gets an answer that later changes. The cure is one isolation guard and one witness case.
- **Ten advisories follow.**

REFUSED
