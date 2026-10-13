*Saved verbatim by the orchestrating hand from door 5098's round-2d SubagentHandback message (DOOR-AC5F1-b round 2d under §4.8b over the AC-5 cure's round 2d, `c51cfacca..742552a29`; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 12:48 IST, 2026-10-13. Disclosure: the text below is the agent's own; nothing added or removed.*

DOOR 5098, round 2d under §4.8b: the ruling-64(b) bypass door over the cure of my round-2c B1 on `claude/ac5-floor1-5094`, `c51cfacca..742552a29` (5 commits). Report-only: nothing edited, committed, pushed or fetched, no `gh`, no agent spawned. Every write went under `<scratchpad>/5098/r2d/`.

**Verdict: SAFE.** My round-2c B1 is cured. FM-8a's new young leg goes red under my SB-8y, run unchanged. I have no new blocking finding, so this round raises no second refusal and no §4.8b HOLD. Ruling 123 is not engaged.

## State
- **Start, `Tue Oct 13 12:28:51 IST 2026`.** Load average was 5.43 / 4.97 / 5.00. W HEAD `742552a29eae34d5e60d65b25797c26af225485c`, porcelain 0. No container was named 5098.
- **Close, `Tue Oct 13 12:47:20 IST 2026`.** W HEAD `742552a29…`, porcelain 0. No container named 5098. The export, the indexed copy and the product copies are deleted; logs and scripts remain in `r2d/`.
- **H moved during this round,** to `80337c1ee` with porcelain 0. That is the hand's work; I wrote nothing to H.
- **Method, as in earlier rounds:**
  - `tools/sab.py` applies each sabotage, replacing exactly one occurrence and refusing otherwise. Each was restored from the tip copy with `cmp` exit 0.
  - Before the module runs, the export was `diff -rq -x __pycache__`-equal to a fresh extraction.
  - `SPINE_TEST_WORKER=5098`.
- **`worker.py` changes are words only.** `r2d/tools/codeeq.py` compares the AST with every docstring removed and printed `code equal (docstrings/comments ignored) = True`. The numstat is +29 −0.

## Mandate, item by item

### 1. Is B1 cured?
**Yes.** I ran SB-8y unchanged from round 2c: a strand is armed at pass start only if it is also at least 4.5 s old.

- **FM-8a under SB-8y is red:** `PROBE assertGreaterEqual(2.748898, 4.2)` / `AssertionError: 2.748898 not greater than or equal to 4.2 : a YOUNG strand (journey 4's) landed 2.749 s after the worker started: …` / `Ran 1 test in 27.019s` / `FAILED (failures=1)`.
- **Journey 4's probe under SB-8y stays green:** `Ran 1 test in 28.822s` / `OK`, with the restart card at `('f97cae1b', 1.537, 'understanding')` walked `receipt-armed`. Journey 4 still cannot tell the two rules apart. The witness for this is FM-8a now, as B1 asked.
- **The 1.7 s seat is right.** At a seat of about 0 s, a receipt-armed strand lands at about receipt + 4.5, which is about worker start + 4.5. That passes the start bound (≥ 4.2). It also passes the wire bound, at about 4.5 − setup. So the two rules agree there, and the maker's arithmetic holds. The bound can only discriminate when age + setup at the fetch exceeds about 0.3 s, and the age must stay under 4.5 s or both rules arm at pass start anyway. 1.7 s sits inside that range, at journey 4's measured age, with 2.75 against 4.2 as the margin.

### 2. Round-2c A1/A2: bounds measured from the first mind call
- **SB-8g** (a past `received` card given 2 s more) makes FM-8c red: `PROBE assertLessEqual(1.9820478749167023, 0.3)` / `AssertionError: 1.9820478749167023 not less than or equal to 0.3 : the old card landed 1.982 s after its first round went on the wire …` / `Ran 1 test in 36.118s`.
- **SB-8f** (a strand armed at the fetch, plus `time.sleep(1.0)` of setup per card):
  - FM-8a's start bound passed: `PROBE assertGreaterEqual(4.524768, 4.2)`.
  - The wire bound went red: `AssertionError: 3.4736022909608035 not greater than or equal to 4.2 : a YOUNG strand (journey 4's) landed 3.474 s after its first round went on the wire (1.051 s after the worker started) …` / `Ran 1 test in 29.898s`.
- **Is the first call a sound stand-in for pass start?** Yes, in the direction that matters.
  - `_run_pass` arms the clock before round 1, then builds the prompts and spawns the call. So the first call comes at or after the arming.
  - A hold measured from that call can only be shorter than the true hold. So the bound can never pass a short clock falsely.
  - The failure mode is a slow pre-call step under load, which would false-red rather than false-green.
  - Measured on the tip at load 15.53: young leg 4.5014 from the first call, old leg 4.556856 from start and 4.501606 from the first call. So the arming-to-call gap is about 0 s, and the 0.3 s margin is all left for scheduling.

### 3. Round-2c A3: FM-7's organ spies
- **The spy list is complete.** `beat` has 11 organs: `understanding` (allowed), `chain` (`_seal`, counted separately), and the nine spied: `_handoff`, `_expire`, `_dispatch`, `_sweep`, `_terminal`, `_route_ratified`, `_draft_work_orders`, `sweep_stale`, `sweep_pages`. I read these from the tip's `organ("…", lambda: …)` calls.
- **SB-7c makes FM-7 red:** `AssertionError: Lists differ: ['_dispatch', '_draft_work_orders', '_expi[70 chars]ale'] != []` / `Ran 1 test in 31.947s`. My copy also ran organs whose seam is missing, hence `_dispatch` in the list.

### 4. Door 5097's wording
One sentence is false; the rest I found true.
- **The false sentence** appears in the `_understand` docstring, the register's round-2d line and the PS-106 round-2d line: "past 5.0 s for any strand, young ones included". A strand whose age plus setup at the fetch is under about 0.5 s lands before 5.0 s after receipt. FM-10b's own `_stranded` cards are seated at about 0 s and are exactly that case. This is wording only (A3).
- "Refused at the lease before any arming" is true for strands: they pass `None`, so the clock is armed inside `_run_pass`, under the lease.

### 5. Rulings 64(b)/89 and 123
- **Assertion multiset, `c51cfacca → 742552a29`:**
  - Whole module: `base 64 tip 67 removed 2 added 5`.
  - Per method: FM-7 7→8 (+assertEqual), FM-8a 2→3 (removed 2, added 3), FM-8c 4→5 (+assertLessEqual). Every other method is unchanged. The module still has 14 tests.
  - **What was removed:** FM-8a's two assertions, "landed exactly once" and the start bound, changed only their messages to name the leg. Both now run in a two-leg loop (young, then old), and the new wire bound was added.
  - Every change matches the round-2d note's before → after list.
- **Only this unit's files changed:** `git diff --name-only c51cfacca 742552a29` lists the register, the PS file, `test_ac5_floor1.py` and `worker.py`. The register is 19/0 and the PS file 2/0, both append-only.
- **Revert line:** 5 commits, matching `git log c51cfacca..742552a29`.
- **Ruling 123:**
  - `git diff --name-only a2eed0dfb..742552a29` lists 7 files; their intersection with the 14 bound files is `[]`.
  - `tools/stranger_sources.json` is unchanged (`git diff` printed 0 lines).
  - `check_source` on the export: `check_source: PASS (no Refused raised)`.
- **Ruled numbers:** `BUDGETS`, `BREAKER`, `BEAT_SECONDS 30` and `CARDS_PER_BEAT 10` are literal-equal at `a2eed0dfb` and the tip (`tools/ruled.py`).

RULING 123: not engaged (measured)

### 6. Modules, one per call, on the tip's bytes
I read `uptime` before each long run. Load was 4.92 before the first, then 11.70 to 15.53; there are 10 CPUs. No timing test went red, so nothing needed a solo re-run.

| module | tree | result |
|---|---|---|
| test_ac5_floor1 | export | `Ran 14 tests in 158.741s` / `OK` |
| test_pipeline | export | `Ran 82 tests in 74.484s` / `OK` |
| test_worker_seams | export | `Ran 19 tests in 112.488s` / `OK` |
| test_living_loop | export | `Ran 20 tests in 45.979s` / `OK` |
| test_journey_1_member_reports | export | `Ran 1 test in 22.694s` / `OK` |
| test_journey_4_maintainer_recovers | export | `Ran 1 test in 29.329s` / `OK` |
| test_suite_integrity | export | `Ran 6 tests in 41.900s` / `OK` |
| test_tenancy_guard | export | `Ran 11 tests in 19.082s` / `OK` |
| test_fictional_register | indexed copy (1756 files = the tip's tree minus walled paths) | `Ran 13 tests in 13.222s` / `OK` |
| `tools/archmap.py --check` | indexed copy | `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration` (exit 0) |

**Person-data guard over `c51cfacca..742552a29`:** 143 added lines in 4 files — CHECKER_CHANGES.md 19, PROVISIONAL_SETTINGS.md 2, test_ac5_floor1.py 93, worker.py 29 (19+2+93+29 = 143). Kinds `none` in each.

## BLOCKING
**None.**

## Advisory
- **A1. The young leg covers strands at least about 1.7 s old at the fetch.** Journey 4's restart card measured 1.537 s this run; earlier rounds measured 1.722, 1.727 and 2.143 s. A rule with an age cut-off between about 1.54 and 1.75 s would pass FM-8a and still arm journey 4's card at receipt. That rule is contrived, and the tip's code has no age term.
- **A2. The wire bound can only err toward false red.** If prompt build or thread spawn slows the first call by more than 0.3 s after arming, a correct worker would fail. It can never pass a short clock, and on the tip the arming-to-call gap measured about 0 s.
- **A3. One wording fix.** "Past 5.0 s for any strand, young ones included" (the `_understand` docstring, register round-2d line and PS-106 round-2d line) should be qualified for strands younger than about 0.5 s less setup, such as FM-10b's `_stranded` cards.
- **A4. Journey 4 itself still cannot tell the rules apart.** Under SB-8y its restart card was armed at receipt and the journey stayed green. FM-8a carries that distinction now.
- **A5. The drain on a raise out of `run_forever` is still unwitnessed.** This is carried from earlier rounds and was disclosed by the maker.

## Could not verify
- The 9.5 s worst-case stop, the burst limit and the spend overshoot. All unmeasured, as the maker says.
- Door 5097's round-2d findings. Not seen.

## Disclosures
- **Walls:** no walled path opened. Exports excluded the three walled paths. The `ls-tree` count piped names through `grep -v -c` and printed nothing else.
- **What I read in H, writing nothing:** the round-2d maker report only.
- **Command hygiene:** no `cd` in any chain. The only heredoc wrote my own script into scratch.

SAFE
