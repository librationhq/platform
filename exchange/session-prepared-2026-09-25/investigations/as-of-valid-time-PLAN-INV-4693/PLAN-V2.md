*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` in this copy (records door 4537, B4: the account name in such a path is person-data by shape); nothing else differs from the report the agent wrote.*

*Saved by the orchestrator from investigator 4693's own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 2 of 2 in that transcript.*

# PLAN v2 — the as-of question's valid-time half, with the 23P01 leg (INVESTIGATOR 4693, under PR-139)

## Basis

- **W2** (`~/.codex/worktrees/platform-landing/Libration AI Platform`):
  - HEAD is `0425c9f981a8cb5e9e357b9ec8c92dd5ebb8d3a5`, tree `0d02499a5070649507042c486ed2c5c3cb32dbc3`.
  - `git status --short` prints 0 lines.
  - `git rev-list --count origin/main..HEAD` = **147** (`origin/main` = `ac26388c`).
  - `git diff --stat 1be34465 HEAD` lists one file, `packages/spine/tests/test_governed_handoff_races.py`. So every anchor below sits in a file unchanged since v1's tip.
  - I re-took the load-bearing anchors with `grep -n` at `0425c9f9`, and all hold. One correction: `T2` in `test_criteria_people.py` is `:23`, not v1's `:24`.
  - `git diff --stat 1be34465 HEAD -- packages/spine/criteria packages/spine/tests/test_criteria_people.py packages/spine/tests/test_living_loop.py packages/spine/tests/test_tenancy_guard.py db ARCHITECTURE_MAP.md tools/stranger_sources.json` prints nothing.
- **C** (records checkout):
  - HEAD is `07e61b7f` (PR-139). I read PR-139 whole; its (2)–(5) are this plan's instructions.
  - I also read PR-138 (4), the queue order.
- **Door 4701's report** was read whole at `…/scratchpad/4701/REPORT.md`.
- **The measurement** was read whole: `C/exchange/session-prepared-2026-09-25/btree-gist-measure-20260930/probe.sql`, `probe.out` and `psql-exit.txt` (`psql exit=0`, with `\set ON_ERROR_STOP off`, `probe.sql:1`).
  - `probe.out:42` "unterminated quoted string" is the orchestrator's echo slip at `probe.sql:17`. It truncates the heading at `probe.out:43` only; the statements at `probe.sql:18–23` ran (`probe.out:44–45`).
  - The out file interleaves stdout and stderr, so I cite errors by their `probe.sql:<line>` prefix.
- **Effort:** my definition pins extra-high and the founder asked for high. I ran as defined.
- **What I ran:** read-only commands only. No `cd` in any chain this run. No container, no database test, nothing edited.
- **Scratch files** (`…/scratchpad/4693/`): `stamp_sites.py`, which classifies fixture insert sites, plus v1's scripts.

## §0 What exists

**0.1 System time (W2-only).**
- **What it is:** `console/ledger.py::read_ledger_as_recorded:290`, "Stored timestamp selection, never a reconstruction of knowledge at T" (`:261`).
- **Its route:** `GET /api/console/cards/{card_id}/ledger/as-recorded`, behind `require_operator` (`api/console_api.py:933–958`).
- **What it does:**
  - one SELECT of the tenant chain;
  - `recorded_at <= cutoff` (`ledger.py:320`);
  - it refuses a naive cutoff (`:300–303`);
  - its `not_established` list (`:336–339`) names commit-time visibility, pending/unsealed facts, "graph or membership history", past/current card state, and authenticated time.
- **Witnessed by:** `test_ledger_as_recorded.py:89, :143, :171, :189`.
- **Not on main:** `git show origin/main:packages/spine/tests/test_ledger_as_recorded.py` → "exists on disk, but not in 'origin/main'".
- **What AC-9 needs beyond it** (`GROUNDWORK.md:295–297`):
  - membership and graph history at T;
  - card state at T;
  - G-A9-b;
  - the 23P01 leg;
  - authenticated time. The stranger's only authenticated time is each checkpoint's genTime (`verifier/verify_libration_export.py:69–73`).

**0.2 The memberships mirror, the only table with a validity interval.**
- **Columns:** `valid_from`/`valid_to`, `source`, `as_of`, `mirrored_at DEFAULT now()` (`0050:91–95`), and `superseded_at` (`0051:77–78`).
- **CHECKs:**
  - validity runs forward (`0050:110–111`);
  - `as_of <= mirrored_at` (`:114–115`);
  - clocks 2000–2100 (`:117–125`);
  - `superseded_at >= mirrored_at` (`0051:80–86`).
- **Keys and index:**
  - natural key `UNIQUE (tenant_id, member_ref, entity_ref, relation, valid_from, source)`, **not partial** (`0051:71–74`);
  - index `memberships_by_entity_in_window` (`0050:142–143`);
  - RLS ENABLE plus FORCE (`0050:128–131`).
- **ALWAYS trigger** (`0051:88–132`):
  - DELETE refused (`:91–95`);
  - an INSERT with `as_of > now()` refused (`:98–105`);
  - re-opening a superseded row refused, "this belief was already superseded and is closed" (`:107–109`);
  - any other rewrite refused (`:111–123`).
- **Transitions admitted:**
  - insert live;
  - insert born-superseded (no rule forbids it; `test_criteria_people.py:64–76` does it);
  - live → superseded, once.
- **The belief clocks are writer-supplied.** "**Both values are supplied by the writer**" (`0051:35–36`). No rule ties `mirrored_at` or `superseded_at` to `now()`; only `as_of` is checked (`:98–105`).
- **Fixture count.** Of **60** insert sites that write the mirror, **59** stamp `mirrored_at` themselves.
  - The 60 are the door's 64 (`git grep -c -i 'INTO spine\.memberships\|INTO {TABLE}' -- packages/spine/tests`, 64 in 49 files) minus 4 in `test_assignment.py`, whose `TABLE = "spine.assignment_states"` (`:34`).
  - The 60th, `test_rls_probe.py:130`, takes the column default.
  - Measured by `python3 …/4693/stamp_sites.py`.
  - **4** supersession sites also stamp `superseded_at` themselves: `test_confession.py:2875`, `test_living_candidate.py:215`, `test_memberships.py:382`, `test_reassess_identity.py:90`.
- **Readers of the mirror.** v1's "only lawful reader" is **struck**. `criteria/people.py` holds the active-card guard, and that is why the new read goes there, not because it is the only reader. Four other product modules read the mirror:
  - `notify/confession.py:158–165` (by member, `superseded_at IS NULL`) and `:1553` (by sealed id);
  - `notify/send.py:468–486` (by sealed id; it resolves superseded memberships on purpose, `:433–437`);
  - `notify/reassess.py:135` (by sealed id);
  - `notify/restore_reach.py:637` (joined from sealed traces).
  - None reads by place with belief bounds, and none returns superseded beliefs by place.
- **`resolve_people:337`:**
  - reads current belief only, `superseded_at IS NULL` with a validity window (`:389–396`);
  - calls `assert_session_tenant` (`:370`) and `assert_active_card` (`:223`);
  - `assert_active_card`'s query carries its own `tenant_id = %s` and never reads the session (`:248–249`), and refuses terminal cards (`:263–265`);
  - it names case-skewed refs (`possible_ref_case_mismatch`, `:426–433`, `:452`).
- **Declared reasons share the trace field.** A declared reason's `membership_ref` is the dependency id (`:583`), and traces seal `[r.membership_ref for r in p.reasons]` (`:1064–1066`).
- **§5.5** (`ARCHITECTURE.md:484–489`): "queryable only through the criteria engine's typed joins … reads outside an active card context are access-logged anomalies". No access log exists (`people.py:22–27`).
- **The mirror's product writer: NOT FOUND.** Every write is test SQL; the only other hit is `REHEARSAL.md:173`.

**0.3 The graph: no valid-time axis.**
- `graph_releases` has no timestamp (`0031:57–64`); `releases.ratified_at` is a `date` (`0005:23`).
- Pinning "lands with tenant activation" (`0005:11–12`).
- Per card, the assessment pins its release (`impact_snapshots.graph_release_ref`, `0006:138`; `ARCHITECTURE.md:491–494`). That is system time.

**0.4 Constraints and extensions.**
- No exclusion constraint exists. The only extension is pgcrypto, created in a migration (`0092:34–38`), and the runbook step quoted at `infra/README.md:71–73` verifies it.
- **Tests:** `pgvector/pgvector:pg18` (`db_util.py:10`), applied as `postgres` (`db_util.py:74–78`; `apply_harness.py:31–33`).
- **Deployed shape:** "GATE A SCAFFOLD — REVIEWED TEXT, NOT AN ACT" (`infra/rds.tf:2`), `engine_version = "18"` (`:20`), master `spine_master` (`:35`); "MIGRATIONS run as the schema owner" (`infra/migrate.sh:28`).
- **Measured on the suite's image** (`probe.out`):
  - **server:** PostgreSQL 18.6 (`:4`);
  - **offered:** `btree_gist` 1.2–1.8, `superuser t`, `trusted t`, as `pgcrypto` 1.3–1.4 (`:10–18`);
  - **`WITHOUT OVERLAPS` over text without the extension:** "42704: data type text has no default operator class for access method "gist"" (`:22`);
  - **with the extension, the same table is created** (`:26–27`);
  - **`WITHOUT OVERLAPS` refused in three shapes** — over an expression, with `WHERE`, and in `CREATE UNIQUE INDEX`: three 42601 syntax errors (`:30`, `:34`, `:38`);
  - **the plan's partial EXCLUDE:**
    - refuses a live overlap with a new `valid_from` as **23P01** "m_one_live_window" (`probe.sql:26`, `probe.out:49–53`), with a DETAIL printing the key, member and place included (`:50`);
    - answers an identical row first with the natural key's **23505** (`probe.sql:28`, `:55–59`);
    - admits a different source (`:62`), a correction over a superseded window (`:64–65`), and adjacent half-open terms (`:67–68`), ending with 5 rows, 4 of them live (`:71`);
  - **0** SECURITY DEFINER functions come with the extension (`:77`);
  - **a NOSUPERUSER database owner created it** (`:84–87`).

**0.5 Witnessed today.**
- `test_memberships` (shard 6; privacy carve-out):
  - column set pinned whole (`:291–322`);
  - `pg_rewrite` closure (`:182–222`);
  - duplicate → `UniqueViolation` (`:352–363`);
  - supersede-then-mirror (`:365–385`).
- `test_criteria_people`: window, supersession, active-card and session witnesses (`:94–657`).
- No test names 23P01.

## §1 The design

**1.1 U1 — the read.** One function and one frozen dataclass in `packages/spine/criteria/people.py`.

- **Row type** `MembershipBelief`: `membership_id: str`, `member_ref`, `entity_ref`, `relation`, `source`, `valid_from`, `valid_to`, `mirrored_at`, `superseded_at`.
  - Each row carries its stamps **as stored now**. A belief held at K and retracted later shows its later `superseded_at`.
- **Signature:** `memberships_believed_at(cur, *, tenant_id, card_id, entities, valid_at, known_at) -> tuple[MembershipBelief, ...]`.
- **Docstring first line** (the map prints it): *"Memberships valid at `valid_at` as the mirror's belief stamps held them at `known_at` — belief is `mirrored_at`/`superseded_at`, never the column `as_of`."*
- **Guards, in order:**
  1. `valid_at` and `known_at` must be timezone-aware datetimes, else `TypeError` naming the parameter and "timezone-AWARE". This is the incumbent wording (`people.py:350–356`).
  2. `entities` is a `str` → `TypeError` "… a collection of place refs, not one string". Otherwise `places = sorted(set(entities))`; empty → `ValueError` "no place was asked about …".
  3. `assert_session_tenant(cur, tenant_id)` (`tenancy.py:78`).
     - **This is the only belt on a superuser or BYPASSRLS connection.** RLS does not bind there. Guard 4's query names the campus and never reads the session (`people.py:248–249`). Both statements below carry `tenant_id = %(t)s`. `test_tenancy_guard`'s tooth one is satisfied module-wide by `resolve_people`'s call (`:370`).
     - So deleting this call would let a session with no authority over the campus read it. That is a security refusal; its witness is §5 W4(b).
  4. `assert_active_card(cur, tenant_id, card_id)`, reused. It refuses missing, foreign-tenant, unreadable and terminal cards.
  5. Statement 1: `"SELECT statement_timestamp(), min(mirrored_at) FROM spine.memberships WHERE tenant_id = %(t)s"`.
     - `known_at >` the database clock → `ValueError` "… later than the database clock …".
     - The minimum is NULL, or `known_at < min` → `ValueError` "… nothing was mirrored anywhere on this campus at or before known_at; this refusal is campus-wide, not per place …".
  6. Statement 2, written as adjacent string literals so the AST holds **one constant**:
     ```
     "SELECT membership_id, member_ref, entity_ref, relation, source, valid_from, valid_to, "
     "mirrored_at, superseded_at FROM spine.memberships "
     "WHERE tenant_id = %(t)s AND entity_ref = ANY(%(places)s) "
     "AND mirrored_at <= %(known)s AND (superseded_at IS NULL OR superseded_at > %(known)s) "
     "AND valid_from <= %(valid)s AND (valid_to IS NULL OR valid_to > %(valid)s) "
     "ORDER BY entity_ref, member_ref, relation, source, valid_from, membership_id"
     ```
     - Then `membership_id` is converted with `str()`, as `people.py:411` does.
- **Placeholders: one style, named, throughout.** psycopg is pinned at `==3.3.4`, which refuses mixed placeholder styles (door 4701, A2).
- **What `test_tenancy_guard` requires of these strings:**
  - Tooth two reads SQL "in whole string constants — including concatenated and f-string parts, which FLAG conservatively" (`:161–162`).
  - It demands, **in the same constant**, `_SCOPING` (`:199–210`): `(?<!SET )tenant_id\s*=\s*%(?:s|\([^)]*\)s)` or a join-leg.
  - So: no f-string, no `+` assembly. Both statements must carry `tenant_id = %(t)s`.
  - `test_NO_MODULE_KEEPS_A_PRIVATE_COPY_OF_THE_LAW` (`:682–713`) forbids any non-docstring string holding `spine.current_tenant()` or `current_setting('app.tenant_id'`. So the RLS clause is not an option.
  - No refusal message may contain `FROM|JOIN|UPDATE|INTO spine.<table>`: `_TOUCHES` (`:212–218`) reads messages as SQL.
- **Conventions:**
  - belief `[mirrored_at, superseded_at)` and validity `[valid_from, valid_to)`, both half-open;
  - `known_at = min(mirrored_at)` is admitted;
  - the same validity edge as `resolve_people` (`:394–395`).
- **Transactions and locks:** the caller's cursor, no transaction of its own, AccessShare only. No writes, no timeout.
  - `ponytail:` bounded by the place list and served by `memberships_by_entity_in_window`.
- **Failures:** worker death leaves nothing to undo. Driver errors propagate. The future check uses the database clock.
- **The docstring states, besides the first line:**
  - **An empty tuple** means no belief about these places, valid at `valid_at`, was recorded as held at `known_at`. It never means nobody was there.
  - **Refusal (b) is campus-wide.** A place never mirrored, or a class not yet mirrored at K, returns empty.
  - **Refs match exactly.** A place ref that differs from the mirror's only by case matches nothing and is **not reported**; `possible_ref_case_mismatch` (`:426–433`) is not carried.
  - **The stamps are writer-asserted** (`0051:35–36`).
    - A later write with a past `mirrored_at`, or a backdated supersession, changes a past answer.
    - A supersession stamped in the future leaves the old belief "held" until then.
    - The incumbent writer at `test_confession.py:2875–2892` already makes a belief and its correction both held for K in [NOW, NOW+2h).
  - No commit-time visibility.
  - The graph release in force is not answered. Terminal cards are refused. Retention ages superseded rows out (`ARCHITECTURE.md:1816–1817`).
  - **The capability it adds (§2).** Application code under any active card of the campus can read **retracted beliefs about who was at a place, with their validity and belief bounds**. No incumbent read returns superseded beliefs by place.
- **Not built:** a route, view, console field or export field (§5.5); terminal cards (FF-2); the graph; the SIS adapter; database-stamped belief (FF-12).

**1.2 U2 — the 23P01 leg (planned now; BUILT only after FF-11 is ruled, PR-139 (5)).** One migration; its number is assigned at landing (SR-3).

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
VALUES ('NNNN', '(computed by the apply harness at apply time)');
COMMIT;
```

- **The measurement settles the mechanism** (0.4):
  - `WITHOUT OVERLAPS` cannot be partial or take an expression;
  - this exact shape refuses an overlap with 23P01, lets an identical row hit 23505 first, and admits a different source, a correction and adjacency.
- **The COMMENT literal** must avoid L6 spellings (`test_migrations.py:1321–1379`; literals are not stripped), and must avoid email and phone shapes (`:1937`).
- **The writer contract:** supersede first, then insert, in one transaction.
- **Concurrent writers:** that one waits for another's transaction was **not measured**.
- **The table is empty** in every shape, because no migration seeds it.
- **For a populated database**, run a counts-only overlap check before the act.
- **The 23P01 DETAIL prints member and place** (`probe.out:50`), as the 23505 DETAIL does (`:56`). No writer may log DETAIL.

**1.3 The interface G-A9-b compares against.**
- The signature and the predicate above: tenant ∧ place ∈ places ∧ `mirrored_at ≤ K` ∧ (`superseded_at` null ∨ `> K`) ∧ `valid_from ≤ T` ∧ (`valid_to` null ∨ `> T`).
- The refusals: the future K, and K before the campus's first mirroring.
- The write rule: a live insert overlapping a live row with the same five-part key and half-open range → 23P01. "Live" means NULL now, not relative to K.
- The floor's "8 shapes × 4 domains" are **not named** in `MERGED_FLOORS_PROPOSAL.md:61`. The reference model's basis waits on FF-12.

## §2 What the machine may not do, and what it adds

- **It never:**
  - serves membership history on a route, view, console surface or export;
  - reads outside an active card of the named campus, or for a session that is not that campus's;
  - answers a K the database has not reached, or a K before the campus's first mirroring;
  - writes, seals or sends;
  - resolves an overlap by choosing a row;
  - supersedes automatically;
  - claims commit-time or database-clock belief;
  - claims the graph release in force;
  - puts member refs in its own refusal messages.
- **It adds** (PR-139 (2) A9; into the founder's digest): application code, under **any** active card of the campus, can read **retracted (superseded) beliefs about who was at a place**, with their validity and belief bounds.
  - This is inside §5.5's letter (`ARCHITECTURE.md:484–489`; `0051:24–30`). It is not a widening of who may authorize what.
  - **Residual:** `entities` is caller-supplied, as `resolve_people`'s expansion is. The card is a context key, not a binding to its own places.
- **What ledger row G-A9-a may claim after U1** (W2-only; nothing on `main`), in three parts:
  - **(i) System time over `spine.events`:** a stored-`recorded_at` selection of one card's sealed events exists, W2-only, "never a reconstruction of knowledge at T". U1 does not change it.
  - **(ii) Valid time over memberships:** a library read answering validity × **writer-asserted** belief stamps. Rows only, inside an active card, no route. Witnessed by W1–W5; W1 is not an E\* test.
  - **(iii) The graph:** nothing. There is no valid-time axis.
  - **No row is promoted.** G-A9-a stays RED on `main` with its floor `UNMEASURED`; any move goes through PR-126 (1).
  - `test_capability_ledger.py:652–655` refuses a RED row that names a mechanism unless the capability says "in flight".
  - After U2, G-A9-c would hold a 23P01 leg over one table, not the floor's four domains.

## §3 What a person sees

- **Reporter, operator, recipient, verifier:** nothing changes on any surface. The console's "graph or membership history" disclaimer stays true.
- **Maintainer:** after U2, an overlapping live SIS write is refused with 23P01. No adapter exists yet.
- **Words:** none needed, none seated, none invented. `git grep` of `web/src/console/lexicon.ts` and `exchange/SEATED_SENTENCES_2026-09-24.md` for as-of, membership and valid-time words prints nothing. Refusals are machine-facing code strings.

## §4 The paths

- **U1-W (witness maker):** `packages/spine/tests/test_criteria_people.py` only.
  - Append class `WhatWasTrueAtT` above `if __name__` (`:688`).
  - Add two module-level imports: `from packages.spine.criteria import people` and `from packages.spine.tests import test_living_loop as living`.
- **U1-B (build maker):** `packages/spine/criteria/people.py` (the row type and the function), and `ARCHITECTURE_MAP.md` via `python3 tools/archmap.py > ARCHITECTURE_MAP.md`.
  - The build maker never edits the witness file. A wrong witness → stop and report.
- **U2 (planned):** a witness maker appends ⑤ to W1. A build maker adds `db/migrations/NNNN_one_live_window_per_membership.sql` and regenerates the map.

**Incumbent instruments, each with its verdict:**
- **`test_migrations`:**
  - U1 does not move it.
  - U2 must take the next number (`:1478–1482`), self-record (`:1484–1491`), and create no table (`:1539–1563`).
  - U2 uses no L6 shape (`:1565–1598`; confirmed by door 4701).
  - Anchors unmoved: ALWAYS **104** (`:1716`), ENABLE RLS **63** (`:1722`), `rls_law` (`:1879–1898`).
- **`test_archmap`:** U1 moves the people.py block (`MAP:282–297`). U2 moves "**127 migrations**" (`MAP:1133`) and adds one row of zeros.
- **`test_suite_integrity`:** the new class calls `db_util.start_db()` itself; no skip; it sits above `if __name__`.
- **`test_tenancy_guard`:**
  - Tooth one (`:537–601`, the text check at `:581–582`) is already satisfied by people.py, so it cannot witness the new call. W4(b) does.
  - Tooth two (`:603–639`) is unmoved **if** both statements are single literal constants carrying `tenant_id = %(t)s` and no message names `FROM spine.`.
  - The private-copy test (`:682–713`) is unmoved if no string holds `spine.current_tenant()`.
- **Unmoved:**
  - `test_memberships` (U2 is measured compatible, `probe.out:55–68`);
  - `test_tenant_coherence` (FK only);
  - `test_rls_probe` (drops only `c`/`f`, `:172–175`);
  - `test_access_matrix` (`relkind` `r/v/m/p`, `:163–165`);
  - `test_assignment_words`, `test_console_lexicon` + `DESIGN.md` §11, `test_human_act_actor`, `test_notice_templates`;
  - `test_living_loop` (imported, unchanged);
  - db-apply (the extension brings 0 SECURITY DEFINER functions, `probe.out:77`).
- **U2 only:**
  - `test_migration_release::test_current_corpus_bootstrap_and_unchanged_repeat` (`:266–281`) applies the whole corpus through `infra/migrate.py` with a `postgres` owner DSN (`:194–196`). U2's statements pass the envelope (`infra/migrate.py:148–163`).
  - Journey 4's capture leg (`test_journey_4_maintainer_recovers.py:494`, bound) compares captured versions with the ledger.
  - Both are unmoved by reading.
- **`test_capability_ledger`** (bound): unmoved; the ledger is not edited.
- **The 14 bound files** — `tests/__init__.py`, `db_util.py`, `local_tsa.py`, `stranger_capture.py`, `test_capability_ledger.py`, journeys 1–5, `test_living_loop.py`, `test_third_party_verifier.py`, `tools/stranger.py`, `verifier/verify_libration_export.py`: **none changed**. Evidence: `git diff --stat <base> HEAD -- <14>` is empty.
- **Sealed set:** none touched.
- **Journey 5's bullet** (`:39–42`) stays true of the card question.

## §5 The witnesses, red-first

**Where and what it costs.**
- All live in `test_criteria_people.py::WhatWasTrueAtT`, shard 4 at `0425c9f9`: 153 modules, sizes 26/26/26/25/25/25, `test_criteria_people 4`, `test_memberships 6` (read-only `partition(discover(),6)`). Appending a class moves nothing.
- **Projected** +15 to +25 s on shard 4 (553.0 s):
  - floor: `test_memberships` 15.51 s whole-module;
  - ceiling: `test_living_loop` 25.05 s (INV-4507 table `:93`, `:91`; serial, at `cc207fd5`).
  - Provisional.
- Recompute the shard at build time; the ride-back adds modules.

**Setup (`setUpClass`).**
- `db_util.start_db()`, then `living.prepare_living_campus(cls)` (`test_living_loop.py:404`):
  - the superuser autocommit connection (`:420`), session set to T1 (`:422`);
  - four residents at `space-loop-hall`, valid from NOW−30d, mirrored at NOW (`:452–460`);
  - Wren's declaration (`:487–491`).
- Tenant 2 inserted with `test_criteria_people.py:52–55`'s idiom.
- `_report`, `_beat`, `_understanding` = `living.LivingLoop._report/_beat/_understanding` (`:702`, `:558`, `:513`), the journey-1 idiom (`test_journey_1_member_reports.py:229–231`).

**Build-free runs FAIL and ERROR nowhere** (PR-139 (2) A1). Everything the maker needs to hold to:
- **No new product name at module or class level.** Every call goes through `_fn()`:
  ```python
  fn = getattr(people, "memberships_believed_at", None)
  self.assertTrue(callable(fn), "no belief-time read: people.memberships_believed_at does not exist")
  return fn
  ```
- `_fn()` is fetched **before** any `assertRaises` block.
- **Comparisons are on plain tuples**: `(member_ref, entity_ref, relation, source, valid_from, valid_to, mirrored_at, superseded_at)`.
- **Both sides are sorted in Python** with `key=lambda t: tuple((v is None, v) for v in t)`, so a sabotage yields a FAIL, not a `None`-vs-datetime ERROR.
- **History writes go through `_write(cur, sql, params)`**, which turns any `psycopg.Error` into `self.fail(f"history write refused: {e.sqlstate} {e.diag.constraint_name}")`. No DETAIL is printed.
- **Waits:** only `db_util`'s bounded readiness (600 s run timeout, 60 × 1 s, then 2 s, `db_util.py:60–73`).
- No skip, no sleep, no trigger disablement. The beat's `now=NOW` is its domain input.

**1. W1 — integration witness with an end-to-end prologue.** Not an E\* candidate by the doctrine's §2 letter: the feature has, by design, no public entry.
- **Failure mode:** the answer to "valid at T, believed at K" disagrees with the stamps written or with the sealed assessment.
- **① The report:** the member POSTs `/api/reports` through `_report`.
- **② The beat:**
  - One beat. Assert `errors == {}` and one understood-and-drafted card, in journey 1's shape (`:476–477`).
  - Read the card's `impact_snapshots.inclusion_traces`. Assert exactly one snapshot — *predicted, not run*.
  - Keep `refs ∩ {every T1 membership_id}` from its `reason_refs`. This excludes declared reasons (`people.py:583`) (A3).
- **③ History, every write through `_write`:**
  - **T2** `loop-wren`@hall, residence, sis.housing, valid [NOW−30d, ∞), `as_of` NOW−1h, mirrored at NOW. These clocks let the tenant sabotage bite at q1 (A5).
  - **In one transaction:** supersede tam at NOW+1h, then mirror tam at [NOW−29d, NOW−3d), `as_of` NOW+30m, mirrored at NOW+1h.
  - **Mirrored at NOW+2h** (`as_of` NOW+90m):
    - `loop-late` [NOW−10d, ∞);
    - `loop-term` [NOW−60d, NOW−20d) and [NOW−20d, ∞);
    - okafor `role`@hall;
    - okafor residence@hall from `sis.registrar`;
    - wren residence@`space-loop-annex`.
- **④ Queries** over places `[hall]`, as (valid, known):
  - q1 (NOW, NOW)
  - q2 (NOW, NOW+3h)
  - q3 (NOW−5d, NOW+3h)
  - q4 (NOW−20d, NOW+3h)
  - q5 (NOW−5d, NOW+1h)
- **What each is compared with:**
  - Each query is compared with a pure in-test reference computed over the tuples the test wrote, plus the fixture's constants.
  - q1's ids equal the snapshot's membership refs.
  - Non-vacuity: the five references are pairwise distinct.
- **⑤ (U2)** Mirror wren@hall [NOW−5d, ∞) directly:
  - `assertRaises(psycopg.errors.ExclusionViolation)`;
  - `sqlstate == "23P01"`;
  - `diag.constraint_name == "memberships_one_live_window_per_source"`;
  - then q2 is re-asked and is unchanged.
- **Surfaces read:** the route JSON, the beat dict, the sealed snapshot row, the return values, the psycopg error.
- **First red:**
  - U1: the presence assertion at q1, after ①②③ pass — *predicted, not run*.
  - U2: "ExclusionViolation not raised" at ⑤ — *predicted, not run*. 0051's key includes `valid_from`, and `probe.out:49` shows the built shape refuses this row.
- **σ that redden it:**

  | σ | red at | why |
  |---|---|---|
  | `superseded_at IS NULL` | q1 | tam's original is dropped |
  | drop `mirrored_at <= K` | q1 | late, term, okafor-role and okafor-registrar appear |
  | `superseded_at >= K` | q5 | tam's original appears |
  | `mirrored_at < K` | q1, q5 | |
  | `valid_to >= T` | q4 | term's first window appears |
  | `valid_from < T` | q4 | term's second window is dropped |
  | drop the place predicate | q2 | wren@annex appears |
  | drop the tenant predicate | q1 | T2's wren appears |
  | refusal (b) `<` → `<=` | q1 | q1 sits on the edge |
  | U2: drop the constraint | ⑤ | |
  | U2: drop its WHERE | ③ | tam's correction fails via `_write` |
  | U2: `'[]'` | ③ | term's second window |
  | U2: drop `relation`, `source`, `entity_ref` or `tenant_id` from the key | ③ | okafor-role, okafor-registrar, wren@annex, T2 wren |
  | U2: drop `member_ref` | ERROR in `setUpClass` | the bound fixture's four residents — cannot be made a FAIL without changing a bound file; named |
- **Not refused:** the ORDER BY (both sides are sorted in Python).

**2. W2.** A K the database has not reached is refused.
- **Case:** K = `datetime.now(UTC) + 1 day` → `ValueError` containing "database clock".
- **Positive control:** K = NOW+3h answers.
- **σ:** delete the branch.

**3. W3.** An answer that could only mislead is refused.
- **(a)** K = NOW − 1 s → `ValueError` containing "campus-wide".
- **(b)** `entities=[]` → `ValueError` containing "no place".
- **(c)** `entities="space-loop-hall"` → `TypeError` containing "not one string".
- **Positive control:** K = NOW answers.
- **σ:** delete each refusal.

**4. W4** — privacy and security refusals; carve-out.
- **(a) The card.** With the session on T1, each of these → `ValueError`:
  - a T2 card;
  - an unknown uuid;
  - a non-uuid string;
  - a terminal T1 card (`test_criteria_people.py:296–306` idiom).
- **(b) The session (B1).**
  - Session unset (`set_config('app.tenant_id','',false)`) → `ValueError` containing "no tenant context" (`tenancy.py:104`).
  - Session set to T2 → `ValueError` containing "different campus" (`:118`).
  - Both ask about T1's **live** card.
  - Restore in `finally`. The same call then answers — the positive control.
- **σ:**
  - (a) delete the `assert_active_card` call;
  - (b) delete the `assert_session_tenant` call.
- **Why (b)'s σ bites:** on this superuser connection RLS does not bind. The card check names T1 and never reads the session (`people.py:248–249`). Both statements carry `tenant_id = %(t)s` = T1. Tooth one cannot see the call. Nothing else refuses.
- **The incumbent idiom** is `test_criteria_people.py:531–578`.

**5. W5.** A naive time is refused by the guard, not by arithmetic.
- **(a)** A naive `valid_at` with an aware `known_at` → `TypeError` containing "timezone-AWARE" and "valid_at". This is the subcase that bites (A4).
- **(b)** A naive `known_at` → `TypeError` containing "known_at". It bites only through message identity, because Python's own aware/naive comparison raises a different text.
- **Positive control:** the aware pair answers.
- **σ:** delete the timezone check.

## §6 Decisions for the orchestrator

- **D1** Placement in `test_criteria_people`, shard 4, zero modules moved. Confirmed; recompute at build.
- **D2** The graph is out.
- **D3** Rows only, with A7's conditions.
- **D5** 0051's non-partial UNIQUE stays.
- **D6** W1 is not an E\* candidate. Decided (PR-139 (2)).
- **D7** U2's apply cost lands on every shard. Unmeasured; to be measured.
- **D8** Canon note for the hand: EXCLUDE, because `WITHOUT OVERLAPS` is measured not applicable.
- **D9** The acceptance map's "N13c … 23P01" conflates the PERIOD-FK 23503 case.
- **Open:**
  - **D11** Keep the ORDER BY. First: keep it (deterministic, cheap, unwitnessed). Second: drop it.
  - **D12** Rows return their stamps as stored now. First: this. Second: stamps as they stood at K.

## §7 Forks for the founder

**FF-11 — a second database extension (was FF-1). His because of what the measurement cannot settle.**
- **Measured:**
  - PG 18.6 (`probe.out:4`);
  - `btree_gist` offered and **trusted**, as pgcrypto is (`:10–18`);
  - a NOSUPERUSER database owner created it (`:84–87`);
  - 0 SECURITY DEFINER functions (`:77`);
  - `WITHOUT OVERLAPS` needs it for text (`:22`) and cannot be partial or take an expression (`:30`, `:34`, `:38`);
  - the planned constraint behaves as designed (`:49–71`).
- **Not measured:** RDS. No instance exists (`infra/rds.tf:2`); read the supported list for the engine at the §IV-A sitting.
- **Canon, quoted with its subject:** "System-time is our own append-only pattern (boring, no exotic extension dependency)" (`DECISIONS.md:104–106`) is a sentence about system time. The same decision's valid-time choice is "PG18 native valid-time constraints (`WITHOUT OVERLAPS` …)" (`:86–87`), which canon's spike ran as "temporal PK `WITHOUT OVERLAPS` (btree_gist)" (`RESEARCH.md:849`).
- **What remains his:** that the platform takes a second extension as a **deployment prerequisite**, with a verify line beside pgcrypto's in his runbook. §IV-A step 3 is quoted at `infra/README.md:71–73`; the runbook itself is in `sheets/`.
- **Options:**
  - (a) the extension with the partial EXCLUDE;
  - (b) no extension: an ALWAYS trigger raising 23P01 under a per-key advisory lock. An imitation; the ALWAYS anchor goes 104→105; a race witness becomes mandatory;
  - (c) `WITHOUT OVERLAPS` — measured not viable;
  - (d) defer; G-A9-c stays RED.
- **Recommendation:** first (a) — the same trusted class as the pgcrypto already in the corpus. Second (d) — better than an imitation.
- **Without waiting:** all of U1. U2 is planned; it is built only after he rules.

**FF-12 (new) — can writer-asserted belief stamps ever answer AC-9, or must belief time be stamped by the database? Put to him now, before G-A9-b is planned; its reference model inherits the basis.**
- **Canon's system-time shape** names `recorded_at` (`ARCHITECTURE.md:1801–1802`). The mirror's `mirrored_at` and `superseded_at` are writer-supplied (`0051:35–36`).
- **The same question reaches `events.recorded_at`** (`DEFAULT now()`, `0002:121`), under the as-recorded read.
- **Options:**
  - **(a) Keep the writer stamps, disclosed (as U1 builds).**
    - Costs 0 now.
    - Forecloses promoting the membership half under a strong reading of AC-9. G-A9-b would be re-based if he later chooses otherwise.
  - **(b) The database stamps in place.** 0051's trigger sets `mirrored_at` at insert and `superseded_at` at supersession.
    - One migration replacing the trigger function. L6's `CREATE OR REPLACE FUNCTION` → an `ALLOWED_WEAKENINGS` entry plus a `named=` re-witness in `db/apply_harness.py` → the ruling-64 ceremony.
    - The 59 insert sites and 4 supersession sites that stamp their own time (§0.2) would have their values **overridden** under an overwrite rule, or **rewritten** under a refusal rule. The refusal rule touches 49 files, **4 of them bound** (`test_living_loop.py`, `test_journey_1…`, `test_journey_2…`, `test_third_party_verifier.py`) — his re-binding.
    - `test_memberships`' clock witnesses (`:113`, `:131`, `:324`, `:387`; carve-out, shard 6) change meaning.
    - W1 would be rewritten.
    - Forecloses any back-dated belief.
  - **(c) A database-stamped belief column beside the writer's** (canon's `recorded_at`, plus a stamped retraction time).
    - One migration adding two columns and a trigger.
    - `test_memberships`' whole-column pin (`:291–322`) must name them: a ruled change to a carve-out witness.
    - U1's predicate would move to the new columns and W1 would be rewritten: one follow-on unit.
    - No fixture or bound file changes.
    - Forecloses nothing; keeps the source's claim.
  - **Under every option,** `now()` is transaction-start time, so commit-time visibility stays unestablished.
- **Recommendation:** first (c) — the system's own clock in canon's own word, without discarding input or touching a bound file. Second (a) — honest if he reads "as-recorded" literally, as the as-recorded read does.
- **Without waiting:** U1 as planned; its disclosed limits stand. U2, after FF-11. The G-A9-b plan waits for this ruling.

**Carried unchanged.**
- **FF-2:** the read on a closed card (§5.5 "active card"). First: active only. Second: admit closed cards once §7.4's access log exists.
- **FF-3:** the stranger's leg — membership history in the export, and the bound verifier reading it.
- **The digest line (A9, not a fork):** §2's new capability.
- **PR-132 FF-9 stands:** the full oracle is RED on `test_stranger`.

## §8 The cut

- **U1 — two agents, beside the ride-back** (PR-139 (5)). Paths disjoint: the SMS branch touches `test_governed_handoff*.py` and `triage/handoff.py`, and the ride-back witness branch is at its base (door 4701's diffs). The map is shared — whichever unit integrates second regenerates it.
  - **U1-W (witness maker)** commits W1 ①–④ and W2–W5.
    - Done = a run on the unbuilt tree showing every test a **FAIL** at `_fn()`'s assertion, with **zero ERRORs**, including the rest of `test_criteria_people`.
  - **U1-B (build maker)**, on U1-W's tip, adds the code and the map.
    - Done =
      - the witnesses green;
      - each σ in §5 as a one-hunk diff with its red — W4(b)'s σ included;
      - module walls before and after;
      - the shard recomputed and not 1 or 6;
      - `test_tenancy_guard`, `test_archmap`, `test_suite_integrity` and `test_memberships` green;
      - the map diff;
      - the 14-file diff empty.
  - One ordinary door over the pair, which built none of it.
- **U2 — planned here; built only after FF-11 is ruled.** It also waits for the ride-back's migration; under PR-138 (4) the in-place 0127 amendment may run beside. Witness maker, then build maker.
  - Done =
    - ⑤ red, then green;
    - U2's σ rows, each a FAIL except `member_ref`'s named ERROR;
    - runs of `test_memberships`, `test_confession`, `test_reassess_identity`, `test_criteria_people`, `test_rls_probe`, `test_migrations`, `test_migration_release`, `test_journey_4_maintainer_recovers`, `test_tenant_coherence`, `test_access_matrix`, `test_archmap`, `test_suite_integrity`;
    - the apply time;
    - db-apply green in the orchestrator's oracle;
    - the 14-file diff empty;
    - the full oracle RED only on PR-132's cause, its whole output kept.

**THE INTERFACE THE WITNESSES FIX** — the build must meet every name here:
- **Module:** `packages.spine.criteria.people`. **Function:** `memberships_believed_at(cur, *, tenant_id, card_id, entities, valid_at, known_at)`.
- **Return:** an iterable of rows with attributes `membership_id` (str), `member_ref`, `entity_ref`, `relation`, `source`, `valid_from`, `valid_to`, `mirrored_at`, `superseded_at`.
  - The witnesses name no row type. The build names it `MembershipBelief`, with its docstring's first line as in §1.1.
- **Semantics:** §1.3's predicate. Stamps are returned as stored now.
- **Refusals and their substrings:**
  - `TypeError` "timezone-AWARE" plus the parameter name;
  - `TypeError` "not one string";
  - `ValueError` "no place";
  - `ValueError` "database clock";
  - `ValueError` "campus-wide";
  - the incumbent `ValueError`s "no tenant context" and "different campus" (`tenancy.py:104`, `:118`);
  - the incumbent `assert_active_card` refusals.
- **U2:** constraint `memberships_one_live_window_per_source`, SQLSTATE `23P01`, `psycopg.errors.ExclusionViolation`.
- **Fixture names** (bound, read-only): `living.prepare_living_campus`, `LivingLoop._report`/`_beat`/`_understanding`, `NOW`, `T1`, `HALL`, `ANNEX`, `WREN`, `OKAFOR`, `NADIA`, `TAM`.

## §9 What I could not establish

- **Not run — predicted, from reading:**
  - every first red and σ outcome;
  - one beat drafting once with `errors == {}` on this campus;
  - one snapshot per card;
  - q1 equalling the snapshot's refs after the intersection.
- **Not measured:**
  - RDS support for `btree_gist`;
  - concurrent exclusion waits;
  - U2's apply cost;
  - the runtimes;
  - which `btree_gist` version `CREATE EXTENSION` installed (not printed; 1.2–1.8 are offered).
- **Not a run:** the absence of live same-key overlaps across the 60 fixture sites is a reading.
- **Not named in the lawful basis:** the floor's shapes and domains.
- **Not checked by me:** in-flight units other than the branches door 4701 diffed.
- **Not assigned in PR-139:** the batch numbers of FF-2 and FF-3.

## What changed since v1

- **B1** → §5 W4(b), plus §1.1 guard 3's note on why nothing else refuses on the superuser connection.
- **A1** → §5's preamble (`_fn()`, no new name at module or class level, tuples) and §8 U1-W's "FAIL, zero ERROR".
- **A2** → §1.1: one named style, one literal constant per statement, `tenant_id = %(t)s`; tooth two's rule quoted.
- **A3** → W1 ②: the refs are intersected with membership ids.
- **A4** → W5(a), with (b) kept by message identity.
- **A5** → W1 ③: T2's clocks fixed.
- **A6** → §5's `_write` helper and the U2 σ rows; `member_ref`'s ERROR named.
- **A7** → §1.1's docstring and refusals (empty meaning, campus-wide, bare string, case-skew) and W3.
- **A8** → §0.2: "only lawful reader" struck, the four readers named.
- **A9** → §1.1's docstring, §2, and the digest line in §7.
- **A10** → W1's label and D6.
- **A11** → §4: `test_tenancy_guard` (both teeth and the private-copy test), `test_migration_release`, journey 4's capture leg, `test_capability_ledger`.
- **A12** → FF-11: the measured facts, and D-002 quoted with its subject beside the spike.
- **A13** → §1.1 and the interface: `memberships_believed_at`, `MembershipBelief`, the docstring's first line.
- **A14** → §8: U2 built only after FF-11 (PR-139 (5)).
- **A15** → §5's preamble: both sides sorted in Python with a `None`-safe key.
- **Also corrected:**
  - v1's "58 sites in 46 files" is replaced by §0.2's defined count of 60;
  - FF-11's second recommendation changed from (b) to (d), for the reason given there;
  - FF-12 added under PR-139 (3).
