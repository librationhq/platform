*Saved verbatim by the orchestrating hand from door 5098's round-2c SubagentHandback message (DOOR-AC5F1-b round 2c: the ruling-64(b) bypass door over the AC-5 cure's round 2c, `f3f78b137..c51cfacca`; cut by the fifth strike mid-round and finished after the resume; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 07:40 IST, 2026-10-13. Disclosure: the text below is the agent's own; nothing added or removed.*

DOOR 5098, round 2c: the ruling-64(b) bypass door over AC5-FLOOR-1's round 2c on `claude/ac5-floor1-5094`, `f3f78b137..c51cfacca` (8 commits). I worked report-only: nothing edited, committed, pushed or fetched, no `gh`, no agent spawned. Every write went under `<scratchpad>/5098/r2c/`.

**Verdict: REFUSED, on one finding.** The new rule arms a crash strand at pass start "whatever its age". No witness checks that for a young strand, which is exactly journey 4's case, the case that grounded the reversal. I swapped in the rejected alternative, and every witness and journey 4 stayed green (B1). The fix is one more strand case in FM-8. Everything else in this round holds.

## The cut, and state
- **Start:** `Tue Oct 13 02:58:19 IST 2026`. W HEAD `c51cfacca8ff74b4b24633e26e013cf2015ee7cf`, porcelain 0. No container named 5098.
- **Cut:** the session limit cut me at about 03:22 IST. My last file before it was `sb7b_fm7.txt` at 03:21:24, and after it I restored `worker.py` (`cmp` 0).
- **Done before the cut** (logs in `r2c/`):
  - Mandate 6: the `test_ac5_floor1` run.
  - Mandate 1: the journey-4 probe, under high load.
  - Mandate 2: the live-lease drive and the code reading on `received_at`.
  - Mandate 3: FM-8c red on `f3f78b137`, plus SB-10, SB-10b and SB-7b.
- **Resumed:** `Tue Oct 13 07:19:55 IST 2026`. W still at `c51cfacca`, porcelain 0, no container named 5098 (`grep` exit 1). Before continuing I confirmed the export matched a fresh extraction of the tip (`diff -rq -x __pycache__` exit 0).
- **Done after the resume:**
  - Mandate 1 again under low load, with the arming recorded.
  - Mandate 2: the report-writer check.
  - Mandate 3: SB-7c, SB-12, SB-12b, SB-8y, SB-8g and SB-pin.
  - Mandates 4 and 5.
  - Mandate 6: the other nine modules, archmap and the person-data guard.
- **Close:** `Tue Oct 13 07:38:22 IST 2026`.
  - W HEAD `c51cfacca8ff74b4b24633e26e013cf2015ee7cf`, porcelain 0. No container named 5098.
  - The export, indexed copy and product copies are deleted; logs and scripts stay in `r2c/`.
  - H now reads `ee828ab2a` with porcelain 10. It moved during the round. I wrote nothing to H; this is the hand's own work.
- **Load:** load averages were 43.51 / 33.68 / 25.41 at 03:09 IST, with 16 containers running, and 3.66 at 07:20. Runs before the cut were timed under that load.
- **Method, unchanged from earlier rounds:**
  - `tools/sab.py` applies a sabotage only if its target occurs exactly once. After each sabotage I restored the file from the tip copy, `cmp` exit 0.
  - Modules ran through `tools/runmod.py`, `r2c/tools/runmany.py` or `r2c/tools/printge.py`. Each puts the tree first on `sys.path` and printed the export's or the indexed copy's `packages`.
  - `SPINE_TEST_WORKER=5098` throughout.

## Mandate, item by item

### 1. My round-2 A1, re-driven: journey 4 at the tip
`r2c/tools/j4probe.py` runs the module unmodified. It records each in-process `_walk`'s card clock and each `_pending_cards(with_age=True)` row's age and base.

- **Low load, 07:2x:**
  - `PROBE ages at fetch (card id prefix, s): [('f77bf3d4', 1.722, 'understanding'), …]`
  - `PROBE in-process walks (clock, card id prefix): [('None', 'f77bf3d4'), ('receipt-armed', …) ×5]`
  - `Ran 1 test in 30.184s` / `OK`
- **High load, 03:08:**
  - restart card `0af70575`, age `10.725` s, base `understanding`, arming `None`
  - `Ran 1 test in 145.901s` / `OK`
- **Answer:** yes. The restart card (the first reported) is now a strand on `understanding`, armed at pass start (`card_deadline_at=None`). That holds at the same 1.72 s age that round 2 measured as receipt-armed. Journey 4 passes for the right reason at the tip.
- **But nothing makes it fail for the wrong one:** under SB-8y it still passes (B1).

### 2. The bypass questions on the new rule
**A card on `understanding` that a live pass holds.** I drove it with `r2c/tools/drive_lease.py`, a subclass of `Floor1` with one method:
- Setup: the lease was held on another session (`P._card_lease(other, …)`) and the card moved by `P.enter_understanding(other, …)`, the way a second worker's live pass holds a card.
- While held, an inline `worker.beat` took 0.60 s and reported `failures ["ValueError: an understand pass is already running on card 'a…"]`.
- `run_forever(once=True)`, off the beat, took 0.46 s and reported the same failure.
- While held: 0 mind calls, the base stayed `understanding`, and the card carried 1 staged event (intake's `report.received`, written in the same intake transaction, `intake.py:175`).
- After the lease was released: the next beat re-ran it as a strand. That was 1 mind call, it ended `triage_review`, and the fetches recorded `('a9dd1bd8', True) ×3`, meaning fetched and armed at pass start each time.
- **So** the live card is fetched as a strand and armed at pass start. The lease refuses it before `enter_understanding` and before any model call:
  - `_card_lease` wraps `_run_pass`, `enter_understanding` is inside it (`pipeline.py:1620`), and `pg_try_advisory_lock` tries rather than waits.
- **Result:** no second pass, no double work, no held stop. The only cost is one refused attempt per fetch (A4).

**A stale `received_at`.**
- No product code writes `received_at`; it is `DEFAULT now()`, the intake transaction's start.
- The only product writer of `spine.reports` is `intake_report` (`intake.py:163`), and it creates a new card in the same transaction. So in production a card has exactly one report.
- `min(r.received_at)` (`worker.py:500`) can only make the deadline earlier, and the transaction start is never later than the commit.
- `picked_at` is read before the query, so `picked_at - age` maps at or before receipt.
- **The receipt clock cannot be defeated by report order.** Multi-report cards exist only in fixtures.

### 3. Every witness, as a witness
Each row below was applied to a copy and restored, `cmp` 0.

| sabotage / prior code | witness | result, verbatim |
|---|---|---|
| `f3f78b137` worker | FM-8c, 8a, 8b | FM-8c `AssertionError: 6.179882 not less than or equal to 4.8 : the young card landed 6.180 s after its receipt (the old one 11.025 s after its own)`. FM-8a and FM-8b `ok`. `Ran 3 tests in 235.329s` / `FAILED (failures=1)` |
| SB-10, the stop check between cards removed | FM-10b | `AssertionError: 15.491245083976537 not less than or equal to 9.5 : a stop taken during a hold took 15.49 s …` |
| **SB-10b (mine)**, the stop flag read once before the fetch | FM-10b | `AssertionError: 15.982870792038739 not less than or equal to 9.5` (caught) |
| SB-7b, every organ but chain and terminal runs in a pickup | FM-7 | `AssertionError: Lists differ: [['dispatch', 'emergency_handoff', 'errors[84 chars]er']] != []` |
| **SB-7c (mine)**, non-sealing organs run in a pickup but are left out of its report | FM-7 | `Ran 1 test in 34.789s` / `OK`: **not caught** (A3) |
| SB-12, `if False:` before the pickup log line | FM-12 | `AssertionError: [] is not true : a pickup that failed a card logged nothing` |
| **SB-12b (mine)**, a pickup logged only on organ-level `errors` | FM-12 | the same red (caught) |
| **SB-8y (mine)**, a YOUNG strand armed at receipt | FM-8a, 8b, 8c, FM-10b | `Ran 4 tests in 76.226s` / `OK`: **not caught** (B1) |
| SB-8y | journey 4 (probe) | `Ran 1 test in 34.121s` / `OK`, restart card `('05cfbb4a', 2.143, 'understanding')` walked `receipt-armed`: **not caught** (B1) |
| **SB-8g (mine)**, a past `received` card given 2 s more | FM-8c | `Ran 1 test in 38.692s` / `OK`: **not caught** (A2) |
| **SB-pin (mine)**, `TAIL_DRAIN_SECONDS = 6` | FM-10, FM-10b | both `AssertionError: 11.5 not less than or equal to 10.0 : the one-card stop bound is 11.5 s, past `docker stop`'s 10 s grace` |

Figures on the tip, from `printge.py`: FM-8a `assertGreaterEqual(4.5489, 4.2)`; FM-8c young `4.503218` (bounds 4.2 to 4.8), old `assertLess(0.051435, 4.2)`.

### 4. Rulings 64(b)/89
- **Only this unit's own test module changed among the tests:** `git diff --name-only f3f78b137..c51cfacca` lists 4 files, and the only test file is `test_ac5_floor1.py`. The register is 31/0 and the PS file 4/0, both append-only.
- **AST, the whole module:** `base 49 tip 64 removed 3 added 18`.
- **Per test method:**

  | method | before | after | added | removed |
  |---|---|---|---|---|
  | FM-7 | 5 | 7 | assertEqual, assertTrue | — |
  | FM-10 | 5 | 6 | assertLessEqual | — |
  | FM-12 | 4 | 5 | assertTrue | — |
  | FM-8a | 2 | 2 | 2 | 2 |
  | FM-8b | 2 | 2 | 1 | 1 |
  | FM-8c (new) | 0 | 4 | | |
  | FM-10b (new) | 0 | 5 | | |
  | all others | unchanged | | | |

  Test methods go 48 → 61. The module goes from 12 to 14 tests.
- **The 3 removed are the FM-8a/8b re-shape:**
  - FM-8a's and FM-8b's messages changed.
  - FM-8a's measure moved from "landing minus when the watcher saw the card leave `received`" to "landing minus `clock_timestamp()` at worker start".
  - The register gives this before and after. Its effect is a small loosening (A1).
- **The round-2c entry (§32) is present and complete:**
  - the reversal and its two grounds, quoted with saved paths;
  - every red verbatim;
  - every changed assertion before → after;
  - the revert line of 8, which matches `git log f3f78b137..c51cfacca`.
- **The register's journey-4 line, "a strand armed at pass start … whatever its age", is true by my probe.** No witness holds it (B1).

### 5. Ruling 123
- **The brief's range does not apply to this branch.**
  - `a947eb415` is a commit on `claude/em1-recut-5072` ("register: round-2 note under entries 32a, 32b and 32c …"). It is not an ancestor of the tip (`merge-base --is-ancestor` exit 1).
  - I made no re-binding in round 2. `db_util.py` and `tools/stranger_sources.json` are unchanged over `a2eed0dfb..c51cfacca` (`git diff` printed 0 lines).
- **Measured over the unit's own base:**
  - `git diff --name-only a2eed0dfb..c51cfacca` lists 7 files, and their intersection with the 14 bound files is `[]`.
  - Over `f3f78b137..c51cfacca` there are 4 files, none bound.
  - `tools.stranger.check_source(root)` on the export printed `check_source: PASS (no Refused raised)`.
  - test_stranger on the indexed copy passed: `Ran 34 tests in 6.714s` / `OK`.
- **Ruled numbers, unchanged:** `BUDGETS`, `BREAKER`, `BEAT_SECONDS 30` and `CARDS_PER_BEAT 10` are literal-equal at `a2eed0dfb` and `c51cfacca` (`tools/ruled.py`). `TAIL_DRAIN_SECONDS = 4` and `UNDERSTAND_PICKUP_SECONDS = 2`.

RULING 123: not engaged (measured)

### 6. Modules, one per call, on the tip's bytes

| module | tree | result |
|---|---|---|
| test_ac5_floor1 | export (pre-cut, under load ~43) | `Ran 14 tests in 229.823s` / `OK` |
| test_pipeline | export | `Ran 82 tests in 70.878s` / `OK` |
| test_worker_seams | export | `Ran 19 tests in 112.330s` / `OK` |
| test_living_loop | export | `Ran 20 tests in 56.656s` / `OK` |
| test_journey_1_member_reports | export | `Ran 1 test in 27.951s` / `OK` |
| test_journey_4_maintainer_recovers | export | `Ran 1 test in 34.737s` / `OK` |
| test_suite_integrity | export | `Ran 6 tests in 46.405s` / `OK` |
| test_tenancy_guard | export | `Ran 11 tests in 27.790s` / `OK` |
| test_fictional_register | indexed copy | `Ran 13 tests in 14.232s` / `OK` |
| test_stranger | indexed copy | `Ran 34 tests in 6.714s` / `OK` |
| `tools/archmap.py --check` | indexed copy | `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration` (exit 0) |

- The indexed copy holds 1756 files, equal to `ls-tree -r c51cfacca` minus the walled prefixes.
- **Person-data guard over `f3f78b137..c51cfacca`:** 286 added lines in 4 files (CHECKER_CHANGES.md 31, PROVISIONAL_SETTINGS.md 4, test_ac5_floor1.py 196, worker.py 55). Kinds `none` in each.

## BLOCKING

**B1. FM-8 does not measure its own claim that a crash strand keeps the full pass window. The case it misses is the young strand, which is journey 4's case and the ground of the reversal.** The module docstring (FM-8, reshaped) and §32 state the rule without an age limit: "a crash STRAND — a card found on `understanding` … keeps the full pass window". The register's journey-4 line says "the leg's margin is the full 4.5 s from pass start, whatever its age". But FM-8a and FM-8b only ever seat a strand that is at least 5.0 s old: `Floor1Campus._strand` sleeps `card_landing_seconds + 0.5` before the move, and its docstring calls that "journey 4's shape: a report the worker reaches only after its 4.5 s have run out". That shape is the one my round-2 A1 refuted. Journey 4's restart card is 1.72 s old at the fetch: 1.727 s in round 2, 1.722 s today, and 2.143 s under SB-8y. SB-8y swaps in the rejected alternative: a strand is armed at pass start only if it is also at least 4.5 s old, so a young strand is armed at its receipt. Under it, FM-8a, FM-8b, FM-8c and FM-10b all pass (`Ran 4 tests in 76.226s` / `OK`), and journey 4 passes with its restart card walked `receipt-armed` (`Ran 1 test in 34.121s` / `OK`). So no witness can tell the rule the hand chose from the rule it rejected, in the one case that decided it. The arming at the tip is right; I measured `None` for the restart card at 1.722 s. Only the witness is missing. Under SB-8y, journey 4's leg would go back to depending on host speed: on a host where the restart card's age falls between 4.5 s less setup and 4.5 s, the instant stub's race at `wait(0)` decides it again. **Cure (for the orchestrator to dispatch):** a young-strand case in FM-8a, for example seating the strand without the 5.0 s sleep, as FM-10b's `_stranded` already does. It must land at least 4.2 s after the worker starts and must go red under SB-8y. Also an appended correction to `_strand`'s "journey 4's shape" sentence, and a register line.

## Advisory
- **A1. FM-8a's re-shape slightly loosens its lower bound.**
  - It now measures from `clock_timestamp()` at worker start, which is no later than pass start. So it accepts a strand clock that is short by the gap between worker start and pass start.
  - That gap is small at low load: FM-8a measured `4.5489` against 4.2, which puts the gap at about 0.05 s. It grows under load.
  - The register states the before and after. A probe of pass start itself, such as the first mind call or the first `ai_runs` row, would close it.
- **A2. FM-8c bounds "lands at once" only by its old card landing less than 4.2 s after worker start.** Under SB-8g, a past `received` card given 2 s more still passed.
- **A3. FM-7 trusts the pickup's own report.**
  - Under SB-7c, an organ that runs in a pickup but is left out of `out` passes. This is contrived, and it is the residual of my round-2 A2.
  - Spying on the organ functions themselves would close it.
- **A4. A card whose pass is live on another worker is re-fetched and refused on every fetch.**
  - That means about every 2 s under PS-106, each attempt opening a connection.
  - With FM-12 now two-sided, each failing pickup logs a line, so two standing workers on one campus produce one refusal line per pickup for each live card.
  - It is noise, not a bypass. It is partly disclosed in the `_pending_cards` comment, which says each attempt opens and closes its own connection; the extra log lines are not mentioned.
- **A5. The brief carried two errors from another unit.** `a947eb415` is on `claude/em1-recut-5072` and is not an ancestor of this tip. "`db_util.py` was your round-2 re-binding" is not so: I made no re-binding, and `db_util.py` is unchanged in this unit. I measured ruling 123 over `a2eed0dfb..c51cfacca` instead.
- **A6. The drain on a raise out of `run_forever` is still unwitnessed.** This is carried from round 2 and disclosed by the maker.
- **A7. Load:** the first half of this round ran at load average about 43. FM-8c's red on the prior code measured 6.18 s, against the maker's 5.61 s. Every witness on the tip stayed green under that load.

## Could not verify
- A second live standing worker, as opposed to a lease held by hand: I drove the lease, not two `run_forever` processes.
- Journey 4 on a host where the restart card's age falls between 4.5 s less setup and 4.5 s.
- The maker's SB-8s and its FM-10b red on `c71113aef`: not re-run, I ran mine instead.
- Door 5097's round-2c findings: not seen.

## Disclosures
- **Walls:** no walled path opened. Every search ran in exports that excluded them. The `ls-tree` counts piped names through `grep -v -c` of the walled prefixes and printed nothing else.
- **What I read in H, writing nothing:** the round-2c maker report. I did not open the two saved round-2 door reports; I cite them by path only.
- **Command hygiene:** no `cd` in any chain. The only heredocs wrote my own scripts into scratch.
- **The cut** is described under "The cut, and state" above.

REFUSED
