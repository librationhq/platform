*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` in this copy (records door 4537, B4: the account name in such a path is person-data by shape); nothing else differs from the report the agent wrote.*

*Saved by the orchestrator from investigator 4693's own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 1 of 1 in that transcript.*

## Basis

- **W2** (`~/.codex/worktrees/platform-landing/Libration AI Platform`): HEAD `1be34465a26686865a02027b66069b2bfc4de706`, the expected tip. It was the same at the end of the run. `git status --short` was empty. Branch `codex/governed-handoff-root-r3`.
  - `git rev-list --count origin/main..HEAD` = **145** (origin/main `ac26388c`).
  - W2's local `refs/heads/main` is stale at `cc207fd5`, and counting against it gives 310. Use origin/main.
- **C** (records checkout): HEAD was `fced91ea` at the start. **It moved forward during my run** to `e8cfdca3` (commits `f213baa5`, then `e8cfdca3`, which adds PR-135).
  - PR-126, PR-132, INV-4681's REPORT and the as-recorded contract were read at `fced91ea`. PR-135 was read at `e8cfdca3`.
- **Effort:** my definition pins extra-high and the founder asked for high. I ran as defined; I cannot observe the setting beyond the brief's statement.
- **Anchors re-grepped.** Every anchor in the brief was re-grepped in W2. All hold, with these refinements:
  - §6.6 runs `ARCHITECTURE.md:1799–1808`.
  - The reader's filter is `people.py:389–396`. `as_of` is read for staleness at `:402`; it is not filtered on.
  - `superseded_at` comes from `0051:78`, not `0050`.
- **Scratch files:** `…/scratchpad/4693/` holds `membership_inserts.txt`, `shards.py`, `tail.py`, `names.py`, `shards.out`.
- **Slips, disclosed:**
  - One command began with `cd /;` — a `cd` in a chain against the brief. It only moved to `/`, ran greps and changed nothing.
  - I did not use the network. Every statement about PostgreSQL internals is marked as my understanding and was not measured.
- **Walls:** no walled path was opened. `DEPLOY_RUNBOOK.md` exists only as `sheets/DEPLOY_RUNBOOK.md`; I name it and did not open it. Its §IV-A is quoted in-repo at `infra/README.md:59–73`.

## §0 What exists

**0.1 System time: the as-recorded read (W2-only).** `git show origin/main:packages/spine/tests/test_ledger_as_recorded.py` → "exists on disk, but not in 'origin/main'". It was added in `66325fbb`.
- **The read:** `packages/spine/console/ledger.py::read_ledger_as_recorded:290`, "Stored timestamp selection, never a reconstruction of knowledge at T" (`:261`).
  - It reads the whole tenant chain in one SELECT (`:280–287`, `:313`).
  - It selects the card's events with `recorded_at <= cutoff` (`:320`).
  - It refuses a naive cutoff (`:300–303`). Missing, foreign and unsealed cards share one `LookupError` (`:306–318`).
  - It returns `not_established` = commit-time visibility, pending or unsealed facts, graph or membership history, past or current card state, externally authenticated event time (`:336–339`).
- **The route:** `GET /api/console/cards/{card_id}/ledger/as-recorded`, at `packages/spine/api/console_api.py::console_card_ledger_as_recorded:933–958`, behind `require_operator`. Its docstring (joined across its wrap) says it "does not answer everything known at that instant".
- **Witnessed by** `packages/spine/tests/test_ledger_as_recorded.py`:
  - `:89` real route against an independent time model
  - `:143` auth and flat misses
  - `:171` tenant boundary as postgres and as `spine_app`
  - `:189` commit straddle
- **What AC-9 needs beyond it.** AC-9 asks "what did the system know about card X at time T?" and wants "the as-recorded truth" (`GROUNDWORK.md:295–297`). Beyond the as-recorded read it still needs:
  - (a) membership and graph history at T — this unit covers memberships only;
  - (b) card state at T;
  - (c) the oracle harness (G-A9-b, `MERGED_FLOORS_PROPOSAL.md:61`);
  - (d) the 23P01 leg (G-A9-c);
  - (e) authenticated time. The only authenticated time a stranger holds is each checkpoint's genTime, printed by `verifier/verify_libration_export.py:69–73` as the `anchored: card C at GENTIME` line.

**0.2 Valid time: the memberships mirror, the only table with a validity interval.** Command: PCRE grep over `db/migrations/` for `valid_from|valid_to|…` column definitions. Only `0050` and W2-only `0127:112` (emergency-handoff artifacts) carry `valid_from`.
- **Columns** (`0050:75–126`):
  - `valid_from timestamptz NOT NULL`, `valid_to timestamptz` ("NULL = still true", `:91–92`)
  - `source`, `as_of`, `mirrored_at DEFAULT now()` (`:93–95`)
  - `superseded_at` (`0051:77–78`)
- **CHECKs** (`0050`):
  - `memberships_validity_runs_forward` `valid_to IS NULL OR valid_to > valid_from` (`:110–111`)
  - `as_of <= mirrored_at` (`:114–115`)
  - clock ranges 2000–2100 (`:117–125`)
- **Natural key:** `UNIQUE (tenant_id, member_ref, entity_ref, relation, valid_from, source)`. It is **not partial** (`0051:71–74`).
- **Other CHECKs:** `superseded_at >= mirrored_at` and its clock range (`0051:80–86`).
- **Index:** `memberships_by_entity_in_window (tenant_id, entity_ref, valid_from)` (`0050:142–143`). RLS is ENABLE plus FORCE (`0050:128–131`).
- **Trigger** `memberships_are_beliefs_not_scratch`, ENABLE ALWAYS (`0051:88–132`):
  - DELETE: refused — "a mirrored membership is a recorded BELIEF and is not deletable…" (`:91–95`).
  - INSERT: refused when `as_of > now()` (`:98–105`).
  - UPDATE of a superseded row: refused — "this belief was already superseded and is closed" (`:107–109`).
  - UPDATE of any other column: refused (`:111–123`).
- **States and transitions admitted:**
  - INSERT live (`superseded_at NULL`).
  - INSERT born-superseded. No rule forbids it, and `test_criteria_people.py:64–76` does it.
  - live → superseded, once, by stamping `superseded_at`.
  - No DELETE, no re-opening, no rewrite.
  - The lawful correction is "a NEW row plus a supersession stamp — never an in-place rewrite" (`0051:134–137`).
- **The belief clocks are writer-supplied.** `0051:35–36`: "**Both values are supplied by the writer**" (`as_of`, `mirrored_at`). `superseded_at` is set by the writer's UPDATE and only checked `>= mirrored_at`. No rule ties `mirrored_at` or `superseded_at` to the database clock.
- **The reader:** `packages/spine/criteria/people.py::resolve_people:337`.
  - Its predicate (`:389–396`): `superseded_at IS NULL AND valid_from <= window_end AND (valid_to IS NULL OR valid_to > window_start)`, ordered by the natural key.
  - That is current belief only. There is no knowledge-time axis.
  - Guards: `assert_session_tenant` (`tenancy.py:78`) and `assert_active_card` (`people.py:223`). The latter refuses a missing, foreign or unreadable card and any §5.9 terminal: "who is affected is not a question a closed card asks" (`:263–265`).
  - The module header says "a direct read is the law" (`:9–15`). `0051:24–30` forbids any relation depending on the table.
- **§5.5's guard:** membership data is "queryable only through the criteria engine's typed joins (no ad-hoc person-location query surface exists anywhere in the system)… reads outside an active card context are access-logged anomalies" (`ARCHITECTURE.md:484–489`). No access log exists (`people.py:22–27`).
- **The mirror's writer: NOT FOUND.** `git grep -n -i 'INTO spine\.memberships\|UPDATE spine\.memberships'` outside tests prints only `REHEARSAL.md:173`, a markdown sample.
  - In the tests there are 58 insert sites in 46 files: `git grep -c`, summed.
  - `test_memberships.py::_mirror:69` inserts through `f"INSERT INTO {TABLE}"`, which that grep does not match.
  - The "store's own writer" is therefore its SQL contract: constraints plus trigger.

**0.3 The graph: no valid-time axis.**
- `spine.graph_releases/nodes/edges` are insert-only (`0031:137–155`), and `graph_releases` has no timestamp (`0031:57–64`). `spine.releases.ratified_at` is a `date` (`0005:23`).
- "which release a tenant runs" is not represented: "Tenant-scoped RELEASE PINNING (which release a tenant runs) lands with tenant activation" (`0005:11–12`).
- Per card, the release an assessment used is pinned in `spine.impact_snapshots.graph_release_ref` with `created_at` (`0006:138`, `:143`; `ARCHITECTURE.md:491–494`). That is system time, not valid time.

**0.4 Other time axes, none of them valid time.**
- `member_contacts` and `channel_suppressions`: `as_of` and `superseded_at` only (`0069:31–33`, `0081:38–39`).
- `declared_dependencies`: `placed_at`/`revoked_at` (`0006:161–162`). This is interval-like; whether it is a "proof-bearing domain" is not established.
- `events.recorded_at DEFAULT now()` (`0002:121`), which the witness at `test_ledger_as_recorded.py:73–78` supplies itself.

**0.5 Constraints and extensions.**
- `git grep -n -i 'btree_gist\|EXCLUDE USING\|tstzrange\|23P01\|exclusion_violation\|CREATE EXTENSION\|WITHOUT OVERLAPS' -- db/ packages/ tools/ evals/ verifier/ web/src scripts/` prints two lines: `0002:263` (`declared_gap tstzrange`, a column) and `0092:38` (`CREATE EXTENSION IF NOT EXISTS pgcrypto;`).
  - 0092 argues "Migrations run as superuser (db/apply_harness.py header), so installing the extension here is lawful" (`:34–37`).
  - No ruling on it was found: `git grep -i pgcrypto` over `DECISIONS.md`, `fix_plan.md`, `exchange/RULINGS_*.md` and `exchange/STANDING_AUTHORITY.md` returned nothing.
- **Test server:**
  - `pgvector/pgvector:pg18` (`db_util.py:10`, `apply_harness.py:163`), a floating tag; `test_migrations.py:810–811` says it "pulls 18.6 now".
  - The last recorded run was on "PostgreSQL18.6" (`test_migrations.py:1692`).
  - Migrations are applied as `postgres` (`db_util.py:74–78`); the harness docstring says "MIGRATIONS RUN AS A SUPERUSER" (`apply_harness.py:31–33`).
- **Deployed shape:**
  - `infra/rds.tf` is "GATE A SCAFFOLD — REVIEWED TEXT, NOT AN ACT" (`:2`), with `engine_version = "18"` (`:20`) and master `spine_master` (`:35`).
  - "MIGRATIONS run as the schema owner" (`infra/migrate.sh:28`).
  - The §IV-A step quoted at `infra/README.md:71–73` verifies "`pgcrypto` extension present".
  - `infra/migrate.py:148–163` requires one `BEGIN; … COMMIT;`, no `SET` beyond `SET LOCAL app.tenant_id`, and no routine body.

**0.6 Witnessed today.**
- `test_memberships` (shard 6; privacy carve-out):
  - column set pinned whole (`:291–322`)
  - `pg_rewrite` closure (`:182–222`)
  - duplicate → `UniqueViolation` (`:352–363`)
  - supersede-then-mirror (`:365–385`)
- `test_criteria_people` covers the window, supersession and active-card behaviour (`:94–425`).
- No test mentions 23P01.

## §1 The design

**1.1 The read (unit U1).** One function and one frozen dataclass, added to `packages/spine/criteria/people.py`, the only lawful reader.

- **Row type:** `MembershipAsOf`, with fields `membership_id, member_ref, entity_ref, relation, source, valid_from, valid_to, mirrored_at, superseded_at`.
- **Signature:** `memberships_as_of(cur, *, tenant_id, card_id, entities, valid_at, known_at) -> tuple[MembershipAsOf, ...]`.
- **Guards, in order:**
  1. `valid_at` and `known_at` must be timezone-aware datetimes, else `TypeError` (resolve_people's wording pattern, `:350–356`).
  2. `refs = sorted(set(entities))`. If empty → `ValueError`: an answer over no entity can only be "nobody".
  3. `assert_session_tenant(cur, tenant_id)`.
  4. `assert_active_card(cur, tenant_id, card_id)`, reused. It covers a foreign-tenant card, a missing card, an unreadable id and a terminal card.
  5. `SELECT statement_timestamp(), min(mirrored_at) FROM spine.memberships WHERE tenant_id=%s`:
     - `known_at >` the database clock → `ValueError` (knowledge the system cannot yet have had);
     - `min IS NULL` or `known_at < min` → `ValueError` (the mirror had recorded nothing by then, so an empty answer would read as nobody).
  6. The answer:
     ```sql
     SELECT membership_id, member_ref, entity_ref, relation, source,
            valid_from, valid_to, mirrored_at, superseded_at
     FROM spine.memberships
     WHERE tenant_id = %s AND entity_ref = ANY(%s)
       AND mirrored_at <= %(known)s
       AND (superseded_at IS NULL OR superseded_at > %(known)s)
       AND valid_from <= %(valid)s
       AND (valid_to IS NULL OR valid_to > %(valid)s)
     ORDER BY entity_ref, member_ref, relation, source, valid_from, membership_id
     ```
- **Conventions:**
  - Known from the instant it was mirrored (inclusive); not believed from the instant it was superseded (exclusive).
  - Valid on a half-open `[valid_from, valid_to)`, the same edge as resolve_people and the constraint below.
- **Transactions and locks:** the function uses the caller's cursor and opens no transaction. It takes AccessShare on `cards` and `memberships`. No row locks, no writes, no timeout added.
  - `ponytail:` the read is bounded by the entity list and served by `memberships_by_entity_in_window`.
- **Idempotent:** it is a pure read.
- **Failures:**
  - Worker dies: nothing to undo.
  - The database refuses: the error propagates.
  - Clock moved: the future check uses the database clock, never the app's. A caller must pass a past or database-derived `known_at`.
  - Races: a row committed between steps 5 and 6 with a past `mirrored_at` (a backfill) appears. That is the writer-supplied-clock limit below, and it is stated, not cured.
- **No route, no view, no console field, no export field.** §5.5 (`ARCHITECTURE.md:484–489`), `0051:24–30` and `people.py:9–15` settle this.
  - The asker is AC-9's oracle case: W1 now, G-A9-b later.
  - The console's as-recorded `not_established` "graph or membership history" stays true.
- **The docstring must name its limits:**
  - `mirrored_at` and `superseded_at` are writer-asserted, so a backfill can change a past answer.
  - A supersession stamped in the future leaves the old belief "known" until then. An answer can then hold two overlapping live beliefs even under 1.2.
  - No commit-time visibility.
  - The graph release in force is not answered.
  - Terminal cards are refused.
  - Retention says "superseded rows age out" (`ARCHITECTURE.md:1816–1817`), so history is only as long as retention keeps rows. No such clock exists yet.

**1.2 The 23P01 leg (unit U2).** One new migration. Its number is assigned when built (SR-3). The whole file:

```sql
BEGIN;
CREATE EXTENSION IF NOT EXISTS btree_gist;
ALTER TABLE spine.memberships
    ADD CONSTRAINT memberships_one_live_window_per_source
    EXCLUDE USING gist (
        tenant_id WITH =, member_ref WITH =, entity_ref WITH =,
        relation WITH =, source WITH =,
        tstzrange(valid_from, valid_to, '[)') WITH &&)
    WHERE (superseded_at IS NULL);
COMMENT ON CONSTRAINT memberships_one_live_window_per_source ON spine.memberships IS '…';
INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('NNNN', '(computed by the apply harness at apply time)');
COMMIT;
```

- **Partial, because corrections overlap superseded rows.** `test_confession.py::test_the_confession_seals_the_CURRENT_belief_never_a_SUPERSEDED_one:2847` supersedes (`:2875`) and then mirrors a correction over the superseded window ("the only shape 0050's `memberships_one_assertion_per_source_and_window` admits", `:2883–2885`). A non-partial constraint would 23P01 that lawful write. The trigger forbids re-opening (`0051:107–109`), so no row re-enters the constraint's scope.
- **`source` in the key.** `test_memberships.py:360–363`: "a DIFFERENT source asserting the same fact is a distinct belief, not a duplicate, and must still land". `test_reassess_identity.py:208–209` does the same.
- **Half-open range.** Consecutive terms (`people.py:380–388`) must both land.
- **Mechanism: EXCLUDE, not PG18 `WITHOUT OVERLAPS`.**
  - `WITHOUT OVERLAPS` is PRIMARY KEY/UNIQUE syntax. It takes columns, not an expression, and cannot carry a WHERE. That is my understanding of PG18, not verified in this run.
  - So it would need a stored range column. `test_memberships.py:291–322` pins the column set whole, in shard 6, a privacy carve-out.
  - And it cannot exclude superseded rows.
  - Both mechanisms need GiST equality operator classes for `uuid`/`text`, which come from `btree_gist`. The canon spike ran "temporal PK `WITHOUT OVERLAPS` (btree_gist)" (`RESEARCH.md:849–851`).
  - `tstzrange &&` is core.
- **Server:** PG 18.x from the floating tag. The last recorded minor is 18.6.
  - `btree_gist` presence in the image is inferred, not measured: it ships in the same contrib set as pgcrypto, which `0092` creates in every test run.
- **Why 23P01, not 23505.** The refused row must differ in `valid_from`, so 0051's UNIQUE cannot fire. An identical row still hits the UNIQUE first. My understanding is that index checks run in index-OID order and 0051's index is older; not measured.
- **Writer contract:** supersede first, then insert, in one transaction. The constraint is not deferrable, so insert-first is refused.
- **Two writers race:** the second insert waits for the first's transaction, then gets 23P01 if it committed or lands if it aborted. This is database behaviour as I understand it.
- **Failures:**
  - Extension absent → the migration fails → `start_db` raises naming the file; every DB module errors, loudly.
  - Worker dies mid-migration → transactional DDL rolls back.
  - A populated database with live overlaps → ADD CONSTRAINT fails atomically. There is no deployed data (Gate A not applied); the check for FF-1, counts only and no refs printed: `SELECT a.tenant_id, count(*) … a.membership_id < b.membership_id AND both superseded_at IS NULL AND ranges && … GROUP BY 1`.
- **Lock:** ACCESS EXCLUSIVE on an empty table (no migration seeds memberships — see 0.2).
- **Privacy:** the 23P01 DETAIL prints the key, including the member and the place. The 23505 already does today. A future SIS adapter must not log DETAIL.

**1.3 Not built:** the graph half (§6 D2), a route, an export field, terminal cards (FF-2), the SIS adapter, database-stamped belief time (§6 D4), and a race witness (redundant under EXCLUDE; mandatory under FF-1 option b).

**1.4 What G-A9-b compares against.** The signature above, and this exact predicate:
- tenant ∧ entity ∈ refs ∧ `mirrored_at ≤ known` ∧ (`superseded` null ∨ `superseded > known`) ∧ `valid_from ≤ valid` ∧ (`valid_to` null ∨ `valid_to > valid`);
- the two ValueError refusals, which a model can predict;
- the write rule: a live insert overlapping a live row with the same five-part key, half-open → 23P01. "Live" here means `superseded_at IS NULL` now, not relative to `known_at`.

The reference model must not import product code. The "8 temporal shapes × 4 proof-bearing domains" are **not named** in `MERGED_FLOORS_PROPOSAL.md:61`. These are shapes this store admits, offered as candidates only: open, closed, adjacent, superseded before or after T, born-superseded, backfilled, future-dated, overlap refused.

## §2 What the machine may not do

- It never serves membership history on any route, view, console surface or export.
- It never reads outside an active card of the session's tenant.
- It never answers a `known_at` the database has not reached, and never returns empty for a time before any mirroring.
- It never writes, seals or sends.
- It never resolves an overlap by choosing a row: the database refuses the write.
- It never supersedes automatically.
- It never claims commit-time or database-clock belief time.
- It never claims to answer the graph release in force at T.
- It never puts member refs in its own refusal messages; only the card id appears, as `assert_active_card` already does.
- Honest residual: `entities` is caller-supplied, exactly as resolve_people's expansion is. The card is a context key, not a binding to the card's own places.

## §3 What a person sees

- **Reporter, operator, recipient:** nothing changes on any surface. The operator's as-recorded cutoff view is unchanged and still truthful.
- **Maintainer:** an SIS write that overlaps a live belief is refused with 23P01. No adapter exists, so today only test writers meet it.
- **Verifier:** nothing new. The bundle and the CLI are unchanged.
- **Words:** none needed, none seated, none invented. `git grep` of `web/src/console/lexicon.ts` and `exchange/SEATED_SENTENCES_2026-09-24.md` for as-of, membership and valid-time words prints nothing. Refusal texts are machine-facing code strings, as people.py's already are.

## §4 The paths

- **U1:**
  - `packages/spine/criteria/people.py`: add the dataclass and the function; no existing line changes.
  - `packages/spine/tests/test_criteria_people.py`: append class `WhatWasTrueAtT` above `if __name__` (`:688`). Import `from packages.spine.criteria import people` as a module — a named import would error all of `ResolvePeople` before the build. Also import `test_living_loop as living`.
  - `ARCHITECTURE_MAP.md`: regenerate with `python3 tools/archmap.py > ARCHITECTURE_MAP.md`.
- **U2:**
  - `db/migrations/NNNN_one_live_window_per_membership.sql`.
  - Append leg ⑤ to W1's method.
  - Regenerate the map.

**Incumbent instruments:**
- **`test_migrations`**:
  - gapless numbering (`:1478–1482`): the file must take the next number;
  - L3 self-record (`:1484–1491`);
  - counting tripwire (`:1539–1563`): no CREATE TABLE;
  - L6 (`:1565–1598`, `_WEAKENING :1321–1379`): no enumerated shape. The COMMENT literal must avoid `GRANT `, `DROP …` and `ALTER … TYPE`, because literals are not stripped;
  - ALWAYS anchor **104** (`:1716`) and ENABLE RLS **63** (`:1722`): unmoved (no trigger, no table);
  - `rls_law` and `fictional_only_seeds`: nothing to add;
  - if an anchor moves, stop and report.
- **`test_archmap`**: moves. The people.py block (`MAP:282–297`), "**127 migrations**" (`MAP:1133`) and one new row of zeros.
- **`test_suite_integrity`**: the class must call `db_util.start_db()` itself, sit above `if __name__`, and skip nothing.
- **`test_memberships`**: must pass unchanged.
- **`test_tenant_coherence`**: FK-only; unmoved.
- **`test_rls_probe`**: drops only contype `c`/`f` (`:173`). Identical probe rows hit the UNIQUE first; unmoved by my reading.
- **`test_access_matrix`**: relations `r/v/m/p` only (`:163–165`); btree_gist adds none.
- **`test_assignment_words`, `test_console_lexicon` + `DESIGN.md` §11, `test_human_act_actor`, `test_notice_templates`** (people.py never names `spine.notice_templates`), **`test_living_loop`** (organ list; imported, not changed): unmoved.
- **db-apply harness**: no GLOBALS or tables; btree_gist should add no SECURITY DEFINER function (`apply_harness.py:493–497`) — not measured.

**The 14 bound files, file by file** (PR-132): `tests/__init__.py`, `db_util.py`, `local_tsa.py`, `stranger_capture.py`, `test_capability_ledger.py`, journeys 1–5, `test_living_loop.py` (imported read-only), `test_third_party_verifier.py`, `tools/stranger.py`, `verifier/verify_libration_export.py` — **none changed**. Evidence: `git diff --stat <base> HEAD -- <14 paths>` is empty.

**Sealed set:** no listed path is touched.

**Journey 5's bullet** (`:39–42`): "no query, function or route answers…" stays arguably true of the full card question. If a door judges it stale, the correction is the founder's.

## §5 The witnesses, red-first

All are in `test_criteria_people.py::WhatWasTrueAtT`, which is shard 4 at `1be34465` (my `partition(discover(),6)` script). Appending a class moves no module.
- **Projected cost:** +15 to +25 s on shard 4 (553.0 s → ≈570 s).
  - Floor: one database build, `test_memberships` 15.51 s whole-module.
  - Ceiling: `test_living_loop` 25.05 s for 18 tests.
  - Both from `exchange/investigations/testing-inventory-INV-4507.md:91,93`, measured serially at cc207fd5 with 124 migrations. Provisional.
- **Fixture:**
  - `db_util.start_db`, then `living.prepare_living_campus(cls)` (`test_living_loop.py:404`): four residents at `space-loop-hall`, mirrored at `NOW` (`:452–460`).
  - Tenant 2 via the idiom at `test_criteria_people.py:52–55`, plus a T2 `loop-wren`@hall row.
  - `_report`/`_beat`/`_understanding` = `living.LivingLoop._report/_beat/_understanding` (`:702`, `:558`, `:513`), the journey-1 reuse idiom (`test_journey_1_member_reports.py:229–231`).
- **Finite:** no skip, no sleep, no trigger disablement. The beat's `now=NOW` is its domain input, not a clock override. The only waits are `db_util`'s existing bounded readiness loop.

1. **W1, end to end (U1 writes ①–④; U2 appends ⑤).** Failure mode: the answer to "what was true at T, as known at K" disagrees with what the system recorded.
   - ① The member POSTs `/api/reports`.
   - ② One beat. Assert no errors and one draft (journey 1's shape, `:476–477`). Read the card's `impact_snapshots.inclusion_traces` `reason_refs`.
   - ③ History, in single transactions:
     - H1 at NOW+1h: supersede tam, then mirror tam [NOW−29d, NOW−3d);
     - H2 at NOW+2h: `loop-late` [NOW−10d, ∞); `loop-term` [NOW−60d, NOW−20d) and [NOW−20d, ∞); okafor `role`@hall; wren@`space-loop-annex`.
   - ④ Queries over entities=[hall]: (valid, known) = (NOW, NOW), (NOW, NOW+3h), (NOW−5d, NOW+3h), (NOW−20d, NOW+3h), (NOW−5d, NOW+1h). Each is compared as a list with a pure in-test reference over the rows the test wrote. The (NOW, NOW) ids must equal the snapshot's membership refs. Non-vacuity: the five reference answers are pairwise distinct.
   - ⑤ Mirror wren@hall [NOW−5d, ∞). Assert `ExclusionViolation`, `sqlstate == "23P01"` and `diag.constraint_name`. Then query (NOW, NOW+3h) again: unchanged.
   - Surfaces read: route JSON, the beat dict, the sealed snapshot row, the return value, the psycopg error.
   - **First red:**
     - U1: `AttributeError` at the first query, after ①② pass — the missing read is the first thing the base lacks.
     - U2: "ExclusionViolation not raised" at ⑤ — nothing else refuses a row with a new `valid_from`.
   - **σ that must redden:**
     - `superseded_at IS NULL` → q1
     - drop `mirrored_at <= known` → q1
     - `>= known` / `< known` boundaries → q5
     - `valid_to >= valid` / `valid_from < valid` → q4
     - drop the tenant predicate → q1
     - drop the entity predicate → q2
     - U2: drop the constraint → ⑤; drop its WHERE → ③ (and the confession test); `'[]'` → ③; drop `relation`/`entity_ref`/`tenant_id` from the key → ③ or setUpClass; drop `source` → the incumbents at `test_memberships.py:361`, `test_reassess_identity.py:208`.
   - **Not refused, named:** ORDER BY (planner-dependent).
2. **W2.** A `known_at` of the database clock + 1 day → `ValueError`. Anchor: NOW+3h answers. σ: delete the branch.
3. **W3.** (a) `known_at` = NOW − 1s → `ValueError`; (b) `entities=[]` → `ValueError`. σ: delete each branch.
4. **W4** (privacy carve-out). A T2 card, an unknown uuid, a non-uuid string, and a terminal card (`test_criteria_people.py:296–306` idiom) → `ValueError`. Anchor: the live card answers. σ: drop the `assert_active_card` call.
5. **W5.** A naive `valid_at` or `known_at` → `TypeError`. σ: drop the timezone check.

## §6 Decisions for the orchestrator

- **D1 Placement.**
  - First: append to `test_criteria_people` (0 modules move).
  - Second: a new `test_what_was_true.py` (shard 2; moves `test_worker_seams` 2→3 and `test_writer_order` 3→4).
  - Recompute at build time with the same script. The ride-back adds modules, and every added module sorting earlier shifts the placement.
- **D2 The graph half.**
  - First: out of this unit; G-A9-a stays partial.
  - Second: a card-scoped read of `impact_snapshots.graph_release_ref` by `created_at <= known` — system time only.
  - Tenant release-pinning periods are tenant activation's work.
- **D3** Return rows only (first) or also name entities with no rows (second).
- **D4 Writer-asserted belief clocks.**
  - First: disclose.
  - Second: a follow-on that refuses `mirrored_at`/`superseded_at > now()`. That is a `CREATE OR REPLACE FUNCTION` on 0051's trigger, so an L6 entry plus a harness re-witness, the ruling-64 ceremony. I read the fixtures' stamps as past, but did not run them.
  - If §6.6's "mechanically" is read as requiring database-clock belief time, this becomes a fork.
- **D5** 0051's non-partial UNIQUE blocks a correction that changes only `valid_to`. Out of scope; do not touch.
- **D6** W1's admission to E\* is a dated append to the doctrine, not the maker's call.
- **D7** Every start_db in every shard pays the migration's apply cost, shards 1 and 6 included, as any migration does. Measure it.
- **D8** Canon note for the hand: the mirror uses EXCLUDE, because `WITHOUT OVERLAPS` "where applicable" does not apply to a supersede-in-place mirror (`ARCHITECTURE.md:1800–1801`).
- **D9** `evidence/maps/acceptance-2026-09-24.md:95` names "N13c the adjacent-parent-windows 23P01 schema test". PERIOD-FK violations are 23503, adjacency is accepted (`RESEARCH.md:851`, `:875–876`), and no temporal parent/child pair exists. Not this unit's.

## §7 Forks for the founder

- **FF-1 The btree_gist extension (a deployment act).**
  - Canon evidence: D-002 prefers "no exotic extension dependency" (`DECISIONS.md:105–106`), while its own PG18 choice was spiked with btree_gist (`RESEARCH.md:849`). Precedent: `0092:38` (pgcrypto), unruled, and the §IV-A verify line (`infra/README.md:73`).
  - Options:
    - (a) btree_gist plus a partial EXCLUDE — native 23P01, race-safe;
    - (b) no extension: an ALWAYS trigger raising `ERRCODE '23P01'` under a per-key advisory lock. That imitates an exclusion constraint, moves the 104 anchor, and makes a race witness mandatory;
    - (c) `WITHOUT OVERLAPS` — not viable (1.2);
    - (d) defer; G-A9-c stays RED.
  - Recommendation: first (a), second (b).
  - **Buildable without him:** all of U1. U2 can be built and doored against the test image, but is held out of W2 until he rules. His runbook (`sheets/`) would gain a verify line.
- **FF-2 The as-of read on a closed card.** A stranger usually asks about one. §5.5 and `people.py:263–265` refuse.
  - First: active only (as built).
  - Second: admit terminal cards once §7.4's access log exists.
- **FF-3 The stranger's leg.** Membership history in the export would need the export to carry person-location history (G-A16-c) and the bound verifier to read it. Not planned; it is his.
- **Standing:** PR-132's FF-9. Every full oracle is RED on `test_stranger`, so each unit reports its named modules and the RED isolated to that cause.

## §8 The cut

- **U1** (one maker; red commit, then code; its own door):
  - Starts now, beside the ride-back. Its paths are disjoint from what PR-135 lists — I did not read the ride-back plan's own path list. The one shared file is the regenerated map.
  - Done =
    - the red and green runs with the first-failure text;
    - each σ diff with its red;
    - module walls before and after;
    - the shard recomputed and not 1 or 6;
    - `test_archmap`/`test_suite_integrity`/`test_memberships` green;
    - the 14-file diff empty.
- **U2** (one maker; its own door):
  - After U1 is integrated, after the ride-back's migration and 0127's second amendment (PR-135 (3)), and after FF-1.
  - Done =
    - the red at ⑤, then green;
    - the migration σ runs;
    - runs of `test_memberships`, `test_confession`, `test_reassess_identity`, `test_criteria_people`, `test_rls_probe`, `test_migrations`, `test_tenant_coherence`, `test_access_matrix`, `test_archmap`, `test_suite_integrity`;
    - captured `version()`, the btree_gist `extversion`/`trusted`, and the apply time;
    - db-apply green in the orchestrator's oracle;
    - the 14-file diff empty.

## §9 What I could not establish

- The PostgreSQL minor used today, btree_gist's `trusted` flag and presence in the current image, RDS support for it and who may create it there.
- The UNIQUE-before-EXCLUDE order in `test_memberships.py:358`.
- All PostgreSQL behaviour marked "my understanding".
- The runtimes and the migration's apply cost.
- The content of the 8 shapes × 4 domains.
- Whether the snapshot cites exactly the four residents: I read `people.py:389–411` and `:1064–1066` but did not run it.
- The no-overlap claim over all fixtures is a reading of the 58 sites, not a run.
- Whether any in-flight unit touches `people.py` or `test_criteria_people.py`.
- The E\* status of W1 and whether journey 5's bullet is stale.
