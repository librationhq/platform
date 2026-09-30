*Saved by the orchestrator from investigator 4693 (the as-of plan v5)'s own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 5 of 5 in that transcript.*

# PLAN-V5 — the as-of read on database-stamped belief time: final answers only, READ COMMITTED only; and the 23P01 constraint (INVESTIGATOR 4693; rulings 132, 133; door 4701's round 4)

## Basis

**Checked against the bytes before building on the hand's decisions**

Every decision holds against the bytes. Three notes:
- **The branch has moved one commit.** `claude/r17-integration` is now at `9133c95e`, one commit past `8255e63d` (`git merge-base --is-ancestor` exit 0). That commit changes only `design/console/DESIGN.md` (`git diff --stat 8255e63d 9133c95e`). Every file this plan names is identical at both, so the plan anchors on **`8255e63d`** as decided.
- **Send-crash recovery does move the same anchor.** Its Amendment 1 adds `spine.outbox_dead_letter_guard()` + `ENABLE ALWAYS TRIGGER` and re-measures `test_migrations`' ALWAYS anchor (`investigations/send-crash-recovery-PLAN-INV-4684/PLAN-V3-AMENDMENT-1.md:453`, `:465`). So "+1 over the value at integration" is right.
- **Where the founder's lines go.** The two added digest lines (A7, A10) are written in **§10 "For the founder"**, the section that holds his items. §7 is the build list.

**The trees read**
- **r17 at `8255e63d9639cc98abae8853d6a7fb926fc97ed4`**, through my own detached worktree `…/scratchpad/4693/wt-8255e63d`, created from W2's object store (`git worktree add --detach`, exit 0).
  - `status --short --ignored` printed one line before removal: an ignored bytecode file from my read-only import of `evals/statespec_shards.py`.
  - Removed: `git worktree remove` exit 0, and `git worktree list | grep -c wt-8255e63d` → 0.
  - r17 = `main` (`aec4670b`) + 13 commits, the ride-back pair (`git rev-list --count aec4670b..8255e63d`).
  - W2's own checkout is at `5d5a58eb`, another line. It was not used.
- **C** (records) at `9062cac4`. I read whole door 4701's round-4 report (`exchange/session-prepared-2026-09-25/doors/as-of-valid-time-PLAN-DOOR-4701/RECHECK-3-REPORT.md`), PR-145, PR-153 and PR-180.
- **The door's drives read:** `r17_cure_c6.out`, `r17_cure_c9.out` (and its `.py`), `r17_d5_part1.out`, `r17_u2_census.out`, `r17_collide.out`, `r17_prepared.out`.

**My one container** (worker 4693)
- `spine-intake-test-pg-4693`, port 10194, `pgvector/pgvector:pg18`, `-c max_connections=150`.
- The r17 corpus came from my worktree: "applied 128 migrations, last 0128_the_reporter_is_asked.sql in 12.1s" (`setup_r17.out`).
- U1 v5 applied: rc 0, 78 ms against a 57–77 ms round-trip baseline (`apply_v5.out`).
- Removed with its volume: `docker rm -f -v` exit 0; `docker ps -a --filter name=spine-intake-test-pg-4693` prints nothing (`rm_r17.out`).
- I touched no other container.

**My measurements this round** (`…/scratchpad/4693/`)
- `m_v5.py/.out`: the isolation settings, the isolation guard's witness construction, the statement-order witness through a proxy cursor, and `belief_second`'s floor.
- `m_v5_i3_repeat.out`: the order witness, three runs per order.

**How I worked**
- Effort as defined: extra-high, pinned; the founder asked for high.
- **Slips, disclosed:**
  - One command was `cd /private/tmp 2>/dev/null; true`, a `cd` in a chain against the brief. It did nothing else.
  - My first repeat harness re-ran a seed insert and failed on the natural key before measuring anything. Its output is kept (`m_v5_i3_repeat_failed_run1.out`), and the clean rerun is `m_v5_i3_repeat.out`.
- No network, no `gh`, nothing edited in any tree. The harness refused no command.

## What changed from v4

| Change in v5 | Where | Source |
|---|---|---|
| Before statement 0 the read refuses unless the server reports `read committed`, with one engineering sentence. The server is asked because a level set by SQL is invisible to psycopg's attribute (measured) | §3 guard 3 | B1; decision 1 |
| W8 gains the isolation leg (REPEATABLE READ and SERIALIZABLE readers are refused); σ: delete the guard → FAIL (the measured answer CHANGED) | §5 W8(c) | B1; decision 1 |
| Every REPEATABLE READ reader in the tree is named, with what it would meet | §3 | decision 1 |
| The statement order is witnessed through a proxy cursor, measured deterministic 3/3; "timing race" is struck | §5 W8(d) | A3; decision 2 |
| Re-anchored on r17 `8255e63d`; anchors stated as "+1 over the value at integration" (ALWAYS 106, RLS 64 at `8255e63d`); migrations `01NN` | throughout, §7 | A1; decision 3 |
| PR-145 D2 carried whole into U1-B's done: bypass door, drafted register entry, revert path | §7 | A2; decision 4 |
| Populated-table costs measured by the door replace "unmeasured" | §1, §4, §9 | A4; decision 4 |
| Collision behaviour written in the code comment beside the keys | §1 | A5; decision 4 |
| D6: the first caller brings the `NotYetFinal(ValueError)` subclass; the as-recorded route's 500 path is shown; what the first caller must do | §3, Decisions | A6; decision 4 |
| Prepared transactions: a digest line for the founder | §10 | A7; decision 4 |
| The grain's range and a pre-2000 clock in code; `greatest(0, …)` added, measured | §1 | A8; decision 4 |
| A reader refused by its own open writer, said in the docstring | §3 | A9; decision 4 |
| Campus-key collisions: a digest line for the founder | §10 | A10; decision 4 |
| E-30 is out of this unit | §0 | decision 5 |

## §0 What exists at `8255e63d`

**The mirror** (unchanged since `8e9a12da`)
- Source stamps: `valid_from`/`valid_to`, `as_of`, `mirrored_at` (`0050:91–95`) and `superseded_at` (`0051:77–78`).
- Natural key, not partial (`0051:71–74`).
- One user trigger, `memberships_are_beliefs_not_scratch`, ALWAYS (`0051:88–132`). It refuses DELETE, re-opening and rewrites of ten listed columns.
- The writer supplies the clocks (`0051:35–36`).
- `spine_app` holds INSERT, SELECT and UPDATE only (`0116:50`).

**Fixture writers.** 48 test files write the mirror: 59 of 60 insert sites stamp `mirrored_at`, and 4 UPDATE sites stamp `superseded_at`. Four of the 48 are bound files:
- `test_living_loop.py:455`;
- journey 1 `test_journey_1_member_reports.py:298–305`;
- journey 2 `test_journey_2_operator_accepts.py:284–291`;
- `test_third_party_verifier.py:156`.

**Readers of the mirror.** `criteria/people.py`, plus four others:
- `notify/confession.py:158–165`, `:1553`;
- `notify/send.py:468–486`;
- `notify/reassess.py:135`;
- `notify/restore_reach.py:637`.

None reads by place with belief bounds. Nothing in `packages`, `web/src`, `db`, `verifier` or `tools` names `memberships_believed_at`, `MembershipBelief` or `earliest_belief_in_flight` (grep, empty).

**The sealed store's clocks**
- `events.recorded_at DEFAULT now()` (`0002:121`), taken in the fold's transaction (`store/fold.py:243`) before its lock (`:249–250`). That is residual E-30, out of this unit: this plan never reads `spine.events`.
- `impact_snapshots.created_at DEFAULT now()` (`0006:143`), sealed in its own transaction (`criteria/people.py:1190`) after `resolve_people`'s read (`notify/draft.py:260`).

**The one as-of surface in the tree.** `GET /api/console/cards/{card_id}/ledger/as-recorded` (`api/console_api.py:943`), on `main` since `aec4670b`.
- It reads `spine.events` through `console/ledger.py`, never the mirror.
- It maps only its own timestamp-parse `ValueError` to 422 (`:961`) and `LookupError` to 404 (`:968`). Any other `ValueError` from the read becomes a 500.

**The isolation contract already in the tree**
- `notify/dispatch.py:212–220`: `SHOW transaction_isolation`, then refuse unless `read committed`. This read's guard follows that idiom.
- `triage/handoff.py:1509` checks the client attribute `conn.isolation_level` instead, which cannot see a level set by SQL (measured, §3).

**Measured on the suite's image**
- PostgreSQL 18.6.
- `max_locks_per_transaction` 64, `max_connections` 150, `max_prepared_transactions` 0.
- `idle_in_transaction_session_timeout`, `statement_timeout` and `lock_timeout` all 0.
- `btree_gist` trusted and creatable by a NOSUPERUSER database owner (`probe.out:10–18`, `:83–87`).

## §1 The two columns and the migration (U1)

**On `spine.memberships` only.**
- `recorded_at timestamptz NOT NULL`, the database's record of the belief (canon's word, `ARCHITECTURE.md:1802`).
- `supersession_recorded_at timestamptz`, nullable, the database's record of its retraction.
- The source's stamps stay as the source's claim (ruling 132).

**The migration**
- Number `01NN`, taken at integration (SR-3).
- It lands after send-crash recovery's migration in the queue (PR-180 (2)).
- Measured on my container as 0129 over r17 (`apply_v5.out`).
- The `--` comments below are part of the specified text (A5, A8). Comments are stripped by L6's scanner. `COMMENT ON` literals are not, so they must avoid `_WEAKENING`'s words and any email or phone shape.

```sql
BEGIN;
-- ruling 132: the database's own belief clock, beside the source's stamps. D5: no UPDATE —
-- a stored generated column, then its expression dropped — so it applies under a migrating role
-- that bypasses no row security (measured; the UPDATE backfill is refused there).
ALTER TABLE spine.memberships
    ADD COLUMN recorded_at timestamptz NOT NULL DEFAULT transaction_timestamp(),
    ADD COLUMN supersession_recorded_at timestamptz GENERATED ALWAYS AS
        (CASE WHEN superseded_at IS NULL THEN NULL ELSE recorded_at END) STORED;
ALTER TABLE spine.memberships ALTER COLUMN supersession_recorded_at DROP EXPRESSION;
ALTER TABLE spine.memberships ALTER COLUMN recorded_at DROP DEFAULT;
-- two belts, witnessed by nothing on purpose: a retraction and its database stamp travel together;
-- a retraction is never recorded before its belief.
ALTER TABLE spine.memberships
    ADD CONSTRAINT memberships_retraction_is_recorded_with_it
        CHECK ((superseded_at IS NULL) = (supersession_recorded_at IS NULL)),
    ADD CONSTRAINT memberships_retraction_follows_the_recording
        CHECK (supersession_recorded_at IS NULL OR supersession_recorded_at >= recorded_at);
-- THE CAMPUS KEY. Collisions only ever widen a refusal, never narrow it (measured):
--  * two campuses whose keys collide (2 of 400,000 random campus ids shared one) refuse each
--    other's "now" while either has a belief writer open;
--  * any other holder of a campus key's two-int class (a per-key lock whose first key happens to
--    match, or anything else in that space) drives the campus's minimum toward 2000-01-01;
--  * pg_locks.database is not filtered, so another database's locks in the cluster widen too.
CREATE FUNCTION spine.belief_writers_key(campus uuid) RETURNS integer
LANGUAGE sql IMMUTABLE AS $$ SELECT hashtext('spine.memberships belief writers ' || campus::text) $$;
-- THE GRAIN'S RANGE: whole seconds since 2000-01-01 UTC in an int4. From 2068-01-19 03:14:08Z every
-- stamping write fails with 22003 — a full stop of mirror writes; readers are unaffected. greatest(0, …)
-- holds a server clock before 2000 at second 0, so such a writer widens every refusal instead of
-- vanishing (unguarded, its key would read in pg_locks as 4294967295, about year 2136).
CREATE FUNCTION spine.belief_second(moment timestamptz) RETURNS integer
LANGUAGE sql IMMUTABLE AS $$
    SELECT greatest(0, floor(extract(epoch FROM moment - timestamptz '2000-01-01 00:00:00+00')))::integer $$;
CREATE FUNCTION spine.earliest_belief_in_flight(campus uuid) RETURNS timestamptz
LANGUAGE sql STABLE AS $$
    SELECT timestamptz '2000-01-01 00:00:00+00' + make_interval(secs => min(l.objid::bigint))
    FROM pg_locks l
    WHERE l.locktype = 'advisory' AND l.objsubid = 2 AND l.granted
      AND l.classid = (spine.belief_writers_key(campus)::bigint & 4294967295)::oid $$;
-- the per-key lock FIRST (it orders beliefs of one key), the campus lock (never waits), THEN the
-- clock (residual E-27's lesson). ponytail: one exclusive lock per distinct key plus one shared lock
-- per campus per writing transaction; a bulk feed commits in chunks.
CREATE FUNCTION spine.a_belief_is_stamped_by_the_database()
RETURNS trigger LANGUAGE plpgsql AS $$
DECLARE moment timestamptz;
BEGIN
    IF TG_OP = 'INSERT' OR (OLD.superseded_at IS NULL AND NEW.superseded_at IS NOT NULL) THEN
        PERFORM pg_advisory_xact_lock(hashtext('spine.memberships'),
            hashtext(concat_ws(chr(31), NEW.tenant_id::text, NEW.member_ref,
                               NEW.entity_ref, NEW.relation, NEW.source)));
        PERFORM pg_advisory_xact_lock_shared(spine.belief_writers_key(NEW.tenant_id),
            spine.belief_second(transaction_timestamp()));
        moment := clock_timestamp();
    END IF;
    IF TG_OP = 'INSERT' THEN
        NEW.recorded_at := moment;
        NEW.supersession_recorded_at :=
            CASE WHEN NEW.superseded_at IS NULL THEN NULL ELSE moment END;
    ELSE
        NEW.recorded_at := OLD.recorded_at;
        NEW.supersession_recorded_at :=
            CASE WHEN OLD.superseded_at IS NULL AND NEW.superseded_at IS NOT NULL
                 THEN moment ELSE OLD.supersession_recorded_at END;
    END IF;
    RETURN NEW;
END $$;
CREATE TRIGGER memberships_belief_is_stamped_by_the_database
    BEFORE INSERT OR UPDATE ON spine.memberships
    FOR EACH ROW EXECUTE FUNCTION spine.a_belief_is_stamped_by_the_database();
ALTER TABLE spine.memberships
    ENABLE ALWAYS TRIGGER memberships_belief_is_stamped_by_the_database;
COMMENT ON COLUMN spine.memberships.recorded_at IS '…';
COMMENT ON COLUMN spine.memberships.supersession_recorded_at IS '…';
INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('01NN', '(computed by the apply harness at apply time)');
COMMIT;
```

**The trigger — measured by the door**
- It overwrites every writer value in both columns: planted INSERT, UPDATE of either column, a supersession planting NULL, born-superseded, multi-row, COPY, `ON CONFLICT DO UPDATE`, MERGE, `INSERT … SELECT` (`phaseB.out` B3).
- It leaves the source's `superseded_at` as written (`m_w6w7.out`).
- It fires after 0051's by name order (B1).
- The tuple lock is taken before it (B2).
- Home: a new ALWAYS trigger.
  - `test_migrations`' ALWAYS anchor moves **+1 over its value at integration** (106 at `8255e63d`, `test_migrations.py:1731`).
  - ENABLE RLS is **unmoved** (64 at `8255e63d`, `:1737`).
  - The failing test until the re-measure is `test_ENABLE_REPLICA_TRIGGER_IS_AN_ENUMERATED_WEAKENING` (door's `r17_scanners.out`).

**What a backfilled stamp claims.** The database vouches for a belief from the migration onward. A row already superseded is recorded and retracted at the migration's own moment, never held on the database's clock. Every K before the migration is refused campus-wide.

**Measured costs** (A4; the door's drive, `r17_d5_part1.out`, 120,000 rows with 18,353 superseded, 47 MB)
- The ADD step: 663 ms, rewriting the table and every index under ACCESS EXCLUSIVE.
- `DROP EXPRESSION`: 1 ms. `DROP DEFAULT`: 1 ms. The two CHECKs: 10 ms. None of these rewrites.
- In the release runner's shape, as a NOSUPERUSER NOBYPASSRLS owner: rc 0 in **0.8 s**.
- The UPDATE backfill in that shape: refused, 23514.
- On an empty table: 78 ms per `start_db` here (`apply_v5.out`); 67–68 ms in earlier rounds.

**Fixture writers.** None of the 48 files changes its writes.
- `test_memberships.py:311–322`'s column pin gains two names at attnum 12–13.
- `test_rls_probe` is unmoved.

**The two CHECKs are unwitnessed belts.** Deleting either reddens nothing.
- The pairing CHECK still guards against a row whose two retraction stamps disagree. That is reachable only through an owner or superuser bypassing the trigger, or a later migration.
- The ordering CHECK refuses a lawful supersession after the server clock steps back past the row's recording (23514, loud).

## §2 The clock and the locks

**The choice.** `clock_timestamp()`, read after the per-key exclusive advisory lock and the campus shared lock.
- `now()` (`spine.events`' idiom) is the transaction's start, taken before every wait. It would stamp a writer that began earlier but waited behind another's retraction before that retraction: E-27's class, measured by the door (`phaseB.out` B6), re-measured under v4 (`m_w6w7.out`).
- A supersede-then-insert correction leaves a gap between its statements (755 µs measured). The reference models it from the returned stamps.

**Waits relative to the clock read** (measured where marked)
- **INSERT**, in order:
  1. RowExclusiveLock;
  2. 0051's trigger;
  3. the **per-key lock**, which orders one key's beliefs;
  4. the **campus shared lock**, which never waits — a second writer of the same campus landed in 10.3 ms (door C3) and 0.003 s (mine);
  5. then the clock.
  - After the read: the natural-key UNIQUE and U2's EXCLUDE can only meet same-key rows, which our lock has already serialized. The RI check on `spine.tenants` delays commit only.
- **UPDATE (supersession):** the tuple lock (measured before the trigger), then the triggers, then the locks, then the clock.
- The campus lock's second comes from `transaction_timestamp()`. It is only a lower bound that widens a refusal, never compared, so E-27's hazard does not arise (door C4: a writer that began before the read but locked after it stamps after the reader's clock).

**Key spaces**
- `damper.py:784` and `intake/worker.py:165` use the one-key form; `confession.py:1120` and `understand/pipeline.py:1267` use one-key `hashtextextended`.
- The two-int space is shared only with `infra/migrate.py`'s lock (`:24`, `:199`), whose first key 1279873618 differs from `hashtext('spine.memberships')` = −1815469165.

**Deadlocks.** Both are loud (40P01, `deadlock_timeout` 1 s).
- **Same key** (measured, B5): insert-then-supersede against a concurrent superseder. The writer contract **"supersede first, then insert"** avoids it.
- **Multi-key:** opposite lock orders.

**Ceiling.** One exclusive lock per distinct key plus one shared lock per campus, per writing transaction (measured: five T1 keys and one T2 key → 6 Exclusive + 2 Share). The shared table has 64 × 150 = 9,600 slots in the tests' container.

**Prepared transactions** (door, `r17_prepared.out`, with `max_prepared_transactions=10`)
- The locks survive `PREPARE TRANSACTION` with pid NULL. While prepared, K is refused; after `COMMIT PREPARED`, K answers and K0 is unchanged.
- An abandoned prepared transaction keeps refusing its campus's "now" until it is resolved.
- On the image `max_prepared_transactions` is 0, so none can exist there.

## §3 The read (U1)

**Where and what**
- `packages/spine/criteria/people.py`: `memberships_believed_at(cur, *, tenant_id, card_id, entities, valid_at, known_at) -> tuple[MembershipBelief, ...]`.
- `MembershipBelief` (frozen): `membership_id: str, member_ref, entity_ref, relation, source, valid_from, valid_to, mirrored_at, recorded_at`.
- **D12:** the row as the database held it at K; no retraction field is returned.

**The docstring's first physical line** (the map prints it, `tools/archmap.py:117–118`):
`    """Valid at T, believed at K by recorded_at/supersession_recorded_at, not as_of.`

**The promise, in the docstring's opening lines.** An answer this read gives for K never changes afterwards through any write by the application role. A K whose answer could still change is refused and may be asked again. The read runs only under READ COMMITTED.

**Its scope** (the founder's digest; PR-153 plus §10's two new lines)
- Owners and superusers can disable the trigger, truncate or rewrite.
- It rests on the server clock not stepping backwards.
- Retention will delete retracted beliefs.
- A "now" question is refused while a writer is open, and nothing bounds that today (E-26's class).
- A prepared transaction left open keeps refusing.
- Colliding campus keys share refusals.

**`known_at`, in one sentence.** K selects exactly the rows whose `recorded_at` — the database clock, read in the writing statement after its locks — is at or before K, and whose `supersession_recorded_at` is empty or later than K.

**Guards and statements, in order**
1. `valid_at` and `known_at` timezone-aware, else `TypeError` naming the parameter and "timezone-AWARE".
2. `entities` a `str` → `TypeError` "… not one string". Empty → `ValueError` "no place …".
3. **The isolation guard (B1).** `"SELECT current_setting('transaction_isolation')"`. Unless it returns `read committed` → `ValueError`, one fixed engineering sentence:
   **"the as-of read must run under READ COMMITTED: a snapshot taken earlier in this transaction can miss a belief committed since, and the answer could then change"**.
   - It asks the **server**, following `notify/dispatch.py:212–220`.
   - Measured (`m_v5.out` I1): `living_candidate.py:468`'s shape (SQL `BEGIN` + `SET TRANSACTION … REPEATABLE READ`) reports `repeatable read` to the server while psycopg's `conn.isolation_level` reports `None`. A client-side check like `triage/handoff.py:1509` would admit it.
   - `queue.py`'s `SET LOCAL TRANSACTION … REPEATABLE READ` → `repeatable read`. psycopg `REPEATABLE_READ`/`SERIALIZABLE` → `repeatable read`/`serializable`. Autocommit default and non-autocommit default → `read committed`.
   - An autocommit session with `default_transaction_isolation = 'repeatable read'` is also refused (measured). That is wider than needed, since each autocommit statement takes a fresh snapshot. Named.
4. `assert_session_tenant(cur, tenant_id)` (`tenancy.py:78`).
5. `assert_active_card(cur, tenant_id, card_id)` (`people.py:223`).
6. **Statement 0**, `"SELECT clock_timestamp()"` → if K is later: `ValueError` "… later than the database clock …".
7. **Statement 1**, `"SELECT spine.earliest_belief_in_flight(%(t)s)"` → *f*. If K ≥ *f*: **"the answer for this moment is not yet final: a belief recorded at or before it may still be committed; ask again"**.
8. **Statement 2**, `"SELECT min(recorded_at) FROM spine.memberships WHERE tenant_id = %(t)s"` → NULL or K below it: `ValueError` "… nothing was recorded anywhere on this campus at or before known_at; this refusal is campus-wide, not per place …".
9. **Statement 3**, one literal constant, named placeholders:
   `recorded_at <= K AND (supersession_recorded_at IS NULL OR supersession_recorded_at > K) AND valid_from <= T AND (valid_to IS NULL OR valid_to > T)` over the campus and the places, ordered by the natural key and `membership_id`.

**Why each piece holds**
- **Under READ COMMITTED** every statement takes a fresh snapshot, so statement 3 sees every commit that happened before statement 1 ran. Under a snapshot isolation it does not.
  - Measured by the door (`r17_cure_c6.out`): a REPEATABLE READ or SERIALIZABLE reader answered **without** a row that a fresh reader found at the same K, so the answer CHANGED. That is B1.
  - Re-measured with the guard (`m_v5.out` I2): guard on → REFUSED; guard off → CHANGED.
- **The not-final rule.** *f* is the earliest open belief-writing transaction's start on the campus, **rounded down to the whole second**. Every stamp such a writer can still commit is at or after *f*, so refusing every K ≥ *f*, the equality included, is only ever wider than needed.
- **The order: statement 0 before statement 1.** A writer invisible to statement 1 took its lock after statement 1, so it stamps after statement 0's clock, which is at or after K. This is witnessed (W8(d)), not a timing race.
  - Measured deterministic: 3/3 plan order unchanged, 3/3 swapped CHANGED (`m_v5_i3_repeat.out`).
  - The door's own construction also measured it deterministic (`r17_cure_c9.out`).
- **The last clause** rests on PostgreSQL making a commit visible before it releases the committer's locks. My understanding; measured sequentially only.

**Tenancy guards.** Tooth two finds nothing unscoped in these statements (`lints.out`, v4). No string holds `spine.current_tenant()` or `current_setting('app.tenant_id'`. Tooth one is module-wide, which is why W4(b) exists.

**The docstring also states**
- An empty tuple means no belief about these places, valid at T, was held at K — never that nobody was there.
- Refusal (8) is campus-wide; every K before the migration is refused by it.
- Places match exactly; a case-skewed ref is not reported (`people.py:426–433` is not carried).
- **A9:** a caller whose own open transaction wrote beliefs is refused for any K at or after its own start second. Its lock is in `pg_locks`, and the function does not exclude `pg_backend_pid()`. That is consistent: its own uncommitted rows would otherwise be visible to it.
- **The capability it adds:** application code, under any active card of the campus, can read beliefs about who was at a place as the database held them at a past K, retracted ones included, with their validity bounds and recording time. It is inside §5.5's letter, and the founder is told.
- The graph and closed cards are out.

**The REPEATABLE READ readers in the tree today.** None of them asks an as-of question.

| Reader at `8255e63d` | Where it sets the level | What it would meet if it asked an as-of question |
|---|---|---|
| `notify/living_candidate.py` | `:468`, SQL `BEGIN` + `SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY`, then `resolve_people` at `:481` | The isolation refusal. It would have to ask on a READ COMMITTED connection, outside its observation, and must not treat the answer as part of that snapshot. The answer is the database's final belief at K, a different question from "what my snapshot shows". |
| `console/disposition_read.py` | `:98`, inside `conn.transaction()` | The same. |
| `console/queue.py` | `:350–351` and `:449–450`, `SET LOCAL TRANSACTION ISOLATION LEVEL REPEATABLE READ` | The same. |

**Asked at a sealed assessment's own moment**
- The call: `memberships_believed_at(…, card_id=<snapshot.card_id>, known_at=<impact_snapshots.created_at>, entities=<places>, valid_at=<T>)`. The places and T are not sealed: `people.py:1059–1063`, `draft.py:251–257`.
- It answers only under READ COMMITTED and only when no writer that started at or before K_seal (second grain) is still open. That answer is final.
- It **equals what the assessment used in W1's sequential, open-ended fixture**. In general equality also needs:
  1. no belief writer open across the assessment's read;
  2. every row valid anywhere in the unsealed window `[now−1d, now+7d]` (`draft.py:258–259`) valid at the chosen T;
  3. no retention deletion since;
  4. no outer transaction around `assess_and_draft`. The product callers are `worker.py:665` and `:1087`; that reading is not exhaustive.

**D6 and the first caller (A6).** Both refusals added this round are plain `ValueError`s with fixed sentences, because no caller exists (§0). The first caller:
- brings the subclass `NotYetFinal(ValueError)` in `people.py`, in its own change, raised for the not-final refusal only;
- catches it as retryable — bounded re-asks, or a distinct "not yet final" state;
- never lets it, or any other `ValueError` from this read, escape as the generic error the as-recorded route shows: its route maps only its own parse `ValueError` (`console_api.py:961`) and `LookupError` (`:968`), so anything else becomes a 500;
- has no person-location route to serve: §5.5 (`ARCHITECTURE.md:484–489`) forbids one.

## §4 The constraint (U2, IF-6b)

**The migration** — number `01NN`, later in the queue (PR-180 (2)):
```sql
BEGIN;
CREATE EXTENSION IF NOT EXISTS btree_gist;
ALTER TABLE spine.memberships
    ADD CONSTRAINT memberships_one_live_window_per_source
    EXCLUDE USING gist (tenant_id WITH =, member_ref WITH =, entity_ref WITH =,
        relation WITH =, source WITH =, tstzrange(valid_from, valid_to, '[)') WITH &&)
    WHERE (superseded_at IS NULL);
COMMENT ON CONSTRAINT memberships_one_live_window_per_source ON spine.memberships IS '…';
INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('01NN', '(computed by the apply harness at apply time)');
COMMIT;
```
- It sits beside pgcrypto's precedent (`0092:38`).
- It ranges over valid time among rows live now. §2's lock-then-clock keeps belief time non-overlapping.

**Measured by the door** (`phaseC.out`)
- Supersede-then-insert in one transaction lands. Insert-then-supersede → `23P01`. An identical row → `23505` first. `extversion` 1.8. **`DEFERRABLE` is not needed.**
- Over the 120,000-row table: rc 0 in **6.76 s** (`r17_u2_census.out`), with all 102 non-internal triggers `A`.
- Empty table: 162 ms (mine), 305 ms (door).
- No anchor moves.

**U2-B's first act:** re-run the door's C1–C3 on its own worker container against the final text, and capture the output.

**Not measured:** RDS; concurrent exclusion waits beyond W6's construction.

## §5 The witnesses, red first

**Placement:** all in `packages/spine/tests/test_criteria_people.py::WhatWasTrueAtT`, appended above `if __name__` (`:688`). Shard 4 at r17 (153 modules, 26/26/26/25/25/25), zero re-deal.

**Imports:** `from packages.spine.criteria import people`; `from packages.spine.tests import test_living_loop as living`.

**Fixture names are written explicitly:** `living.NOW` (2026-08-12 14:00Z, `test_living_loop.py:107`) — never the module's `NOW` (`test_criteria_people.py:25`) — and `living.T1`, `living.HALL`, `living.ANNEX`, `living.WREN`, `living.OKAFOR`, `living.NADIA`, `living.TAM`.

**`setUpClass`**
- `db_util.start_db()`;
- `living.prepare_living_campus(cls)` (`:404`; superuser autocommit `cls.conn`, session T1 at `:420–422`; four residents at `:452–460`; wren's declaration at `:487–491`);
- the T2 tenant (`test_criteria_people.py:52–55`);
- **T1's live card** (`:50–51` idiom), for W2–W5 and W8.
- No witness reads another's state or depends on method order. W6–W8 write only at places W1 never asks about.

**Helpers**
- `_fn()`:
  ```python
  fn = getattr(people, "memberships_believed_at", None)
  self.assertTrue(callable(fn), "no belief-time read: people.memberships_believed_at does not exist")
  return fn
  ```
  It is fetched before any `assertRaises` and before any read of `recorded_at`/`supersession_recorded_at`.
- `_ask(label, **kw)`: an unexpected `ValueError`/`TypeError` becomes `self.fail(…)`.
- `_write(sql, params, conn=None)`: any `psycopg.Error` becomes `self.fail(f"history write refused: {e.sqlstate} {e.diag.constraint_name}")`. DETAIL is never printed.
- Tuples are compared sorted in Python on both sides with `key=lambda t: tuple((v is None, v) for v in t)`.
- A reader running as the application role: a second connection with `SET ROLE spine_app` (the incumbent idiom, `test_ledger_as_recorded.py:171–187`) and session T1.

**The real-time idiom** (once, in full)
```python
late_id, late_recorded = self._write(
    "INSERT INTO spine.memberships (tenant_id, member_ref, entity_ref, relation, "
    "valid_from, valid_to, source, as_of, mirrored_at) "
    "VALUES (%s,%s,%s,'residence',%s,NULL,'sis.housing',%s,%s) "
    "RETURNING membership_id::text, recorded_at",
    (living.T1, "loop-late", living.HALL, living.NOW - timedelta(days=10),
     living.NOW - timedelta(hours=1), living.NOW))
with self.conn.transaction():                       # supersede FIRST, then insert
    (tam_retracted,) = self._write(
        "UPDATE spine.memberships SET superseded_at = %s WHERE tenant_id = %s "
        "AND member_ref = %s AND entity_ref = %s AND superseded_at IS NULL "
        "RETURNING supersession_recorded_at",
        (living.NOW + timedelta(hours=1), living.T1, living.TAM, living.HALL))
    tam_corr_id, tam_corr_recorded = self._write("INSERT … RETURNING membership_id::text, recorded_at", (…))
```
Rows written by the bound fixture are read back with `SELECT … recorded_at`, after `_fn()`.

---

**W1** — `test_criteria_people.WhatWasTrueAtT.test_a_SEALED_ASSESSMENT_is_answered_at_its_OWN_MOMENT_and_later_beliefs_by_their_DATABASE_STAMPS`

An integration witness with an end-to-end prologue; not an E\* candidate.

- **Failure mode:** an answer disagrees with the recorded stamps, or with the sealed assessment.
- **Construction:**
  - ① The report (`_report`).
  - T2 `loop-wren`@HALL through `_write`, before the beat.
  - ② One `_beat()`: `errors == {}` and one draft, journey 1's shape (`test_journey_1_member_reports.py:494`). Read the one snapshot's `created_at` (K_seal) and its `reason_refs ∩ T1 membership ids`, which excludes declared reasons (`people.py:583`).
  - `_fn()`. Read back the fixture's and T2's `recorded_at`.
  - ③ In order, through `_write` with RETURNING:
    1. tam supersede-then-correct, in one transaction;
    2. `loop-late`;
    3. `loop-term` [NOW−60d, NOW−20d), then [NOW−20d, ∞);
    4. okafor `role`@HALL;
    5. okafor@HALL from `sis.registrar`;
    6. wren@ANNEX.
    - Assert the returned stamps are non-decreasing: "the database clock moved backwards during the history".
  - ④ q1–q6 as (valid, known):
    - q1 (NOW, K_seal) — its ids must also equal the snapshot's refs;
    - q2 (NOW, K_end)
    - q3 (NOW−5d, K_end)
    - q4 (NOW−20d, K_end)
    - q5 (NOW−5d, tam_retracted)
    - q6 (NOW, late_recorded)
    - Each is compared with the pure reference. The six references are pairwise distinct.
  - ⑤ (U2): wren@HALL [NOW−5d, ∞) → `ExclusionViolation`, `sqlstate "23P01"`, the constraint's name. Then q2 again, unchanged.
- **First red:** U1 — `_fn()`'s FAIL after ①, the T2 write and ②; U2 — "ExclusionViolation not raised". Both predicted.
- **σ (each a FAIL):**

  | σ | red at |
  |---|---|
  | `supersession_recorded_at IS NULL` | q1 |
  | drop `recorded_at <= K` | q1 |
  | `supersession_recorded_at >= K` | q5 |
  | `recorded_at < K` | q6 |
  | `valid_to >= T` | q4 |
  | `valid_from < T` | q4 |
  | drop the place predicate | q2 |
  | drop the tenant predicate | q1 |
  | the predicate on `mirrored_at` | q1 |

  | U2 σ | red at |
  |---|---|
  | drop the constraint | ⑤ |
  | drop its `WHERE` | ③ tam |
  | `'[]'` | ③ term |
  | drop `relation` / `source` / `entity_ref` from the key | ③ |
  | drop `tenant_id` from the key | the T2 write |

  **Dropping `member_ref` is not made a FAIL here:** E\* journeys 1 and 2 refuse this sabotage in their own `setUpClass` (`test_journey_1_member_reports.py:298–305`; `test_journey_2_operator_accepts.py:284–291`).

**W2** — `…test_a_KNOWN_AT_the_database_has_not_reached_is_REFUSED`
- **Case:** K = `datetime.now(UTC)+1 day` → "database clock".
- **Positive control:** K = the fixture's last `recorded_at`, read after `_fn()`, answers.
- **σ:** delete the branch.

**W3** — `…test_an_answer_that_could_only_be_EMPTY_is_REFUSED_never_NOBODY`
- **Cases:**
  - (a) K = the campus minimum `recorded_at` − 1 µs → "campus-wide";
  - (b) `entities=[]` → "no place";
  - (c) `entities=living.HALL` → "not one string".
- **Positive control:** K = the minimum answers, so `<` → `<=` bites.
- **σ:** each refusal deleted.

**W4** — `…test_the_read_happens_only_for_THIS_campus_SESSION_and_ITS_ACTIVE_card` (a security refusal; carve-out)
- **(a) The card:** a T2 card, an unknown uuid, a non-uuid string and a terminal T1 card (`:296–306`) → `ValueError`.
- **(b) The session:** unset → "no tenant context" (`tenancy.py:104`); T2 → "different campus" (`:118–119`); restored, the same call answers.
- **σ:** delete `assert_active_card` / `assert_session_tenant`.
  - (b) bites because on the superuser connection nothing else refuses (`people.py:248–249`; tooth one is module-wide, `test_tenancy_guard.py:581–582`).

**W5** — `…test_a_NAIVE_instant_is_REFUSED_by_the_guard_not_by_arithmetic`
- **Cases:** (a) a naive `valid_at` → "timezone-AWARE" and "valid_at"; (b) a naive `known_at` → "known_at", by message identity.
- **Positive control:** the aware pair answers.
- **σ:** delete the timezone check.

**W6** — `…test_a_BELIEF_waiting_on_another_is_STAMPED_AFTER_it_never_before`
- **Construction:**
  - R [N−30d, N+30d) at `space-race-hall`;
  - B opens;
  - A records R_new [N+60d, N+90d);
  - a thread inserts R2 [N−10d, N+30d) on B, errors kept in a box;
  - poll `locktype='advisory' AND objsubid=2 AND NOT granted AND classid = (hashtext('spine.memberships')::bigint & 4294967295)::oid` for B's pid, up to 5 s;
  - A supersedes R and commits;
  - join (10 s); assert the thread ended and the box holds a row;
  - B commits;
  - assert R2's `recorded_at` ≥ R's retraction.
- Measured under v4 (`m_w6w7.out`).
- **σ:** clock before the lock; `transaction_timestamp()`; no lock.

**W7** — `…test_a_WRITER_cannot_PLANT_or_MOVE_a_database_belief_stamp`
- **Cases** at `space-plant-hall`:
  - (a) planted INSERT → `recorded_at` ≥ the clock read before; retraction NULL;
  - (b) UPDATE of either stamp on a live row → unchanged;
  - (c) a supersession planting `supersession_recorded_at` → stamped ≥ the clock before, and `superseded_at` returned as written;
  - (d) born-superseded → `recorded_at == supersession_recorded_at`, and `superseded_at` as written.
- **σ:** each branch; overwriting `NEW.superseded_at`.

**W8** — `…test_an_answer_that_could_still_CHANGE_is_REFUSED_and_every_answer_given_is_FINAL`
- Four legs, each in its own `self.subTest(leg=…)` so that one leg's failure hides no other.
- Each leg has its own place and its own writer, closed or rolled back in `finally`.
- `_fn()` comes first; that is the first red — predicted.

- **(a) Not final.**
  - Writer W (`postgres`, non-autocommit, session T1) inserts `loop-final`@`space-final-hall` through `_write(conn=W)` and stays open.
  - The reader is `spine_app`.
  - **Observe W open:** poll `pg_locks` for W's pid holding a granted `ShareLock` of class `spine.belief_writers_key(living.T1)`, up to 5 s. Otherwise FAIL "the writer was never observed open".
  - K = W's stamp → "not yet final".
  - K0 = the clock before W began − 1 s → answers A0.
  - W commits.
  - K = stamp → answers **with** the row. K0 → A0, unchanged.
  - **σ:** the refusal removed → FAIL; the trigger not taking the campus lock → the observation fails; a grain rounding up → K = stamp answers (unless W started on an exact second).
- **(b) The equality edge.** A writer open; K = `SELECT spine.earliest_belief_in_flight(living.T1)` exactly → "not yet final".
  - **σ:** `>` for `>=` → the edge K answers → FAIL.
- **(c) Isolation (B1).** Measured construction, `m_v5.out` I2. Two subtests:
  - **REPEATABLE READ** in `living_candidate.py:468`'s own shape (SQL `BEGIN`, `SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY`);
  - **SERIALIZABLE** through psycopg's `isolation_level`.
  - In each: the reader (`spine_app`) takes its snapshot (`SELECT 1`). A writer inserts at `space-iso-hall` and **commits**. K = a clock read after the commit. The reader's call → `ValueError` containing "READ COMMITTED".
  - **Positive control:** after `ROLLBACK`, a READ COMMITTED reader at the same K answers **with** the row.
  - **σ:** delete the isolation guard → the snapshot reader answers **without** the row while the READ COMMITTED re-ask has it. The measured consequence is CHANGED; the leg's `assertRaises` FAILs first.
- **(d) The statement order (A3).** Measured deterministic 3/3 (`m_v5_i3_repeat.out`).
  - The caller supplies K = the database clock + 1.5 s.
  - It passes a **proxy cursor**, a class local to the test. The proxy forwards every attribute to the real `spine_app` cursor. After the **first** executed statement whose SQL contains `clock_timestamp()` or `earliest_belief_in_flight`:
    - it opens a writer that inserts `loop-order`@`space-order-hall` and stays open, keeping the stamp;
    - it then waits, polling the database clock at 0.05 s steps with a 5 s bound (FAIL "the database clock never passed K"), until the clock passes K + 0.1 s.
  - After the call, the writer commits. The same K is re-asked on a plain `spine_app` cursor.
  - **Assert:** the interposed stamp ≤ K (the scenario is real), and either the first call raised the "database clock" refusal or its answer equals the re-ask.
  - **Plan order:** statement 0 runs before the interposition, so K is later than its clock → refused → unchanged.
  - **σ: swap statements 0 and 1.** Statement 1 misses the writer; the interposition then lets the clock pass K; the answer lacks the row; the re-ask has it → CHANGED → FAIL.
  - This construction differs from the door's C9: the caller cannot pass statement 0's own clock, so K is set 1.5 s ahead and the proxy waits. Measured both ways.

**Finite.** No skip, no clock override, no trigger disablement. Real waits only:
- `db_util`'s bounded start (600 s, 60 × 1 s, then 2 s);
- W6's 5 s poll and 10 s join;
- W8(a)'s 5 s poll;
- W8(d)'s wait of at most 5 s, measured at about 1.6 s.

**`test_schema_immutability`'s ALWAYS census** (`:403–440`) and `test_migrations`' anchor both refuse a dropped `ENABLE ALWAYS`.

## §6 The generative harness's basis (G-A9-b, later)

The reference model is built from what the harness wrote and what the database returned: each row's key and validity, and each `recorded_at`/`supersession_recorded_at` read back by RETURNING from real serial writes.
- It computes answers by §3's predicate under D12, never by calling the read.
- Query K's come from the returned stamps and between them.
- It predicts the refusals:
  - K beyond the clock;
  - K below the campus's first recording;
  - K at or after an open writer's start second;
  - 23P01 on a live same-key half-open overlap.
- **The harness asks under READ COMMITTED**, or it meets the isolation refusal.
- The floor's shapes and domains are not named in `MERGED_FLOORS_PROPOSAL.md:61`.

## §7 What the build changes

**U1 (IF-6) — the read on the stamped columns.** Migration-bearing; in the queue after send-crash recovery (PR-180 (2)); built on the stack's tip at its turn.

**U1-W (witness maker)**
- Paths: `packages/spine/tests/test_criteria_people.py` only — the class, the helpers, W1 ①–④, W2–W8.
- **Done:** the unbuilt run shows every new test (and every W8 subtest) as a **FAIL**, with **zero ERRORs** in the whole module, its 23 incumbent tests included.

**U1-B (build maker)**
- Paths:
  - `db/migrations/01NN_belief_rests_on_the_databases_clock.sql` (§1, with its comments);
  - `packages/spine/criteria/people.py`: `MembershipBelief` + `memberships_believed_at` with guards 1–9 and the docstring of §3; no existing function changed;
  - `packages/spine/tests/test_migrations.py`: the ALWAYS anchor **+1 over its value at integration** (106 at `8255e63d`), with dated lines in its docstring and `_WEAKENING` note, per the test's own instruction; ENABLE RLS unmoved;
  - `packages/spine/tests/test_memberships.py`: the column pin gains `"recorded_at", "supersession_recorded_at"`;
  - `ARCHITECTURE_MAP.md`, regenerated.
- It never edits the witnesses.
- **Done, PR-145 D2 carried whole (A2):**
  - the witnesses green;
  - every σ in §5 as a one-hunk FAIL;
  - green runs of `test_criteria_people`, `test_memberships`, `test_migrations`, `test_schema_immutability`, `test_tenancy_guard`, `test_rls_probe`, `test_tenant_coherence`, `test_access_matrix`, `test_archmap`, `test_suite_integrity`, `test_confession`, `test_living_candidate`, `test_reassess_identity`, `test_migration_release`;
  - db-apply green in the orchestrator's oracle;
  - walls before and after;
  - the 14-file diff empty;
  - **the anchor and pin edits' instrument-change package** (ruling 64, PR-145 D2):
    - (i) a **bypass-question door** of a different vantage, charged only with "enumerate every check before and after; does any weaken or gain a bypass?", answering in writing;
    - (ii) **a register entry drafted** for `exchange/CHECKER_CHANGES.md` in the file's own shape — What changed, The rule and what moved it, Commits, The doors on the landed bytes (Ordinary; Bypass), Disclosed ceilings, Revert, Digest (as entry 20, `:356–369` at `8255e63d`);
    - (iii) **a revert path**, `git revert` of the unit's commits; the anchor and pin edits are reverted with the migration, never alone.

**U2 (IF-6b) — the extension and the constraint.** Later in the queue.
- **U2-W:** appends ⑤ only.
- **U2-B:**
  - re-runs the door's C1–C3 on its own container;
  - `db/migrations/01NN_one_live_window_per_membership.sql`;
  - the map.
  - No anchor moves.
  - **Done** as U1's, plus the C1–C3 capture and `extversion`.

## §8 Bound and sealed files

**Bound files.** None of the fourteen bound by `tools/stranger_sources.json` (14 entries at `8255e63d`) changes.
- The four that write the mirror name no new column.
- `test_living_loop.py` is imported read-only.
- So no re-binding under ruling 123.

**Sealed files.** None is on any list.

## §9 Runtime

**Test time: shard 4 only.** Projected **+18 to +41 s**.
- Floor: `test_memberships` 15.51 s, plus W6's and W8(a)'s sub-second waits, plus W8(d)'s ~1.6 s.
- Ceiling: `test_living_loop` 25.05 s, plus W6's, W8(a)'s and W8(d)'s 5 s bounds, plus about 1 s for W7 and W8(c).
- Both from `testing-inventory-INV-4507.md:91`, `:93`, measured at `cc207fd5`.
- Provisional. Shards 1 and 6 gain no test time.

**Apply cost per `start_db`**
- U1 ≈ 0.07–0.08 s: 78 ms here against a 57–77 ms baseline; 67–68 ms in earlier rounds.
- U2 ≈ 0.16–0.31 s.
- `start_db` call sites per shard at r17 (door's AST count, not invocations): 31 / 24 / 22 / 20 / 19 / 37.
- Added: shard 1 ≈ 2.2 s + 5.0–9.6 s; shard 6 ≈ 2.6 s + 5.9–11.5 s. Far under the sealed 1,800 s.

**On a populated mirror** (door, 120,000 rows): U1 0.8 s, U2 6.76 s, each under ACCESS EXCLUSIVE.

Docker Desktop on aarch64 is not CI. Provisional.

## §10 For the founder

**His act, and his only:** the verify line in his runbook (`sheets/DEPLOY_RUNBOOK.md` §IV-A step 3; quoted at `infra/README.md:71–73`), beside "`pgcrypto` extension present":

> · `btree_gist` extension present (`SELECT extname FROM pg_extension WHERE extname IN ('pgcrypto','btree_gist') ORDER BY 1` returns both)

Ruling 133's pre-Gate-A check: `SELECT name, trusted FROM pg_available_extension_versions WHERE name = 'btree_gist'` returns a row with `trusted = t`.

**Two lines added to the promise's scope for his digest** (A7, A10). In his plain words, they narrow nothing he ruled:
- "If a change to who-was-where is left half-finished in two-phase commit, questions about 'now' for that campus are refused until someone finishes or cancels it. Our database is set so this cannot happen today."
- "Very rarely, two campuses share the marker that says 'a change is still being written'. Then a change at one makes the other's questions about 'now' wait for a retry too. Answers are never wrong because of it — only refused for a moment."

**Not his new questions:**
- The idle-in-transaction bound (E-26's class, already his).
- Retention's collision (it comes with the retention unit).
- The isolation guard, which is B1's cure, not scope.

## Decisions for the orchestrator

- **D1–D3, D5 and D6 stand as decided.**
  - D6 now adds that the first caller brings `NotYetFinal(ValueError)` (§3).
  - The isolation refusal stays a plain `ValueError`; no caller needs to retry it.
- **D4:** the CHECKs are recorded as belts.
- **New, small — the isolation guard's placement** (guard 3, before the session and card guards).
  - First: as specified, so a snapshot reader is refused before any row is read.
  - Second: after them, immediately before statement 0, as the decision's letter says. Either satisfies "before statement 0".

## Could not verify

- **Predicted, not run:**
  - every first red and σ outcome of the witnesses as written;
  - one beat drafting once;
  - one snapshot per card;
  - q1 equalling the snapshot's refs;
  - W8(a)'s grain-rounds-up σ when the writer starts on an exact second.
- **Measured only sequentially:** that PostgreSQL makes a commit visible before it releases the committer's locks. The prepared case follows the same order.
- **Measured this round:**
  - the isolation settings in every shape the tree uses;
  - the isolation guard's construction (refused with it, CHANGED without);
  - the statement-order witness (3/3 unchanged in plan order, 3/3 CHANGED swapped);
  - `belief_second`'s floor (1999-12-31 → 0; 2068-01-19 03:14:08Z → 22003).
- **Measured by the door:** D5 and U2 on a populated table; collisions; prepared transactions; the REPEATABLE READ/SERIALIZABLE break.
- **Not measured:**
  - E-30;
  - RDS;
  - the deploy role's privileges (Q8);
  - CI apply times;
  - rewrite cost beyond 120,000 rows;
  - concurrent exclusion waits.
- **Readings, not runs:**
  - no live same-key overlaps across the 60 fixture sites;
  - no outer transaction wraps `assess_and_draft`;
  - no incumbent test interleaves uncommitted same-key writers (only `test_living_candidate` read).
- **Not named in the lawful basis:** the floor's shapes and domains.

## Closure

PLAN-V5 is complete and stands on its own, anchored at r17 `8255e63d`.
- The read keeps its promise across roles, prepared transactions and a writer that began before its lock.
- Door 4701's blocking case is closed by one server-side isolation guard, measured to refuse a REPEATABLE READ or SERIALIZABLE snapshot and to have been load-bearing.
- The statement order is witnessed deterministically, not called a race.
- Every anchor is stated as +1 over its value at integration.
- U1-B's done carries the full instrument-change package.
- The measured costs, the collision and grain notes, and the two digest lines are in place.
- No bound or sealed file changes.
- My container and my worktree are removed.
