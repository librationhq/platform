*Saved verbatim by the orchestrating hand from door 5097's SubagentHandback message (DOOR-AC5F1-a: the ordinary door over AC5-FLOOR-1, `claude/ac5-floor1-5094`, `a2eed0dfb..54f07d2a5`; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 13:03 IST, 2026-10-12. Disclosure: the text below is the agent's own; nothing added or removed.*

# DOOR 5097 — the ordinary door over AC5-FLOOR-1 (maker 5094), `claude/ac5-floor1-5094`, `a2eed0dfb..54f07d2a5`

I built none of this: not the investigation, not the witnesses, not the cure. I worked report-only. I made no edit, commit, push or fetch in W or H, ran no `gh`, and spawned no agent.

**Verdict: SAFE.** I found no blocking finding and nine advisories. I judge the C5 exposure (A1) advisory, not blocking; the hand should decide it before landing.

## State and disclosures
- **Clock.** Read with `date` on this host, in IST. Start 12:17:02 IST; close 12:57:46 IST.
- **W at start.** `git -C W rev-parse HEAD` gave `54f07d2a59acd2b86a1faf20cd155d5d84d00826`; `git -C W status --porcelain | wc -l` gave `0`.
- **W at close.** Same HEAD; `git --no-optional-locks -C W status --porcelain | wc -l` gave `0`.
- **H at close.** `a2eed0dfb42a3416b5ef437168285d245d555c81`, porcelain `5`, read with `--no-optional-locks`. H was never edited.
- **The delta.** `git log --oneline a2eed0dfb..54f07d2a5` gives 8 commits: `76f17c887`, `2ed7619f4`, `a2046a38d`, `3c5665b34`, `d4be31840`, `d86e47790`, `59e998f0c`, `54f07d2a5`. The witnesses come first, before any product code.
- **numstat over 7 paths:**
  - `ARCHITECTURE_MAP.md` 2/1
  - `exchange/CHECKER_CHANGES.md` 8/0
  - `exchange/PROVISIONAL_SETTINGS.md` 9/0
  - `packages/spine/tests/test_ac5_floor1.py` 386/0
  - `packages/spine/understand/pipeline.py` 34/4
  - `packages/spine/walk.py` 10/2
  - `packages/spine/worker.py` 260/41
- **The export.** Made with `git -C W archive 54f07d2a5 -- . ':!sheets' ':!exchange/founder-lane' ':!exchange/sealed-lane' | tar -x -C <scratch>/5097/ex` (`pipestatus=0 0`), then `git init` and `git add -A` inside it (1756 files indexed).
  - `test -e` on `sheets`, `exchange/founder-lane` and `exchange/sealed-lane` returned exit 1 for each.
  - A `find` for `*DOSSIER*`, `.env` and `crucible/ANSWERS*` counted 0.
  - The export and its index were deleted at close (`test -e` exit 1).
  - No container named for 5097 remains: `docker ps -a … | grep -c spine-intake-test-pg-5097` gave `0`.
- **The runner.** Every module ran as `SPINE_TEST_WORKER=5097 PYTHONDONTWRITEBYTECODE=1 python3 -P <scratch>/5097/bin/run.py <export> packages.spine.tests.<module>`, one module per call. `run.py` does `os.chdir(export)`, `sys.path.insert(0, export)` and `runpy.run_module("unittest")`. That is the brief's `python3 -P -m unittest` from the export root, done this way to avoid a `cd` in a chain.
- **Local is not CI.** These ran on this host's `python3` (I did not print its version). CI pins 3.12, so a local green is not a CI green.
- **No walled path was opened.** Every search ran over the export (which holds none of them), over named files, or through `git grep` with the wall exclusions. No search printed a walled line.
- **Slips, disclosed.**
  1. One command was `cd <export> && grep -rlE …`: a `cd` in a chain. It was read-only and ran in my export.
  2. My start measurement used plain `git status --porcelain` on W. That can refresh W's index stat cache under an optional lock; no content changed. Later W reads used `--no-optional-locks`.
  3. I ran `test_walked_reach`. It is outside the brief's list but inside its stated test (A8).
  4. My sabotages are my own rebuilds of the maker's one-line descriptions. The red lines below come from my runs.
- **Scratch.** Everything I wrote is under `<scratchpad>/5097/` (`bin/run.py`, `bin/sab.py`, `bin/pii_scan.py`, `logs/`).

## Mandate 1 — the product change, traced end to end on the tip
I read the three product diffs whole (`git diff a2eed0dfb 54f07d2a5 -- packages/spine/worker.py packages/spine/understand/pipeline.py packages/spine/walk.py`), plus the functions they call.

**What runs on which thread and which connection**
- **Receipt.** `reports.received_at` is the intake transaction's `now()` (`worker.py:445-448`; driven by `test_ac5_floor1.py:103-111`).
- **The pick: the beat thread, on the beat connection `conn`.** `conn` is run_forever's `_connect(dsn, tenant)`: autocommit, with the tenant setting applied (`worker.py:411-437`, `:2533-2534`).
  - `_understand` reads `picked_at = time.monotonic()` (`:652`) before `_pending_cards(..., with_age=True)` (`:653-654`).
  - That query adds `extract(epoch FROM now() - min(r.received_at))::float8` (`:488`) and selects the bases `('received','understanding')` (`:518-519`).
  - Each card's deadline is `picked_at - age + BUDGETS["card_landing_seconds"]` (`:672-673`).
  - The statement's `now()` is read after `picked_at`, so by arithmetic the deadline can only be earlier than receipt + 4.5 s, never later. The comment at `:648-651` holds.
- **Per card, on the beat thread and `conn`:** `_recover_sealed_strand` (`:658`) and `graph_release_in_force(conn)` (`:666`).
  - With `understanding.connect is None`, the walk runs inline on `conn` (`:674`). That is every direct `beat` caller.
  - Otherwise `_off_the_beat` runs (`:675-676`).
- **`_off_the_beat` (`:765-839`).**
  - The beat thread opens `own = connect(tenant_id)` (`:807`): a fresh autocommit connection with the tenant setting, from `partial(_connect, dsn)`, which run_forever fills in at `:2526-2528`.
  - It starts the daemon thread `understand-tail:<card>` (`:827`), which runs `_walk(own, on_landed=…)`.
  - The beat thread then blocks on `released.wait()` (`:833`), with no timeout.
- **The tail thread, on `own`.**
  - The chain is `understand_and_route(own)` (`walk.py:70-75`), then `run_pipeline(own)`, then `_card_lease(own)`.
  - `_card_lease` first checks the connection is autocommit and idle (`pipeline.py:1255-1264`), then takes `pg_try_advisory_lock` on own's session (`:1267-1274`).
  - `_run_pass` uses the caller's `card_deadline_at`, or arms 4.5 s at pass start when given `None` (`:1700-1701`).
  - Prompts are built on `own`: `_walk` binds `prompts_for` to `c`.
  - The step threads `u-step-*` (`:306-315`) touch no connection.
  - `_await_round(..., wait_until=None if landed else card_deadline_at)` (`:1768-1771`) runs on the tail thread.
  - The breaker is thread-safe under both stores: `ProviderHealth` takes a lock (`:397`, `:400`, `:456`); `DbProviderHealth` uses one connection per operation under `FOR UPDATE` (`health_store.py:34-36`, `:100-105`, `:167-178`).
- **At the deadline.**
  - `_land_the_card(own)` commits the move to `triage_review` and `understand.card_landed` in one transaction (`pipeline.py:1511-1546`).
  - `on_landed()` (`:1784-1785`) then sets `landed` and `released`.
  - The beat thread wakes, gets `None`, counts `released += 1` (`worker.py:677-679`) and moves to the next card.
- **The tail continues on `own`.**
  - It re-awaits the same slots under their own budgets (`:1786-1789`), seals the steps, runs the later rounds with `wait_until=None`, and seals the conclusion.
  - A landed card is never routed (`walk.py:79-95`).
  - The lease unlocks on `own` (`pipeline.py:1275-1284`).
  - The tail's own `finally` runs `own.close()`, then `released.set()` (`worker.py:822-825`).
  - A raise after the landing is logged by card id and exception type only (`:820`).
- **A pass that ends without landing.**
  - The beat thread joins the tail, then either re-raises its exception into the per-card isolation or takes its result (`:834-839`).
  - `route_card` has already run on `own` inside the walk. The draft (`assess_and_draft`) runs on `conn` (`:705-714`), after the join.
- **At a stop.**
  - run_forever's `finally` calls `_drain_tails(TAIL_DRAIN_SECONDS)` (`:2565-2566`). It joins every thread named `understand-tail:` for at most 5 s in total, logs the card ids still in flight (`:842-860`), then closes `conn`.
  - An abandoned tail is a daemon thread; its connection dies with the process.
- **The pickup.**
  - After each full beat, run_forever calls `_pick_up_between_beats(conn, interval, …)` (`:2542-2543`).
  - With a mind, it loops: `_sleep_unless_stopped(min(2, left))`, then `beat(conn, only="understanding", **seams)` if still before `end` (`:2493-2499`). This runs on the same thread and connection.
  - `organ()` returns for every other name (`:1909-1910`), and the mark is skipped (`:2035-2036`).
  - Without a mind it is the old sleep (`:2491-2492`). At `interval=0` the loop body never runs.

**The single-picker invariant, and whether the maker's argument holds.** It holds.
- One thread per process picks: the run_forever thread, which runs full beats and pickups one after another.
- A card whose pass has not landed cannot be picked again, because the picker is blocked in `released.wait()` (or inside the inline walk).
- A landed card sits on `triage_review`, which `_pending_cards` never selects, and nothing moves a card back:
  - `git -C W grep -nE "SET[[:space:]]+base[[:space:]]*=[[:space:]]*'(received|understanding)'" 54f07d2a5` (with the wall exclusions, tests filtered) finds one product write: `packages/spine/understand/pipeline.py:1993`. That is `enter_understanding`'s compare-and-swap from `received` (`:1993-1995`). Its only other hit is a candidate file under `exchange/`.
  - No code writes `base = 'received'`, migrations included.
  - The statespec's only transition into `understanding` is `u_pipeline_start`, "§5.9: received → understanding" (`statespec/model.py:210`).
- Behind that, the lease refuses a concurrent second pass on any other connection. FM-3 drives this on the off-beat path: `run_pipeline(self.conn, …)` raises `ValueError … already running`.

**The four questions**
- **Can two tails act on one card?** No. The picker cannot select it (above), and the lease refuses a second pass on any other connection. Each pass has its own connection, so the re-entrancy hazard `_card_lease` names (two threads sharing one connection are both granted, `pipeline.py:1168-1177`) never arises.
- **Can a tail outlive its connection?** No. `own.close()` is the tail's own last act, after the unlock. Only the `u-step-*` threads, which hold no connection, can outlive a pass, as before. An abandoned daemon tail dies together with its process and connection.
- **Is any lock, lease or seal written on the wrong connection?** No. The lease's acquire and unlock, the landing transaction, the step seals and the conclusion seal are all on `own`. The beat connection writes only the narrow strand advance, and the draft after the join.
- **Is anything committed twice?** No. `card_landed` is staged at most once per pass, because the landing branch runs only while `landed` is False; FM-3 asserts the count is 1.

## Mandate 2 — the six witnesses
**On the tip** (`logs/tip_floor1.log`): `Ran 6 tests in 70.370s` / `OK`.

**Red on main's product code.** I wrote `git -C W show "a2eed0dfb:<f>"` over the three product files in the export (`git -C <export> diff --numstat` showed 4/34 pipeline, 2/10 walk, 41/260 worker), then ran the module:
- `FAIL: test_FM1_…` — `AssertionError: False is not true : receipt -> actionable, per card, 3.2 s apart: [4.578, 7.403, 10.22] against a 5.0 s MAXIMUM — a card waited behind the one before it`
- `FAIL: test_FM2_…` — `AssertionError: 6.537246 not less than or equal to 4.8 : \`card_landed\` staged 6.537 s after durable receipt, against 4.8 s: …`
- `FAIL: test_FM7_…` — `AssertionError: False is not true : at the shipped 30 s beat the card was actionable None s after receipt, against 5.0 s: it waited on \`received\` for the next beat`
- `ERROR: test_FM5_…` — `AttributeError: <module 'packages.spine.worker' …> does not have the attribute 'TAIL_DRAIN_SECONDS'`
- `Ran 6 tests in 92.769s` / `FAILED (failures=3, errors=1)`. FM-3 and FM-4 passed on main, as the maker says.
- I then restored the tip's files from `git show "54f07d2a5:<f>"`. `cmp` gave exit 0 for all three, and `git diff --numstat | wc -l` gave `0`.

**Sabotages, one test each.** I restored the file and confirmed `cmp` exit 0 after every one. I did six of the maker's seven; I did not do S3b.

| sabotage (my edit) | witness | red, verbatim |
|---|---|---|
| S1: `th.join()` before `released.wait()` in `_off_the_beat` | FM-1 | `receipt -> actionable, per card, 3.2 s apart: [4.516, 4.559, 5.794] against a 5.0 s MAXIMUM …` / `Ran 1 test in 35.871s` / `FAILED (failures=1)` |
| S2: `card_deadline_at=None` in `_understand` | FM-2 | `AssertionError: 6.545914 not less than or equal to 4.8 …` / `Ran 1 test in 26.520s` |
| S3a: the re-await records into `type(health)()` | FM-3 | `AssertionError: Lists differ: [] != [False]` / `Ran 1 test in 23.234s` |
| S4: the post-landing `log.warning` disabled | FM-4 | `… a pass that raised after its card landed left no line naming the card and the exception type:` / `Ran 1 test in 22.002s` |
| S5: `_drain_tails` removed from run_forever's `finally` | FM-5 | `AssertionError: 0 != 1 : the stop returned while the landed card's pass was still in flight: its conclusion was never sealed` / `Ran 1 test in 22.069s` |
| S7: `_pick_up_between_beats` always sleeps the whole interval | FM-7 | `… actionable None s after receipt, against 5.0 s: it waited on \`received\` for the next beat` / `Ran 1 test in 48.876s` |

**Why there is no FM-6.** The investigator's report gives the reason (`floors/INV-AC5-FLOOR-1-5091.md:173`): *"FM-6, for C3 only: five simultaneous reports, all ≤ 5.0 s. Red on main **and** red under C1b + C5. It is the witness that tells the two designs apart."* The maker's bytes give no reason: `grep "FM-6"` over the module and the maker's report returned exit 1. The maker's `ponytail:` comment in `_off_the_beat` names the burst limit instead (A7).

## Mandate 3 — the C5 exposure
**Is it a real change in product behaviour? Yes.**
- **The mechanism.** With `card_deadline_at` already past, `_wait_alive` sets `deadline = min(…, wait_until)` (`pipeline.py:526-527`). That makes `slot.done.wait(max(0.0, deadline - now))` a zero-length wait (`:528`). Unless the step's thread has already set `done`, `:535-536` returns `"card_deadline"` and the card lands.
- **It applies to every round, not only U1.** `wait_until=None if landed else card_deadline_at` (`:1770`), so every dispatched step of rounds 2 and 3 must also have answered before its own zero-length check.
- **Before the cure,** such a card had 4.5 s from pass start.
- **Who hits it:**
  - every backlog card after a restart or a stopped worker;
  - a card a crashed worker left on `understanding`;
  - a card the beat reaches late: behind a full beat's organs (the emergency handoff runs before understanding), or deep in a 10-card fetch or a burst;
  - on the inline path, any card older than 4.5 s at a direct `beat`.

**What a human sees then.**
- The card appears in the operator queue at once, on `triage_review`, with `understand.card_landed` (`cause: card_deadline`).
- The pass runs on. A confident verdict seals only as an enrichment: `route == "continue" and landed` means no `_advance_to_triaged`, no `route_card` and `outcome: None` (`walk.py:79-95`).
- Organ 1 drafts nothing, because it drafts only for an `Assignment` outcome (`worker.py:688-714`).
- So routing and the member's notice wait for a human's ratify and the `ratified` organ.

**Journey 4's restart leg.**
- Two process boots and a SIGKILLed worker stand between the card's receipt and the next beat (`test_journey_4_maintainer_recovers.py:24`, `:283-309`).
- The leg asserts `(understood, recovered, drafted) == (1, 0, 1)` and `("active", "owner_assigned")` (`:301-309`). It passed on the tip: `Ran 1 test in 26.733s` / `OK`.
- It stays routed only because the living loop's stub is in-process and instant (`test_living_loop.py:521-544`, `_confident(step)`, no I/O), driven through a direct `beat` (`:558-565`). Each stub step finishes on its new thread before the beat thread resumes.
- The margin it had was 4.5 s; it is now a zero-length wait.

**Judged advisory, not blocking (A1).**
- It is the designed meaning of C5, which the hand chose. The investigator already noted that under C5 the window "lengthens for a card picked up after its deadline" (`INV-…5091.md:199`).
- It is what D-137 ruling 1 prescribes for a landed card. walk.py's own words: "landing is sticky; operators are never yanked", `walk.py:80-93`.
- It serves AC-5's per-report promise for a card already past it.
- No journey assertion changed or went red.
- What changed is that machine routing, and organ 1's draft, are lost for every card reached more than 4.5 s after receipt, and that journey 4 ② now rests on thread scheduling. Both are the hand's to weigh (A1).

## Mandate 4 — PS-11, PS-14, PS-4
- **PS-11** (`PROVISIONAL_SETTINGS.md:17`): "at most two `_seal` calls per beat per worker", which gives ≤ 5,760 a day.
- **`_seal`'s callers.** `grep -n "_seal(" worker.py` finds the definition at `:1419` and two callers: `_terminal` (`:1818`) and the chain organ (`:1969`).
- **A pickup never seals or marks.** A pickup's `beat(only="understanding")` returns from `organ()` for every other organ (`:1909-1910`) and returns before `_mark_beat` (`:2035-2036`). `_understand` takes no `sign` (`:626-627`). So a pickup never calls `_seal`, `_terminal`, `checkpoint_card` (where PS-14's stamps happen, `:1443-1446`) or `_mark_beat`.
- **Full beats are never closer together than before.** `_pick_up_between_beats` returns no earlier than `end = start + interval` (or on a stop). `BEAT_SECONDS = 30` is unchanged (`:352`). A pickup that starts just before `end` can lengthen the gap between beats, never shorten it.
- **Conclusion.** The beats per day, PS-11's two seals per beat, PS-14's stamp ceiling, and PS-4's "exceed a beat widely" (ride-back, which is not in organ 1) are unchanged, by reading. FM-7 asserts the mark does not move inside the interval, and it passed on the tip.
- **Counts that do change.** None of them is pinned by a ledger, a receipt or a test, as far as I found:
  - one `beat:` log line per pickup (A5);
  - a card landed off the beat counts as `released`, not `understood`. `grep '"understood"'` outside the tests finds no product consumer;
  - the retry cadence for a card that keeps failing (A6).

## Mandate 5 — the instrument and the direct `beat` callers
- **The instrument gets the cure with no change. Confirmed.**
  - `evals/ac5_campaign.py:356-361` (other worktree, HEAD `ffa1b90097d3272600ae0f631805789bd84b6565`) builds `W.Understanding(call=…, prompts_for=…, model_for=…, taxonomy_release=…, window_at=_window, health=health)` with no `connect`.
  - It calls `W.run_forever(db_util.DSN, tenant_id=T, interval=0, understanding=mind, window_at=_window)`.
  - run_forever fills `connect` (`worker.py:2526-2528`), so the instrument runs the off-beat path.
  - At `interval=0` it never exercises the PS-106 pickup. The maker says so.
- **Direct `beat` callers in the tests.** `grep -rlE "worker\.beat\(|W\.beat\(|…"` lists 15 files besides `test_ac5_floor1`.
  - 8 pass a mind: journeys 1, 2, 4 and 5, `test_living_loop`, `test_verification`, `test_walked_reach`, `test_your_number_never_reaches_the_mind`.
  - 7 do not: `test_confession`, `test_governed_handoff_races`, `test_governed_handoff`, `test_paging`, `test_terminal_organ`, `test_triage_exits`, `test_worker_seams`.
  - No test passes `connect=` (`grep -rnE "[^_.a-z]connect\s*=" packages/spine/tests` printed nothing). So every one runs the old inline path, with C5 still applied.
- **Disclosed.** The register note's item (c), the maker's report ("Only a direct `beat` caller must pass `connect=partial(W._connect, dsn)`"), and the `Understanding` comment (`worker.py:331-336`) all say it.

## Mandate 6 — modules, archmap, the person-data guard, the register
Each module ran once, one per call, on the tip, all green. In each "Ran …" line, "tests" means unittest's own count.

| module | result, verbatim |
|---|---|
| test_ac5_floor1 | `Ran 6 tests in 70.370s` `OK` |
| test_pipeline | `Ran 82 tests in 68.622s` `OK` |
| test_worker_seams | `Ran 19 tests in 109.010s` `OK` |
| test_living_loop | `Ran 20 tests in 35.577s` `OK` |
| test_journey_1_member_reports | `Ran 1 test in 20.606s` `OK` |
| test_journey_3_recipient_guided | `Ran 1 test in 29.060s` `OK` |
| test_journey_4_maintainer_recovers | `Ran 1 test in 26.733s` `OK` |
| test_console | `Ran 54 tests in 17.185s` `OK` |
| test_suite_integrity | `Ran 6 tests in 35.344s` `OK` |
| test_fictional_register | `Ran 13 tests in 11.597s` `OK` |
| test_tenancy_guard | `Ran 11 tests in 18.333s` `OK` |
| test_journey_2_operator_accepts | `Ran 1 test in 21.255s` `OK` |
| test_journey_5_verifier_establishes | `Ran 1 test in 19.281s` `OK` |
| test_verification | `Ran 47 tests in 182.467s` `OK` |
| test_your_number_never_reaches_the_mind | `Ran 2 tests in 19.093s` `OK` |
| test_full_loop_rehearsal | `Ran 1 test in 19.426s` `OK` |
| test_notice_templates | `Ran 47 tests in 101.915s` `OK` |
| test_prompts | `Ran 42 tests in 35.382s` `OK` |
| test_stale_clock | `Ran 21 tests in 18.440s` `OK` |
| test_walked_reach (inside the brief's test, outside its list) | `Ran 7 tests in 20.952s` `OK` |

- **Totals.** 20 modules and 383 tests: the maker's eleven (214) + the brief's eight (162) + test_walked_reach (7) = 383.
- **archmap.** `python3 -P <export>/tools/archmap.py --check` printed `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, exit 0.
- **The person-data guard.** `bin/pii_scan.py` runs one `git -C W diff --no-renames --text a2eed0dfb 54f07d2a5 -- <path>` per path and applies `packages.spine.pii.non_fictional_pii` to every added line. It prints kinds only.
  - Per path: ARCHITECTURE_MAP 2, CHECKER_CHANGES 8, PROVISIONAL_SETTINGS 9, test_ac5_floor1 386, pipeline 34, walk 10, worker 260. Kinds `none` for each.
  - `paths=7 added_total=709`, which matches the numstat sum.
- **The register and PS files.** `git diff --numstat` gives `8 0 exchange/CHECKER_CHANGES.md` and `9 0 exchange/PROVISIONAL_SETTINGS.md`: 0 removed lines.
  - PS-106's cited lines hold at `3c5665b34`: `:354`/`:369` are the pickup comment and `UNDERSTAND_PICKUP_SECONDS = 2`; `:371`/`:377` are the drain comment and `TAIL_DRAIN_SECONDS = 5`.
- **The ruled numbers are untouched.** The only removed line naming a budget is the old arming line, `card_deadline_at = time.monotonic() + BUDGETS["card_landing_seconds"]`, which returns under `if card_deadline_at is None:`. No `BUDGETS` or `BREAKER` value moved.

## BLOCKING
**None.**

## Advisory
- **A1. The C5 exposure is real and designed; whether to accept or narrow it is the hand's call. I judge it advisory, not blocking (Mandate 3).**
  - Any card first reached more than 4.5 s after receipt lands at once, unless every dispatched step has already answered at its zero-length check (`pipeline.py:526-536`, `:1770`). It is then never machine-routed and organ 1 drafts nothing for it (`walk.py:79-95`, `worker.py:688-714`); its routing and notice wait for a human's ratify.
  - Who hits it: restart backlogs, crash strands, cards a stopped worker left behind, late positions in a burst or fetch, and every inline `beat` caller with an old card.
  - Not blocking, because it is C5's intended meaning, it is lawful under D-137 ruling 1 ("landing is sticky"), and no journey assertion changed or went red.
  - The cost to journey 4 ②: its routed outcome now rests on an in-process instant stub winning a thread-scheduling race (`test_living_loop.py:521-544`), not on the 4.5 s margin it had.
  - Options for the hand: exempt re-runs of cards left on `understanding` from C5 (the maker's option), or accept it and say in J-4 ②'s row that the routed outcome holds only for an instant mind.
- **A2. No test drives the off-beat path for a card that finishes before its deadline, and no journey drives the off-beat path or the pickup at all.**
  - Every journey, and `test_living_loop`, calls `beat` directly (inline).
  - The six witnesses that use `run_forever` all land their card (`_hang`, or `alive_then_answers`), or run inline (FM-2).
  - So in production, a confident card that finishes under 4.5 s (routed on the tail's connection, drafted on the beat's) has no witness.
  - By reading, no session state crosses that split: `grep -nE "advisory|SET LOCAL|set_config|TEMP |TEMPORARY|LISTEN|prepare"` over `route/apply.py` and `notify/draft.py` returned exit 1.
  - The primary verdict is still the later campaign re-run, which at `interval=0` will not exercise the pickup either.
- **A3. The spend ceiling can now be overshot by the unsealed spend of tails still in flight; and a stop cuts healthy-slow tails.**
  - `spend_ceiling_reached` prices sealed rows only (`spend.py:193-205`) and is checked once per pass (`pipeline.py:1668`).
  - Under C1b a new pass starts while earlier tails' calls are still on the wire, and the number of live tails is uncapped (the maker's own `ponytail:`). The overshoot is bounded by live tails × one round's unsealed spend. Not measured.
  - The investigator named this race for C3 (`INV-…5091.md:158`) but not for C1b (`:156`).
  - A stop or `--once` now cuts a tail after 5 s. Before, the inline pass ran on to its own budgets. The card is with a human either way. But the cut tail's in-flight calls are never sealed, so the meter misses them, and `_drain_tails`' docstring (`worker.py:842-848`) does not say so.
- **A4. The bundle run_forever fills in now carries the credentialed DSN in its `repr`.**
  - Driven with a fictional DSN: `"not-a-secret" in repr(m._replace(connect=partial(W._connect, "postgresql://fiction:not-a-secret@db.example.edu/x")))` printed `True`.
  - No current code logs or reprs the bundle (grep over non-test `packages/spine` for `%r`/`!r`/`repr(`/`log.*(` with understanding/mind/seams found only unrelated lines), so this is latent.
  - The comment at `worker.py:331-336` itself notes the DSN carries the password. A closure, or a small wrapper with a redacted `repr`, removes the problem.
- **A5. Every idle pickup writes one `beat:` log line.**
  - Driven: `_log_beat` on an idle pickup's report printed `beat: {"understanding": {"understood": 0, "recovered": 0, "drafted": 0, "to_a_human": 0, "released": 0, "failures": []}}`.
  - At the shipped interval that is about 14 pickups per 30 s (arithmetic from 2 s sleeps inside 30 s; not measured), against one line per beat before.
  - The instrument already filters this at `interval=0` (`ac5_campaign.py:340-344`).
- **A6. A card that keeps failing is now retried every pickup, about every 2 s, instead of every beat.**
  - `_pending_cards`' docstring bounds a re-failing `understanding` card's real calls "each beat" (`worker.py:514-517`). At PS-106 that becomes each pickup: up to 15× the rate, still bounded by the spend ceiling and the breaker.
  - Each off-beat attempt also opens and closes a fresh connection. Not measured. That sentence of the docstring is now stale.
- **A7. FM-6 is absent because the chosen design fails it by construction.**
  - The investigator's FM-6 is C3's witness: "red under C1b + C5" (`INV-…5091.md:173`).
  - The burst limit (j ≥ 3 can pass 5.0 s, the investigator's estimate, unmeasured) is named only in a `ponytail:` comment.
  - Whether AC-5's per-report promise covers admitted bursts is the hand's reading (`INV-…5091.md:182-184`).
- **A8. The brief's module list missed one module that drives organ 1 with a mind through `beat`.**
  - `test_walked_reach` (`:61-62`, `understanding=self._understanding()`): I ran it, `Ran 7 tests in 20.952s` / `OK`.
  - Six more files call `beat` with no mind (grep count of `understanding=`/`Understanding(`/`_understanding(` is 0 in each): `test_confession`, `test_governed_handoff_races`, `test_governed_handoff`, `test_paging`, `test_terminal_organ`, `test_triage_exits`. I did not run them. On their path the diff changes only `beat`'s `only=None` default.
- **A9. Under a half-open breaker, a new pass during a tail's probe is skipped as `breaker_open`.**
  - `admit` returns `(False, False)` while `probing` is set (`pipeline.py:464-465`), so such a card concludes degraded and goes to a human without a `card_landed`. Before, it waited behind the probe.
  - This is a consequence of concurrent passes, by reading. The investigator counts it as "probe queue cured" (`INV-…5091.md:156`), so it is noted rather than raised as a fault.

## Could not verify
- The maker's measurement "instant stub answered before the past-deadline check: 20000 of 20000" at load average 11.19. Its scratch loop is in maker 5094's scratchpad and I did not reproduce it. It also covers one slot, not the up to seven dispatched steps of a pass. Whether journey 4 ② or any other inline-path test flakes under heavier load, or on CI's Python 3.12, is not established.
- Whether the cards in the other direct-`beat` tests (journeys 1, 2, 5, `test_living_loop`, `test_verification`, `test_walked_reach`, `test_your_number_…`) are older than 4.5 s when their beat runs, and so also rest on the zero-length check. Not measured.
- The AC-5 floor itself. The six witnesses run on one unpinned host, with three cards and an in-memory breaker. The floor's verdict is the campaign re-run on the cured tip (three runs, worst graded), a later round; the inversion clause stays the founder's (item 49).
- S3b ("record at the landing too"). Not reproduced.
- `DbProviderHealth` under concurrent tails. Thread-safe by reading only; FM-3 uses the in-memory breaker.
- Connection pressure and spend overshoot from uncapped tails under a healthy-slow provider. Not measured.
- CI. Everything ran on this host's `python3`; `ai-code-gates.yml` pins 3.12. A local green is not a CI green.
- Whether the register note is lawful under ruling 235. Not read, and not in the mandate.

SAFE
