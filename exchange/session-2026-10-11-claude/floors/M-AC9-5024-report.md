*Saved verbatim by the orchestrating hand from worker 5024's SubagentHandback message (M-AC9, the bitemporal query and harness; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 19:42 IST, 2026-10-11. Disclosure: the text below is the agent's own; nothing added or removed.*

# MAKER 5024: AC-9, the bitemporal "what was known when" query. Report.

I built on main `a2eed0dfb`. Branch `claude/ac9-bitemporal-5024`, worktree `/Users/deepankerseth/Work/.libration-platform-worktrees/ac9-bitemporal-5024`. I committed locally only: nothing pushed, nothing fetched, no pull request. The clock (`date`) read 18:52:28 IST at the start and 19:41:27 IST at the end. My containers at the end: 0 (`docker ps -a` exit 0; `grep -c 5024` → 0).

## What I built: four commits

1. **`acd38e947` — the as-of query.** New file `packages/spine/store/as_of.py`.
   - `card_events(conn, *, tenant_id, card_id)` reads a card's sealed events. It carries the `WHERE tenant_id = %s` predicate and calls `assert_session_tenant`. A card with no sealed events, or a malformed id, raises `LookupError`.
   - `as_of(events, *, recorded_at, effective_at=None)` is pure. It answers what was known at T, effective at E (E defaults to T). It returns `{field: Known(literal, value, justified_by)}`, where `justified_by` is a list of (release id, event id) pairs.
   - **These rules are my reading of canon, not canon's words; door-check them:**
     - A fact is known if `recorded_at <= T`. It is never computed as a seq prefix (residual E-30, PR-145).
     - The effective time is the payload's `effective_at`, else `recorded_at`.
     - The standing fact is the one with the greatest (effective time, seq) among facts not retracted.
     - A `correction.issued` retracts the event its `corrects_event_id` names. Its id joins the proof whenever it retracted a fact that would otherwise outrank the answer.
     - The release cited is the `graph_release` the fact itself sealed.
     - There is one domain: `FIELDS = {route.resolved, route.exception} → "routing"`. A `ponytail:` comment marks this ceiling; the four proof-bearing domains are SEALED — PENDING.
   - **No route.** ARCHITECTURE names none, and `console/ledger.py` flags payload values on the console as an open person-data question.
   - The commit carries its witnesses: the 24 probes, F2 (E-30) and F7 (unsealed card). ARCHITECTURE_MAP.md is regenerated.
2. **`6eb0ed4d8` — the 23P01 leg.** New migration `db/migrations/0129_one_live_window_per_membership.sql`.
   - It adds `CREATE EXTENSION IF NOT EXISTS btree_gist` and the constraint `memberships_one_live_window_per_source`: EXCLUDE over (tenant, member, entity, relation, source, `tstzrange(valid_from, valid_to, '[)')`) WHERE `superseded_at IS NULL`.
   - **Canon did not choose the table; the record did.** Founder ruling 133 (`RULINGS_2026-09-30.md`) was asked of "the constraint that makes two live overlapping beliefs fail loudly" and answered "Take it". The SQL is the as-of plan v5's unit U2 (§4), which door 4701 signed SAFE in round 4 (PR-183; on `e884b36e9`).
   - The header records the number's collision class: other unlanded units also plan the next number, and two files at one number collide on `schema_migrations`' primary key, so the number is taken at integration.
   - The migration adds no trigger and no RLS, so `test_migrations`' anchors stay green and unmoved.
   - Witnesses: an overlapping live belief raises `ExclusionViolation`, sqlstate `23P01`, `diag.constraint_name` equal to the constraint's name. A supersede-first correction is not refused. Two adjacent windows are not refused.
3. **`9aaaaf2d4` — the generative harness** in `packages/spine/tests/test_ac9_bitemporal.py`.
   - Seeded with `SEED = 20261011`, which is printed with the count. `HISTORIES = 1000` is a module constant.
   - Each history has at least 20 events and mixes all six kinds (asserted per history). Histories are sealed by `fold_staging` in shared folds on one database.
   - Each answer is checked against `_reference`, an ascending dictionary fold over the generator's own list. It shares no code with the product and takes only the event id, seq and `recorded_at` from the database. The reference is itself held to the hand-written answers for the 24 probes.
   - Comparison is exact: the literal, the sealed payload, and the whole `justified_by` tuple, so the justification ids must equal the reference's exactly.
   - `KINDS` is the `strata` parameter, and a stratum with no generator is refused. The docstring marks the 8 shapes × 4 domains SEALED — PENDING and carries the 24-probe table, labelled "the hand's derivation of the shape; the sealed lane's fixed 24 are pending".
4. **`e386bd203` — journey 5's bound sentence, corrected in words only, with the re-binding** (ruling 123; PR-187 (1)).
   - Six dated lines follow the "no query, function or route answers…" bullet. The original four lines are byte-identical, and no assertion changed.
   - `tools/stranger_sources.json` moves journey 5's one digest: `f81a6049…` → `fe490f7efb88faadbcb83b649075594cb4fe307c70341a20cc7c47fba906e93a`.
   - The guard's refusal was recorded first, at 19:32:35 IST: `packages.spine.tests.stranger_capture.Refused: source differs from reviewed contract: packages/spine/tests/test_journey_5_verifier_establishes.py` (exit 1). After the digest moved: `check_source: the contract holds` (exit 0).
   - **Register entry heading:** `## 32 (provisional) · 2026-10-11 — journey 5's as-of bullet carries a dated correction, and the named replay re-binds the file (AC-9; rulings 64, 89 and 123; PR-187 (1))`. Two doors are owed: the ordinary door, and the bypass door with ruling 123's question.

## Files changed (numstat against `a2eed0dfb`; line count; sha256, first 16 hex)

| file | numstat | lines | sha256/16 |
|---|---|---|---|
| ARCHITECTURE_MAP.md | +14 −3 | 1629 | 3e24c6f16fcd154f |
| db/migrations/0129_one_live_window_per_membership.sql | +70 −0 | 70 | c0034dcd2c3120e0 |
| exchange/CHECKER_CHANGES.md | +17 −0 | 742 | c386c42eb674bd57 |
| packages/spine/store/as_of.py | +153 −0 | 153 | 59f5e58dc0eed1e5 |
| packages/spine/tests/test_ac9_bitemporal.py | +504 −0 | 504 | cb2773bc4b9d71b4 |
| packages/spine/tests/test_journey_5_verifier_establishes.py | +6 −0 | 364 | fe490f7efb88faad |
| tools/stranger_sources.json | +1 −1 | 27 | 2ab396873b272e84 |

## Red first (verbatim result lines)

- **The product absent** (`as_of.py` moved to my scratch directory), 19:11 IST: `Ran 4 tests in 17.221s` / `FAILED (errors=4)`. All four errors were `ModuleNotFoundError: No module named 'packages.spine.store.as_of'`: the probes, F2, F7 and the harness. The fixed history sealed through the fold.
- **Before migration 0129:** `AssertionError: ExclusionViolation not raised` / `Ran 5 tests in 17.891s` / `FAILED (failures=1)`.
- **First green, 19:12:** `AC-9 seed 20261011: 5024 exact matches of 5024 (1000 histories, 20134 events; answers {'fact': 4290, 'retracted': 25, 'none': 709}); sealed in 29.5s, 33.6s in all` / `Ran 4 tests in 51.423s` / `OK`.

## Sabotages (one module run each, the file restored and its digest checked by my script)

**`as_of.py`:**
- S1, bound `<` instead of `<=`: harness 4816 of 5024; 12 probes FAIL.
- S2, the known set as a seq prefix: only F2 FAILS, and the harness stays at 5024 of 5024. Its folds are serial, so only the isolated witness can see E-30.
- S3, no effective-time filter: 2593 of 5024; all 24 probes FAIL.
- S4, rank by seq alone: 2593 of 5024, then 2536 on a re-run (the instants are drawn from real recorded times, so counts vary); 9 probes FAIL.
- S5, corrections ignored: 4591; 4 probes FAIL.
- S6, corrections dropped from the proof: 4613; 4 probes FAIL.
- S7, an unsealed card answered: only F7 FAILS.
- S8, the reader's `assert_session_tenant` removed: `test_EVERY_SET_COMPUTING_READER_CALLS_THE_ONE_GUARD` FAILS.
- S9, the tenant predicate removed: `test_NO_STATEMENT_TOUCHES_A_TENANT_TABLE_UNSCOPED` FAILS.

**Migration 0129:**
- M1, a closed range `'[]'`: only `test_two_ADJACENT_windows_are_NOT_refused` ERRORS.
- M2, superseded rows compared too: only `test_a_belief_SUPERSEDED_first_is_NOT_refused` ERRORS.

## Every module's result line and wall time (one module per call, worker 5024)

| module | when | result | wall time |
|---|---|---|---|
| test_ac9_bitemporal | final bytes | `AC-9 seed 20261011: 5024 exact matches of 5024 (1000 histories, 20134 events; answers {'fact': 4290, 'retracted': 25, 'none': 709}); sealed in 32.7s, 38.3s in all` / `Ran 7 tests in 59.692s` / `OK` | real 59.99 |
| test_journey_5_verifier_establishes | final bytes | `Ran 1 test in 25.704s` / `OK` | real 26.38 |
| test_verification | tip | `Ran 47 tests in 199.197s` / `OK` | real 200.03 |
| test_migrations | 0129 in tree | `Ran 10 tests in 0.449s` / `OK` | real 0.53 |
| test_schema_immutability | 0129 in tree | `Ran 5 tests in 19.471s` / `OK` | real 19.65 |
| test_tenancy_guard | tip | `Ran 11 tests in 21.948s` / `OK` | real 22.14 |
| test_suite_integrity | tip | `Ran 6 tests in 39.965s` / `OK` | real 40.14 |
| test_fictional_register | tip | `Ran 13 tests in 12.516s` / `OK` | real 12.65 |
| `tools/archmap.py --check` | tip | `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration` | exit 0 |

1,000 histories run in 38.3 s, well under six minutes, so no smoke count was needed. The default stays 1,000.

## What the brief asked that I did not do, and why

- **The 24 probes run once, not "for each history".** The ratified arithmetic is 5,024 = 1,000 × 5 + 24, so the 24 are one fixed suite on one fixed history. Running them per history would give 29,000 answers, not 5,024.
- **8 shapes × 4 domains: not built.** They are SEALED — PENDING. The harness counts the six kinds and no shape.
- **"The product handling 23P01 as a refusal by name" — STOP on that part.**
  - There is no product writer of `spine.memberships`: grep of `packages/` outside tests, `tools/`, `db/apply_harness.py`.
  - A handler would be dead code. The constraint's name travels in the database error, and that is witnessed.
  - The first writer (an SIS adapter) owes the catch.
  - If you meant the graph releases' valid ranges instead: they have none (0031, 0039), which is a design decision canon does not make.
  - §6.6's adjacent-parent-windows PERIOD-FK case is not built; no PERIOD FK exists.
- **A route:** none, because ARCHITECTURE names none.
- **Not run:** the 47 test files that insert into `spine.memberships` (they are outside my allowed list). Whether 0129 refuses any fixture is a reading, not a run: plan v5 read "no live same-key overlaps across the 60 fixture sites". The landing's oracle must establish it. **This is the main residual risk.**
- **Not established:**
  - E-30, measured.
  - The effective axis on any real producer's record. No producer seals `effective_at`; only harness-staged events exercise it.
  - Finality of an answer under concurrent folds.
- **Ledger rows not moved:** `CAPABILITY_LEDGER.md:145` and `:178–180` ("no as-of query layer exists") now read stale. Moving rows is the hand's act on landing (ruling 125).
- **The measurement claim is partly inexact.** Investigator 4963's "no query, function or route answers" is not exact on main. `console/ledger.py::read_ledger_as_recorded` and `GET /api/console/cards/{card_id}/ledger/as-recorded` (`console_api.py:943`) list sealed entries by stored time, and say outright that they reconstruct no card state. The rest of the claim holds at `a2eed0dfb`: no harness, no reference model, no EXCLUDE among the 128 migrations, nothing handling 23P01.
- **Slips, disclosed:**
  - Two `cd`s inside chains: `cd /tmp;` in a read-only `git show` loop, and `cd <worktree> &&` for the first red run.
  - The first red and green runs were piped through `tail`, which hides the exit status. Every later run captured its exit code.

## Revert

The branch is local and unpushed. Revert with `git -C /Users/deepankerseth/Work/.libration-platform-worktrees/ac9-bitemporal-5024 revert --no-edit e386bd203 9aaaaf2d4 6eb0ed4d8 acd38e947`. Commit 4 reverts alone: the words and the digest go together.

## Branch sha

Not pushed (the brief said local only).

e386bd20365f1cf6b8f81af625b7a526f24621d4
