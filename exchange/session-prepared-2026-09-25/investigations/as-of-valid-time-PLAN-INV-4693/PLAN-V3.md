*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

*Saved by the orchestrator from investigator 4693's own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 3 of 3 in that transcript.*

# PLAN-V3 — the as-of read on database-stamped belief time, and the 23P01 constraint (INVESTIGATOR 4693; rulings 132 and 133)

## Basis

**The product tip: W2** (`~/.codex/worktrees/platform-landing/Libration AI Platform`)
- HEAD `8e9a12daa1a1e827421a13e04ec698b807828b31`, tree `1599948a…`, clean, **152** commits ahead of `origin/main` (`ac26388c`).
- It moved twice during this run:
  - `0425c9f9 → 99b3b45b` touched `tools/stranger_sources.json` (ruling 123's re-binding).
  - `99b3b45b → 8e9a12da` integrated the SMS distress unit: `710a5c1b`, `aee161c7`, `1c49eeeb`, `8e9a12da`.
- `git diff --name-status 0425c9f9 HEAD` shows exactly four files, all `M`: `test_governed_handoff.py`, `test_overlay_release.py`, `triage/handoff.py`, `tools/stranger_sources.json`.
- **None of this plan's files is touched**, and no module is added. A second diff of `99b3b45b..HEAD` over this plan's paths printed nothing.
- Every anchor below was re-read with `grep -n`/`sed -n` at `0425c9f9`, in files the later commits do not touch.
- **Shards**, recomputed read-only with `partition(discover(),6)`: 153 modules, 26/26/26/25/25/25; `test_criteria_people` in 4, `test_memberships` in 6.

**The records checkout: C**
- Read at `d92b4a23`: rulings 122–125, 132, 133, 142 and 146 (`exchange/RULINGS_2026-09-30.md:9–32`, `:75–86`, `:141–147`, `:166–173`) and PR-138, PR-139.
- It is now at `128b05cd` (append-only).

**Also read whole**
- Door 4701's re-check (`…/scratchpad/4701/RECHECK-REPORT.md`).
- The probe (`C/exchange/session-prepared-2026-09-25/btree-gist-measure-20260930/probe.sql`, `probe.out`).
- E-27's measurement report (`…/investigations/governed-E27-false-clock-MEASUREMENT-4703/REPORT.md`, head).

**How I worked**
- Effort as defined: extra-high, pinned; the founder asked for high.
- Read-only. No `cd`. No container, no database test, nothing edited.
- Scratch: `…/scratchpad/4693/stamp_sites.py`.
- No command was refused by the harness.

## §0 What exists, as far as this plan now depends on it

**The mirror** (unchanged since v2)
- Columns: `valid_from`/`valid_to`, `as_of`, `mirrored_at DEFAULT now()` (`0050:91–95`), `superseded_at` (`0051:77–78`).
- Natural key, not partial: `UNIQUE (tenant_id, member_ref, entity_ref, relation, valid_from, source)` (`0051:71–74`).
- One user trigger: `memberships_are_beliefs_not_scratch`, `BEFORE INSERT OR UPDATE OR DELETE`, ENABLE ALWAYS (`0051:128–132`).
  - It refuses DELETE, a re-opened supersession, and any rewrite of the ten listed columns (`0051:91–123`).
- `git grep -i 'ON spine\.memberships'` over `db/migrations` finds no other trigger.
- The writer's clocks are writer-supplied (`0051:35–36`).

**Fixture writers**
- **48** test files write the mirror, in 60 insert sites.
  - Command: `git grep -l -i -P 'INTO\s+(spine\.memberships|\{table\}|\{TABLE\})' -- packages/spine/tests | grep -v test_assignment.py | wc -l` → 48.
- **59** of the 60 sites stamp `mirrored_at` themselves (`python3 …/4693/stamp_sites.py`).
  - The 60th is `test_rls_probe.py:130`, which fills only NOT NULL columns without a default (`:118–131`).
- **4** sites stamp `superseded_at` by UPDATE: `test_confession.py:2875`, `test_living_candidate.py:215`, `test_memberships.py:382`, `test_reassess_identity.py:90`.
- The mirror has no product writer; the only non-test hit is `REHEARSAL.md:173`.

**How the sealed store stamps its own time**
- `spine.events.recorded_at timestamptz NOT NULL DEFAULT now()` (`0002:121`).
- The fold never supplies it (`store/fold.py:458–464`).
- The fold's transaction opens at `:229`, **before** its `chain_state … FOR UPDATE` lock at `:234–236`.
- So the event stamp is the transaction's start, read before the fold's lock wait.
- `impact_snapshots.created_at` is likewise `DEFAULT now()` (`0006:143`).
  - It is written by `criteria/people.py::seal_assessment:950` inside its own transaction (`:1190`, INSERT at `:1200–1215`).
  - That seal runs after `resolve_people`'s read (`notify/draft.py:260`).

**The readers, the column pin and the grants**
- Readers of the mirror: `criteria/people.py`, plus four others:
  - `notify/confession.py:158–165` and `:1553`;
  - `notify/send.py:468–486`;
  - `notify/reassess.py:135`;
  - `notify/restore_reach.py:637`.
- **Column pin** (`test_memberships.py:311–322`): it lists the eleven columns whole, in order.
- **Grants**: `spine_app` holds table-level `SELECT, INSERT, UPDATE ON ALL TABLES IN SCHEMA spine` (`0116:50`), so new columns are covered.

**What the probe measured on the suite's image** (`probe.out`)
- PostgreSQL 18.6 (`:4`).
- `btree_gist` 1.2–1.8 offered, `trusted t`, as `pgcrypto` is (`:10–18`).
- `WITHOUT OVERLAPS` over text needs it (`:22`). With it, `WITHOUT OVERLAPS` can take neither an expression nor a `WHERE`, nor appear in a unique index (`:30`, `:34`, `:38`).
- The partial EXCLUDE of this plan's shape:
  - refuses a live overlap as 23P01 (`probe.sql:26` → `:49–54`);
  - lets an identical row hit 23505 first (`probe.sql:28` → `:55–60`);
  - admits a different source (`:62`), a correction over a superseded window (`:64–65`) and adjacent terms (`:67–68`).
- The extension brings 0 SECURITY DEFINER functions (`:77`).
- A NOSUPERUSER database owner created it (`:83–87`).

**What the probe did not measure**
- It ran on a replica table in `public`, without 0051's trigger, RLS or FK.
- Its supersession and correction ran as two autocommit statements (`probe.sql:32–33`).
- Supersede-then-insert in **one** transaction under the constraint is **unmeasured** (§4).
- So are a generated-column `WITHOUT OVERLAPS` variant, concurrent exclusion waits, and RDS.

## §1 The two columns (U1's migration)

**On `spine.memberships` only.**
- `member_contacts` (`0069:31–33`) and `channel_suppressions` (`0081:38–39`) carry the same writer-stamp shape. No read here touches them, so they are not stamped (YAGNI; named).

**The columns**
- `recorded_at timestamptz NOT NULL`: when the database recorded the belief.
- `supersession_recorded_at timestamptz` (nullable): when the database recorded its retraction.
- Canon's own word for system time is `recorded_at` (`ARCHITECTURE.md:1801–1802`).
- The source's `mirrored_at`/`superseded_at` stay untouched, as the source's claim (ruling 132).

**The migration.** Its number is taken at landing (SR-3); `<NNNN>` below.

```sql
BEGIN;
ALTER TABLE spine.memberships
    ADD COLUMN recorded_at timestamptz NOT NULL DEFAULT transaction_timestamp(),
    ADD COLUMN supersession_recorded_at timestamptz;
ALTER TABLE spine.memberships ALTER COLUMN recorded_at DROP DEFAULT;
ALTER TABLE spine.memberships
    ADD CONSTRAINT memberships_retraction_is_recorded_with_it
        CHECK ((superseded_at IS NULL) = (supersession_recorded_at IS NULL)),
    ADD CONSTRAINT memberships_retraction_follows_the_recording
        CHECK (supersession_recorded_at IS NULL OR supersession_recorded_at >= recorded_at);
CREATE FUNCTION spine.a_belief_is_stamped_by_the_database()
RETURNS trigger LANGUAGE plpgsql AS $$
DECLARE moment timestamptz;
BEGIN
    IF TG_OP = 'INSERT' OR (OLD.superseded_at IS NULL AND NEW.superseded_at IS NOT NULL) THEN
        -- the per-key lock FIRST, the clock AFTER it (residual E-27's lesson)
        PERFORM pg_advisory_xact_lock(hashtext('spine.memberships'),
            hashtext(concat_ws(chr(31), NEW.tenant_id::text, NEW.member_ref,
                               NEW.entity_ref, NEW.relation, NEW.source)));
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

**The trigger overwrites everything a writer supplies.**
- On INSERT, both stamps come from `moment`.
- On UPDATE, `recorded_at` keeps OLD. `supersession_recorded_at` is stamped only at the one lawful transition (live → superseded) and otherwise keeps OLD.
- 0051 already refuses re-opening and rewrites of its listed columns (`0051:107–123`). So nothing can move a stamp once it is written.
- A born-superseded insert gets `recorded_at = supersession_recorded_at`: a belief never held.

**Ordering against 0051's trigger.** PostgreSQL fires row triggers of one event in name order (its documented rule; not measured here).
- `memberships_are_beliefs_not_scratch` sorts before `memberships_belief_is_stamped_by_the_database`.
- So 0051's refusals run first, and a refused write takes no lock and reads no clock.

**Home of the trigger.** A **new ALWAYS trigger** (A9's first home), chosen.
- *Cost:* the stripped `ENABLE ALWAYS TRIGGER` anchor moves by +1 (`test_migrations.py:1716`, 104 → 105).
  - If the ride-back's migration lands first it moves to 106 (+2, ride-back plan v2:412), and this unit's to 107.
  - The test itself orders the re-measure "here AND in the docstring above (and in `_WEAKENING`'s note)".
  - Precedent: PR-107/PR-111, "verification-instrument maintenance", with a distinct door reviewing the arithmetic.
- *The other home* is `CREATE OR REPLACE FUNCTION spine.a_mirrored_belief_is_not_rewritten()`.
  - That is L6-enumerated (`test_migrations.py:1321–1379`), needing an `ALLOWED_WEAKENINGS` entry plus a `named=` re-witness in `db/apply_harness.py`, an instrument, under ruling 64's ceremony.
  - And it restates 0051's whole audited body, where a silent weakening can hide.
- *Reason for the choice:* one re-measured number beats re-issuing the mirror's guard.

**No L6 spelling in the migration's code.**
- None of `CREATE FUNCTION`, `CREATE TRIGGER`, `ADD COLUMN`, `DROP DEFAULT` or `ADD CONSTRAINT … CHECK` matches `_WEAKENING`.
- The COMMENT literals must avoid its words (`GRANT `, `DROP …`, `ALTER … TYPE`), and email/phone shapes (`:1937`).

**Incumbent rows and backfill.** Every present shape is empty at migration time: tests migrate a fresh container (`db_util.py:74–78`), and Gate A has never been applied (`infra/rds.tf:2`).
- The rule for any non-empty table:
  - **live rows** take `recorded_at` = the migration's transaction time, through the non-volatile fast default, with no UPDATE and no trigger fired;
  - that stamp claims only that **the database vouches for the belief from the migration onward**, never when the source mirrored it or when the belief began.
- **Already-superseded rows cannot be backfilled honestly.**
  - An UPDATE would be refused by 0051's own trigger (`:107–109`).
  - So `memberships_retraction_is_recorded_with_it` fails the migration loudly on such a table.
  - It is validated at `ALTER TABLE`; my understanding is that validation is not filtered by RLS (not measured).
- The default is then dropped, so a missing trigger fails on NOT NULL rather than silently stamping.

**The 48 fixture files: none of their writes changes.**
- No fixture names the new columns; the trigger stamps them.
- The one file among the 48 that changes is `test_memberships.py`: its column pin gains the two names (`:313–316`), not a write.
- `test_rls_probe`'s FILL covers `timestamp with time zone` (`:113–116`). It drops only `c`/`f` constraints (`:172–175`) and never picks a new column as `update[0]`, which is `tenant_id` or the lowest attnum (`:151–157`).

**The two CHECKs have no witness, and why.**
- The pairing CHECK is reachable only at migration time over a pre-existing superseded row, or with the trigger disabled.
- The ordering CHECK is reachable only by a real clock stepping back between recording and retraction.
- Witnessing either needs a corpus-prefix apply (`test_migration_release`, shard 1, where no time is to be added) or a clock override, which is forbidden.
- Named as belts.

## §2 The clock

**Choice:** `clock_timestamp()`, read inside the BEFORE-row trigger **after** it takes a transaction-scoped advisory lock on the belief's five-part key. The lock is `pg_advisory_xact_lock(hashtext('spine.memberships'), hashtext(<key>))`, following the `damper.py:784` idiom, in the two-int key space.

**Why not match `spine.events`.** Its `now()` is the transaction's start, read before its lock (§0).
- For beliefs that is wrong. A writer B whose transaction began before writer A's, but whose insert of a replacement lands only after A's committed retraction, would carry a belief time earlier than A's retraction.
- Two same-key, validity-overlapping beliefs would then both be "held" at some K: the double the constraint exists to forbid.
- `statement_timestamp()` has the same defect within a statement (read before its waits).
- This is residual E-27's class: "compared a reading taken before its wait against one committed during it" (4703 report).
- Observed and not this unit's to cure: `events.recorded_at` can run backwards along `seq` under concurrent folds of one campus.

**Same-transaction ordering.**
- Within one transaction, `clock_timestamp()` orders the writes. A retraction precedes the replacement: `c_retract ≤ c_insert`.
- A supersede-then-insert correction therefore leaves a gap of the time between its two statements, microseconds, in which no belief of that key is held.
- The read reports the stamps, and the in-test reference models them because it is built from the returned stamps. Named.

**Every lock the statement can wait on, relative to the clock read**
- **INSERT:**
  - before the read:
    - RowExclusiveLock on the table (waits only behind a migration's ACCESS EXCLUSIVE);
    - 0051's trigger (no locks);
    - the per-key advisory lock — the wait that orders beliefs of one key;
  - after the read:
    - the natural-key UNIQUE and U2's EXCLUDE can wait only on an in-progress row of the **same** five-part key, which already holds our key lock, so no wait remains;
    - the RI check on `spine.tenants` (FOR KEY SHARE) may wait on a concurrent tenant-row change; it delays commit but cannot admit a conflicting belief.
- **UPDATE (supersession):**
  - before the read:
    - the tuple lock on the row being updated (my understanding: the executor locks the tuple before BEFORE-row triggers; not measured);
    - 0051's trigger;
    - the per-key advisory lock;
  - after the read: nothing that orders beliefs. The new version has `superseded_at` set, so it is outside the partial EXCLUDE.
- **Transaction level:** every earlier statement's locks are held throughout; the clock read is never compared against anything.

**What no clock closes: commit-time visibility.**
- Stamps precede commit by the rest of the transaction. The gap widens by any post-read wait, such as the RI check.
- Only `track_commit_timestamp`, a server setting, could close it. Not proposed.

**Ceilings**
- `ponytail:` one advisory lock per distinct key per transaction.
  - A single transaction writing more distinct keys than the shared lock table holds fails with "out of shared memory". The table's size is `max_locks_per_transaction` × connections; not read from the image.
  - A future SIS batch commits in chunks.
  - Upgrade path: a per-campus lock, one per transaction. It was rejected now because it would hang any incumbent test that interleaves an uncommitted mirror write with another connection's write for the same campus. I did not audit all 48 files for that; I read `test_living_candidate.py:318–383`, which is safe under either design.
- Two concurrent multi-key writers locking keys in opposite orders can now deadlock. PostgreSQL detects it (40P01, loud).

## §3 The read (U1)

**Where and what**
- In `packages/spine/criteria/people.py`, beside the active-card guard it uses.
- `memberships_believed_at(cur, *, tenant_id, card_id, entities, valid_at, known_at) -> tuple[MembershipBelief, ...]`.
- `MembershipBelief` (frozen dataclass): `membership_id: str, member_ref, entity_ref, relation, source, valid_from, valid_to, mirrored_at, recorded_at`.
- **D12, decided (A8): the answer is the row as the database held it at K.**
  - Nothing recorded after K appears. So neither `superseded_at` nor `supersession_recorded_at` is returned: for a row held at K both were NULL at K.
  - This changes v2's row type (it drops `superseded_at` and adds `recorded_at`).
  - The in-test reference models exactly this rule.

**The docstring's first physical line** (A4; the map prints it whole, `tools/archmap.py:117–118`):
`    """Valid at T, believed at K by recorded_at/supersession_recorded_at, not as_of.`
That is 84 characters on one line; `people.py`'s longest line today is 84.

**`known_at` in one sentence a stranger can check.** K selects exactly the rows whose `recorded_at` — the database's clock, read inside the writing statement after its per-key lock — is at or before K, and whose `supersession_recorded_at` is empty or later than K.

**Guards, in v2's order**
1. `valid_at` and `known_at` timezone-aware, else `TypeError` naming the parameter and "timezone-AWARE".
2. `entities` a `str` → `TypeError` "… not one string". Empty → `ValueError` "no place …".
3. `assert_session_tenant(cur, tenant_id)` — the only belt on a superuser or BYPASSRLS connection (B1).
4. `assert_active_card(cur, tenant_id, card_id)`.
5. Statement 1, one literal constant: `"SELECT clock_timestamp(), min(recorded_at) FROM spine.memberships WHERE tenant_id = %(t)s"`.
   - K later than that clock → `ValueError` "… later than the database clock …".
   - The minimum is NULL, or K is below it → `ValueError` "… nothing was recorded anywhere on this campus at or before known_at; this refusal is campus-wide, not per place …".
6. Statement 2, one literal constant (adjacent literals):
   ```
   "SELECT membership_id, member_ref, entity_ref, relation, source, valid_from, "
   "valid_to, mirrored_at, recorded_at FROM spine.memberships "
   "WHERE tenant_id = %(t)s AND entity_ref = ANY(%(places)s) "
   "AND recorded_at <= %(known)s "
   "AND (supersession_recorded_at IS NULL OR supersession_recorded_at > %(known)s) "
   "AND valid_from <= %(valid)s AND (valid_to IS NULL OR valid_to > %(valid)s) "
   "ORDER BY entity_ref, member_ref, relation, source, valid_from, membership_id"
   ```
   Then `membership_id` goes through `str()`.

**The tenancy-guard constraints** (quoted in v2 and confirmed by 4701):
- tooth two's `_SCOPING` in the same constant (`test_tenancy_guard.py:199–210`, `:161–162`);
- no `spine.current_tenant()` (`:682–713`);
- no message naming `FROM|JOIN|UPDATE|INTO spine.` (`:212–218`);
- one named placeholder style (psycopg 3.3.4).

**The docstring states**
- An empty tuple means no belief about these places, valid at T, was recorded as held at K. It never means nobody was there.
- Refusal (b) is campus-wide.
- Places match exactly; the case-skew miss is **not reported** (`people.py:426–433` is not carried).
- **The capability it adds (A9):** application code, under any active card of the campus, can read beliefs about who was at a place **as the database held them at a past K**, including ones the campus later retracted, with their validity bounds and recording time.
- Commit-time visibility is not established.
- The graph and closed cards are out.
- Retention ages superseded rows out (`ARCHITECTURE.md:1816–1817`).

**Asked at a sealed assessment's own moment, concretely**
- The sealed record is the `spine.impact_snapshots` row that `seal_assessment:950` wrote. Its fields `created_at` (`0006:143`) and `card_id` are used.
- The call:
  ```
  memberships_believed_at(cur, tenant_id=<the snapshot's tenant>,
      card_id=<snapshot.card_id>, entities=<places>, valid_at=<T>,
      known_at=<snapshot.created_at>)
  ```
- Two inputs are not sealed and the asker supplies them:
  - the places — the snapshot and the `impact.assessed` payload carry no reached-places list (`people.py:1059–1063`);
  - `valid_at` — the window "reaches no seal" (`notify/draft.py:251–257`).
- **Exactness:**
  - `created_at` is stamped when the seal's transaction opens, after `resolve_people`'s read (`draft.py:260`, `people.py:1190`).
  - So the answer equals the assessment's read if and only if no belief was recorded, and no recording transaction was open, between that read and that seal.
  - That is true of W1's sequential history. It is not guaranteed under concurrent mirror writes (named).

## §4 The constraint (U2, built only after ruling 133 — which is given — and after the migration queue)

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

**What it ranges over.** **Valid time** among rows live now. By the pairing CHECK, `superseded_at IS NULL` ⇔ `supersession_recorded_at IS NULL`, and the measured form is kept.
- It does not range over belief time.
- Belief intervals of validity-overlapping same-key rows never overlap. That follows from this constraint at write time plus the per-key lock-then-clock (§2), and is witnessed by W6 and W1.

**What is measured and what is not** (A6)
- Measured: the six outcomes of §0.
- Unmeasured:
  - supersede-then-insert in one transaction;
  - concurrent waits;
  - behaviour on the real table with 0051's trigger and RLS;
  - RDS;
  - the apply time.

**U2-B's first act, before any edit.**
- On its own worker's container, apply the full corpus with U1's migration and this draft.
- Then run W1 ③'s tam step verbatim, supersede then insert in **one** transaction, with `\timing` on the draft's apply.
- If it refuses with 23P01, stop and report. The design would then need `DEFERRABLE INITIALLY DEFERRED`, which is his to hear of.
- Capture as evidence: `version()`, `SELECT extversion FROM pg_extension WHERE extname='btree_gist'`, and the apply time.

**The verify line** — §10.

## §5 The witnesses, red first

**Placement:** all in `packages/spine/tests/test_criteria_people.py::WhatWasTrueAtT`, appended above `if __name__` (`:688`). No new module, so no re-deal.

**Imports:** `from packages.spine.criteria import people` and `from packages.spine.tests import test_living_loop as living`.

**Every living fixture name is written explicitly (A3):**
- `living.NOW` (2026-08-12 14:00Z, `test_living_loop.py:107`) — never the module's own `NOW` (2026-08-04, `test_criteria_people.py:25`);
- `living.T1`, `living.HALL`, `living.ANNEX`, `living.WREN`, `living.OKAFOR`, `living.NADIA`, `living.TAM`.

**`setUpClass`** (A2):
- `db_util.start_db()`;
- `living.prepare_living_campus(cls)` (`:404`; superuser autocommit `cls.conn`, session T1, four residents at HALL, wren's declaration);
- the T2 tenant (`test_criteria_people.py:52–55` idiom);
- **T1's live card**, `INSERT INTO spine.cards (tenant_id, base) VALUES (living.T1,'triaged') RETURNING card_id` (`:50–51` idiom), for W2–W5.
- W1 uses its own reported card. No witness reads another's state or relies on method order.
- `_report`, `_beat` and `_understanding` are `living.LivingLoop._report/_beat/_understanding` (`:702`, `:558`, `:513`; the journey-1 idiom at `:229–231`).

**Helpers — no new product name at module or class level (A1)**
- `_fn()`:
  ```python
  fn = getattr(people, "memberships_believed_at", None)
  self.assertTrue(callable(fn), "no belief-time read: people.memberships_believed_at does not exist")
  return fn
  ```
  It is fetched before any `assertRaises`.
- `_ask(label, **kw)`: calls `_fn()(cur, **kw)`. An unexpected `ValueError`/`TypeError` becomes `self.fail(f"{label}: refused unexpectedly: {type(e).__name__}")`.
- `_write(sql, params)` turns any `psycopg.Error` into `self.fail(f"history write refused: {e.sqlstate} {e.diag.constraint_name}")`. No DETAIL is printed; 23P01's DETAIL names member and place (`probe.out:50`).
- Comparisons are on plain tuples `(member_ref, entity_ref, relation, source, valid_from, valid_to, mirrored_at, recorded_at)`, sorted in Python on both sides with `key=lambda t: tuple((v is None, v) for v in t)` (A15).

**The real-time idiom, shown once.** Belief times are never chosen; they are read back.
```python
def _write(self, sql, params):
    try:
        with self.conn.cursor() as cur:
            cur.execute(sql, params)
            return cur.fetchone() if cur.description else None
    except psycopg.Error as e:
        self.fail(f"history write refused: {e.sqlstate} {e.diag.constraint_name}")

# a belief, its time read back
late_id, late_recorded = self._write(
    "INSERT INTO spine.memberships (tenant_id, member_ref, entity_ref, relation, "
    "valid_from, valid_to, source, as_of, mirrored_at) "
    "VALUES (%s,%s,%s,'residence',%s,NULL,'sis.housing',%s,%s) "
    "RETURNING membership_id::text, recorded_at",
    (living.T1, "loop-late", living.HALL, living.NOW - timedelta(days=10),
     living.NOW - timedelta(hours=1), living.NOW))
# a correction: supersede FIRST, then insert, in ONE transaction
with self.conn.transaction():
    (tam_retracted,) = self._write(
        "UPDATE spine.memberships SET superseded_at = %s WHERE tenant_id = %s "
        "AND member_ref = %s AND entity_ref = %s AND superseded_at IS NULL "
        "RETURNING supersession_recorded_at",
        (living.NOW + timedelta(hours=1), living.T1, living.TAM, living.HALL))
    tam_corr_id, tam_corr_recorded = self._write("INSERT … RETURNING membership_id::text, recorded_at", (…))
```
- An AssertionError raised inside `conn.transaction()` rolls it back and propagates as a FAIL.
- Rows the bound fixture wrote cannot use RETURNING, so their times are read back after the fact: `SELECT membership_id::text, member_ref, recorded_at FROM spine.memberships WHERE tenant_id = %s AND entity_ref = %s`.

---

**W1** — `test_criteria_people.WhatWasTrueAtT.test_a_SEALED_ASSESSMENT_is_answered_at_its_OWN_MOMENT_and_later_beliefs_by_their_DATABASE_STAMPS`

An integration witness with an end-to-end prologue. Not an E\* candidate.

- **Failure mode:** the answer at K disagrees with the stamps the database recorded, or with what the sealed assessment used.
- **① The report:** the member POSTs `/api/reports` through `_report`.
- **The other campus's row**, through `_write`: T2 `loop-wren`@HALL, residence, sis.housing, [living.NOW−30d, ∞). It is recorded before the seal and valid at living.NOW, so the tenant sabotage bites.
- **② The beat:** one `_beat()`. Assert `errors == {}` and one draft, in journey 1's shape (`:476–477`).
  - Read the card's single `impact_snapshots` row: `created_at` = K_seal, and `inclusion_traces`.
  - Keep `reason_refs ∩ {every T1 membership_id}`, which excludes declared reasons (`people.py:583`).
  - "Single" is predicted, not run.
- **`fn = self._fn()`.** **First red for U1: here** — predicted, not run. ①, the T2 write and ② are incumbent.
- **Read back** the fixture's and T2's `recorded_at`.
- **③ The history, in this order, each write through `_write` with RETURNING:**
  1. tam superseded at living.NOW+1h (source stamp), then tam [NOW−29d, NOW−3d), in one transaction;
  2. `loop-late` [NOW−10d, ∞);
  3. `loop-term` [NOW−60d, NOW−20d);
  4. `loop-term` [NOW−20d, ∞);
  5. okafor `role`@HALL;
  6. okafor residence@HALL from `sis.registrar`;
  7. wren residence@ANNEX.
  - All carry `as_of` NOW−1h and `mirrored_at` NOW+2h (source stamps).
  - Assert the returned database stamps are non-decreasing in write order. Otherwise FAIL "the database clock moved backwards during the history".
- **④ Queries** over places `[living.HALL]`, as (valid_at, known_at):
  - q1 (NOW, K_seal)
  - q2 (NOW, K_end)
  - q3 (NOW−5d, K_end)
  - q4 (NOW−20d, K_end)
  - q5 (NOW−5d, tam_retracted)
  - q6 (NOW, late_recorded)
  - K_end is the last returned stamp.
- **Each query is compared with a pure reference** over the tuples the test wrote and read back, under §3's predicate and D12.
  - q1's ids must also equal the snapshot's membership refs.
  - Non-vacuity: the six references are pairwise distinct.
- **⑤ (U2):**
  - Insert, directly, wren@HALL [NOW−5d, ∞): `assertRaises(psycopg.errors.ExclusionViolation)`, `sqlstate == "23P01"`, `diag.constraint_name == "memberships_one_live_window_per_source"`.
  - Then re-ask q2: unchanged.
  - **First red for U2:** "ExclusionViolation not raised" — predicted, not run.

**W1's one-hunk sabotages, each reddening as a FAIL**

| σ (one hunk) | red at | why |
|---|---|---|
| `supersession_recorded_at IS NULL` | q1 | tam's original, retracted after the seal, drops |
| drop `recorded_at <= K` | q1 | ③'s rows appear |
| `supersession_recorded_at >= K` | q5 | tam's original appears |
| `recorded_at < K` | q6 | late drops |
| `valid_to >= T` | q4 | term's first window appears |
| `valid_from < T` | q4 | term's second window drops |
| drop the place predicate | q2 | wren@ANNEX appears |
| drop the tenant predicate | q1 | T2's wren appears |
| the predicate on `mirrored_at`, not `recorded_at` | q1 | ③'s source-stamped rows (August) fall before K_seal (the real clock) |

| U2 σ (one hunk) | red at | why |
|---|---|---|
| drop the constraint | ⑤ | |
| drop its `WHERE` | ③ | tam's correction |
| `'[]'` | ③ | term's second window |
| drop `relation` / `source` / `entity_ref` from the key | ③ | okafor-role / okafor-registrar / wren@ANNEX |
| drop `tenant_id` from the key | the T2 write | |
| drop `member_ref` from the key | ERROR in `setUpClass` | **not made a FAIL here**: E\* journeys 1 and 2 refuse this sabotage in their own `setUpClass` (`test_journey_1_member_reports.py:280–287`; `test_journey_2_operator_accepts.py:284–291`) (A7) |

---

**W2** — `…test_a_KNOWN_AT_the_database_has_not_reached_is_REFUSED`
- **Failure mode:** the read claims a belief at a time that has not come.
- **Case:** K = `datetime.now(UTC)+1 day` → `ValueError` containing "database clock".
- **Positive control:** K = the fixture's last `recorded_at` answers.
- **First red:** `_fn()` — predicted.
- **σ:** delete the branch.

**W3** — `…test_an_answer_that_could_only_be_EMPTY_is_REFUSED_never_NOBODY`
- **Failure mode:** an answer that can only be empty is returned as if it meant nobody.
- **Cases:**
  - (a) K = min fixture `recorded_at` − 1 µs → `ValueError` containing "campus-wide";
  - (b) `entities=[]` → `ValueError` containing "no place";
  - (c) `entities=living.HALL` → `TypeError` containing "not one string".
- **Positive control:** K = the minimum exactly answers. That sits on refusal (b)'s edge, so a σ turning `<` into `<=` bites.
- **First red:** `_fn()`.
- **σ:** delete each refusal.

**W4** — `…test_the_read_happens_only_for_THIS_campus_SESSION_and_ITS_ACTIVE_card` (a security refusal; carve-out)
- **Failure mode:** the read answers about a campus to a session without authority over it, or outside an active card of that campus.
- **(a) The card**, with the session on T1: a T2 card, an unknown uuid, a non-uuid string and a terminal T1 card (`:296–306` idiom) each → `ValueError`.
- **(b) The session (B1),** always asking about T1's live card:
  - session unset (`set_config('app.tenant_id','',false)`) → "no tenant context" (`tenancy.py:104`);
  - session set to T2 → "different campus" (`:118–119`);
  - restored in `finally`, the same call answers.
- **σ:**
  - (a) delete the `assert_active_card` call;
  - (b) delete the `assert_session_tenant` call.
- **Why (b) bites:** on this superuser connection RLS does not bind. The card check names T1 and never reads the session (`people.py:248–249`). Both statements carry `tenant_id = %(t)s` = T1. Tooth one is module-wide and already satisfied (`test_tenancy_guard.py:581–582`, `people.py:370`). Nothing else refuses.

**W5** — `…test_a_NAIVE_instant_is_REFUSED_by_the_guard_not_by_arithmetic`
- **Failure mode:** a naive time is compared in the session's zone and silently changes the answer.
- **Cases:**
  - (a) naive `valid_at` with aware `known_at` → `TypeError` containing "timezone-AWARE" and "valid_at";
  - (b) naive `known_at` → the message contains "known_at". It bites only through message identity (A4 of the first report).
- **Positive control:** the aware pair answers.
- **σ:** delete the timezone check.

**W6** — `…test_a_BELIEF_waiting_on_another_is_STAMPED_AFTER_it_never_before` (E-27's class)
- **Failure mode:** a belief's time is read before a wait, so a replacement recorded after a retraction carries an earlier time, and two beliefs of one key are held at once.
- **Construction:** key (T1, `loop-race`, `space-race-hall`, residence, sis.housing); W1 never asks about this place.
  1. `self.conn` records R [N−30d, N+30d), N = `living.NOW`.
  2. Connection B (non-autocommit) executes `SELECT 1`; its transaction is open.
  3. Connection A records R_new [N+60d, N+90d), taking the key lock.
  4. A thread runs B's `INSERT` of R2 [N−10d, N+30d) `RETURNING recorded_at`. Errors are kept in a box, never raised in the thread.
  5. The main thread polls `pg_locks` for B's backend pid: `locktype='advisory' AND NOT granted`, at 0.05 s steps up to 5 s. Never seen → FAIL "B never waited on the belief lock".
  6. A supersedes R `RETURNING supersession_recorded_at`, then commits.
  7. Join the thread (at most 10 s). B commits.
  8. Assert R2's `recorded_at >= R`'s `supersession_recorded_at`.
  - Connections are closed and rolled back in `finally`.
- **σ that redden it:**
  - the clock read before the lock (B read its time at step 4);
  - `transaction_timestamp()` (B's transaction began first);
  - no lock (step 5).
- **First red:** step 1's RETURNING names `recorded_at` → 42703 through `_write` → FAIL — predicted.
- **Under U2:** R_new does not overlap R; R2 lands after R is retracted.

**W7** — `…test_a_WRITER_cannot_PLANT_or_MOVE_a_database_belief_stamp` (ruling 132: "No later write can change a past answer")
- **Construction:** at `space-plant-hall`, with `K0 = SELECT clock_timestamp()` read first.
  - (a) Insert with `recorded_at='2001-01-01Z'` and `supersession_recorded_at='2001-01-02Z'`. The returned `recorded_at >= K0`, and the retraction is NULL.
  - (b) Update the live row setting `recorded_at` or `supersession_recorded_at`. Both return unchanged.
  - (c) Supersede, planting `supersession_recorded_at='2001-01-01Z'`. It returns ≥ a clock read just before.
  - (d) A born-superseded insert returns `recorded_at == supersession_recorded_at`.
- **σ, one per case:**
  - (a) the INSERT branch not overwriting;
  - (b) the UPDATE branch not restoring OLD;
  - (c) the retraction not stamped (the planted value survives, or the ordering CHECK refuses it: FAIL through `_write`);
  - (d) the born-superseded branch left NULL (the pairing CHECK refuses: FAIL).
- **First red:** (a) → 42703 → FAIL — predicted.

---

**Finite**
- No skip, no clock override (the beat's `now=living.NOW` is its domain input), no trigger disablement.
- Real waits only: `db_util`'s bounded start (600 s run, 60 × 1 s, then 2 s; `db_util.py:60–73`), W6's 5 s poll and 10 s join.

**One sabotage no new witness refuses:** the trigger's `ENABLE ALWAYS` dropped. `test_migrations`' ALWAYS anchor refuses the missing statement by count.

## §6 The generative harness's basis (G-A9-b, a later unit)

The reference model takes as its basis only what the harness itself wrote and what the database returned for it:
- each row's key fields and validity interval, as written;
- each row's `recorded_at` and `supersession_recorded_at`, **as read back by RETURNING** from real, serial writes (insert live, insert born-superseded, supersede, supersede-then-insert in one transaction, and under U2 a refused overlap).

It computes every answer by §3's predicate under D12's "as held at K", never by calling the read and never from chosen belief times.
- Query K's are drawn from the returned stamps, both exact boundary values and points between them.
- Refusals are predicted from the same data: K beyond the database clock; K below the campus's first `recorded_at`.
- 23P01 is predicted from live same-key half-open overlap at write time.

Because the harness writes serially from one connection, commit-time visibility is outside its basis, and it must say so. Its eight shapes and four domains are not named in the lawful basis (`MERGED_FLOORS_PROPOSAL.md:61`).

## §7 What the build changes, by unit and file

**U1 — the read on the stamped columns (migration-bearing).**
- **U1-W, witness maker:** `packages/spine/tests/test_criteria_people.py` only — the class, helpers and W1 ①–④ plus W2–W7.
  - **Done** = a run on the unbuilt tip where every new test is a **FAIL** and there are **zero ERRORs** in the whole module, the 23 incumbent tests included.
- **U1-B, build maker**, on U1-W's tip:
  - `db/migrations/<NNNN>_belief_rests_on_the_databases_clock.sql` (§1);
  - `packages/spine/criteria/people.py`: `MembershipBelief` plus `memberships_believed_at` (§3); no existing function changes;
  - `packages/spine/tests/test_migrations.py`: the ALWAYS anchor at `:1716` re-measured, with dated lines in its docstring and the `_WEAKENING` note (ENABLE RLS stays 63);
  - `packages/spine/tests/test_memberships.py`: the pin at `:313–316` gains `"recorded_at", "supersession_recorded_at"`;
  - `ARCHITECTURE_MAP.md`, regenerated by `python3 tools/archmap.py > ARCHITECTURE_MAP.md`: the people.py block plus the migration row and count.
  - It never edits the witness file; a wrong witness → stop and report.
  - **Done** =
    - the witnesses green;
    - every σ of §5 (U1 rows, W2–W7) as a one-hunk diff with its FAIL;
    - green runs of `test_criteria_people`, `test_memberships`, `test_migrations`, `test_tenancy_guard` (both teeth and the private-copy test), `test_rls_probe`, `test_tenant_coherence`, `test_access_matrix`, `test_archmap`, `test_suite_integrity`, `test_confession`, `test_living_candidate`, `test_reassess_identity`;
    - db-apply green in the orchestrator's oracle;
    - module walls before and after;
    - the 14-file diff empty.
- **Doors:** one ordinary door over the pair, plus the anchor and pin edits read by the bypass-question door, conservatively (the ride-back plan's D-11 precedent).

**U2 — the extension and the constraint.** Planned here; built after U1 is integrated and in the migration queue's turn.
- **U2-W:** appends ⑤ to W1 only.
  - **Done** = the unbuilt run FAILs at ⑤, zero ERRORs.
- **U2-B:**
  - first act, §4;
  - `db/migrations/<NNNN>_one_live_window_per_membership.sql`;
  - the map.
  - No anchor moves: no trigger and no RLS, so 104/105 and 63 stand.
  - **Done** =
    - ⑤ green;
    - the U2 σ table;
    - runs of `test_memberships`, `test_confession`, `test_reassess_identity`, `test_criteria_people`, `test_migrations`, `test_migration_release` (`:266–281`, owner DSN `postgres`, `:194–196`), `test_journey_4_maintainer_recovers` (capture leg `:494`), `test_rls_probe`, `test_archmap`, `test_suite_integrity`;
    - db-apply green;
    - the captures of §4.

**Order.** U1 is now **migration-bearing** and shares the ALWAYS anchor and the migration numbering with the ride-back's migration (+2, its plan v2:412). Under PR-126 (6) and PR-138 (4) they cannot be built beside each other unless a door shows no shared anchor, and they share one. So:
- U1-W may run now; it touches no migration.
- U1-B follows the ride-back's integration, or re-anchors at integration — D1 below.

## §8 Bound and sealed files

**Bound files.** Of the fourteen bound by `tools/stranger_sources.json` (as re-bound at `99b3b45b`), **none changes.**
- Four of them write the mirror: `test_living_loop.py:452–460`, journey 1 `:280–287`, journey 2 `:284–291`, `test_third_party_verifier.py:156`.
- They name no new column; the trigger stamps them. Their bytes are untouched.
- `test_living_loop.py` is imported read-only.
- So no re-binding under ruling 123 is needed.
- Evidence: `git diff --stat <base> HEAD -- <the 14>` is empty.

**Sealed files.** No sealed file is on any list. `tools/session.py`'s `SEALED` names none of: the two migrations, `people.py`, `test_criteria_people.py`, `test_migrations.py`, `test_memberships.py`, `ARCHITECTURE_MAP.md`.

## §9 Runtime

**Test time: shard 4 only.**
- One appended class = one more `start_db` plus the living campus, one report, one beat, about 20 writes, about 15 reads, and W6's waits.
- **Projected +16 to +31 s** on shard 4 (553.0 s at the 2026-09-29T20:32Z oracle).
  - Floor: `test_memberships`' whole module, 15.51 s, plus about 0.5 s for W6.
  - Ceiling: `test_living_loop`'s 25.05 s, plus W6's 5 s bound, plus about 1 s for W7.
  - Both from `exchange/investigations/testing-inventory-INV-4507.md:93` and `:91`, measured serially at `cc207fd5` with 124 migrations.
  - Provisional.
- Shards 1 and 6 gain **no test time**. The `test_memberships` pin and the `test_migrations` anchor are constant-time list and count edits.

**Migration apply cost: every `start_db` in every shard, 1 and 6 included** (unavoidable for any migration; D7).
- U1's: two `ADD COLUMN` on an empty table, a `DROP DEFAULT`, two CHECKs, a function, a trigger — **not measured**.
- U2's: `CREATE EXTENSION btree_gist` plus an EXCLUDE on an empty table — **not measured**; the probe printed no timing.
- **The measurement:** `\timing` on each migration in the builder's own container, times the `start_db` count per shard. That count is not measured at this tip; the inventory counted 113 builds at `cc207fd5`.

## §10 For the founder

Only this is his after rulings 132 and 133: **the verify line in his runbook** (`sheets/DEPLOY_RUNBOOK.md` §IV-A step 3, which only he edits; quoted in-repo at `infra/README.md:71–73`).

The line for him to place, beside "`pgcrypto` extension present":

> · `btree_gist` extension present (`SELECT extname FROM pg_extension WHERE extname IN ('pgcrypto','btree_gist') ORDER BY 1` returns both)

Ruling 133's own condition, "the managed service's support is checked before Gate A", is a check at that sitting:
- on the instance, `SELECT name, trusted FROM pg_available_extension_versions WHERE name = 'btree_gist'` returns a row, `trusted = t`;
- on this image it does (`probe.out:10–16`).

v2's forks on closed cards (FF-2) and the export (FF-3) are not raised. This plan stays inside them: active cards only, no export.

## Decisions for the orchestrator

- **D1 — U1-B's timing against the ride-back.**
  - First: after the ride-back's integration.
  - Second: beside it, with the second to land re-measuring the ALWAYS anchor (106 + 1).
- **D2 — the pin and anchor edits as ruling-64 instrument changes.**
  - First: yes, with the bypass door, a register entry and a revert — conservatively.
  - Second: treat them as the tests' designed maintenance (PR-107/111), one distinct door only.
- **D3 — lock granularity.**
  - First: per key, as designed.
  - Second: per campus (no lock-table ceiling, but a hang risk for interleaved incumbent writers, not audited).
- **D4 — the two CHECKs.**
  - First: keep them as named, unwitnessed belts.
  - Second: drop the ordering CHECK (YAGNI).
- **Observation, not acted on:** `events.recorded_at` is stamped before the fold's lock (§0, §2), so it can run backwards along `seq` under concurrent folds. That bears on the as-recorded read's basis. It is its own unit if pursued.

## What changed since v2

- **Belief rests on the database's pair** (ruling 132): §1, §2, §3. The predicate, refusal (b)'s minimum and the row type move to `recorded_at`/`supersession_recorded_at`.
- **Door 4701's re-check A1–A9, all adopted:**
  - A1 → `_ask`;
  - A2 → the `setUpClass` card, and independence;
  - A3 → `living.*` written explicitly;
  - A4 → the one-line first line;
  - A5 → the 48/47 counts, §0;
  - A6 → §0 and §4 state exactly what was measured;
  - A7 → the `member_ref` row;
  - A8 → D12 decided: as held at K;
  - A9 → §1's home and cost, §5's real-time idiom, and the sealed-moment benefit in §3.
- **The extension is taken** (ruling 133): U2 is planned; the runbook line is in §10.
- **New since v2:**
  - W6 (E-27's class) and W7 (overwrite);
  - U1 is now migration-bearing;
  - the witness file gains no fixture change; `test_memberships`' pin and `test_migrations`' anchor move.

## Could not verify

- **Predicted, not run:**
  - every first red and every σ outcome;
  - one beat drafting once with `errors == {}`;
  - one snapshot per card;
  - q1 equalling the snapshot's membership refs after the intersection;
  - the stamps coming back non-decreasing.
- **PostgreSQL behaviour from understanding, not measured:**
  - name-ordered firing of row triggers;
  - the tuple lock taken before BEFORE-UPDATE triggers;
  - a STABLE `ADD COLUMN` default applied without rewrite or trigger;
  - CHECK validation unfiltered by RLS;
  - an exclusion check treating a tuple updated in the same transaction as gone (U2-B's first act settles this);
  - concurrent exclusion waits;
  - the lock-table capacity on the image (`max_locks_per_transaction` not read).
- **Not measured:** RDS support, and the deploy role's CREATE privilege (Q8).
- **Not measured:** runtimes and both apply costs.
- **A reading, not a run:** that no fixture interleaves uncommitted same-key writes (I read only `test_living_candidate`); and the no-overlap reading across the 60 insert sites.
- **Read, not exhaustive:** that `assess_and_draft` is never called inside an outer transaction (`worker.py:664` shows none).
- **Not named in the lawful basis:** the content of the floor's eight shapes and four domains.

## Closure

PLAN-V3 is complete and stands on its own.
- Belief time rests on two database-stamped columns, stamped by a new ALWAYS trigger that overwrites every writer value, with the clock read after a per-key lock.
- The read and its refusals are fixed, with D12 decided.
- Seven witnesses are named by id, each with its failure mode, first red and sabotage.
- U2 is planned, with its first act and the founder's single remaining line.
- No bound or sealed file changes.
- Two things wait on the orchestrator: D1 (ordering against the ride-back) and D2 (instrument class of the anchor and pin edits). Nothing else waits on the founder.
