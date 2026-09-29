*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

*Saved by the orchestrator from investigator 4693's own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 4 of 4 in that transcript.*

# PLAN-V4 — the as-of read on database-stamped belief time, with final answers only, and the 23P01 constraint (INVESTIGATOR 4693; rulings 132, 133; door 4701's second re-check)

## Basis

**The product tip: W2** (`~/.codex/worktrees/platform-landing/Libration AI Platform`)
- HEAD `8e9a12daa1a1e827421a13e04ec698b807828b31`, clean, 152 commits ahead of `origin/main`. Unchanged at the start and at the end of this run.
- It moved since v2 through ruling 123's re-binding (`99b3b45b`) and the SMS distress unit (`710a5c1b…8e9a12da`). Those touched `test_governed_handoff.py`, `test_overlay_release.py`, `triage/handoff.py` and `tools/stranger_sources.json`.
  - **None of this plan's files is touched**, and no test module was added.
  - Every anchor cited below sits in a file unchanged since `0425c9f9`, where v3 re-read it.

**The records checkout: C**
- At `e8e08a56`.
- Door 4701's second re-check is filed there (`exchange/session-prepared-2026-09-25/doors/as-of-valid-time-PLAN-DOOR-4701/RECHECK-2-REPORT.md`); I read the scratch copy whole.
- I read the door's scripts and outputs under `…/scratchpad/4701/` (`setup`, `phaseA`–`phaseF`, `phaseD2`, `startdb_count`, `shards-8e9a12da`), PR-137 (E-26) and E-27's report.

**My one container**
- Worker 4693: `spine-intake-test-pg-4693`, port 10194, image `pgvector/pgvector:pg18`.
- W2's corpus was applied read-only, as `db_util.start_db` does: "applied 127 migrations … in 12.1s" (`…/4693/setup.out`).
- Removed with its volume: `docker rm -f -v` exit 0; `docker ps -a --filter name=spine-intake-test-pg-4693` then printed nothing (`rm.out`).
- I touched no other container. `spine-intake-test-pg-4706` was running, and I left it alone.

**Scripts and outputs** (all under `…/scratchpad/4693/`)
- `m3_backfill.py/.out`, `apply_time.py/.out`, `m_cure.py/.out`, `m_w6w7.py/.out`, `lints.py/.out`.
- The drafts `u1_v4.sql` (the door's backfill) and `u1_v4b.sql` (the one this plan carries).

**How I worked**
- Effort as defined: extra-high, pinned; the founder asked for high.
- No `cd`, no network, no `gh`, nothing edited in any tree.
- No command was refused by the harness.

## §0 What exists, as far as this plan depends on it

**The mirror**
- Source stamps: `valid_from`/`valid_to`, `as_of`, `mirrored_at` (`0050:91–95`) and `superseded_at` (`0051:77–78`).
- Natural key, not partial (`0051:71–74`).
- One user trigger, `memberships_are_beliefs_not_scratch`, ALWAYS (`0051:88–132`). It refuses DELETE, re-opening and rewrites of its ten listed columns.
- Writer-supplied clocks (`0051:35–36`).
- The application role `spine_app` holds INSERT, SELECT and UPDATE only (`0116:50`; the door measured it in `information_schema`).

**Fixture writers.** 48 test files write the mirror; 59 of 60 insert sites stamp `mirrored_at`; 4 UPDATE sites stamp `superseded_at` (§0 of v3, confirmed by the door).

**The sealed store's clocks**
- `spine.events.recorded_at DEFAULT now()` (`0002:121`), taken before the fold's lock (`store/fold.py:229`, `:234–236`).
- `impact_snapshots.created_at DEFAULT now()` (`0006:143`), sealed in its own transaction (`criteria/people.py:1190`) after `resolve_people`'s read (`notify/draft.py:260`).

**Readers of the mirror**
- `criteria/people.py`, plus four others:
  - `notify/confession.py:158–165`, `:1553`;
  - `notify/send.py:468–486`;
  - `notify/reassess.py:135`;
  - `notify/restore_reach.py:637`.
- None reads by place with belief bounds.

**Measured on the suite's image** (the orchestrator's probe, the door and me)
- The server:
  - PostgreSQL 18.6 (`probe.out:4`; `m_cure.out` settings row);
  - `max_locks_per_transaction` 64, `max_connections` 150, `max_prepared_transactions` 0;
  - `idle_in_transaction_session_timeout`, `statement_timeout` and `lock_timeout` all 0 (`m_cure.out`; the door's `phaseF.out` agrees on the first two).
- `btree_gist` is trusted and creatable by a NOSUPERUSER database owner (`probe.out:10–18`, `:83–87`).
- `WITHOUT OVERLAPS` can be neither partial nor expressional (`probe.out:30–38`).

## §1 The two columns and the migration (U1)

**On `spine.memberships` only.**
- `recorded_at timestamptz NOT NULL` and `supersession_recorded_at timestamptz` (nullable). This is canon's word for system time (`ARCHITECTURE.md:1801–1802`).
- The source's stamps stay as the source's claim (ruling 132).
- `member_contacts` and `channel_suppressions` are not stamped; no read here touches them.

**The migration.** Its number is taken at landing (SR-3). The text below is `u1_v4b.sql`, applied and measured on my container:

```sql
BEGIN;
ALTER TABLE spine.memberships
    ADD COLUMN recorded_at timestamptz NOT NULL DEFAULT transaction_timestamp(),
    ADD COLUMN supersession_recorded_at timestamptz GENERATED ALWAYS AS
        (CASE WHEN superseded_at IS NULL THEN NULL ELSE recorded_at END) STORED;
ALTER TABLE spine.memberships ALTER COLUMN supersession_recorded_at DROP EXPRESSION;
ALTER TABLE spine.memberships ALTER COLUMN recorded_at DROP DEFAULT;
ALTER TABLE spine.memberships
    ADD CONSTRAINT memberships_retraction_is_recorded_with_it
        CHECK ((superseded_at IS NULL) = (supersession_recorded_at IS NULL)),
    ADD CONSTRAINT memberships_retraction_follows_the_recording
        CHECK (supersession_recorded_at IS NULL OR supersession_recorded_at >= recorded_at);
CREATE FUNCTION spine.belief_writers_key(campus uuid) RETURNS integer
LANGUAGE sql IMMUTABLE AS $$ SELECT hashtext('spine.memberships belief writers ' || campus::text) $$;
CREATE FUNCTION spine.belief_second(moment timestamptz) RETURNS integer
LANGUAGE sql IMMUTABLE AS $$
    SELECT floor(extract(epoch FROM moment - timestamptz '2000-01-01 00:00:00+00'))::integer $$;
CREATE FUNCTION spine.earliest_belief_in_flight(campus uuid) RETURNS timestamptz
LANGUAGE sql STABLE AS $$
    SELECT timestamptz '2000-01-01 00:00:00+00' + make_interval(secs => min(l.objid::bigint))
    FROM pg_locks l
    WHERE l.locktype = 'advisory' AND l.objsubid = 2 AND l.granted
      AND l.classid = (spine.belief_writers_key(campus)::bigint & 4294967295)::oid $$;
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
VALUES ('<NNNN>', '(computed by the apply harness at apply time)');
COMMIT;
```

**What the trigger does**
- It **overwrites** every writer value in both columns, on every path the door drove (`phaseB.out` B3: planted INSERT, UPDATE of either column, supersession planting NULL, born-superseded, multi-row, COPY, ON CONFLICT DO UPDATE, MERGE, INSERT…SELECT).
- It never touches the source's `superseded_at`. Measured (`m_w6w7.out`): W7(c) and W7(d) return `superseded_at` exactly as written.
- It fires after 0051's trigger by name order. Measured: 0051's refusals return in 0.001 s while the key lock is held elsewhere; a lawful write waits (`phaseB.out` B1).
- Its home is a **new ALWAYS trigger**.
  - Cost: `test_migrations`' ALWAYS anchor +1 (`:1716`: 104 → 105, or 106 → 107 after the ride-back).
  - ENABLE RLS is **unmoved by this unit** (63, or 64 after the ride-back; `:1722`).
  - The other home, re-issuing 0051's function, is L6's ceremony plus a `named=` harness re-witness. Rejected.

**Backfill over incumbent rows**
- *What a backfilled stamp claims:* the database vouches for a belief from the migration onward, and never before. A row already superseded is recorded and retracted at the migration's own moment — never held on the database's clock. Every K before the migration is refused campus-wide by refusal (b), since `min(recorded_at)` is then the migration's moment. The migration's comment says this.
- **The door's decided sequence differs under re-measurement** (`m3_backfill.out`). The sequence is ADD with STABLE defaults; `UPDATE … SET supersession_recorded_at = NULL WHERE superseded_at IS NULL`; drop the defaults; add the CHECKs.
  - (a) As `postgres`: APPLIED. 11 live rows got the migration's time and no retraction; 7 superseded rows got recorded = retraction = the migration's time.
  - (b) As a NOSUPERUSER NOBYPASSRLS owner, under FORCE RLS, with `app.tenant_id = ''` — exactly what `infra/migrate.py` sets: **REFUSED, `23514 memberships_retraction_is_recorded_with_it`**. The owner sees 0 rows, so the UPDATE touched none.
  - So under a migrating role that does not bypass RLS it still "refuses at upgrade". Whether the deploy role bypasses RLS is Q8, which is open.
- **The text above carries a variant with no UPDATE:** a STORED generated column, then `DROP EXPRESSION`.
  - Measured APPLIED, with identical per-row results, as `postgres` (c) **and** as the NOSUPERUSER NOBYPASSRLS owner (d).
  - Its cost is a whole-table rewrite under ACCESS EXCLUSIVE at upgrade. That is trivial on the empty tables of every present shape; on a populated table it is not measured.
  - `lints.out`: no L6 spelling, no vocabulary pattern, ALWAYS +1, RLS 0.
  - This substitutes for the orchestrator's decision in service of its stated intent. **D5** below.

**The fixture writers.** None of the 48 files changes its writes.
- The column pin in `test_memberships.py:311–322` gains `"recorded_at", "supersession_recorded_at"` at attnum 12–13.
- `test_rls_probe` is unmoved: FILL covers `timestamp with time zone` (`:113–116`); `update[0]` is `tenant_id` (`:151–157`); CHECKs are dropped inside its rolled-back probe (`:172–175`).

**The two CHECKs are unwitnessed belts** (the door's correction of D4)
- Deleting either reddens nothing. W7 reddens through its own assertions whether or not a CHECK exists.
- With the variant, the pairing CHECK no longer refuses the migration over incumbent retractions. What it still guards: no row may carry a source retraction without a database retraction stamp, or the reverse. That is reachable only if an owner or superuser disables or bypasses the trigger, or a future migration writes one column without the other.
- The ordering CHECK refuses a lawful supersession after the server clock steps back past the row's recording. That failure is loud (23514).

## §2 The clock and the locks

**Choice:** `clock_timestamp()`, read inside the BEFORE-row trigger **after** the per-key exclusive advisory lock and the per-campus shared lock.

- **Why not `now()`, as `spine.events` uses.** It is the transaction start, taken before every wait.
  - Measured (`phaseB.out` B6, re-measured under v4 in `m_w6w7.out`): B's transaction began before A's retraction. `transaction_timestamp()` would therefore have stamped B's replacement before A's retraction — two beliefs of one key held at once.
  - This is E-27's class: "compared a reading taken before its wait against one committed during it".
- **Within one transaction** the clock orders the writes. A supersede-then-insert correction leaves a gap between its two statements, measured at 755 µs (`phaseC.out` C1), in which no belief of that key is held. The reference models it, because it is built from the returned stamps.

**Every wait, relative to the clock read**
- *INSERT, before the read:*
  - RowExclusiveLock on the table;
  - 0051's trigger;
  - the **per-key lock** — the wait that orders beliefs of one key;
  - the **campus shared lock**, which never waits, because nothing takes it exclusive. The one theoretical exception is a hash collision with `infra/migrate.py`'s session lock (`LOCK = '1279873618, 1296648018'`, `:24`, `:199`), which needs a campus key equal to 1279873618 and a second equal to 1296648018 (about 2041). Named.
- *INSERT, after the read:*
  - the natural-key UNIQUE and U2's EXCLUDE can wait only on a same-key in-progress row, which already holds our key lock, so no wait remains;
  - the RI check on `spine.tenants` delays commit but orders nothing.
- *UPDATE (supersession):* the tuple lock is taken before the trigger. Measured: `FOR UPDATE NOWAIT` on the row got `55P03` while the updater waited in its trigger (`phaseB.out` B2). Then 0051's trigger, the key lock, the campus lock, and then the clock.
- The campus lock's second key comes from `transaction_timestamp()`, a pre-wait value. It is used **only as a lower bound that widens a refusal (§3), never compared**, so E-27's hazard does not arise.

**Key spaces** (corrected, A6)
- `damper.py:784` and `intake/worker.py:165` use the **one-key** form; `confession.py:1120` and `understand/pipeline.py:1267` use one-key `hashtextextended`.
- The two-int space is shared only with `infra/migrate.py`'s lock. Its first key 1279873618 differs from `hashtext('spine.memberships')` = −1815469165 (door, `phaseF.out`).
- Campus keys are `hashtext('spine.memberships belief writers ' || tenant)`.
  - A collision between two campuses only widens a refusal.
  - A collision with the per-key first key would add arbitrary seconds to the minimum. Taking a minimum only lowers it, so the refusal can only widen.

**Deadlocks** (A6). Both are loud (`40P01` after `deadlock_timeout` = 1 s).
- *Same key* — measured (`phaseB.out` B5):
  - one transaction inserts a key-k row and then supersedes a key-k row;
  - another concurrently supersedes that same row, holds its tuple lock, and waits on the key lock.
  - The writer contract **"supersede first, then insert"** avoids it.
- *Multi-key:* two writers locking keys in opposite orders.

**The lock-table ceiling**
- Per writing transaction: one exclusive lock per distinct belief key plus **one shared lock per campus**.
  - Measured: one key → 1 Exclusive + 1 Share; five T1 keys plus one T2 key → 6 Exclusive + 2 Share (`m_cure.out` M4).
- The shared table has 64 × (150 + 0) = 9,600 slots in the tests' container, shared by every session and every lock type.
- The second lock adds one slot per (transaction, campus). The per-key locks set the ceiling.
- `ponytail:` a bulk feed commits in chunks well under that. The per-campus alternative (D3) was rejected.

**The grain's range.** `spine.belief_second` counts whole seconds from 2000-01-01 UTC into an int4. It overflows at `2068-01-19 03:14:08Z`: measured `22003 integer out of range`, while `…03:14:07Z` → 2147483647 (`m_cure.out` M5).
- From then on every stamping write fails loudly.
- `ponytail:` the upgrade path is a minute grain or an unsigned encoding.

## §3 The read (U1)

**Where and what**
- `packages/spine/criteria/people.py`: `memberships_believed_at(cur, *, tenant_id, card_id, entities, valid_at, known_at) -> tuple[MembershipBelief, ...]`.
- `MembershipBelief` (frozen): `membership_id: str, member_ref, entity_ref, relation, source, valid_from, valid_to, mirrored_at, recorded_at`.
- **D12 stands:** the row as the database held it at K; no retraction field is returned.

**The docstring's first physical line** (the map prints it, `tools/archmap.py:117–118`):
`    """Valid at T, believed at K by recorded_at/supersession_recorded_at, not as_of.`

**The promise, in the docstring's opening lines.** An answer this read gives for K never changes afterwards through any write by the application role. A K whose answer could still change is refused, and may be asked again.

**The promise's scope** (A1–A3, told to the founder in the digest; it narrows nothing he ruled):
- a table owner or superuser can disable the trigger, truncate or rewrite, as with every at-rest guard in this repository;
- the promise rests on the server clock not stepping backwards. After a backward step, a write stamped at or before an answered K would change that answer, and the ordering CHECK refuses a lawful supersession of a row recorded after the step's target;
- retention, when it is built, deletes superseded rows (`ARCHITECTURE.md:1816–1817`) and will change answers for past K. That collision goes to the founder with the retention unit.

**`known_at` in one sentence.** K selects exactly the rows whose `recorded_at` — the database clock, read in the writing statement after its locks — is at or before K, and whose `supersession_recorded_at` is empty or later than K.

**Guards, in order**
1. `valid_at` and `known_at` timezone-aware, else `TypeError` naming the parameter and "timezone-AWARE".
2. `entities` a `str` → `TypeError` "… not one string". Empty → `ValueError` "no place …".
3. `assert_session_tenant(cur, tenant_id)` (`tenancy.py:78`).
4. `assert_active_card(cur, tenant_id, card_id)` (`people.py:223`).
5. **Statement 0**, `"SELECT clock_timestamp()"`. If K > it: `ValueError` "… later than the database clock …".
6. **Statement 1**, `"SELECT spine.earliest_belief_in_flight(%(t)s)"`, returning *f*. If *f* is not NULL and K ≥ *f*: **`ValueError`, one sentence: "the answer for this moment is not yet final: a belief recorded at or before it may still be committed; ask again"** — no table named.
7. **Statement 2**, `"SELECT min(recorded_at) FROM spine.memberships WHERE tenant_id = %(t)s"`. If NULL or K < it: `ValueError` "… nothing was recorded anywhere on this campus at or before known_at; this refusal is campus-wide, not per place …".
8. **Statement 3**, the answer (v3's text; one literal constant; named placeholders):
   `recorded_at <= K AND (supersession_recorded_at IS NULL OR supersession_recorded_at > K) AND valid_from <= T AND (valid_to IS NULL OR valid_to > T)`, over the campus and the places.

**The refusal's exact rule**
- *f* is the earliest, over the campus's open belief-writing transactions, of **each transaction's start, rounded DOWN to the whole second**.
- Every stamp a writer can still commit is at or after its transaction's start, which is at or after *f*. So refusing every K ≥ *f*, the equality included, can only be wider than needed, never narrower.
- The excess is at most the time from that transaction's start to its first stamp, plus under one second.

**Why the order of statements 0 and 1 matters.** The clock is read before `pg_locks`. A writer that statement 1 cannot see took its campus lock after statement 1 ran, so its stamps are later than statement 0's clock, and later than K.
- A writer that committed before statement 1 is visible to statement 3.
- This rests on PostgreSQL making a commit visible before it releases the committer's locks — my understanding. It was measured only sequentially (M2 below).

**Why a lock and not the holder's transaction start: measured** (`m_cure.out` M1).
- `pg_stat_activity.xact_start` of another role's backend is **invisible** to a NOSUPERUSER reader in 5 of the 6 role pairs I drove. It was visible only for `spine_app` reading `spine_app`.
- The campus lock was **seen by every reader in all 6 pairs**, with the earliest in flight at or before the writer's stamp.
- No other catalog read and no role dependence. The pairs drove readers `spine_app` and `fictional_reader` against writers `postgres`, `spine_app` and `fictional_writer`, all readers NOSUPERUSER NOBYPASSRLS.

**The cure, measured** (M2; reader `spine_app`, writer `fictional_writer`, another role)
- Writer open: stamp `…50.177157`, `xact_start` `…50.173401`, *f* `…50+00`, so *f* ≤ `xact_start` ≤ stamp.
- K = stamp + 1 s → REFUSED "not yet final".
- K = before the writer's start − 1 s → 0 rows.
- Writer committed: the same K → 1 row; the earlier K → 0 (**unchanged**).
- A read without the refusal would have said 0 and then 1.
- M6: another campus's question is not refused by this campus's writer.
- M4: a second writer of the same campus on a different key landed in 0.003 s. The shared lock never makes one wait.

**What it costs a caller**
- A question about "now" is refused while any belief-writing transaction of that campus is open, from its start second.
- **Nothing bounds a writer's open time today:** all three timeouts are 0 on the image, and no product writer of the mirror exists.
- **The plan asks of writers:** short transactions; a bulk feed commits in chunks; never hold a mirror transaction open across other work.
- A bound on idle-in-transaction time is a deployment setting in residual E-26's class. PR-137 records that it is the founder's deployment question. It goes on the deploy checklist; this unit does not set it.

**`ponytail:`**
- One `pg_locks` scan per read, taking every lock partition briefly. Acceptable for a library read.
- The not-final refusal is a plain `ValueError` with its fixed sentence (D6).

**The docstring also states**
- An empty tuple means no belief about these places, valid at T, was recorded as held at K — never that nobody was there.
- Refusal (b) is campus-wide; every K before the migration is refused by it.
- Places match exactly, and a case-skewed ref is not reported (`people.py:426–433` is not carried).
- **The capability it adds:** application code, under any active card of the campus, can read beliefs about who was at a place as the database held them at a past K, including beliefs later retracted, with their validity bounds and recording time. It is inside §5.5's letter; the founder is told.
- The graph and closed cards are out.

**Asked at a sealed assessment's own moment**
- The call: `memberships_believed_at(…, card_id=<snapshot.card_id>, known_at=<impact_snapshots.created_at>, entities=<places>, valid_at=<T>)`. The places and T are not sealed: `people.py:1059–1063`, `draft.py:251–257`.
- **Under the cure** it answers only when no belief writer that started at or before K_seal (second grain) is still open, and that answer is final.
- It **equals what the assessment used in W1's sequential, open-ended fixture** — not "if and only if". In general equality also needs (A5):
  1. no belief writer open across the assessment's read. The door showed the hazard is this same gap: a writer open at the read, stamped before K_seal and committing after, is in the final answer and was not in the assessment;
  2. every row valid anywhere in the unsealed window `[now−1d, now+7d]` (`draft.py:258–259`) valid at the chosen T;
  3. no retention deletion since;
  4. no outer transaction around `assess_and_draft`. The door read the product callers at `worker.py:664` and `:1065`; that reading is not exhaustive.

**The tenancy guards** (`lints.out`)
- Tooth two finds nothing unscoped in the four planned statements; a deliberately unscoped control is flagged.
- No string holds `spine.current_tenant()`.
- Tooth one is satisfied module-wide already, which is why W4(b) exists.

## §4 The constraint (U2) — its first act is already answered

**The migration**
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
VALUES ('<NNNN>', '(computed by the apply harness at apply time)');
COMMIT;
```
- It sits beside pgcrypto's precedent (`0092:38`).
- It ranges over **valid time among rows live now**. Belief time is kept non-overlapping by §2's lock-then-clock.

**Measured by the door** (`phaseC.py/.out`, on the real table with 0051's and U1's triggers)
- Supersede-then-insert in **one** transaction **lands**, the correction recorded 755 µs after the retraction.
- Insert-then-supersede is refused `23P01 memberships_one_live_window_per_source`.
- An identical row meets `23505` first.
- `extversion` 1.8.
- **`DEFERRABLE` is not needed.**

**Measured by me.** U2's draft applied after U1 v4: rc 0 in 162 ms (`apply_time.out`).

**Not measured:** RDS; concurrent exclusion waits beyond W6's construction; a populated table.

U2-B's first act is therefore only to re-run `phaseC`'s C1–C3 on its own worker container against the final text and capture the output.

## §5 The witnesses, red first

**Placement:** all in `packages/spine/tests/test_criteria_people.py::WhatWasTrueAtT`, above `if __name__` (`:688`). Shard 4, zero re-deal (`shards-8e9a12da.out`).

**Imports:** `from packages.spine.criteria import people`; `from packages.spine.tests import test_living_loop as living`.

**Fixture names are written explicitly (A3):** `living.NOW` (2026-08-12 14:00Z, `test_living_loop.py:107`) — never the module's `NOW` (`test_criteria_people.py:25`) — and `living.T1`, `living.HALL`, `living.ANNEX`, `living.WREN`, `living.OKAFOR`, `living.NADIA`, `living.TAM`.

**`setUpClass`** (A2)
- `db_util.start_db()`;
- `living.prepare_living_campus(cls)` (`:404`; superuser autocommit `cls.conn`, session T1, `:420–422`);
- the T2 tenant (`test_criteria_people.py:52–55`);
- T1's live card, `INSERT INTO spine.cards (tenant_id, base) VALUES (living.T1,'triaged')` (`:50–51`), for W2–W5 and W8.
- No witness reads another's state or depends on method order.
- W6–W8 write only at places W1 never asks about.

**Helpers** (A1, A8)
- `_fn()`:
  ```python
  fn = getattr(people, "memberships_believed_at", None)
  self.assertTrue(callable(fn), "no belief-time read: people.memberships_believed_at does not exist")
  return fn
  ```
  It is fetched before any `assertRaises`, and before **any** read of `recorded_at`/`supersession_recorded_at`.
- `_ask(label, **kw)`: an unexpected `ValueError`/`TypeError` becomes `self.fail(…)`.
- `_write(sql, params, conn=None)`: any `psycopg.Error` becomes `self.fail(f"history write refused: {e.sqlstate} {e.diag.constraint_name}")`. DETAIL is never printed; it names member and place (`probe.out:50`).
- Tuples are compared sorted in Python on both sides with `key=lambda t: tuple((v is None, v) for v in t)` (A15).

**The real-time idiom** (once, in full)
```python
row = self._write(
    "INSERT INTO spine.memberships (tenant_id, member_ref, entity_ref, relation, "
    "valid_from, valid_to, source, as_of, mirrored_at) "
    "VALUES (%s,%s,%s,'residence',%s,NULL,'sis.housing',%s,%s) "
    "RETURNING membership_id::text, recorded_at",
    (living.T1, "loop-late", living.HALL, living.NOW - timedelta(days=10),
     living.NOW - timedelta(hours=1), living.NOW))
late_id, late_recorded = row
with self.conn.transaction():                       # supersede FIRST, then insert
    (tam_retracted,) = self._write(
        "UPDATE spine.memberships SET superseded_at = %s WHERE tenant_id = %s "
        "AND member_ref = %s AND entity_ref = %s AND superseded_at IS NULL "
        "RETURNING supersession_recorded_at",
        (living.NOW + timedelta(hours=1), living.T1, living.TAM, living.HALL))
    tam_corr_id, tam_corr_recorded = self._write("INSERT … RETURNING membership_id::text, recorded_at", (…))
```
Rows written by the bound fixture are read back by `SELECT … recorded_at`, after `_fn()`.

---

**W1** — `test_criteria_people.WhatWasTrueAtT.test_a_SEALED_ASSESSMENT_is_answered_at_its_OWN_MOMENT_and_later_beliefs_by_their_DATABASE_STAMPS`

An integration witness with an end-to-end prologue. Not an E\* candidate.

- **Failure mode:** an answer disagrees with the recorded stamps, or with the sealed assessment.
- **Construction:**
  - ① The report (`_report`).
  - T2 `loop-wren`@HALL, written through `_write` **before** the beat, so it is recorded before K_seal and valid at `living.NOW`.
  - ② One `_beat()`: `errors == {}` and one draft (journey 1's shape, `:476–477`). Read the one snapshot's `created_at` (K_seal) and its `reason_refs ∩ T1 membership ids`, which excludes declared reasons (`people.py:583`).
  - `_fn()`. Read back the fixture's and T2's `recorded_at`.
  - ③ In order, each write through `_write` with RETURNING:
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
- **First red:**
  - U1: `_fn()`'s FAIL, after ①, the T2 write and ② — predicted, not run.
  - U2: "ExclusionViolation not raised" — predicted.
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
  | refusal (b) `<` → `<=` | not here: W3's control |

  | U2 σ | red at |
  |---|---|
  | drop the constraint | ⑤ |
  | drop its `WHERE` | ③ tam |
  | `'[]'` | ③ term |
  | drop `relation` / `source` / `entity_ref` from the key | ③ |
  | drop `tenant_id` from the key | the T2 write |

  **Dropping `member_ref` is not made a FAIL here:** E\* journeys 1 and 2 refuse this sabotage in their own `setUpClass` (`test_journey_1_member_reports.py:280–287`; `test_journey_2_operator_accepts.py:284–291`).

**W2** — `…test_a_KNOWN_AT_the_database_has_not_reached_is_REFUSED`
- **Failure mode:** a belief is claimed at a time that has not come.
- **Case:** K = `datetime.now(UTC)+1 day` → "database clock".
- **Positive control:** K = the fixture's last `recorded_at`, read after `_fn()`, answers.
- **First red:** `_fn()`.
- **σ:** delete the branch.

**W3** — `…test_an_answer_that_could_only_be_EMPTY_is_REFUSED_never_NOBODY`
- **Cases:**
  - (a) K = the campus minimum `recorded_at` (read after `_fn()`) − 1 µs → "campus-wide";
  - (b) `entities=[]` → "no place";
  - (c) `entities=living.HALL` → "not one string".
- **Positive control:** K = the minimum answers, so `<` → `<=` bites.
- **σ:** each refusal deleted.

**W4** — `…test_the_read_happens_only_for_THIS_campus_SESSION_and_ITS_ACTIVE_card` (a security refusal; carve-out)
- **(a) The card:** a T2 card, an unknown uuid, a non-uuid string and a terminal T1 card (`:296–306`) → `ValueError`.
- **(b) The session (B1 of round 1):** session unset → "no tenant context" (`tenancy.py:104`); session T2 → "different campus" (`:118–119`); restored, the same call answers.
- **σ:** delete `assert_active_card` / `assert_session_tenant`.
  - (b) bites because on the superuser connection nothing else refuses (`people.py:248–249`; tooth one is module-wide, `test_tenancy_guard.py:581–582`).

**W5** — `…test_a_NAIVE_instant_is_REFUSED_by_the_guard_not_by_arithmetic`
- **Cases:** (a) a naive `valid_at` → "timezone-AWARE" and "valid_at"; (b) a naive `known_at` → "known_at", which bites by message identity.
- **Positive control:** the aware pair answers.
- **σ:** delete the timezone check.

**W6** — `…test_a_BELIEF_waiting_on_another_is_STAMPED_AFTER_it_never_before` (E-27's class)
- **Construction** (re-measured under v4, `m_w6w7.out`):
  - R [N−30d, N+30d) at `space-race-hall`;
  - B opens (`SELECT 1`);
  - A records R_new [N+60d, N+90d);
  - a thread runs B's insert of R2 [N−10d, N+30d), keeping errors in a box;
  - poll (A9) `locktype='advisory' AND objsubid=2 AND NOT granted AND classid = (hashtext('spine.memberships')::bigint & 4294967295)::oid` for B's pid, 0.05 s steps up to 5 s — "B never waited on the belief lock" otherwise;
  - A supersedes R and commits;
  - join (10 s); **assert the thread ended and the box holds a row** (A9);
  - B commits;
  - assert R2's `recorded_at` ≥ R's retraction.
- Measured under v4: waited True; thread ended; row present; ordering True.
- **σ:** clock before the lock; `transaction_timestamp()`; no lock.
- **First red:** 42703 through `_write`.

**W7** — `…test_a_WRITER_cannot_PLANT_or_MOVE_a_database_belief_stamp`
- **Cases** at `space-plant-hall`:
  - (a) planted INSERT → `recorded_at` ≥ the clock read before; retraction NULL;
  - (b) UPDATE of either stamp on a live row → unchanged;
  - (c) supersede, planting `supersession_recorded_at` → stamped ≥ the clock before, **and the returned `superseded_at` equals the value written**;
  - (d) born-superseded → `recorded_at == supersession_recorded_at`, **and `superseded_at` as written** (A4; measured True for both, `m_w6w7.out`).
- **σ:** each branch not overwriting or restoring; the trigger overwriting `NEW.superseded_at` (now reddens at (c) and (d)).
- **First red:** 42703.

**W8 (new)** — `…test_an_answer_that_could_still_CHANGE_is_REFUSED_and_every_answer_given_is_FINAL`
- **Failure mode:** an answer given at K changes when a transaction that stamped at or before K commits.
- **Construction** (M2's measured sequence):
  - `_fn()`.
  - `before` = the clock.
  - Writer W: its own `psycopg.connect(db_util.DSN)`, `postgres`, non-autocommit, session T1. It inserts `loop-final`@`space-final-hall` through `_write(conn=W)`, RETURNING the stamp s, and stays open.
  - The **reader** is a second connection with `SET ROLE spine_app` (the incumbent idiom, `test_ledger_as_recorded.py:171–187`) and session T1, so the read runs as the NOSUPERUSER, NOBYPASSRLS application role, a role other than the writer's.
  - **Observe W open:** poll `pg_locks` for W's pid holding a granted `ShareLock` of class `spine.belief_writers_key(living.T1)`, up to 5 s. Otherwise FAIL "the writer was never observed open". The witness cannot pass without it.
  - K = s → REFUSED, "not yet final".
  - K = `SELECT spine.earliest_belief_in_flight(T1)` exactly → REFUSED (the equality edge).
  - K0 = `before` − 1 s → answers A0, without the row.
  - W commits.
  - K = s → answers **with** the row. K0 → equals A0, unchanged.
- **σ:**
  - the not-final refusal removed → the first K = s answers, a FAIL;
  - `>` for `>=` → the edge K answers;
  - the trigger not taking the campus lock → the observation poll fails;
  - a grain rounding up → K = s answers (unless W started on an exact second);
  - statements 0 and 1 swapped → **not witnessed**: a timing race.
- **First red:** `_fn()`.
- **Cleanup:** `finally` rolls back and closes W.

**Finite.** No skip, no clock override (the beat's `now=living.NOW` is its domain input), no trigger disablement. Real waits only:
- `db_util`'s bounded start (600 s, 60 × 1 s, then 2 s);
- W6's 5 s poll and 10 s join;
- W8's 5 s poll.

**`test_schema_immutability`'s ALWAYS census** (`:403–440`) refuses a dropped `ENABLE ALWAYS`, and so does `test_migrations`' anchor (A10).

## §6 The generative harness's basis (G-A9-b, later)

The reference model is built from what the harness wrote and what the database returned for it, and from nothing else:
- each row's key and validity as written;
- each `recorded_at`/`supersession_recorded_at` **read back by RETURNING** from real serial writes (live, born-superseded, supersede, supersede-then-insert in one transaction, and a refused overlap under U2).

It computes answers by §3's predicate under D12, never by calling the read.
- Query K's come from the returned stamps and between them.
- It predicts four refusals:
  - K beyond the clock;
  - K below the campus's first recording;
  - **K at or after an in-flight writer's start second**, if the harness ever holds a writer open;
  - 23P01 on a live same-key half-open overlap.

A serial harness stays outside commit-time effects only because of the not-final refusal, and it must say so. The floor's shapes and domains are not named in `MERGED_FLOORS_PROPOSAL.md:61`.

## §7 What the build changes

**U1 — the read on the stamped columns** (migration-bearing; D1: its build after the ride-back's integration)
- **U1-W (witness maker):** `test_criteria_people.py` only — the class, the helpers, W1 ①–④, W2–W8.
  - **Done** = the unbuilt run, every new test a **FAIL**, **zero ERRORs** in the whole module (the 23 incumbent tests included).
- **U1-B (build maker):**
  - the migration (§1, `u1_v4b.sql` plus comments);
  - `people.py`: `MembershipBelief` plus `memberships_believed_at`, with no existing function changed;
  - `test_migrations.py`: the ALWAYS anchor re-measured, with dated lines in its docstring and `_WEAKENING` note;
  - `test_memberships.py`: the pin gains two names;
  - `ARCHITECTURE_MAP.md`, regenerated.
  - It never edits the witnesses.
  - **Done** =
    - the witnesses green;
    - every σ of §5 as a one-hunk FAIL;
    - green runs of `test_criteria_people`, `test_memberships`, `test_migrations`, `test_schema_immutability`, `test_tenancy_guard`, `test_rls_probe`, `test_tenant_coherence`, `test_access_matrix`, `test_archmap`, `test_suite_integrity`, `test_confession`, `test_living_candidate`, `test_reassess_identity`, `test_migration_release`;
    - db-apply green in the orchestrator's oracle;
    - walls before and after;
    - the 14-file diff empty.
- **Doors:** an ordinary door over the pair, plus the bypass-question door over the pin and anchor edits (D2).

**U2 — the extension and the constraint** (built after U1, in the queue's turn)
- **U2-W:** appends ⑤ only.
- **U2-B:** re-runs `phaseC` C1–C3 on its container, then writes the migration and the map.
  - No anchor moves.
  - **Done** as in v3, plus `phaseC`'s capture.

## §8 Bound and sealed files

**Bound files.** None of the fourteen bound by `tools/stranger_sources.json` changes.
- The four that write the mirror name no new column: `test_living_loop.py:452–460`, journey 1 `:280–287`, journey 2 `:284–291`, `test_third_party_verifier.py:156`.
- `test_living_loop.py` is imported read-only.
- So no re-binding under ruling 123.

**Sealed files.** None is on any list.

## §9 Runtime

**Test time: shard 4 only.** Projected **+16 to +33 s** (553.0 s at the last oracle).
- Floor: `test_memberships` 15.51 s, plus W6/W8's sub-second waits.
- Ceiling: `test_living_loop` 25.05 s, plus W6's and W8's 5 s poll bounds, plus about 1 s for W7.
- Both from `testing-inventory-INV-4507.md:91`, `:93`, measured at `cc207fd5`.
- Provisional.
- Shards 1 and 6 gain no test time.

**Apply cost per `start_db`** (one `docker exec -i psql` per file)

| | U1 | U2 |
|---|---|---|
| mine (`apply_time.out`) | 67 ms against a 58–73 ms round-trip baseline, ≈0–9 ms of work | 162 ms |
| the door's (`phaseE.out`, v3) | 68 ms against 61–63 ms | 305 ms |

- `start_db` call sites per shard (door's AST count, not invocations): 31 / 24 / 21 / 20 / 19 / 37.
- Added per shard ≈ 0.07 s/site for U1 and 0.16–0.31 s/site for U2:
  - shard 1: ≈2.1 s + 5.0–9.6 s;
  - shard 6: ≈2.6 s + 6.0–11.5 s.
- Against 904.1 / 1,214.5 s, every shard stays far under the sealed 1,800 s.
- Docker Desktop on aarch64 is not CI. Provisional.

## §10 For the founder

Only this remains his after rulings 132 and 133: the verify line in his runbook (`sheets/DEPLOY_RUNBOOK.md` §IV-A step 3, which only he edits; quoted at `infra/README.md:71–73`), beside "`pgcrypto` extension present":

> · `btree_gist` extension present (`SELECT extname FROM pg_extension WHERE extname IN ('pgcrypto','btree_gist') ORDER BY 1` returns both)

Ruling 133's pre-Gate-A check is a query at that sitting: `SELECT name, trusted FROM pg_available_extension_versions WHERE name = 'btree_gist'` returns a row with `trusted = t`.

**Not new questions for him:**
- The idle-in-transaction bound is already his, under E-26 (PR-137).
- A1–A3 reach his digest as the promise's scope.
- Retention's collision goes to him with the retention unit.
- Under D5's second option the backfill would need a migrating role that bypasses RLS — Q8's territory. The first option needs nothing from him.

## Decisions for the orchestrator

- **D5 (new) — the backfill.**
  - First: the no-UPDATE variant — measured to apply as `postgres` and as a NOSUPERUSER NOBYPASSRLS owner under FORCE RLS with the release runner's empty tenant GUC.
  - Second: the decided UPDATE sequence, plus a deployment requirement that the migrating role be superuser or BYPASSRLS. It is measured REFUSED in the second shape.
  - The variant costs a table rewrite at upgrade.
- **D6 (new) — the not-final refusal's type.**
  - First: `ValueError` with the fixed sentence (the house style).
  - Second: a `ValueError` subclass, so callers retry without parsing text.
- **D1–D3 stand. D4 is recorded as belts** (§1).

## What changed since v3

- **B1 cured as decided:** the read refuses a K that is not yet final (§3), through a per-campus shared advisory lock whose second key is the writer's transaction-start second (§1, §2).
  - Measured: cross-role visibility, refusal and finality, isolation, no waits, lock counts and the grain.
  - v3's "only `track_commit_timestamp` could close it" is withdrawn.
  - W8 added.
- **A1–A3:** the promise's scope is in the docstring (§3).
- **A4:** W7(c)(d) return `superseded_at`.
- **A5:** "equal in W1's sequential, open-ended fixture", with four conditions (§3).
- **A6:** the same-key deadlock tied to "supersede first"; the key-space sentence corrected (§2).
- **A7:** "cannot be backfilled honestly" struck; the backfill claim and the campus-wide refusal are stated.
  - The decided sequence is re-measured and **differs** under a non-bypass owner.
  - The variant is carried (§1, D5).
- **A8:** every stamp read comes after `_fn()` (§5).
- **A9:** W6's poll is filtered, and its thread and box are asserted.
- **A10:** RLS unmoved (63 or 64); `test_schema_immutability` named.
- **A11:** §9 and the list below carry the measured facts.
- **D4 corrected:** the CHECKs are belts.
- **U2's first act answered** (`phaseC`).

## Could not verify

- **Predicted, not run:**
  - every first red and σ outcome of the witnesses as written;
  - one beat drafting once;
  - one snapshot per card;
  - q1 equalling the snapshot's refs;
  - W8's grain-rounds-up σ, when the writer starts on an exact second;
  - the reader's statements 0 and 1 swapped (a race, not witnessed).
- **Understood, measured only sequentially:** that PostgreSQL makes a commit visible before it releases the committer's locks.
- **Now measured, by the door:** name-order firing, the tuple lock before the trigger, the STABLE fast default without a rewrite (the door's sequence), CHECK validation unfiltered by RLS, and one-transaction supersede-then-insert under EXCLUDE.
- **Now measured, by me:**
  - the backfill under both roles;
  - the NOSUPERUSER visibility of `pg_locks` and the invisibility of another role's `xact_start`;
  - the cure;
  - the lock counts;
  - the grain's range.
- **Not measured:**
  - the variant's rewrite cost on a populated table;
  - RDS support;
  - the deploy role's privileges (Q8);
  - CI apply times.
- **Readings, not runs:**
  - the absence of live same-key overlaps across the 60 fixture sites;
  - interleaved uncommitted same-key writers in incumbent tests (only `test_living_candidate` was read);
  - that no outer transaction wraps `assess_and_draft` (two callers read).
- **Not checked:** in-flight units beyond the integrated SMS unit.
- **Not named in the lawful basis:** the floor's shapes and domains.

## Closure

PLAN-V4 is complete and stands on its own.
- Belief time rests on two database-stamped columns, stamped after a per-key lock.
- Every open belief writer is visible to any reader through one shared campus lock.
- The read refuses any K whose answer could still change, so every answer it gives is final for the application role. This was measured across roles on the suite's image.
- The backfill carried is the one measured to apply under a non-bypass owner (D5).
- Eight witnesses are named by id, each with its first red and sabotage.
- U2's first act is answered by measurement.
- No bound or sealed file changes.
- Nothing is new for the founder beyond the runbook line.
- My container is removed.
