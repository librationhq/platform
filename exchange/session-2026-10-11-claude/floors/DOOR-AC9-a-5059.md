*Saved verbatim by the orchestrating hand from worker 5059's SubagentHandback message (DOOR-AC9-a, the ordinary door over maker 5024's AC-9 delta a2eed0dfb..e386bd203; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 01:02 IST, 2026-10-12. Disclosure: the text below is the agent's own; nothing added or removed.*

# DOOR 5059 — AC-9, the bitemporal floor (maker 5024, `a2eed0dfb..e386bd203`). Report-only.

## Opening, measured

- **Start (20:13:58 IST, 2026-10-11, from `date`).** W's HEAD was `e386bd20365f1cf6b8f81af625b7a526f24621d4`. `status --porcelain` was empty. Ignored files: three `__pycache__` directories holding 5 `.pyc` files dated 19:21:15, written before I started. No container named 5059 existed. Docker 29.8.2 was up.
- **The coordinator's message.** It said my run stopped at item 4. My scratch outputs show otherwise: the runs went on until 21:16:41 (`test_delivery_receipt_matrix`). At 00:40:19 on 2026-10-12 I measured again:
  - W was still at `e386bd203`, with porcelain 0.
  - No 5059 container existed.
  - My export was still present. Before using it I checked it file by file against the archived tip: 1,758 files, 0 differing, 0 extra.
  - I re-drove item 4 from the export, then ran the 28 modules that were left.
- **End (00:57:33 IST).**
  - W: HEAD `e386bd203`, porcelain 0.
  - H: at `a2eed0dfb`; `status --porcelain --ignored` is the same as before I started.
  - Containers named 5059: 0.
  - The export, its archive and my neutral cwd are deleted.
- **Slips (mine, disclosed):**
  1. **I wrote into W.** My journey-4 run (20:54–20:55) left **65 git-ignored `.pyc` files in W, dated 20:55:28–29**. The cause: `test_journey_4_maintainer_recovers.py:208–211` starts a child process with `env={"PATH": …}`, which drops `PYTHONDONTWRITEBYTECODE`. They are ignored, so porcelain stays 0. I did not delete them, because that would be a second write in W; removing them is the hand's call. Every run after that went against the verified export, not W.
  2. **One `cd` in a command chain**, around 20:20: `cd W && git grep …`. It was read-only.
  3. **`test_governed_handoff` ran with H as its cwd**, before I built the neutral-cwd runner. H's status, ignored files included, is the same before and after.

## Items

**1. Commits and numstat.**
- `git log --oneline a2eed0dfb..e386bd203` shows four commits: `acd38e947`, `6eb0ed4d8`, `9aaaaf2d4`, `e386bd203`.
- `git diff --numstat` matches the report's table exactly:

| file | numstat |
|---|---|
| ARCHITECTURE_MAP.md | +14 −3 |
| db/migrations/0129_one_live_window_per_membership.sql | +70 |
| exchange/CHECKER_CHANGES.md | +17 |
| packages/spine/store/as_of.py | +153 |
| packages/spine/tests/test_ac9_bitemporal.py | +504 |
| packages/spine/tests/test_journey_5_verifier_establishes.py | +6 |
| tools/stranger_sources.json | +1 −1 |

- No walled path is touched. 765 lines are added in all.

**2. The as-of rules (`as_of.py`), read against canon.** None of them contradicts canon's words.
- **Known iff `recorded_at <= T` (`:125`), never a seq prefix.**
  - Canon implies the axis: ARCHITECTURE.md:1809–1812 says system time is "append-only rows, `recorded_at`".
  - Canon is silent on whether the bound is inclusive. The inclusive reading agrees with plan v5 §3 ("at or before K") and with main's incumbent `read_ledger_as_recorded`, which uses `recorded_at <= cutoff`.
  - The filter is applied to `recorded_at`; sorting by seq comes afterwards. E-30 (PR-145) is the record that names the seq-prefix hazard.
- **Effective time is the payload's `effective_at`, else `recorded_at` (`:111–113`).**
  - Canon is silent: no such key exists, and §6.6 puts valid time on tables (WITHOUT OVERLAPS / PERIOD).
  - The floor's event kinds (backfill, late arrival) imply that a separate effective axis is needed. This rule is the maker's reading.
- **The standing fact is the greatest (effective, seq) that is not retracted (`:134–146`).**
  - Canon is silent. It is implied by "supersession, never destruction" (:1812) and by the floor's "same-timestamp tie". The maker's reading.
- **`correction.issued` retracts by `corrects_event_id`.**
  - Canon states the event and the field (ARCHITECTURE.md:1146), and the product's payload key matches (`notify/correction.py:94`).
  - Canon implies that the corrected fact stops standing ("surfaces render the corrected state"). It does not say which fact stands next.
  - Adding the correction to the proof is the maker's reading, backed by the floor's "every answer includes the release and source-event IDs that justify it" (FLOOR-ENUMERATIONS:71).
- **The release cited is the fact's own `graph_release` (`:116–117`).**
  - Canon implies it: routing seals `graph_release` (`route/apply.py:509,532,566`). Choosing the fact's own release over "the release in force at T" is the maker's reading.
- **One domain, routing, with a `ponytail:` comment (`:66–69`).** Present. The four domains are SEALED — PENDING (FLOOR-ENUMERATIONS:73).

**3. Tenant scope.**
- The query carries `WHERE tenant_id = %s AND card_id = %s` (`:89`), and `assert_session_tenant(cur, tenant_id)` is called first (`:102`).
- **S9 re-driven in the export.** I changed the predicate to `WHERE card_id = %s` and ran `test_tenancy_guard.TenancyGuard.test_NO_STATEMENT_TOUCHES_A_TENANT_TABLE_UNSCOPED`:
  - `FAILED (failures=1)`, with `AssertionError: {'store/as_of.py': [('events', 'SELECT eve[79 chars]O')]} != {}`.
  - I restored the file; `cmp` exit 0.
- **Behavioural drive** on a fresh worker-5059 database, as the superuser (row security bypassed):

| session tenant | tenant asked | card asked | result |
|---|---|---|---|
| T1 | T1 | T1's card | answered |
| T1 | T2 | T1's card | `ValueError` |
| T2 | T2 | T1's card | `LookupError` |
| none | T1 | T1's card | `ValueError` |

**4. Migration 0129 on a fresh database.** I drove it twice (20:22 against W; 00:41 against the export) with identical output. Every write was rolled back.

| check | result |
|---|---|
| extensions present | `btree_gist` 1.8 (beside `pgcrypto` 1.4) |
| constraint definition | `EXCLUDE USING gist (tenant_id WITH =, member_ref WITH =, entity_ref WITH =, relation WITH =, source WITH =, tstzrange(valid_from, valid_to, '[)'::text) WITH &&) WHERE ((superseded_at IS NULL))` |
| overlapping live belief, same key | `ExclusionViolation sqlstate=23P01 constraint=memberships_one_live_window_per_source` |
| supersede first, then insert | admitted |
| two adjacent windows `[a,b)` `[b,)` | admitted |
| insert, then supersede | 23P01 |
| windows overlapping by 1 µs | 23P01 |
| overlap, different source | admitted |
| overlap, different relation | admitted |
| identical row | `UniqueViolation 23505 memberships_one_assertion_per_source_and_window` (the natural key fires first) |
| overlapping row born superseded | admitted |
| user triggers on the table | only 0051's `memberships_are_beliefs_not_scratch` |
| row-level security / policies | RLS already on from 0050, FORCE on; 1 policy |
| `schema_migrations` top | 0129 |

- **Anchors, re-counted with `test_migrations`' own expression:** 129 migrations; ALWAYS **106**, RLS **64**. 0129 adds 0 and 0. The test asserts 106 and 64 (`test_migrations.py:1731–1737`). **The brief's figure of 107 is not what the test asserts.**
- The header carries the collision note (`:39–44`).

**5. The main residual risk: the modules that write `spine.memberships`.**
- **The set.**
  - `grep -l 'spine.memberships'` finds 52 files, and `grep -l memberships` finds 59.
  - My script (`closure.py`) took every module with a literal membership insert (50, including `test_ac9_bitemporal`), plus every module that imports a fixture from one of those (7 more).
  - That gives **57 modules, 65 insert sites**.
- **All 57 were run, and all are green.** I also ran the 13 other modules the brief or plan v5's done-list names. Total: **70 modules green, 0 red**.
- **A static read agrees with the runs.**
  - Nearly every site uses a module constant `NOW − 30 days` with a distinct member ref. A second insert on the same key therefore meets the natural key (23505) first, which was already true on main.
  - The only fixture that writes the same key twice with a new window is `test_confession:2875–2891`. It supersedes first, which 0129 admits.
  - `test_full_loop_rehearsal:1077` writes a new resident, IMANI, who is not among the four already mirrored (`:373`).
  - No site takes its window from a wall clock.
- **Outside the tests,** no product code writes the table. The one other hit, `evals/records/the-47-mind-outputs-2026-08-29.sql` (a held record), is not loaded by any test or by the oracle. I did not open it.

**6. The generative harness.**
- **At the tip:** `AC-9 seed 20261011: 5024 exact matches of 5024 (1000 histories, 20134 events; answers {'fact': 4298, 'retracted': 23, 'none': 703})` / `Ran 7 tests in 61.665s` / `OK`.
- **The reference model.** `_reference` (`:260–285`) imports nothing from `as_of`. It folds ascending over the generator's own effective times, releases and payloads, and takes only id, seq and stamp from the database.
- **The count.** The 24 probes are one fixed suite: `HISTORIES * QUESTIONS + len(PROBES)` = 5,000 + 24 = 5,024 (`:500`).
- **S1 (`<` for `<=`), in the export:** `4824 exact matches of 5024`, `FAILED (failures=13)`. That is the harness plus 12 probes (2, 5, 6, 8, 11, 12, 14, 17, 18, 20, 23, 24).
- **S5 (corrections ignored):** `4628 exact matches of 5024`, `FAILED (failures=5)`. That is the harness plus probes 20, 21, 23, 24.
- After each sabotage I restored the file; `cmp` exit 0.

**7. Journey 5 and its re-binding.**
- **The diff** is +6 −0, inserted after line 42. The original four lines of the bullet (39–42 on main) are untouched, and no assertion changed.
- **Digests.** The file's sha256 on main is `f81a6049…`; at the tip it is `fe490f7efb88faadbcb83b649075594cb4fe307c70341a20cc7c47fba906e93a`. This equals the tip's line in `stranger_sources.json`, the only line the contract changes.
- **`check_source`, reproduced from the export:**
  - With main's contract: `packages.spine.tests.stranger_capture.Refused: source differs from reviewed contract: packages/spine/tests/test_journey_5_verifier_establishes.py` (exit 1).
  - With the tip's contract restored (`cmp` 0): `check_source: the contract holds` (exit 0).
- **Ruling 123's second door,** the one asked "does this bind unreviewed bytes or weaken the instrument?", is a separate door. This report is not it.

**8. Register entry 32 and the ledger.**
- **The heading, verbatim:** `## 32 (provisional) · 2026-10-11 — journey 5's as-of bullet carries a dated correction, and the named replay re-binds the file (AC-9; rulings 64, 89 and 123; PR-187 (1))`. It sits at `CHECKER_CHANGES.md:727`.
- **The entry's account** records the refusal first (19:32:35), then "the contract holds", one digest, the revert, and the two doors owed. Both doors are marked OWED.
- **The maker's correction to investigator 4963 holds on main.**
  - `console/ledger.py:290 read_ledger_as_recorded` and `console_api.py:943 GET /cards/{card_id}/ledger/as-recorded` both exist.
  - The model's docstring reads "Stored timestamp selection, never a reconstruction of knowledge at T". Its `not_established` list includes "past or current card state".
- **`CAPABILITY_LEDGER.md` rows.**
  - `:145` (AC-9: "no as-of query layer exists, and no witness") becomes stale when this lands.
  - `:178–180` (G-A9-a/b/c) partly overstate the gap after landing: the 23P01 leg and the event half of the query exist. G-A9-a's valid-time half and G-A9-b's strata stay unbuilt.
  - Moving rows is the hand's act at landing (ruling 125).

**9. The rest.**
- `python3 -P W/tools/archmap.py --check` printed `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration` (exit 0).
- The person-data guard (`non_fictional_pii`) over all 765 added lines: whole-text `[]`, 0 per-line hits.
- `docker ps -a … | grep -c 5059` → **0** at the end.

## Module table

All 70 runs used worker 5059 and a neutral cwd, one module per call. Up to 21:16 they ran against W at the tip; from 00:42 against the export of `e386bd203`, checked file for file.

| module | result | when |
|---|---|---|
| test_governed_handoff | Ran 91 in 990.6s OK | 10-11 20:40 |
| test_ac9_bitemporal (tip) | Ran 7 in 61.7s OK, 5024/5024 | 20:41 |
| ac9 S1 (export) | FAILED (failures=13), 4824 | 20:42 |
| ac9 S5 (export) | FAILED (failures=5), 4628 | 20:44 |
| tenancy_guard S9, one test (export) | FAILED (failures=1) | 20:45 |
| test_living_loop | Ran 20 OK | 20:47 |
| test_graph_release | Ran 22 OK | 20:48 |
| test_memberships | Ran 13 OK | 20:49 |
| test_route | Ran 29 OK | 20:51 |
| journeys 1, 2, 3, 4, 5 | Ran 1 OK each | 20:52–20:56 |
| test_verification | Ran 47 in 295.1s OK | 21:01 |
| test_tenant_coherence | Ran 6 OK | 21:01 |
| test_schema_immutability | Ran 5 OK | 21:02 |
| test_migrations | Ran 10 OK | 21:02 |
| test_suite_integrity | Ran 6 OK | 21:03 |
| test_fictional_register | Ran 13 OK | 21:03 |
| test_tenancy_guard | Ran 11 OK | 21:04 |
| test_criteria_people | Ran 23 OK | 21:05 |
| test_confession | Ran 53 OK | 21:05 |
| test_living_candidate | Ran 23 OK | 21:06 |
| test_reassess_identity | Ran 14 OK | 21:06 |
| test_rls_probe | Ran 5 OK | 21:07 |
| test_access_matrix | Ran 6 OK | 21:07 |
| test_archmap | Ran 13 OK | 21:07 |
| test_migration_release | Ran 18 OK | 21:08 |
| test_capability_ledger | Ran 3 OK | 21:08 |
| test_assignment | Ran 28 OK | 21:09 |
| test_cascade_cancel | Ran 20 OK | 21:10 |
| test_cascade_wire | Ran 11 OK | 21:10 |
| test_channel_suppressions | Ran 13 OK | 21:11 |
| test_consent_carveout | Ran 2 OK | 21:11 |
| test_console_approve | Ran 11 OK | 21:12 |
| test_console_escalations | Ran 16 OK | 21:12 |
| test_console_instruction | Ran 12 OK | 21:13 |
| test_console_ledger | Ran 9 OK | 21:13 |
| test_console_notices | Ran 12 OK | 21:13 |
| test_console_reject | Ran 14 OK | 21:14 |
| test_console_text_boundary | Ran 8 OK | 21:14 |
| test_correction | Ran 7 OK | 21:15 |
| test_criteria_expand | Ran 27 OK | 21:15 |
| test_delivery_receipt_matrix | Ran 16 OK | 21:16 |
| test_epoch_hold | Ran 10 OK | 10-12 00:42 |
| test_full_loop_rehearsal | Ran 1 OK | 00:43 |
| test_lifecycle | Ran 35 OK | 00:43 |
| test_notice_page | Ran 23 OK | 00:44 |
| test_notice_templates | Ran 47 OK | 00:46 |
| test_policy_floors | Ran 5 OK | 00:46 |
| test_proof_chain | Ran 1 OK | 00:46 |
| test_proof_export | Ran 2 OK | 00:47 |
| test_proof_merkle | Ran 1 OK | 00:47 |
| test_proof_verify | Ran 19 OK | 00:48 |
| test_q34_q35 | Ran 2 OK | 00:48 |
| test_reassess | Ran 4 OK | 00:49 |
| test_reassess_rides_order | Ran 6 OK | 00:49 |
| test_restore_reach | Ran 16 OK | 00:49 |
| test_revoked_during_hold | Ran 7 OK | 00:50 |
| test_send_deferral | Ran 6 OK | 00:50 |
| test_send_policy | Ran 10 OK | 00:51 |
| test_send_worker | Ran 20 OK | 00:51 |
| test_stop_during_hold | Ran 7 OK | 00:51 |
| test_terminal_organ | Ran 28 OK | 00:52 |
| test_third_party_verifier | Ran 26 OK | 00:53 |
| test_walk_join | Ran 1 OK | 00:53 |
| test_walking_skeleton | Ran 5 OK | 00:54 |
| test_writer_order | Ran 12 OK | 00:54 |
| test_overlay_release | Ran 11 OK | 00:55 |
| test_store_hold_api | Ran 4 OK | 00:55 |
| test_walked_reach | Ran 7 OK | 00:56 |
| test_your_number_never_reaches_the_mind | Ran 2 OK | 00:56 |

## BLOCKING

**None.**

## Advisory

- **A1. Migration 0129's header mis-cites door 4701.** `0129_…sql:9` says "door 4701 SAFE on round 4; PR-183", and the maker's report repeats it.
  - Round 4 (`RECHECK-3-REPORT.md`) ends `REFUSED`. PR-183 records that refusal and its cure.
  - The SAFE is round 5, `RECHECK-4-REPORT.md` ("the as-of plan v5, round 5"), on `e884b36e9`.
  - A landed migration becomes immutable history, so this comment should be corrected before landing.
- **A2. E-30 finality stays open.** `events.recorded_at` defaults to `now()`, the fold transaction's start, taken before the `FOR UPDATE` chain lock (`0002:121`; `store/fold.py:242–250`).
  - So an answer at T can include a fact committed after T.
  - Main's own reader also says `recorded_at` is not bound by the canonical bytes.
  - `as_of.py:23–29` and `:50` disclose this. Canon's "always answerable" is met; "final" is not claimed.
- **A3. The effective axis is a new payload convention.** No canon names `effective_at` and no producer writes it, so on real records it collapses to `recorded_at`.
  - The hand or the founder should ratify the key, or say where valid time lives, before a producer adopts it.
  - Plan v5 §6 put the generative harness's basis on the membership belief read (U1, unbuilt). The valid-time half of G-A9-a (graph and memberships) stays unbuilt.
- **A4. U2 lands ahead of U1.** Plan v5 queued U2 after U1. The constraint does not depend on U1's columns.
  - Of the plan's U2 sabotages, dropping a key column was not driven. My drive covered other source, other relation, a 1 µs overlap and insert-then-supersede.
  - Whether 0129 keeps its number is decided at integration (the header discloses this).
- **A5. The seed rebuilds the histories, not the questions.** Questions are drawn relative to the database's own stamped instants, so the breakdown varies from run to run.
  - The maker reported `{'fact': 4290, 'retracted': 25, 'none': 709}`; my run gave `{4298, 23, 703}`.
  - S1 gave 4,816 for the maker and 4,824 for me; S5 gave 4,591 and 4,628.
  - The docstring says so at `:86–87`. A failing run prints labelled misses.
- **A6. Gaps in the generator.**
  - It never issues a second correction of an already-retracted fact, and never a correction of a correction.
  - It never interleaves non-routing literals.
  - It never makes a route fact without `graph_release`. The real override does exactly that (`route/apply.py`'s `override` payload), so `as_of` cites release `None` for it.
  - Only 23–25 of 5,024 answers are the "all candidates retracted" case.
- **A7. Who owns the 24 probes, and what the 5,024 does not prove.**
  - The probes are labelled "the hand's derivation" but maker 5024 derived them. FLOOR-ENUMERATIONS:121 makes them the hand's to own.
  - The printed 5,024 is the floor's number without the floor's mandatory 8×4 strata. Any row move under ruling 125 must leave G-A9-b short of GREEN.
- **A8. Canon's §6.6 case and handling clause stay unbuilt.** The "adjacent-parent-windows FK edge" is not built (no PERIOD FK exists). "Error handling … target that class" is not built either: no product writer catches 23P01. The maker says both.
- **A9. Journey 5's words could be tighter.**
  - "No longer true" implies the sentence was true on main; the maker itself found it partly inexact there.
  - "Each answer carrying its release" does not hold for a manual override, which carries release `None`.
- **A10. A deployment prerequisite.** From 0129 on, `btree_gist` must be available when migrations apply. The founder's runbook line is already item 5 of ACTIVATION_SHEET.md. The managed-service support check before Gate A is still owed.
- **A11. History and cleanup.**
  - Each witness was committed in the same commit as its product, so red-first rests on the maker's reported runs. I reproduced S1, S5 and S9 only.
  - The 65 ignored `.pyc` files my journey-4 run left in W should be removed by the hand, or left; they do not affect git.

## Could not verify

- CI: Linux, Python 3.12, the full oracle, the `db-apply` row, the shard re-deal. Not run, because the brief forbids it. My runs used local Python 3.14 on Docker Desktop.
- E-30 as a measurement, and whether answers stay final under concurrent folds.
- The sealed lane's 8×4 strata and its fixed 24 probes (walled), and whether the hand's 24 match them. I took the founder lane's "≥20 events" reading from FLOOR-ENUMERATIONS, without opening the lane.
- The maker's red-first runs (the product absent; before 0129). Not reproduced.
- Whether the held `the-47-mind-outputs` SQL record's `COPY spine.memberships` block would load under 0129. I did not open it.
- A membership writer spelled in a way my closure script does not read, such as SQL built dynamically elsewhere. I mitigated this with 70 module runs.
- Managed-database support for `btree_gist`.
- The bypass door's question under ruling 123. That is a separate door.

SAFE
