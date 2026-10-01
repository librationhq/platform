*Saved by the orchestrator from maker 4804's own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 1 of 1 in that transcript.*

# MAKER 4804: RA-1-B, the builder of the living-audience comparison and the over-magnitude park (G-A14-a)

**What happened:** RA-1-B is built on maker 4796's witnesses without changing a witness byte. All seven witnesses pass at my tip, and each of the sixteen sabotages (σ) reddens its witness at the line maker 4796 reported. Three things for the hand to act on:
- **One sabotage has no S2 signal.** Under σ3, an existing E\* test also goes red (details under The witnesses).
- **One slip of mine:** a `cd` in one command chain (details under Closure).
- **db-apply ran on my own container,** not the one the harness names, because that one belongs to the full oracle (details under Instruments).

Everything was committed on the branch and nothing was pushed.

Clock (`date`, IST): began 2026-10-01 03:45:04. The harness cut the session after 04:53:30 (the exact time was not measured) and I resumed at 07:18:04. Last measurement 07:49:17. I ran as Claude Opus 5.5 (`claude-opus-5-5`); my definition pins extra-high effort and the founder asked for high.

## Summary
- **Commit 1: `07cc5e5f4f78`** — `feat: a standing notice's living audience is compared with the approved one, and a change beyond §7d row 6 parks for a named human (RA-1, G-A14-a)`.
- **Commit 2: `767a9d419ae8`** — `chore: ARCHITECTURE_MAP.md regenerated`.
- **Tip:** `767a9d419ae8dfb4b1f623baa3d1c6da863add77`, tree `58115aa66187c98a79bb9505b81af9e13c9a85ce`.
- **Branch:** `claude/ra1-living-audience-build-4804`, in the worktree `~/Work/.libration-platform-worktrees/ra1-living-audience-build-4804`. **Not pushed** (the brief says so), so no pushed sha exists.
- **What the unit does now:** on every beat, the worker's last-inch organ compares each standing (`notice_active`) notice on a fictional campus:
  - It compares, by identity, the approved audience still owed (B) with the audience the same seeds and graph reach now (C).
  - Every change is recorded as an unapplied `impact.reassessed` observation, which carries counts only.
  - A change beyond GROUNDWORK §7d row 6 in either direction also opens a `living_audience_parked` task for a named human.
  - Nothing is sent to anyone, and nothing is applied.

## Basis
- **Base:** maker 4796's tip `c4d5334049d494272eccb7bae709cf3d25056b1f`, read from W2's object store. I made the worktree with `git -C "<W2>" worktree add -b claude/ra1-living-audience-build-4804 … c4d5334049d4…`; it printed `HEAD is now at c4d533404`.
- **Read whole:**
  - the standing build brief and the unit brief;
  - in C: `PLAN.md`, `PLAN-ERRATA-1.md`, door 4774's `REPORT.md` and `ERRATA-1-RECHECK-REPORT.md`, the witness maker's brief and its `REPORT.md`;
  - in C `exchange/RULINGS_2026-09-30.md`: BATCH 11 (ruling 164 and the hand's readings), BATCH 15 (ruling 175) and BATCH 16 (rulings 176–180, including 178);
  - in WT: `exchange/THE_HANDOFF.md` §2, §3 and §8 with §8.8, `exchange/TESTING_DOCTRINE.md` whole, and `exchange/STANDING_AUTHORITY.md` rules 34–38.
- **Not opened:** `<S>/4796/proto/`, `<S>/4774/proto-e1/`, `<S>/4774/probe/`, and anything else under `<S>/4796/` or `<S>/4774/`. Every σ was re-derived from the witness maker's report text alone.
- **The witness is unchanged:** `packages/spine/tests/test_living_audience.py` at my tip has sha256 `8fc2fbf599cd59aa`, the same as the witness maker's report. `git diff c4d5334049d4 HEAD -- packages/spine/tests` printed 0 lines.
- **Facts in my briefs or the plan that I found wrong or in tension against the bytes:**
  1. **A5 "(the errata's wording)".** The errata §1.5 says `audience_delta.py` is **not** edited. The dated line is the cure in door 4774's re-check A5. I followed the hand's decision, which governs. The wording is mine, shaped on A5's cure: name the production reader of `_SEEDS["D048-row6"]` and say that an edit to that seed moves production parks.
  2. **The trailers.** The standing brief asks for two `Co-Authored-By` lines (Fable and Opus). The unit brief gives one `Claude-Session` line then one `Co-Authored-By` (Opus). I followed the unit brief, which governs. `check_landing` parsed all four commits' trailers.
  3. **db-apply.** The brief asks me to run `db/apply_harness.py`'s db-apply. The harness hardcodes `CONTAINER = "spine-scratch-pg"`, which is the full oracle's container, and the walls forbid me to touch it. I ran it on my own container instead (see Instruments).
  4. **The σ count.** The errata §8's U-B "done" line says σ1–σ14. The witness maker's report names 16: s1–s15 plus s8b. I ran all 16, and s12 twice.
  5. **The errata §1.3 spells the yield as `SET LOCAL lock_timeout = RECORD_LOCK_TIMEOUT`.** A `SET` takes no bind parameter, so I wrote `SELECT set_config('lock_timeout', %s, true)`. That is transaction-local, the same effect, and keeps one copy of the number. σ13 removes exactly this line.
  6. **Confirmed, not wrong:** the partition. Re-measured at my tip: 154 modules, the new one in shard 3, 79 of 153 existing modules change shard, and no HEAVY module moves.

## What was built (file · lines at tip · sha256 first 16 hex · plan section)
| File | Lines | sha256 | What it enacts |
|---|---|---|---|
| `db/migrations/0129_the_living_audience_is_compared.sql` (new) | 53 | `2e48d63ef33dc031` | Errata §1.1, the A8 COMMENT text |
| `packages/spine/criteria/people.py` | 1284 | `f026b4424a87c7eb` | §1.2 and D-7 |
| `packages/spine/notify/draft.py` | 310 | `f4c08f430ae8c5e6` | §1.2 |
| `packages/spine/notify/living_audience.py` (new) | 239 | `fa6d200e4637b7b9` | §1.3 |
| `packages/spine/worker.py` | 2489 | `ec29eafb052ceb15` | §1.4 |
| `packages/spine/notify/living_candidate.py` | 528 | `c471016bb363f0eb` | §1.5, words only |
| `packages/spine/notify/audience_delta.py` | 715 | `466b7b6359dca9aa` | Door 4774 re-check A5, words only |
| `ARCHITECTURE_MAP.md` | 1626 | `152bd9d8120b4eb7` | Regenerated, its own commit |

**Each file:**
- **The migration** adds two nullable columns, each with its COMMENT:
  - `spine.impact_snapshots.seeds text[]`;
  - `spine.notices.living_delta_digest bytea`, whose COMMENT is the A8 text verbatim;
  - and the self-record line. Nothing else: no table, trigger, policy, FK, CHECK, grant or literal.
  - Its header says the number is provisional: another unit's builder holds a 0129 on its own branch, and the stack renumbers at integration.
- **`people.py`:**
  - `seal_assessment(..., seeds=None)`.
  - When seeds are given and are not a non-empty list or tuple of strings that all pass `is_name_shaped`, it raises `ValueError` before the transaction. The check is inline (no new helper), so `test_workorder`'s caller census does not move; it ran 76, OK.
  - The seeds are written to the new column.
  - `NO_MAGNITUDE_SEEDS.why` is amended going forward. The old words are kept struck in a dated comment.
- **`draft.py`:** adds `IMPACT_WINDOW = (timedelta(days=1), timedelta(days=7))`, used by `_assess` and by the organ. `_assess` passes `seeds=list(entities)` through the module's `seal_assessment` name, which is W3's patch point.
- **`living_audience.py`:**
  - `PARK_KIND`, `ACTOR`, and `RECORD_LOCK_TIMEOUT = "250ms"` (provisional; `triage/handoff.py::_start`'s value).
  - `_P, _Q, _ABSOLUTE = audience_delta._SEEDS["D048-row6"]`.
  - `exceeds_guard(*, changed, baseline) -> bool`.
  - `observe_standing_notices(conn, *, tenant_id, now)`:
    - the enclosure read comes first;
    - each notice is then compared in isolation: the baseline join, `assert_active_card` before any membership read, B from `send._signed_audience` members, and C from the module-level `acquire_candidate` called with `card_id=` as a keyword;
    - the refusal codes are `no_row`, `seeds_unrecorded`, `criteria_changed`, `inactive_card`, `baseline_unavailable`, `candidate:<code>` and `moved`;
    - one record transaction: the lock timeout, `lock_notice_parent`, the identity re-check, the digest read under the lock, the UPDATE, the module-level `open_task(cur, tenant_id=, card_id=, kind=)` when parked, then the seal;
    - the seal carries exactly the eight keys, with `_actor` exactly `{type, ref}`, and the cause is formatted from the seed;
    - it returns counts and notice ids, or `{"enclosed": "not_fictional"}`.
- **`worker.py`:**
  - `_sweep(conn, *, tenant_id, now)` runs the comparison first, in its own catch.
  - The `living_audience` key is added only when `recorded`, `parked`, `unobservable`, `errors` or `enclosed` is non-empty.
  - The organ call passes the beat's `now`, and the header's last-inch item gains one clause. No new organ.
- **The two dated lines** (`living_candidate.py`, `audience_delta.py`) are words only.
- **The production callers,** by `git grep -n "observe_standing_notices\|acquire_candidate(" -- packages/spine ':!packages/spine/tests'`: `worker.py:273` imports it, `worker.py:1885` calls it, and `living_audience.py:175` calls `acquire_candidate(`.

## The witnesses
**Red first, re-shown at `c4d53340`:** `[base-red] exit=1 head=c4d5334049d4 dirty=0 start=03:50:23 end=03:51:04 wall=40.7s` / `Ran 7 tests in 40.071s` / `FAILED (failures=1, errors=12)`. These are the witness maker's seven shapes exactly:
- W1: `line 582 … AssertionError: 0 != 1 : expected exactly 1 organ seal(s): []`
- W2: `line 182 … ModuleNotFoundError: No module named 'packages.spine.notify.living_audience'`
- W3: `line 272 … KeyError: 'living_audience'`
- W4: `line 284 … ImportError: cannot import name 'living_audience' from 'packages.spine.notify'`
- W5: `line 320 …`, the same ImportError
- W6: `line 419 … KeyError: 'living_audience'`
- W7: `line 475 → 453 … TypeError: seal_assessment() got an unexpected keyword argument 'seeds'` in each of the six subTests, then `line 476 → 464 psycopg.errors.UndefinedColumn: column "seeds" does not exist`

**Green:**
- Uncommitted build: `[build-green-1] exit=0 head=c4d5334049d4 dirty=7 … wall=37.9s` / `Ran 7 tests in 37.269s` / `OK`.
- At commit 1: `[tip-test_living_audience] exit=0 head=07cc5e5f4f78 dirty=0 … wall=43.1s` / `Ran 7 tests in 42.404s` / `OK`.
- At the final tip: `[final-test_living_audience] exit=0 head=767a9d419ae8 dirty=0 start=07:48:23 end=07:49:10 wall=46.1s` / `Ran 7 tests in 45.498s` / `OK`.

**The sixteen σ**, run 04:25–04:53 by `<S>/4804/sigma.py`. Each was applied uncommitted to commit `07cc5e5f`, then:
- the named witness was run alone;
- the S2 subset ran in one process: journey 1, `test_living_loop` and `test_terminal_organ`, 49 tests;
- the original bytes were restored. Every restore printed `restored: cmp exit=0 porcelain_lines=0`.

The diffs are under `<S>/4804/sigma/`. Every witness line matches the witness maker's report.

| σ | One hunk on my bytes | Witness red at | Witness run | S2 subset |
|---|---|---|---|---|
| s1 | `_sweep`: `living = {}` instead of the call | W1 `582`: `0 != 1 : expected exactly 1 organ seal(s): []` | `Ran 1 test in 23.254s FAILED (failures=1)` | `Ran 49 tests in 129.699s OK` |
| s2 | `>=` in the percent term | W1 `582`: `'parked' != 'within_guard'` | 24.913s FAILED | 113.272s OK |
| s3 | digest comparison dropped | W1 `574`: `Lists differ: [('system_job', {'cause': 'observed, not a[813 chars]20})] != []` | 19.816s FAILED | **49 tests, 105.996s, FAILED (failures=1)** |
| s4 | `task_id = None` (no `open_task`) | W1 `596`: `unexpectedly None` | 20.249s FAILED | 93.103s OK |
| s5 | removal direction dropped | W1 `634`: `'within_guard' != 'parked'` | 19.216s FAILED | 82.990s OK |
| s6 | `_assess` passes no seeds | W1 `582`: `0 != 1` | 18.088s FAILED | 81.388s OK |
| s7 | `approved = set(signed)` | W1 `647`: `4 != 3 : a self-withdrawal was recorded as a departure` | 18.129s FAILED | 84.698s OK |
| s8 | `"added_refs": added` in the payload | W1 `582` (key set, helper line 530): `Lists differ: ['added_refs', 'approval_id', …` | 17.643s FAILED | 81.062s OK |
| s8b | refs leaked into the beat return (`raise _Unobservable(",".join(added))` after the record) | W1 `655`: `Lists differ: ['loop-newa', 'loop-newb', 'loop-newc'] != []` | 17.543s FAILED | 79.023s OK |
| s9 | `last_inch` organ gated on the `understanding` seam | W1 `594`: `1 != 2 : expected exactly 2 organ seal(s)` | 17.418s FAILED | **49 tests, 74.470s, FAILED (failures=2, errors=2)** |
| s10 | `changed >= _ABSOLUTE` | W2 `198`: `True is not False` (twice) | `Ran 1 test in 0.001s FAILED (failures=2)` | 78.626s OK |
| s11 | NULL seeds fall back to `[]` | W3 `271`: `{… 'code': 'seeds_unrecorded'} not found in [{… 'code': 'candidate:empty-seeds'}]` | 16.239s FAILED | 77.273s OK |
| s12 (run 1) | digest read and compare moved before the lock | W4 `306`: `2 != 1 : two workers recorded one delta twice` | 16.634s FAILED | 76.018s OK |
| s12 (run 2) | the same | W4 `306`: the same | 15.877s FAILED | not re-run |
| s13 | the `set_config('lock_timeout', …)` line removed | W5 `395`: `500 != 200 : the named human's answer was refused: {'human': (500, 'Internal Server Error'), …` | 17.054s FAILED | 74.899s OK |
| s14 | the enclosure's return removed | W6 `419`: `{'observed': 1, 'recorded': 1, 'parked': 1, …} != {'enclosed': 'not_fictional'}` | 15.945s FAILED | 75.193s OK |
| s15 | `is_name_shaped` dropped from the seeds check | W7 `474`: `ValueError not raised` (×3), then `Tuples differ: ([['space edge e'], [''], ['space-edge-e\x07']], 3) != ([], 0)` | `FAILED (failures=4)` | 74.778s OK |

**Does any E\* test refuse these σ?** Only for s3.
- **s3 (the digest comparison dropped):** `test_living_loop::LivingLoop::test_ONE_INCIDENT_IS_CARRIED_BY_THE_WORKERS_OWN_BEATS` failed at `test_living_loop.py:1208` with `2 != 0 : the beat re-anchored a card with nothing new …`. That test is named E\* in the inventory (`exchange/investigations/testing-inventory-INV-4507.md` §3b, the `test_living_loop` row, "3/18"). So for s3, W1's leg-1 assertion is **redundant with that E\* test** (S1 holds, S2 does not).
- **s9:** four tests went red:
  - `test_living_loop`: `…test_the_REOPENED_card_RETURNS_only_once…` (ValueError at :2842) and `…test_the_PROCESS_ENTRY_runs_a_beat_and_says_what_is_UNCONFIGURED` (:1785);
  - `test_terminal_organ`: `…test_a_confession_ended_BEFORE_the_REOPEN…` (:1222) and `…test_an_UNTIED_confession…` (:1310).

  By my reading of the inventory §3b and the doctrine's §8.7–§8.8 lists, none of the four is E\*. My s9 hunk gates the whole last-inch organ, so the restore-reach sweep stops too, and these four are that sweep's tests.
- **Every other σ:** all 49 tests of the subset stayed green.
- **The limit of this answer:** S2 against the **whole** E\* is not established. I ran three E\*-bearing modules, not all of E\*.

**s12 is a timing race, and it was red in both runs (2 of 2).** No rate was measured.

## Runs
Every run went through `<S>/4804/run.py`, which records the interpreter's own exit status, HEAD and the dirty count; full logs are in `<S>/4804/logs/`.

**Battery 1** at commit 1 (`head=07cc5e5f4f78 dirty=0`), 03:59–04:24. Every entry printed `OK`:

| Module | Tests | Wall |
|---|---|---|
| `test_living_audience` | 7 | 43.1s |
| `test_notify_compose` | 21 | 37.6s |
| `test_confession` | 53 | 28.2s |
| `test_living_loop` | 20 | 43.9s |
| `test_terminal_organ` | 28 | 30.0s |
| `test_journey_1_member_reports` | 1 | 25.2s |
| `test_journey_2_operator_accepts` | 1 | 25.3s |
| `test_journey_3_recipient_guided` | 1 | 32.1s |
| `test_journey_4_maintainer_recovers` | 1 | 31.0s |
| `test_journey_5_verifier_establishes` | 1 | 23.4s |
| `test_migrations` | 10 | 0.5s |
| `test_access_matrix` | 6 | 20.5s |
| `test_rls_probe` | 5 | 20.5s |
| `test_tenant_coherence` | 6 | 18.4s |
| `test_schema_immutability` | 5 | 20.2s |
| `test_suite_integrity` | 6 | 41.0s |
| `test_fictional_register` | 13 | 12.7s |
| `test_pii` | 14 | 24.9s |
| `test_tenancy_guard` | 11 | 21.0s |
| `test_capability_ledger` | 3 | 2.2s |
| `test_statespec` | 34 | 3.6s |
| `test_human_act_actor` | 10 | 21.0s |
| `test_workorder` | 76 | 27.4s |
| `test_criteria_seal` | 34 | 20.4s |
| `test_criteria_expand` | 27 | 40.5s |
| `test_audience_delta` | 14 | 0.4s |
| `test_living_candidate` | 23 | 23.3s |
| `test_reassess` | 4 | 20.9s |
| `test_reassess_identity` | 14 | 21.4s |
| `test_reassess_rides_order` | 6 | 21.5s |
| `test_writer_order` | 12 | 22.2s |
| `test_walked_reach` | 7 | 23.6s |
| `test_verification` | 47 | 193.9s |
| `test_governed_handoff_races` | 57 | 423.4s |
| `test_worker_seams` | 19 | 123.4s |
| `test_third_party_verifier` | 26 | 46.2s |

- `test_archmap` exit=1 (13 tests, 5.7s): `AssertionError: ARCHITECTURE_MAP.md differs from the tree at line 15`. This was expected before the map commit and is green at the tip (below).
- Tally: `[tip] modules=37 not-ok=1 ['test_archmap']`.

**Battery 2** at commit 1, 07:19–07:45, run after the resume. Every entry printed `OK`:

| Module | Tests | Wall |
|---|---|---|
| `test_cascade_cancel` | 20 | 20.9s |
| `test_cascade_wire` | 11 | 19.7s |
| `test_channel_suppressions` | 13 | 71.3s |
| `test_consent_carveout` | 2 | 18.6s |
| `test_console_approve` | 11 | 20.8s |
| `test_console_escalations` | 16 | 20.7s |
| `test_console_instruction` | 12 | 21.1s |
| `test_console_ledger` | 9 | 21.3s |
| `test_console_notices` | 12 | 19.3s |
| `test_console_reject` | 14 | 18.9s |
| `test_console_text_boundary` | 8 | 18.7s |
| `test_correction` | 7 | 17.1s |
| `test_delivery_receipt_matrix` | 13 | 18.6s |
| `test_epoch_hold` | 10 | 54.4s |
| `test_full_loop_rehearsal` | 1 | 19.7s |
| `test_lifecycle` | 35 | 21.3s |
| `test_notice_page` | 23 | 37.9s |
| `test_notice_templates` | 47 | 103.2s |
| `test_notify_dispatch` | 17 | 17.1s |
| `test_policy_floors` | 5 | 17.3s |
| `test_proof_chain` | 1 | 18.0s |
| `test_proof_export` | 2 | 18.1s |
| `test_proof_merkle` | 1 | 17.2s |
| `test_proof_verify` | 19 | 23.6s |
| `test_q34_q35` | 2 | 18.0s |
| `test_restore_reach` | 16 | 19.9s |
| `test_revoked_during_hold` | 7 | 19.4s |
| `test_send_deferral` | 6 | 18.2s |
| `test_send_policy` | 10 | 18.5s |
| `test_send_worker` | 20 | 18.3s |
| `test_stop_during_hold` | 7 | 18.7s |
| `test_walk_join` | 1 | 17.9s |
| `test_walking_skeleton` | 5 | 17.4s |
| `test_criteria_people` | 23 | 18.0s |
| `test_criteria_declared` | 24 | 17.6s |
| `test_stale_clock` | 21 | 18.4s |
| `test_console` | 54 | 19.6s |
| `test_governed_handoff` | 91 | 674.1s |

Tally: `[tip2] modules=38 not-ok=0 []`.

**The recorded `test_confession` run** (errata §8 U-B), by `<S>/4804/organ_counts.py`, which wraps `worker.observe_standing_notices` to print counts only:
- `[organ-counts-confession] exit=0 head=07cc5e5f4f78 dirty=0 start=07:45:48 end=07:46:22 wall=34.1s` / `Ran 53 tests in 33.548s` / `OK`.
- `organ calls=1 with-something=1`; `0.2411s observed=10 recorded=9 parked=9 unobservable=0 errors=0 enclosed=None`.
- These are the fixture's true positives that the door measured. No assertion in that module reads them.

**Tenancy, before the first commit:** `test_tenancy_guard` `Ran 11 tests in 18.261s` / `OK`. The new SQL carries `tenant_id = %s` in every statement on a tenant table. `test_suite_integrity`: 6 tests OK (above).

**db-apply:** `[db-apply-4804] exit=0 head=07cc5e5f4f78 dirty=0 start=07:46:22 end=07:47:35 wall=73.4s`. The log shows `• applied 0129_the_living_audience_is_compared.sql · sha reconciled 2e48d63ef33d…` and its last line `db-apply: GREEN — migration zero applies and its laws hold on real PostgreSQL`.

**At the final tip `767a9d419ae8`:**
- `[final-test_archmap] exit=0 … wall=5.9s` / `Ran 13 tests in 5.781s` / `OK`.
- `python3 -B tools/archmap.py --check`:
  - on commit 1: exit 1, `differs from regeneration at line 15 · committed: **98 modules · 495 public symbols** · generated: **99 modules · 497 public symbols**`;
  - after the regeneration commit: exit 0, `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`.
- `python3 -B evals/check_landing.py --base d3c31be4 --head HEAD`: exit 0, `check_landing: ✓ all five checks clean`.
  - Sealed set untouched.
  - fix_plan and HANDOFF_LOG untouched.
  - Trailers of 4 commits parsed.
  - 0 digest claims.
  - `person-data: ✓ clean over 1059 added line(s) in 9 file(s)`.

**The partition** (`<S>/4804/partition_probe.py`, the runner's own `discover()`/`partition()` imported from WT, never `main()`):
- `modules: base=153 tip=154`;
- `test_living_audience -> shard 3`;
- `existing modules that change shard: 79 of 153`;
- `heavy moved: []`;
- shard sizes 26/26/26/26/25/25.

Seconds per shard were not measured.

**Not run, by design:** web tests and the web build (this unit has no web work); the full oracle (the orchestrator's).

## Instruments
**None moved, so no register entry is drafted and no bypass door is owed.**
- No census anchor moved: `test_migrations`, `test_tenant_coherence` and `test_access_matrix` are green unchanged.
- No pinned set moved: `test_living_loop`'s organ list is green unchanged (no new organ); `test_statespec` and `test_human_act_actor` are green.
- No `tools/` or `evals/` file changed (`check_landing`: 9 paths in all, none there).
- No bound file was touched. `db/apply_harness.py` is unedited.

**How db-apply ran.** The harness hardcodes `CONTAINER = "spine-scratch-pg"` (`db/apply_harness.py:109`), the full oracle's container. I ran it through its own module, unedited, with only the module global re-pointed to my container:

`python3 -B -c "import sys; sys.path.insert(0, 'db'); import apply_harness as h; h.CONTAINER = 'spine-intake-test-pg-4804'; sys.exit(h.main())"`

All seven of its uses of the container go through that global (`grep -n CONTAINER`). `spine-scratch-pg` was not touched, and `docker ps -a --filter name=spine-scratch-pg` printed nothing afterwards.

## Words and screens
**No member or operator sentence is rendered by this unit.**
- The sealed `cause` is machine text in the verified export, not a screen: "observed, not applied: added a, dropped d, against n approved and still owed; guard: more than 1/20 or more than 25 in either direction (GROUNDWORK §7d row 6)". The numbers are formatted from the seed. The words are the plan's and are not seated.
- The park task carries only its raw kind. It carries no operator-facing sentence, so no "DRAFT — not seated" mark was owed. The surface unit (U-S) is not mine.

## Departures
1. **The lock yield** is `set_config('lock_timeout', %s, true)` with `RECORD_LOCK_TIMEOUT`, not the literal `SET LOCAL` (see Basis 5).
2. **Unspecified shapes I chose:**
   - When the whole comparison raises, `_sweep` reports `living_audience = {"errors": [{"notice_id": None, "error": TypeName}]}`.
   - `observed` counts the standing notices listed.
   - `parked` counts parked seals. When a park of that kind is already open on the card, `open_task` returns None and the parked seal carries `task_id: null`.
3. **The enclosure read is inlined** (three lines). It is not imported from `ride_back._fictional`, which is private to a top-level orchestrator module. That makes a third copy of the read beside `ride_back` and `triage/handoff`.
4. **The `NO_MAGNITUDE_SEEDS.why` wording is mine** (D-7: amend going forward). The plan gives no text.
5. **db-apply ran on my own container** (see Instruments).
6. **How three σ hunks depart from the brief's wording:**
   - s12 is the witness maker's named "moved" sabotage. It is one contiguous reorder that git renders as **two** hunks, so the doctrine's one-hunk letter is not met.
   - s8b and s9 are my own one-hunk re-derivations. s9 gates the **whole** last-inch organ, restore-reach sweep included, not only the comparison.
7. **A behaviour change carried by the design (errata §1.2 with A7):** `_assess` now refuses, with ValueError before sealing, any first look whose entities are not name-shaped. By reading, the worker reaches `assess_and_draft` only after `route_card` resolved an owner from a known graph node, and node ids are held to the same `^[!-~]{1,64}$` range by migration 0045. So I expect no production path to hit it; this was not driven.
8. **The one `ponytail:` comment** (`living_audience.py`): "every standing notice, every beat; a per-beat bound with a reported backlog when a campus carries hundreds (the plan's D-8)."

## For the ledger (a claim for the landing; the moves are the hand's)
- **G-A14-a moves RED → AMBER, not GREEN.**
  - The row's floor reads `UNMEASURED`, and AMBER's own rule admits that.
  - GREEN would also need W1 admitted to E\* by the hand's dated append (ruling 159) and a tracked door report.
  - **Drafted row:** `| G-A14-a | ac | <the founder's words, his F-3; until he rewords, the row's current words> | packages.spine.notify.living_audience::observe_standing_notices; organ:last_inch; migration:0129_the_living_audience_is_compared.sql | tests/test_living_audience.py::LivingAudienceJourney::test_a_CHANGED_AUDIENCE_beyond_the_guard_PARKS_and_NOTHING_is_sent | UNMEASURED | <the landing door's tracked report> | AMBER |`
- **The W1 E\* admission is the hand's (ruling 159).** By §2's letter W1 qualifies: the member's `POST /api/reports`, the worker's beats and the console routes, ending in `_skeptic`'s published-verifier verdict in its own process. The s3 result above belongs to that admission's disposition.
- **Ruling 175's RED ride row** (the hand's draft, errata F-2) is not moved by this unit.

## Could not verify
- **The full oracle** (the orchestrator's). I ran 75 named module runs plus db-apply, not the whole suite.
- **S2 against all of E\*.** Only journey 1, `test_living_loop` and `test_terminal_organ` were run under the σs.
- **E\* membership** of the four tests red under s9 and of the one red under s3 rests on my reading of the inventory §3b and the doctrine's §8.7–§8.8. The hand's register is the authority.
- **W5's actual wait age** on a green run is not printed; I only know it was ≤ 0.7 s whenever W5 passed. The yield rests on PostgreSQL's default `deadlock_timeout`.
- **σ12's bite rate** (2 of 2; no rate measured). Seconds per shard after the re-deal were not measured.
- **The behaviour change in Departures 7** was not driven on a non-name-shaped entity.
- **D-13's doubt-baseline predicate** was not built and not run (named only, as the errata decides).
- **Two python processes** (one running `-m unittest packages.spine.tests.test_tenancy_guard…`) were alive at 07:18:04, about 16 s old and not started by me. They were gone by my next look. I did not establish whose they were and touched nothing.

## Closure
- **The worktree is clean at the tip `767a9d419ae8`:** `git status --porcelain` printed 0 lines.
- **My container is gone:** `docker ps -a --filter name=spine-intake-test-pg-4804` printed 0 lines at 07:49:17 IST. Every class and the harness remove it with `docker rm -f -v`. I did not attribute the machine's dangling volumes (4) to anyone.
- **No process of mine is running:** python processes naming 4804: 0.
- **Scratch is only under `<S>/4804/`:** `run.py`, `batch.py`, `sigma.py` (with `sigma/`, 16 diffs), `partition_probe.py`, `organ_counts.py`, `msg-1.txt`, `msg-2.txt` and `logs/`.
- **The session cut.** The harness cut the session ("session limit", per the coordinator) at some point after 04:53:30, while I was idle waiting. Both batteries finished before it, as their logs show:
  - battery 1's tally line came at 04:24:47;
  - the σ battery's last restore line came at 04:53:30, and its background exit was 0;
  - so I did not re-run them.

  Battery 2, the organ counts and db-apply ran after the resume.
- **A slip I must disclose (my own).** At about 03:58 IST, one read-only command was `cd "$WT" 2>/dev/null; python3 -B "$WT/tools/archmap.py" --check`. That is a `cd` inside a command chain, against the brief's wall. It changed nothing. Every later command uses absolute paths only.
- **The harness refused nothing.** No `gh`, no network, no push.
- **To revert** (the branch is unpushed):
  - `git -C "<W2>" worktree remove "$HOME/Work/.libration-platform-worktrees/ra1-living-audience-build-4804"`, then `git -C "<W2>" branch -D claude/ra1-living-audience-build-4804`;
  - or, on a carrying branch, `git revert --no-edit 767a9d419 07cc5e5f4`.
- **Branch sha pushed:** none, by instruction. The local tip is `767a9d419ae8dfb4b1f623baa3d1c6da863add77`.
