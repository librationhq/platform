*Saved verbatim by the orchestrating hand from worker 5028's round-2 SubagentHandback message (DOOR-AC16-a round 2, the ordinary door over maker 5007's AC-16 round-2 delta 883d18324..c1e878570; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 01:27 IST, 2026-10-12. Disclosure: the text below is the agent's own; nothing added or removed.*

# DOOR 5028 · AC-16 round 2 (`883d18324..c1e878570`, maker 5007), ordinary door · report

Verdict: **SAFE**. All nine mandate items hold, 19 modules are green on W, and nothing blocks. The production queue and X-1 findings reproduce as pinned. Six advisories remain, mostly ceilings and one stale number.

## State, measured first

**Clock** (`date`): started Mon Oct 12 00:53:02 IST, finished 01:25:02 IST.

**W at the start:**
- HEAD `c1e8785701cd91bb24c792127451667e735280a6` on `claude/ac16-shield-5007`.
- `status --porcelain` 0 lines; `--porcelain --ignored` 0 lines.
- `*.pyc` 0 and `__pycache__` 0. So W was clean of the bytecode I removed in round 1, as the coordinator said.

**Containers at the start:** none named 5028. Others present: 5056, 5023, 5059, 5001, 5063, 5025, 1019, 732. I touched none of them. My old scratch was absent.

**Bytecode during this round:**
- The journey modules' worker subprocesses run with a cleared environment, so `PYTHONDONTWRITEBYTECODE` cannot reach them. As in round 1, they wrote 69 `.pyc` files and 13 `__pycache__` directories into W.
- I recorded a marker (00:56:00) before any run. W had 0 `.pyc` files then. All 69 files were born at 01:15.
- I deleted exactly the files and directories newer than the marker.
- After that W had 0 `.pyc` files, 0 `__pycache__` directories and an empty `--ignored` status, and 0 other files newer than the marker.

**W at the end:** same HEAD; porcelain 0; `--ignored` 0.

**Containers at the end:** `docker ps -a --format '{{.Names}}' | grep -c 5028` → `0`.

**Export and scratch:** I exported `c1e878570` with the walled pathspecs excluded; grepping its listing for walled paths gave `0`. I deleted it with the scratch at the end. H's porcelain is unchanged from the session start.

**The delta:**
- `git log 883d18324..c1e878570`: ten commits, no merges.
- Numstat: `0129 +20`, `CHECKER_CHANGES +2`, `apply.py +15`, `test_reporter_shield.py +617/−151`.
- The whole unit has 19 commits, and all nine files' sha256/16 match the report.
- No other file moved.

## 1. The queue cells now use the production read

**Reading.** `_drive_every_surface` reads the queue through `read_queue(conn, …)` and `TestClient(app).get("/api/console/queue")`, with no seat set. `test_the_QUEUE_ROUTE_serves_exactly_what_read_queue_reads` holds the route equal to the function. `KNOWN_FINDINGS` gains `("queue", "implicating", "implicated-chain reader")`, and the claimed-seat helper is renamed `_queue_claiming`.

**My W run** (`-v`, all 34 tests): `Ran 34 tests in 193.442s` · `OK`. The table prints:
- queue × implicating × chain reader: expected `row withheld`, observed `row shown, content withheld`, outcome **FINDING**.
- The totals are 19 PASS, 8 N/A and 5 FINDING. PASS = queue 3 + card 2 + CMMS 4 + delivery 4 + export 2 + U5 4. FINDING = queue 1 + card 2 + export 2. The table is confirmed.

**My production-route reproduction, re-driven on the export:**
- The walk gave `RoutingException`, shield `elevated`.
- `read_queue`: the elevated row is present, `(withheld, text is None) = (True, True)`. The pure row gives `(False, False)`.
- `/api/console/queue`: `200`, the elevated row present, `content_withheld: True`.
  - It answered **with no session at all**. That is pre-existing; see A6.
- As `dean-rivera` and as `ops-lead`:
  - export: the reporter is the `actor_ref` on `[('report.received', 1)]`;
  - the elevated `route.exception` carries `shield_judged = implicating` plus `implicated_scope`, `shield_raised` and `shield_holder` (all `True`);
  - ledger: `['report.received']`.

## 2. The static proof

**Reading.**
- `wire_ports()` finds every `typing.Protocol` class by syntax tree. The test asserts that WorkOrderPort, SmsAdapter and EmailAdapter are among them.
- `walk_names` recurses through `get_origin` and its arguments, which covers Optional, unions, `Annotated` and containers.
- `test_the_MANUAL_ENTRY_form_as_it_is_REALLY_produced` calls `manual_entry_packet` on a `push_failed` order made through `StubbedVendor`.

**Re-driven sabotages** (export, single-occurrence replacement, restored and `cmp`-clean):
- **SB5** (`_Origin` dataclass with `reporter_ref`, plus `origin: "_Origin | None" = None` on `RedactedPacketView`) → `FAIL: test_every_WIRE_PORT_carries_ZERO_identifying_fields`, `AssertionError: Lists differ: ['reporter_ref'] != []`, `Ran 4 tests in 22.829s`, `FAILED (failures=1)`.
- **SB9** (`manual_entry_packet` returns an extra `"reporter_ref"`) → `FAIL: test_the_MANUAL_ENTRY_form_as_it_is_REALLY_produced`, `AssertionError: Lists differ: ['reporter_ref'] != []`, `FAILED (failures=1)`.

## 3. The log half and the query half

**Reading.**
- The capture `os.dup2`s fds 1 and 2 beside DEBUG logging, and writes a canary to fd 2.
- `_log_every_statement` does `ALTER SYSTEM SET log_statement = 'all'` on the class's own container and polls `SHOW log_statement`.
- `_queries` parses the server log into statement records with their DETAIL parameters.
- A control statement (`/* ac16-query-control */`) must be found exactly once.
- `HOMES` lists `INSERT INTO spine.reports`, any statement naming `spine.dek_registry`, `INSERT INTO spine.ai_prose`, and `INSERT INTO spine.event_staging … 'report.received'`. An `INSERT INTO spine.events` also counts as home when its DETAIL carries `'report.received'`.

**My W run:** `AC-16 LOG + QUERY SCAN · 5 captured lines · 720 logged statements · 4 identifiers · log hits 0 · identifiers at home in 60 statements · leaks 0 (+1 control)`.

**Re-driven sabotages:**
- **SB6** (a `propagate=False` logger with `StreamHandler(sys.__stderr__)` logging the reporter ref) → `FAIL: test_the_LOG_SCAN…`, `AssertionError: Lists differ: ['intake from ac16-trace-e@example.edu', 'intake from ac16-trace-p@example.edu'] != []`.
- **SB10** (intake runs `SELECT %s::text` with the reporter ref) → `FAIL: test_the_QUERY_SCAN…`, `AssertionError: Lists differ: ['execute <unnamed>: SELECT $1::text', 'execute <unnamed>: SELECT $1::text'] != []`, `leaks 2 (+1 control)`.

**The `HOMES` ceiling, driven.** I copied the reporter ref into the filing's own provenance (`intake.py:137`, `"provenance": {**provenance, "who": reporter_ref}`). The traces class stayed `Ran 10 tests` · `OK` with `leaks 0`.
- A home statement is trusted whole, so a second copy inside it passes.
- That copy then reaches every witnessed operator through the export (X-1's class).
- The `dek_registry` pattern admits any statement naming the table, not only writes.
- The maker names the first half of this; see A3.

## 4. F5 over `override`, F8 by value and by alias, the driven console placement

- **SB2** (override's raise moved outside its transaction) → `FAIL: test_F5_the_PLACEMENTs_raise_is_ATOMIC_with_the_placement`, `AssertionError: 'elevated' != 'default'`, `Ran 12 tests in 29.635s`, `FAILED (failures=1)`.
- **SB3** (the console passes `implicating=False`) → two failures, `Ran 12 tests in 39.305s`, `FAILED (failures=2)`:
  - `FAIL: test_F8_every_PRODUCTION_caller…` with `Lists differ: ['console_api.py:1249'] != []`;
  - `FAIL: test_F8_the_CONSOLE_lane_raises_on_a_sealed_answer` with `'default' != 'elevated'`.
- **Alias** (`walk.py` imports `route_card as rc`, calls `rc(` and drops the keyword; it still parses) → `FAIL: test_F8_every_PRODUCTION_caller…`, `Lists differ: ['walk.py:133'] != []`.
- The rebinding ceiling (`f = route_card`) is named in the docstring.

## 5. `shield_judged`

**Reading.** `_judged` (`apply.py:488-496`) maps the input to one of four values: `NOT_JUDGED` gives `not_judged`, `None` gives `no_determination`, `False` gives `not_implicating`, anything else gives `implicating`. The key is added to the three `_route_resolved` payloads and to `override`'s payload. No state, refusal or raise changes.

**F11 red first:** I deleted all four `"shield_judged"` lines → `FAIL: test_F11…`, `AssertionError: None != 'not_judged'`.

**Exact key-set pins.** I grepped the 14 files that name `route.resolved` or `route.exception`, every ledger `payload_keys` assertion, and `web/src` and `verifier/` for route-payload key lists or validators.
- No test or reader pins an exact route-seal key set.
- The only `payload_keys` pins are on approvals (`test_console_ledger.py:226`) and on `test_ledger_as_recorded.py:128`.
- The stronger evidence is section 9: every journey, `test_workorder`, `test_verification` and `test_human_act_actor` ran green.

**What F11 does not reach, driven.** I deleted only the no-owner `routing_exception` line (`:704`) and override's line (`:766`). `ElevationAtRouteTest` + `AbstainingJourneyTest` → `Ran 13 tests in 55.370s` · `OK`. See A1.

## 6. Naming, the two former constants, 0129's header

**Docstring.** The module docstring now says the traces are the founder lane's list. It says the sealed 8×2×2 is "SEALED — PENDING and NOT BUILT" (ruling 200), and that the registry-generated matrix is G-16's `test_access_matrix`. The banner and the table test are renamed to match.

**The two former constants are now checks:**
- The export × not-implicating cell now requires the card's own `report.received` in its bundle. Otherwise it reads "THE CARD'S FILING IS MISSING", which fails because it is not in `KNOWN_FINDINGS`.
- The merge N/A gains a state half (0 merged cards and 0 staged `card.merged` after the drive and a beat), and its ceiling is named.

**0129's header.**
- The enclosure's ceilings are named: no trigger on a `tenant_id` move or on a `synthetic` flip, and the app role holds UPDATE on both columns (0116:50).
- The collisions are widened: the anchor, the map's totals and the register number.
- Its "names TWELVE distinct 0129 files" is a total over a moving population. The same command now prints 13; see A2.

## 7. The abstaining journey

**My W run (in the module):** `AC-16 ABSTAINING JOURNEY · walk route=triage_review · ratified organ {'routed': 1, 'drafted': 0, 'unclaimed': 0, 'failures': []} · card active · shield default`. The test asserts the sealed `route.resolved` gives `(owner_ref, shield_judged) == ('seat-doors-access', 'not_judged')` and passes.

**The fail-safe on `None` is unreachable on every journey path**, by reading and by these two drives:
- `walk.py` reaches `route_card` only when `route == "continue"`.
- `pipeline._needs_an_operator` (`pipeline.py:718-729`) sends any non-structural abstention to an operator. So U1 and U4 are always answered when the walk routes, and `card_implicating` returns a bool there.
- The two human lanes turn `None` into `NOT_JUDGED` (`apply.py:485`).
- The landed path returns before routing.
- Only a direct call reaches it (F3).
- Journey 4 and this journey both pin main's behaviour on F-1.

## 8. Entry 32's appended correction

- **Shape:** `+2/−0` at the register's tail. It points back and leaves the old line standing.
- **Its revert list is in the right order:** it equals `git log --reverse a2eed0dfb..c1e878570` reversed, minus `c1e878570` itself.
- **It reverses cleanly in scratch.** I reverse-applied all 19 unit diffs newest first (`patch -R`, correction first) onto scratch copies of the tip's nine files. Seven came out `equal to base`, and the two new files came out empty.
- No `git revert` was run.

## 9. Modules on W

Each was run with `PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=5028 PYTHONPATH=W python3 -P -m unittest …`, one per shell call. All 19 passed:

| module | result |
|---|---|
| `test_reporter_shield` | `Ran 34 tests in 193.442s` · `OK` |
| `test_route` | `Ran 29 tests in 81.510s` · `OK` |
| `test_api` | `Ran 23 tests in 84.010s` · `OK` |
| `test_console` | `Ran 54 tests in 28.941s` · `OK` |
| `test_access_matrix` | `Ran 6 tests in 30.969s` · `OK` |
| `test_tenancy_guard` | `Ran 11 tests in 35.480s` · `OK` |
| `test_schema_immutability` | `Ran 5 tests in 31.416s` · `OK` |
| `test_migrations` | `Ran 10 tests in 0.590s` · `OK` |
| `test_suite_integrity` | `Ran 6 tests in 43.876s` · `OK` |
| `test_fictional_register` | `Ran 13 tests in 14.136s` · `OK` |
| `test_triage_exits` | `Ran 36 tests in 26.240s` · `OK` |
| `test_journey_4_maintainer_recovers` | `Ran 1 test in 39.635s` · `OK` |
| `test_journey_1_member_reports` | `Ran 1 test in 33.832s` · `OK` |
| `test_journey_2_operator_accepts` | `Ran 1 test in 32.417s` · `OK` |
| `test_journey_3_recipient_guided` | `Ran 1 test in 39.743s` · `OK` |
| `test_journey_5_verifier_establishes` | `Ran 1 test in 27.598s` · `OK` |
| `test_workorder` | `Ran 76 tests in 30.827s` · `OK` |
| `test_verification` | `Ran 47 tests in 209.589s` · `OK` |
| `test_human_act_actor` | `Ran 10 tests in 35.208s` · `OK` |

**Other checks:**
- `python3 -P W/tools/archmap.py --check` → `byte-equal to regeneration`, exit 0.
- **Person-data:** `non_fictional_pii` over every added line, 0 lines hit, kinds `[]` in both ranges:
  - `a2eed0dfb..c1e878570`: 2062 lines scanned, equal to the numstat sum;
  - `883d18324..c1e878570`: 654 lines scanned.
- **Bytecode:** cleaned, as stated at the top.
- **Containers:** 0.

## BLOCKING

**None.**

## Advisory

- **A1. `shield_judged` is unwitnessed on two of its four seals.** Deleting it from the no-owner `routing_exception` (`apply.py:704`) and from `override`'s placement (`:766`) leaves leg 1 and the abstaining journey green (13 tests OK). F11 drives only the success branch and the elevated branch. Behaviour is unaffected; the record field can silently go missing.
- **A2. 0129's header carries a number over a moving population.** "names TWELVE distinct 0129 files" was true when written. `git log --all --format= --name-only --diff-filter=A -- 'db/migrations/0129_*' | sort | uniq -c` now lists 13, with `0129_an_inbound_message_is_taken_once.sql` new. Write the command rather than the number (§3.14).
- **A3. The query half's `HOMES` ceiling, measured.**
  - A home statement is trusted whole: a second reporter copy inside the filing's payload passes with `leaks 0` and reaches every operator through the export.
  - `spine.dek_registry` counts as home for any statement, not only writes.
  - Only exact substrings of 4 identifiers are scanned, over one drive and one beat; no API server process logs are included.
  - The maker names the first and last of these, not the `dek_registry` breadth.
- **A4. The new seal travels through X-1's channel.**
  - `shield_judged = "implicating"` goes to every witnessed operator in the export, which I measured.
  - On a no-owner `routing_exception` it labels a card that is still default-shielded as person-implicating, before any placement.
  - Same class as X-1 and the existence leg already pinned; worth naming beside them.
- **A5. Carried forward from round 1, not addressed.** Live elevation stops machine drafting for the card (round-1 A5). Door 5029's A8 (the outer transaction and the lock under a caller already in a transaction) is open too. Both stand beside F-1. The maker says so.
- **A6. The queue finding's reach is wider than "the implicated chain".** `/api/console/queue` answered `200` with no session in my reproduction. Pre-existing, under Q-13 and Q16 of `exchange/QUESTIONS-SETTLEMENT-2026-10-01.md`. The pinned queue FINDING reads truer as "any console reader".

## Could not verify

- CI's Python 3.12. Every run here was Python 3.14.
- The full oracle, and modules outside the 19 above, including `test_worker_seams`, `test_tenant_coherence` and the web tests.
- Whether entry 32's whole-unit `git revert` merges cleanly under git's three-way revert. Only a sequential `patch -R` in scratch was run.
- Recall N/A's red, which needs a catalog change. I did not drive it.
- The sealed 8×2×2, which is walled.
- Door 5029's round-2 findings, if any.

SAFE

