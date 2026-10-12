*Saved verbatim by the orchestrating hand from door 5097's round-2 SubagentHandback message (DOOR-AC5F1-a round 2: the ordinary door over the AC-5 cure's rounds 2 and 2b, `54f07d2a5..f3f78b137`, cut by the fourth strike and finished after the resume; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 02:18 IST, 2026-10-13. Disclosure: the text below is the agent's own; nothing added or removed.*

# DOOR 5097, round 2: the ordinary door's re-read of AC5-FLOOR-1, `54f07d2a5..f3f78b137` on `claude/ac5-floor1-5094`

I built none of this. I worked report-only: no edit, commit, push or fetch in W or H, no `gh`, no agent spawned.

**Verdict: SAFE.** No blocking finding, six advisories. My round-1 SAFE for `54f07d2a5` stands as recorded.

**The decision on my round-1 A1 is advisory, and I would have chosen otherwise.** Its recorded cost leaves out one effect: an old card now holds the picker for its whole window, so younger cards in the same fetch wait behind it (A1 below).

## State, the session cut, and disclosures
**Clock.** All times are this host's `date`, in IST.

**W measured three times,** each with `git -C W rev-parse HEAD` and `git --no-optional-locks -C W status --porcelain | wc -l`. Every reading was `f3f78b13731264a8ceee8cd33e2609d696ab5521` with porcelain `0`:
- 13:59:21 IST on 2026-10-12, at the start;
- 01:46:50 IST on 2026-10-13, at the resume;
- 02:15:16 IST on 2026-10-13, at the close.

**The delta.** `git log --oneline 54f07d2a5..f3f78b137` shows 14 commits, from `17a96157c` to `f3f78b137`. `git diff --numstat` gives:
- `packages/spine/worker.py` +57 −9;
- `packages/spine/tests/test_ac5_floor1.py` +298 −5;
- `exchange/CHECKER_CHANGES.md` +18 −0;
- `exchange/PROVISIONAL_SETTINGS.md` +4 −0.

**The session cut.** The session limit cut me on 2026-10-12, between 14:14 and 14:15 IST.
- The coordinator placed the cut at "Now the round-2 export". My logs place it later: the last pre-cut log, journey 3's, is stamped 14:14.
- **Done before the cut:**
  - the export, `git archive f3f78b137 -- . ':!sheets' ':!exchange/founder-lane' ':!exchange/sealed-lane'` (pipestatus `0 0`), indexed (1756 files);
  - reading both maker reports, door 5098's report and the three diffs;
  - `test_ac5_floor1`, the reds on round 1's `worker.py` and the restore;
  - journey 4, `test_pipeline`, `test_worker_seams`, `test_living_loop`, and journeys 1, 2 and 3. All logs survive under `<scratchpad>/5097/r2/logs/`.
- **At the resume** I deleted that export and made a fresh one of the same commit. `test -e` on `sheets`, `exchange/founder-lane` and `exchange/sealed-lane` gave exit 1 each. A `find` for `*DOSSIER*`, `.env` and `crucible/ANSWERS*` gave 0. `worker.py` in the export compared equal to the tip with `cmp`, exit 0.
- **After the resume** I continued with journey 5 and every module after it, then archmap, the person-data guard and the register counts.
- The pre-cut runs were on the same commit. W did not move across the cut (the three readings above).

**At the close.**
- No container: `docker ps -a … | grep -c 5097` gave `0`.
- The export and its index were deleted: `test -e` gave exit 1.
- What I wrote is under `<scratchpad>/5097/r2/`: `logs/` and `floor1_diff.txt`. The runner `bin/run.py`, the scan `bin/pii_scan.py` and the round-1 scratch under `<scratchpad>/5097/` were reused, not rewritten.
- No walled path was opened.
- This round had no `cd` in any chain, and every W read used `--no-optional-locks`.

## Mandate 1: my round-1 A1, decided by the hand (`17a96157c`), read as product behaviour
**The change.** `worker.py:698-701` now passes `card_deadline_at = picked_at - age + BUDGETS["card_landing_seconds"]` only when `age < card_landing_seconds`. Otherwise it passes `None`, and `_run_pass` arms its own clock at pass start (`pipeline.py:1700-1701`, unchanged since round 1). That arming comes after `enter_understanding`, `load_release`, `campus_list` and the spend gate (`pipeline.py:1620-1668`).

**Who now takes which clock:**
- **A fresh card** (age < 4.5 s when the batch of cards is fetched): armed at receipt (C5).
  - It lands at receipt + 4.5 s, unless its pass finishes first.
  - It still lands at once if that deadline is already past when its pass reaches the wait. That happens behind earlier cards of the same fetch, which the new docstring at `worker.py:652-666` discloses. It also happens when its age is within its own setup time of 4.5 s (A5).
- **A backlog card after a restart** (age ≥ 4.5 s): armed at pass start.
- **A crash strand on `understanding`:** its age counts from its report's `received_at`, so after any realistic restart it is ≥ 4.5 s and it is armed at pass start.
- **The inline `beat` callers:** the same rule. The deadline is computed in `_understand` before the branch on `connect` (`worker.py:696-704`).
- **Direct `run_pipeline` / `understand_and_route` callers:** unchanged, armed at pass start.

**What a human sees for an old card now:**
- If the mind finishes all rounds within pass start + 4.5 s and is confident, the card is routed, and organ 1 drafts its notice. No operator triage is needed.
- Otherwise the card lands on `triage_review` at pass start + 4.5 s. That is roughly age + setup + 4.5 s after receipt. The pass runs on.

**Journey 4's restart leg.**
- On the tip: `Ran 1 test in 32.213s` / `OK` (pre-cut log).
- By the bytes, its routed outcome now follows from the window, not from the stub's speed. Its card was reported before two process boots and a SIGKILLed worker, so it is old. It therefore gets a positive 4.5 s wait from pass start, which the living loop's in-process stub fills in milliseconds. It is no longer a zero-length wait.
- I did not measure the card's age.
- FM-8b shows the same property with a mind that takes 0.2 s per step, so no thread race decides it.

**FM-8 run against round 1's `worker.py`.** I put `git -C W show "54f07d2a5:packages/spine/worker.py"` into the export and ran FM-8, FM-9, FM-11 and FM-12:
- `AssertionError: -0.02042199999999994 not greater than or equal to 4.2 : the old card landed -0.020 s after its pass started …` (FM-8a)
- `AssertionError: 1 != 0 : the old card was LANDED, so the machine never routed it and organ 1 drafted nothing` (FM-8b)
- `Ran 5 tests in 64.429s` / `FAILED (failures=4)`. The other two failures were FM-11 and FM-12 (Mandate 3); FM-9 passed.
- I restored the tip's file: `cmp` exit 0, and `git diff --numstat | wc -l` gave `0`.

**My judgment of the decision:** advisory. I would have chosen otherwise; my words are in A1.

## Mandate 2: my round-1 A2, FM-9 (`f108c8e4f`)
**It is the production path.**
- `worker.run_forever(db_util.DSN, …, once=True, understanding=mind._replace(call=answers_in_a_third))` (`test_ac5_floor1.py:645-675`) gets `connect` filled by `run_forever`, now a closure (`worker.py:2574`).
- The understanding organ calls the real `_off_the_beat`, wrapped only to count calls. The pass runs on its own thread and connection.
- `route_card` runs inside the walk on that connection.
- The result comes back to the beat thread, which drafts on the beat connection through `assess_and_draft` (`worker.py:705-714` in round 1's numbering; the code is unchanged).
- `once=True` only stops `run_forever` after one beat; the off-beat path is the same one the standing loop takes.

**What it asserts:**
- the card is handed off once and its result comes back, `[(card, True)]`;
- 0 `card_landed`;
- `owner_assigned`;
- a notice in `draft`.

**Runs.**
- Green on the tip, inside `test_ac5_floor1`'s 12.
- Green on round 1's `worker.py` too, in the same 5-test run. That matches the maker's claim that the path already held at `54f07d2a5`, and its red is by sabotage only. I did not re-run SB-9 or SB-9b.

**Disclosed by the maker:** it rests on `test_living_loop.prepare_living_campus` and borrowed `LivingLoop` helpers, so a change to that fixture moves this witness.

## Mandate 3: my round-1 A4 and A5 (FM-11, FM-12), and my round-1 A3 and A6 as words
**FM-11.** `connect` is now a closure, `def connect(tenant_id): return _connect(dsn, tenant_id)` (`worker.py:2571-2576`), so its `repr` is a function name.
- On round 1's code: `AssertionError: 'not-a-secret' unexpectedly found in "Understanding(…`. The fictional DSN is `postgresql://floor1:not-a-secret@db.example.edu/floor1`.
- Green on the tip.

**FM-12.** The pickup logs only when `out["errors"] or any(out.get("understanding", {}).values())` (`worker.py:2536-2542`).
- On round 1's code: `AssertionError: Lists differ: ['INFO:packages.spine.worker:beat: {"under[255 chars]]}}'] != []`.
- Green on the tip.
- A pickup that lands or fails a card still logs, because `released` and `failures` count.

**The words, checked against the bytes:**
- **`_drain_tails`** (`worker.py:882-886`): true. A cut tail never reaches the seal loop, where tokens and the H5 estimate are sealed (`pipeline.py:1846-1858`). `spend_ceiling_reached` prices sealed rows only (`spend.py:193-205`).
- **`_pending_cards`** (`worker.py:523-526`): true. "about every 2 s" is right as an approximation; the next pickup comes 2 s after the previous one returns (door 5098's round-1 A5).
- **The spend-gate addition to the uncapped-tails `ponytail:`** (`worker.py:834-837`): only partly true, see A4.

## Mandate 4: round 2b, `TAIL_DRAIN_SECONDS` 5 → 4 (`80b1cb3a9`)
**What I confirmed.**
- `worker.py:382` reads `TAIL_DRAIN_SECONDS = 4`. The dated comment at `:377-381` carries the struck 5.
- FM-10's bound is computed from the constants: `1.0 + P.BUDGETS["card_landing_seconds"] + worker.TAIL_DRAIN_SECONDS` (`test_ac5_floor1.py:494-495`). It is now 9.5 s.
- FM-5's first leg still holds on the tip, inside the 12 green. Its roughly 1.4 s tail, from the landing to U1's 6.0 s first-progress expiry, fits inside the 4 s drain.
- What is given up is stated: one second of drain for tails that would have sealed 4 to 5 s after a stop.
- The round-2 PS amendment says "the worst case is unmeasured". The 2b amendment separates the measured case (3.48 s, a stop after the landing) from the arithmetic.

**Is the worst case stated as such?** As arithmetic, yes. As a worst case, no: the arithmetic covers one card. A2 gives the reasons.

## Mandate 5: door 5098's B1–B3, from the ordinary vantage
None of the three uses an injected test clock. Receipt and actionable come from the watcher: `clock_timestamp()` minus `console.queue`'s `received_at`, with actionable judged against `_RATIFY_BASES` (`test_ac5_floor1.py:205-217`).

**FM-2's lower bound** (`:321-326`) measures `card_landed`'s `created_at` minus `reports.received_at`, both from the database's own clock.
- It reaches the receipt-armed expression through an inline `beat` with a card held 2 s, a young card.
- The pass-start branch is bounded from below by FM-8a, as `held ≥ 4.2` measured from the watcher's off-`received` lag.
- That lag is an upper bound on the moment the pass picked the card up. So `held` is a lower bound on the true hold, and the assertion can only false-red, never false-green.

**FM-7's `_seal` count** (`:449-488`) wraps the module-level `worker._seal`.
- Both callers look it up at call time: the chain organ's lambda (`worker.py:2007`) and `_terminal` (`:1856`).
- The window opens after the first beat's mark has moved, and that beat's seal comes before its mark. It closes once the card is actionable.
- It runs on the test process's own clock, in the same process as the worker thread. It measures what it claims.

**FM-10** measures `stop()` against the bound, also on the test process's clock. Its bound is loose for the case it drives (A3).

## Mandate 6: modules, archmap, the person-data guard, the register
One module per call, all on an export of `f3f78b137`, `SPINE_TEST_WORKER=5097`.

| module | result, verbatim | when |
|---|---|---|
| test_ac5_floor1 | `Ran 12 tests in 131.611s` `OK` | pre-cut |
| test_journey_4_maintainer_recovers | `Ran 1 test in 32.213s` `OK` | pre-cut |
| test_pipeline | `Ran 82 tests in 70.031s` `OK` | pre-cut |
| test_worker_seams | `Ran 19 tests in 113.087s` `OK` | pre-cut |
| test_living_loop | `Ran 20 tests in 40.055s` `OK` | pre-cut |
| test_journey_1_member_reports | `Ran 1 test in 23.277s` `OK` | pre-cut |
| test_journey_2_operator_accepts | `Ran 1 test in 22.915s` `OK` | pre-cut |
| test_journey_3_recipient_guided | `Ran 1 test in 30.756s` `OK` | pre-cut |
| test_journey_5_verifier_establishes | `Ran 1 test in 24.607s` `OK` | resumed |
| test_verification | `Ran 47 tests in 203.520s` `OK` | resumed |
| test_console | `Ran 54 tests in 21.787s` `OK` | resumed |
| test_suite_integrity | `Ran 6 tests in 43.128s` `OK` | resumed |
| test_fictional_register (indexed copy) | `Ran 13 tests in 16.564s` `OK` | resumed |
| test_tenancy_guard | `Ran 11 tests in 23.632s` `OK` | resumed |
| test_walked_reach | `Ran 7 tests in 25.880s` `OK` | resumed |
| test_full_loop_rehearsal | `Ran 1 test in 21.786s` `OK` | resumed |
| test_stale_clock | `Ran 21 tests in 18.819s` `OK` | resumed |
| test_governed_handoff | `Ran 91 tests in 656.119s` `OK` | resumed |
| test_governed_handoff_races | `Ran 57 tests in 423.775s` `OK` | resumed |

- **Totals.** 19 modules and 446 tests, where "tests" is unittest's own count: pre-cut 8 modules, 137 tests; resumed 11 modules, 309 tests.
- **archmap.** `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, exit 0.
- **The person-data guard.** `bin/pii_scan.py` runs one `git -C W diff --no-renames --text 54f07d2a5 f3f78b137 -- <path>` per path and applies `non_fictional_pii` to every added line:
  - `exchange/CHECKER_CHANGES.md` 18, `exchange/PROVISIONAL_SETTINGS.md` 4, `test_ac5_floor1.py` 298, `worker.py` 57. Kinds `none` for each.
  - `paths=4 added_total=377`, which matches the numstat.
- **The register and PS files.** `git diff --numstat` gives `18 0 exchange/CHECKER_CHANGES.md` and `4 0 exchange/PROVISIONAL_SETTINGS.md`: append-only.

## BLOCKING
**None.**

## Advisory
- **A1. The decision on my round-1 A1: I would have chosen otherwise. Its recorded cost ("that card's machine route and draft for at most 4.5 s saved") leaves out what the hold costs the cards behind the old card.**
  - **The mechanism.** Under C1b the picker waits for each card until it lands or its pass ends (`_off_the_beat`). `_pending_cards` returns the oldest first (`ORDER BY c.created_at, c.card_id`, `worker.py:530`). So an old card under a slow or hanging mind holds the picker for its setup plus 4.5 s, and every younger card in the same fetch waits behind it.
  - **Under a hanging mind the hold buys nothing,** because the old card lands at the end anyway.
  - **A worked example.** This is arithmetic from the bytes, not measured. One fetch holds an old card B and a young card C with age 1.0 s, under a hanging mind.
    - At `54f07d2a5`, B lands at once, and C lands at its own receipt + 4.5 s: the floor is met.
    - At the tip, B holds until its pass start + 4.5 s. C's deadline has passed by then, so C lands at once, at about 1.0 + setup + 4.5 + setup ≈ 5.5 s or more after receipt: the floor is missed for a card the previous tip served.
  - **The same can repeat at the shipped interval.** Reports 0.5 s apart during a hold turn old by the next pickup (2 s after the landing). Each old one then holds 4.5 s more, and the young ones fetched with it wait.
  - **Why advisory and not blocking:**
    - the hand decided it explicitly;
    - every case is still better than `main`, which held each full pass inline (C ≈ 11.5 s there);
    - the campaign's paced shape (3.2 s apart) gives an age of about 1.3 s at pickup, so by the arithmetic the re-run will not see it.
  - **What I would do.** Keep the pass-start window only for cards found on `understanding`. That is the crash strand, the one journey 4 needs, and it is the maker's round-1 option. Or cap an old card's hold. Or keep the decision and record this cost beside it.
- **A2. The stop-time arithmetic in round 2b's comment (`worker.py:377-381`) and in both PS-106 amendments is the case of one card, not the worst case. FM-10's docstring sentence "a pickup holds until its card lands, at most 4.5 s" is no longer true after FM-8.**
  - **The slice and the hold cannot stack.** The 1 s slice applies only while the thread sleeps, and no card is held then. So 1 + 4.5 over-counts the one-young-card case.
  - **An old card holds longer than 4.5 s.** Its hold is setup + 4.5 s from its own pass start, which comes after `enter_understanding`, `load_release`, `campus_list` and the spend gate.
  - **Several held cards add up.** `_understand` checks for no stop between cards: there is no `_stop_requested()` inside its loop (`worker.py:680-750`); the checks are at `:411`, `:1953`, `:2543` and `:2585`. So a fetch holding N old cards under a hanging mind keeps a stop waiting about N × (setup + 4.5 s) before the drain. N = 2 already passes the 10 s grace.
  - **That is exactly FM-8's case:** a restart backlog under extreme latency. It is still far better than `main`.
  - **The words** "9.5 s … inside it" should say "with one card in flight". Nothing measures the multi-card case.
- **A3. FM-10's bound is loose for the case it drives.**
  - Its stop is taken after the landing (`test_ac5_floor1.py:504-507`), so the 4.5 s hold term in its 9.5 s bound is never exercised. The maker measured 3.48 s.
  - A regression adding up to about 6 s to that stop path would stay green. One example: a drain that always waits its full 4 s, about 1 + 4 = 5 s.
  - The stop taken during a hold, the case its arithmetic describes, is not driven.
- **A4. The new spend-gate sentence (`worker.py:834-837`) understates what concurrent tails allow: "by up to one round's spend each."**
  - What the gate cannot see per tail is at most that tail's current round. Each round seals at its own end, so that part is true.
  - But that blindness admits whole new passes that a serial gate would have refused. The gate is checked once per pass (`pipeline.py:1668`), so each admitted pass runs all its rounds unchecked.
  - So the overshoot is not bounded by one round per tail. Unmeasured, as the sentence says.
- **A5. A narrow band of the receipt-armed branch still lands at once on the zero-length wait FM-8 removed for older cards.**
  - Affected: a card whose age at the fetch is within its own setup time of 4.5 s, that is, between 4.5 s minus setup and 4.5 s.
  - Its deadline is already past when `_run_pass` reaches the wait. This is the same race FM-8 removed for cards aged 4.5 s and over, at the edge of the band.
  - It is a corollary of the docstring's disclosed "age is read once, at the fetch". I did not measure it.
- **A6. FM-9 and FM-8 rest on borrowed living-loop fixtures, and FM-9 drives `once=True`.**
  - Both are disclosed by the maker.
  - The off-beat code path is the standing loop's. A change to `prepare_living_campus` moves these witnesses.

## Could not verify
- **The actual age** of journey 4's restart card at the fetch. Its old-card status is inferred from two boots and a SIGKILLed worker; not measured.
- **The A1 and A2 scenarios.** Arithmetic only. Not driven, because no named check drives them.
- **The maker's SB-2b, SB-7, SB-8, SB-3, SB-4, SB-5, SB-5once, SB-9 and SB-9b reds.** I did not re-run them. I re-showed only the reds on round 1's code (FM-8a, FM-8b, FM-11, FM-12).
- **The AC-5 floor itself.** That remains the campaign re-run, a later round.
- **CI.** All runs used this host's `python3`; CI pins 3.12, so a local green is not a CI green.
- **The register's lawfulness under rulings 64(b), 89 and 235.** That is door 5098's vantage, not read by me.

SAFE
