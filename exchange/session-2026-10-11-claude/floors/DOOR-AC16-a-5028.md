*Saved verbatim by the orchestrating hand from worker 5028's SubagentHandback message (DOOR-AC16-a, the ordinary door over AC-16; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 19:56 IST, 2026-10-11. Disclosure: the text below is the agent's own; nothing added or removed.*

# DOOR 5028 · AC-16, the reporter-shield floor (maker 5007), ordinary door · report

Branch `claude/ac16-shield-5007`. Range `a2eed0dfb..883d18324`. Worktree W = `/Users/deepankerseth/Work/.libration-platform-worktrees/ac16-shield-5007`. Report-only: nothing fetched, pushed or gated.

## Measured opening and closing

**Clock** (from `date`): started 19:20:34 IST, finished 19:53:35 IST.

**W at the start:**
- `git rev-parse HEAD` → `883d1832436c964197e44abfa9dea930da367cbd`
- `git status --porcelain` → empty

**Containers at the start** (`docker ps -a`): 5005, 5025, 5024, 4956, 1019 and 732. None was 5028's, and I touched none of them.

**W at the end:**
- HEAD is the same sha.
- `git status --porcelain` → 0 lines.
- `git status --porcelain --ignored` → 0 lines.

**Containers at the end:** `docker ps -a --format '{{.Names}}' | grep -c 5028` → `0`.

**My scratch** `/private/tmp/claude-501/5028/` is deleted.

**Slips, disclosed:**
- **I wrote into W, and removed it.** My `test_journey_4` run launched `python3 -m packages.spine.worker` with a cleared environment (`test_journey_4_maintainer_recovers.py:208-213`; `PYTHONDONTWRITEBYTECODE` is not passed on). That process wrote 69 `.pyc` files and 13 `__pycache__` directories into W.
  - Their birth times, by `stat`, are all 19:42:41–42, and no bytecode existed in W before that.
  - I deleted exactly those files and directories. Afterwards W held 0 `.pyc` files and 0 `__pycache__` directories, and the `--ignored` status was empty.
- **Two `cd`s inside command chains**, both read-only and both aimed at my scratch.
- **One `python3 -I` import wrote `__pycache__` into my scratch export.** `-I` ignores `PYTHONDONTWRITEBYTECODE`. The export was excluded from every later comparison and is now deleted.
- **One foreground `sleep 1`.**

## 1. Nine commits, the numstat, the walls

**Commits:** `git -C W log --oneline --reverse a2eed0dfb..883d18324` lists the report's nine shas in its order. `rev-list --count` → `9`, merges → `0`, and `a2eed0dfb` is an ancestor of the tip.

**Numstat** (`git -C W diff --numstat a2eed0dfb..883d18324`):
- `9/4 ARCHITECTURE_MAP.md`
- `95/0 0129_…sql`
- `18/0 exchange/CHECKER_CHANGES.md`
- `4/2 console_api.py`
- `141/5 route/apply.py`
- `15/1 test_migrations.py`
- `1266/0 test_reporter_shield.py`
- `6/2 walk.py`
- `5/2 worker.py`

This equals the report's table row for row. All nine sha256/16 values I re-hashed at the tip match the report.

**No other file moves:** `--name-status` shows two A and seven M.

**No walled and no sealed path:**
- The changed paths were grepped against the walled set and against `tools/session.py`'s `SEALED` list (`:108-121`) plus `1_Vision.md` and `CAMPAIGN_CONTRACT.md`. Exit 1: none.
- No changed file is bound in `tools/stranger_sources.json` (0 hits for each of the nine).

## 2. Leg 1, the producer (`route/apply.py`)

**`card_implicating` (`:453-470`).**
- It reads `output` from every `spine.ai_runs` row of the card whose step's claim type carries `person_implicating`. That is u1 and u4, derived from `CLAIM_TYPES` (`:449-450`).
- It hands those rows to `contracts.person_implicating` (`contracts.py:425-454`: any answered yes wins; no answers gives `None`).
- An abstained or invalid run is sealed as an `Abstained` body (`runs.py:606-608`), which has no `person_implicating` key. So it reads as `None`, never as a no.

**`_raises` (`:488-491`).** It raises unless the input is the `NOT_JUDGED` sentinel or a literal `False`. `None` raises.

**Where the raise happens.**
- In `route_card`, the raise sits inside `with conn.transaction()` (`:591-593`), before the elevated branch.
- In `override`, it sits inside `with conn.transaction()` (`:754-760`).

**What is sealed.**
- `shield_raised {reports, person_implicating: True|None, own_chain: "unestablished_fail_safe"}` goes into the `routing_exception` payload (`:631-632`) and the `manual_route` payload (`:757-758`).
- `shield_holder` is added to every elevated `routing_exception` (`:635`).

**Nothing lowers.** `grep -rn shield_level packages/` on the export returns 41 hits, 10 outside the tests. The only write is `apply.py:508-510`: `UPDATE … SET shield_level = 'elevated' … AND shield_level = 'default'`. No migration writes the column.

**Callers.**
- `walk.py:133-141` passes `card_implicating`.
- `worker._route_ratified` (`worker.py:1056-1063`) and `console_api.py:1249-1253` pass `human_lane_implicating` (a sealed answer, else `NOT_JUDGED`).
- A grep for every non-test call and every aliased import finds exactly these three. The only statespec actions into `active` are `routing_success` and `manual_route`, both reached only through these two functions.

**F6 and F7 by reading.**
- F6: `route_card` raises only on an `Assignment`, and `override` raises on placement.
- F7: the WHERE clause names `default`, so a placement away matches no rows.

**F1–F10:** `python3 -P -m unittest -v …ElevationAtRouteTest` on W → all nine methods `ok`; `Ran 9 tests in 25.161s` / `OK`. F4 is asserted inside F1.

**Re-driven sabotages, in my export, each restored and `cmp`-clean afterwards:**
- **"Read None as no"** (`_raises` → `… and bool(implicating)`) → F3 `FAIL`: `AssertionError: Assignment(owner_ref='seat-doors-access', …) is not an instance of <class 'packages.spine.route.resolve.RoutingException'>`, `FAILED (failures=1)`.
- **"Drop the route transaction"** (`:591` → `if True:`) → F5 `FAIL`: `AssertionError: 'elevated' != 'default'`.
- **A third, mine: drop `override`'s transaction** (`:754`) → `ElevationAtRouteTest` plus `ShieldSeatTest` gave `Ran 13 tests in 49.515s` / `OK`. It survives; see A3.

## 3. Leg 2, the 32 traces

**My W run** printed the table: 20 PASS + 8 N/A + 4 FINDING = 32. The 4 FINDING cells are card × implicating and export × implicating, each × both readers.

**Read paths.**
- Only the queue takes a reader input (`app.reader_seat`).
- For card, export, CMMS, delivery and U5 the two role rows share one observation. The maker discloses this.
- The queue trace does not use `read_queue`. It sets `SET LOCAL ROLE` plus `app.reader_seat` by hand (`test_reporter_shield.py:194-207`). No production code sets `app.reader_seat`: `grep -rn reader_seat packages web/src` finds only tests and 0038. With no seat, 0038 shows the row (0038:53-56). See A1.

**X-1 reproduced myself, through the real HTTP routes.** I intaked one implicating report as `door5028-x1@example.edu`, walked it (→ `RoutingException`, shield `elevated`), folded it and checkpointed it, then used the FastAPI TestClient:
- With no session: export `401`, ledger `401`.
- Signed in as `dean-rivera`:
  - export `200`; events whose `actor_ref` is the reporter: `[('report.received', True, 1)]`.
  - ledger `200`; entries: `[('report.received', 'human')]`.
- The same holds for `shield-officer`.
- The production queue route `/api/console/queue` returns the elevated card's row to both operators, with `content_withheld: True` and `content_text` null.
- The export also carries that card's `route.exception` payload keys, including `implicated_scope`, `shield_holder` and `shield_raised`.

**The lines of the chain:**
1. `intake/intake.py:141` (`"_actor": {"type": "human", "ref": reporter_ref …}`)
2. `proof/export.py:93-94,102` (`actor_ref` selected over the tenant's whole chain, `WHERE tenant_id = %s ORDER BY seq`)
3. `console/ledger.py:250,328` (`actor_ref=r["actor_ref"]`)
4. The routes, gated only by `Depends(require_operator)`: `console_api.py:905/908` (ledger) and `:1508/1511` (export)

No operator is mapped to a duty seat. So "a witnessed seat of the implicated chain" is any witnessed operator. This defect predates the branch (on main every such card's reporter and content were visible); the branch pins it, honestly.

**The 8 N/A rows are named checks, not vacuous ones.** `_table` turns any observation not starting `no producer` into FAIL, and `test_no_trace_FAILS…` asserts that the FAIL list is empty.
- **Merge history, driven.** Pristine → `no producer (statespec/model.py:288, :827 only)`. I confirmed those two lines declare `merge` and map it to `card.merged`. After I planted `_DOOR_5028_PROBE = "card.merged"` in `walk.py` → `PRODUCER FOUND ['walk.py:236']`. Restored and `cmp`-clean.
- **Semantic recall, read only.** It counts `vector` columns and the `vector` extension, and would go red on either. Its ceiling: a producer that stores embeddings without pgvector escapes it (A9).

## 4. Leg 3, the seeded harness

**At the seed:** `AC16_SEED=160016 … SeededChainsTest` on the pristine export → `Ran 3 tests in 67.566s` / `OK` and `AC-16 SEEDED HARNESS · seed=160016 · chains=4 (doors, grounds, mech, vertical) · retro-elevation 100/100 · non-elevation 100/100 · 200 walks in 45.2 s`.

**Producer severed** (the walk's `implicating=` removed): `FAIL: test_RETRO_ELEVATION_is_100_of_100` with `AssertionError: 0 != 100 : [('grounds', 'default', 'Assignment'), …]`, and `retro-elevation 0/100 · non-elevation 100/100`. Restored and `cmp`-clean.

The module run on W printed the same 100/100 and 100/100.

## 5. Leg 4, migration 0129

**On a fresh database** (worker 5028, my script, every drive in a rolled-back transaction):
- `operators triggers: [('operators_shield_seat_fictional_only', 'A')]` (ALWAYS).
- `UNIQUE (tenant_id, shield_seat)`, plus `CHECK (shield_seat = ANY (ARRAY['officer','backup']))`.
- FKs on `spine.operators`: `1` (0092's tenant FK). 0129 has no `REFERENCES` or `FOREIGN KEY` (grep exit 1).
- The function is not `SECURITY DEFINER`.

**The same results as the owner (`postgres`, superuser) and as `spine_app`:**

| drive | result |
|---|---|
| officer or backup seat on a non-synthetic tenant | `CheckViolation` with ruling 140's message |
| UPDATE an ordinary seat to backup on a non-synthetic tenant | `CheckViolation` |
| a second officer on Meridian Ridge | `UniqueViolation` |
| `'chief'` | `CheckViolation` |
| ordinary seats | OK |
| owner in replica mode, non-synthetic | `CheckViolation` |
| flip own tenant to `synthetic = true`, then seat | OK |
| flip Meridian Ridge to non-synthetic with its seats on it | OK |

The last two rows are measured, and appear again under A4.

**`shield_holder`:** officer in / officer out / both out / officer back → `['shield-officer', 'shield-backup', None, 'shield-officer']`.

**S1–S4** pass inside the module run.

**Collision class.** The header claims "by NUMBER only". Eleven other local branches carry a `0129_*` file, by `ls-tree` over local heads. STORE's (`store-composition-4859`) and the mind's (`mind-claude-4975`) contain `ENABLE ALWAYS TRIGGER` text: 20 and 1 lines by raw `grep -c`, not comment-stripped. The appeals' (`appeals-4976`) contains 0. See A7.

**Tenant coherence.** Its census reads `tg.tgisinternal` only (`test_tenant_coherence.py:357-370`), and 0129's trigger is not internal. I did not run that module.

## 6. Leg 5, the static proof

**The list:** `IDENTIFYING` (`:1162-1171`) is `reporter_ref`, `person_ref`, `actor_ref`, `content_text` and `provenance`, each with a reason, plus any name containing "reporter". `recipient_ref` and `endpoint` are excluded with a reason (`ride_back.py:251-256` refuses an elevated report; confirmed).

**Non-vacuity:** every name is a live column of reports, events or ai_prose (the test passes).

**Sabotage:** `reporter_ref: str | None = None` added to `RedactedPacketView` → `FAIL: test_the_CMMS_packet_types_carry_ZERO_identifying_fields` with `AssertionError: Lists differ: ['reporter_ref'] != []`. Restored and `cmp`-clean. See A8 for the hand-typed manual-entry form.

## 7. Leg 6, the log scan

My W run: `AC-16 LOG SCAN · 2 captured lines · 54 server-log lines · 4 identifiers · hits 0 + 0`. By the code, the test asserts three things:
- the canary `ac16 capture canary live` is present;
- a `beat: ` line is present;
- the positive control finds an identifier in the elevated export bundle.

0 hits holds. See A9 for the server-log leg.

## 8. The forks

**F-1.** `human_lane_implicating` returns `NOT_JUDGED` on `None`, and `_raises(NOT_JUDGED)` is False. So on a card with no U-step answer the human lanes behave as on main.
- Journey 4's human lane (`test_journey_4…:362-381`) expects `(routed, drafted) == (1, 1)` for a breaker-open, ratified card. The branch leaves that unchanged.
- `test_journey_4_maintainer_recovers` on W → `Ran 1 test in 34.799s` / `OK`.
- This is correctly read as a fork under ruling 101 ("a change to a promise to a person never presumes").

**F-2.** `override` refuses no one: dispatch.rivera places an elevated card in the traces, and shield-backup does in S3. 0038's untouched override is kept. This is a fork, not a cure.

## 9. The checker change

**Red first, in my export:** with the anchor set back to 106 and 0129 present → `AssertionError: 107 != 106 : the ENABLE ALWAYS TRIGGER anchor moved…`, `FAILED (failures=1)`.

**Re-count with the test's own `strip_comments` and regex** (export, `python3 -I`): 129 files; ALWAYS all `107`, without 0129 `106`, 0129 alone `1`; RLS all `64`, 0129 alone `0`.

**Entry 32, before and after, verbatim:**
- Before: `git show a2eed0dfb:…test_migrations.py` line 1731 reads `for s in stripped), 106,`.
- After: the tip's line 1745 reads `for s in stripped), 107,`.
- Both match the entry word for word.
- The register is append-only: 18 added, 0 removed, after entry 31; `^## 32` occurs 0 times on main.

**Revert rule:**
- Anchor alone reverted → the `107 != 106` above.
- 0129 alone removed (export) → `AssertionError: 106 != 107`.
- Both halves are driven, and both were restored and `cmp`-clean.

## 10. Modules on W

Each was run with `PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=5028 PYTHONPATH=W python3 -P -m unittest packages.spine.tests.<m>`, one per shell call:

| module | result | time |
|---|---|---|
| `test_reporter_shield` | `Ran 26 tests in 155.981s` · `OK` | |
| `test_route` | `Ran 29 tests in 62.277s` · `OK` | |
| `test_api` | `Ran 23 tests in 45.047s` · `OK` | |
| `test_console` | `Ran 54 tests in 20.586s` · `OK` | |
| `test_access_matrix` | `Ran 6 tests in 21.812s` · `OK` | |
| `test_tenancy_guard` | `Ran 11 tests in 20.672s` · `OK` | |
| `test_schema_immutability` | `Ran 5 tests in 22.109s` · `OK` | |
| `test_migrations` | `Ran 10 tests in 0.443s` · `OK` | |
| `test_suite_integrity` | `Ran 6 tests in 41.411s` · `OK` | |
| `test_fictional_register` | `Ran 13 tests in 15.594s` · `OK` | |
| `test_triage_exits` (chosen: drives the console's manual route at `:748-798` and `_route_ratified` at `:833`) | `Ran 36 tests in 20.083s` · `OK` | |
| `test_journey_4_maintainer_recovers` (chosen: the ratified lane with no mind, F-1's site) | `Ran 1 test in 34.799s` · `OK` | |

**Other checks:**
- `python3 -P W/tools/archmap.py --check` → `ARCHITECTURE_MAP.md is byte-equal to regeneration`, exit 0.
- **Person-data:** `non_fictional_pii` over every added line of `git diff -U0 a2eed0dfb..883d18324` → 1559 lines scanned, 0 lines hit, kinds `[]`. The 1559 equals the numstat sum.

**Investigation 4964's AC-16 claim** is at `H/exchange/session-2026-10-11-claude/floors-INV-4964-AC13-16.md` (§AC-16, from `:50`; "The read half works…" at `:63`).
- Its "Nothing sets `shield_level='elevated'`" is true of main and is superseded by this branch.
- Its "the read half works" holds for routing, evidence, packet and ride-back.
- Queue existence-scoping holds only under a hand-supplied seat (A1).

## BLOCKING

**None.**

## Advisory

- **A1. The queue's "row withheld" PASS for the implicated chain is not what the production route delivers.**
  - The trace sets `app.reader_seat` by hand. `READ_PATHS` says the queue is read "via console/queue.py:285 read_queue · api/app.py:567", but neither that function nor any production code sets the seat.
  - Measured through `/api/console/queue`: every witnessed operator sees the elevated card's row, with its content withheld.
  - This is not a regression. On main the same card was assigned with its content visible.
  - The record should state the condition (0038:46-56: the seat is a claim) and not count this cell as a production PASS.
- **A2. The export and the ledger also carry the elevated card's existence and scope to any operator.**
  - `implicated_scope`, `shield_raised` and `shield_holder` are payload keys in the export, and the ledger lists the keys.
  - X-1 pins only the reporter ref. The existence leg should be named beside it, with 0038's own `card_evidence` residue.
- **A3. `override`'s atomicity has no witness.** Dropping its `with conn.transaction()` leaves leg 1 and leg 4 green (13 tests OK). F5 covers `route_card` only. The code is correct today.
- **A4. Ruling 140's enclosure keys on a flag the app role can flip.**
  - `spine_app` has INSERT and UPDATE on `tenants.synthetic` (0116:50). It can set its own tenant to `synthetic = true` and then seat an officer; both are measured OK.
  - A synthetic tenant flipped to false keeps its seats.
  - This is the house pattern (0127:455,496, `ride_back.py:180`), not introduced here. It is for door 5029's bypass vantage.
- **A5. The live producer moves person-implicating, confidently-understood cards out of the drafting lane.**
  - `worker._understand` drafts nothing on a `RoutingException` (`worker.py:649-653`), and no organ drafts after a manual placement.
  - Work orders for elevated cards are withheld under ruling 75 (`worker.py:1128-1140`).
  - This follows §5.0, TCR-1 and 0038. But it is the same guidance cost the maker cites against failing safe in F-1. The founder should see it with F-1.
- **A6. The human lanes' `NOT_JUDGED` pass leaves no trace in the seal.** A ratified card routed with no determination is indistinguishable in the record from one judged "no". This belongs with F-1.
- **A7. The 0129 header's "by NUMBER only" understates the collision.**
  - Any other migration also collides with the regenerated `ARCHITECTURE_MAP.md` totals and with the register's entry number.
  - STORE's and the mind's 0129 contain ALWAYS-trigger text, so whichever lands second must re-measure the anchor.
  - A reverse-patch dry run of `1d9f9611c` against the tip reported an unreversed hunk in `test_reporter_shield.py`, where leg 5 sits after it. So entry 32's pair revert may need conflict resolution. I could not establish otherwise.
- **A8. Leg 5's manual-entry check tests a hand-typed literal**, `{"work_order", "correlation_key", "packet"}` at `:1251`. It does not read `manual_entry_packet` (`workorder/store.py:852-877`), so a key added there would pass. The "foreign projection" set is also the maker's choice: CMMS plus delivery, with the export excluded as X-1.
- **A9. The witnesses' ceilings.**
  - **Server-log leg:** it asserts only that the log is non-empty. `db_util` starts Postgres without `log_statement` (the default logs no statements, by reading), and the positive control runs on the export bundle, not on a log.
  - **Recall N/A:** a non-pgvector embedding store escapes it.
  - **Merge N/A:** a producer naming the act without the literal escapes it.
- **A10. Measurement honesty in the report.**
  - **S3's "the named backup resolves all 30"** is driven by the test passing `actor_ref=holder` (`:1123-1128`). The product neither routes the case to the holder nor refuses anyone else (F-2). S3 proves the officer-to-backup fallback and that a placement is accepted.
  - **The floor's "registry-generated full matrix"** (MERGED_FLOORS `:68`) is not built: `SURFACES` is a literal tuple, and `test_access_matrix` covers grants. The report does not list it among what was not done.

## Could not verify

- CI's Python 3.12. Every run here was Python 3.14 on this machine.
- The full oracle, and the modules I did not run: journeys 1, 2, 3 and 5, `test_worker_seams`, `test_workorder`, `test_verification`, `test_tenant_coherence` (read only) and `test_human_act_actor`. By reading, their walk fixtures answer `person_implicating: False` and their `override` and `route_card` calls omit `implicating`, which means unchanged. That reading is not established by running them.
- The sealed 8×2×2 list (walled; SEALED — PENDING, ruling 200). I read the founder-lane list only through `exchange/FLOOR-ENUMERATIONS.md`.
- The recall N/A's red, which I did not drive (it needs a catalog change), and the server's actual `log_statement` value, which I did not measure.
- Whether entry 32's two-commit revert applies cleanly at the tip. I ran no revert.
- Door 5029's findings.

SAFE

