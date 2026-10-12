*Saved verbatim by the orchestrating hand from worker 5091's SubagentHandback message (INV-AC5-FLOOR-1, the design of the cure for AC-5's mechanism 1, read on main a2eed0dfb and the record on claude/ac5-model-down-5025; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 06:55 IST, 2026-10-12. Disclosure: the text below is the agent's own; nothing added or removed.*

INVESTIGATOR 5091: the design of the cure for AC5-FLOOR-1 (AC-5's mechanism 1). Report only: nothing built, edited, committed, fetched or run, and no container started.

## Opening, measured
- `date`: Mon Oct 12 06:29:34 IST 2026 at start, 06:49:29 IST at close.
- H = `/Users/deepankerseth/Work/Libration AI Platform/.claude/worktrees/libration-phase-1-784211`. H's HEAD equals main: `a2eed0dfb42a3416…`. The branch `claude/ac5-model-down-5025` is at `c5df50611e06…`. At close, H's porcelain still shows only the hand's five entries.
- I extracted the record and the raw rows with `git -C H show claude/ac5-model-down-5025:evidence/ac5/ac5-full-20261011T191605.{json,submissions.jsonl}`.
  - Their sha256 values are `b11f034cc55f6467…` and `870e32f782c89082…`. Both equal the maker's report (`M-AC5-5025-report.md:28-29, :49`).
  - The record's artifact hashes for `worker.py` (`8402f79f…`) and `pipeline.py` (`cd2045df…`) equal `git show main:<file> | shasum -a 256`. So the campaign ran main's worker and pipeline.
- **The brief's premise, corrected by the record.** The cards of an episode do not arrive together.
  - The instrument paces submissions at `PACE_S = 60/20 × 16/15 = 3.2 s` (`evals/ac5_campaign.py:180`; the record's `settings.pace_s` is 3.2).
  - The rows show receipts at +0.0, +3.2, +6.4, +9.6 and +12.8 s.
  - The mechanism is the same: each card's service time is longer than the gap between arrivals. Every design figure below depends on that 3.2 s spacing.
- **The bar.** The enumeration's AC-5 section does not state a fraction. The ratified row does: "≤5.0s maximum per report (the promise is to the individual), p95 reported, zero silent loss, zero ordering inversion of tripwire/LEP priority" (`exchange/MERGED_FLOORS_PROPOSAL.md:57`). That means 100 of 100 per mode, in the worst of three runs.

## 1. The timeline, exactly (main)
1. **The beat.** `run_forever` beats back to back at `--interval 0`: `_sleep_unless_stopped(0)` returns at once (`worker.py:361-372, 2319-2327`). Within a beat the organs run one after another, and understanding is the second (`worker.py:1762-1839`).
2. **`_understand`.** It takes up to `CARDS_PER_BEAT = 10` cards, oldest first (`worker.py:340, 474-477, 595-596`), and walks them **one at a time**: `_recover_sealed_strand`, then `graph_release_in_force`, then a blocking `understand_and_route` (`worker.py:599-639`). That calls `run_pipeline` under `_card_lease` (`walk.py:63-67`; `pipeline.py:1419-1428`).
3. **`_run_pass` setup.** The PII check, `enter_understanding` (the card moves to `understanding`), `load_release`, the campus list and the spend gate run first (`pipeline.py:1594-1665`). Only then is the card clock armed: `card_deadline_at = monotonic() + 4.5` (`pipeline.py:1673`). It is armed **at pass start, not at receipt.**
4. **Round 1 is U1 alone** (`pipeline.py:169-170`). The prompt is built and `round_started` stamped (`:1680-1681`). The breaker is asked (`:1720`); it is closed, so the U1 thread is spawned (`:1726-1728`). The double then hangs for 120 s with no progress (`ac5_campaign.py:182, 270-272`).
5. **The wait.** `_await_round(…, wait_until=card_deadline_at)` (`:1740-1743`) calls `_wait_alive`. That waits to the earliest of round_started+6.0, round_started+30 and the card deadline, which is the card deadline, and returns `"card_deadline"` (`:522-536`). The slot is handed back as abandoned and **no breaker sample is recorded** (`:573-588`).
6. **The landing.** `_land_the_card` (`:1753-1754`) runs one transaction: it stages `understand.card_landed` and moves the card from `understanding` to `triage_review` (`:1492-1527`). That is the card's "visible and actionable" moment, because `triage_review` is a ratify base (`ac5_campaign.py:26-31`).
7. **The re-await (D-137 ruling 1's run-on).** `:1756-1757` waits to round_started + 6.0, and `_wait_alive` returns `"first_progress"` (`:524-542`). Then `health.record(False, ≈6000 ms)` runs (`:594`); the durable breaker opens its own connection and does a FOR UPDATE transaction (`health_store.py:97-138`).
8. **The seals.** U1's row is sealed (`:1823-1828`). An abstained U1 is gated (`:1157-1160`), so the loop breaks (`:1854-1855`) and `_seal_pipeline(pipeline_degraded)` runs (`:1874-1878`). The walk returns without routing (`walk.py:89-98`), and only then does `_understand` take the next card.

**Consequence.** The worker is held for setup + 6.0 s + seals per extreme-latency card. The card itself becomes actionable at pickup + setup + 4.5 s + landing. Card k+1, received 3.2 s later, sits on `received`, listed in the queue but not ratifiable, until card k's re-await, breaker record and seals end. Only then does card k+1's own 4.5 s begin. So latency(k) ≈ latency(1) + (k−1)·(G − 3.2), where G is the service time per card.

**The breaker's part: none, by construction.**
- Two warm cards fill the window with healthy outcomes (`WARM_PER_EPISODE = ceil(10/7) = 2`, `ac5_campaign.py:175-177`).
- Each blackhole card records exactly one failure, at its 6.0 s expiry: only U1 is called (the record shows 60 `mode_a:extreme_latency` calls for 60 cards per run).
- Five bad samples out of ten reach the 0.5 error rate (`pipeline.py:127-135, 416-435`) at card 5's record, which comes after card 5 has already landed.
- `ONSET_PER_EPISODE = ceil(10 × 0.5) = 5` (`ac5_campaign.py:50-53, 178-179`) is sized so that no mode-A card rides an open breaker.

**The raw rows, run 0 episode 0 (r0-192…196).** Offsets are from card 1's receipt.

| card | receipt | landed (record) | receipt→actionable (observed) | priority |
|---|---|---|---|---|
| 1 | +0.00 | +4.55 | 4.565 s | LEP |
| 2 | +3.20 | +10.77 | 7.653 s | normal |
| 3 | +6.38 | +17.09 | 10.764 s | normal |
| 4 | +9.58 | +23.19 | 13.649 s | normal |
| 5 | +12.79 | +29.38 | 16.625 s | normal |

The gaps between landings are 6.22, 6.32, 6.09 and 6.19 s. The worst episode of the graded run (run 2, episode 16) reads 5.788, 9.141, 12.188, 18.195 and 21.554 s.

**All 36 episodes.**
- Definition: the mode-A extreme-latency timed rows, ordered by `received_at` within each (run, episode); latency is observed minus sealed receipt.
- Commands: `python3 -I <scratch>/ep.py <scratch>/subs.jsonl` and `est.py`.

| position in episode | mean | range | over 5.0 s |
|---|---|---|---|
| 1 | 4.83 s | 4.57–5.79 s | 5 of 36 (so 31 of 36 within) |
| 2 | 8.10 s | 7.57–9.14 s | 36 of 36 |
| 3 | 11.19 s | 10.74–12.30 s | 36 of 36 |
| 4 | 14.49 s | 13.65–18.19 s | 36 of 36 |
| 5 | 17.52 s | 16.62–21.55 s | 36 of 36 |

- Positions 2–5 give the maker's 144 of 144 over.
- Gaps between consecutive landings (n=144): minimum 6.067 s, median 6.31 s, maximum 8.968 s.
- The model 4.6 + 3.1(k−1) reproduces the means.

**Why card 2 goes over.** It waits for card 1's pass to end, about 3.0–4.6 s after its own receipt, and then pays its own 4.5 s. Even arriving at the same moment as card 1, it would land at about 6.3 + 4.5 ≈ 10.8 s.

**A smaller margin problem inside mechanism 1, which every queueing cure inherits.** The 4.5 s is armed only after pickup and setup.
- `landed_record_at` is the landing transaction's `now()`, so record latency minus 4.5 measures receipt-to-arm. For the 36 first cards that is median 0.185 s, maximum 1.088 s.
- Observed minus record (commit plus poll) is median 0.058 s, maximum 0.278 s (`first.py`).
- 5 of 36 first cards and 7 of 60 half-open probes went over (maxima 5.788 s and 5.502 s). Six of those twelve are already over on the record latency alone.
- So even if every mode-A card were a first card, mode A would stay RED under this host's load.

**A related case the instrument does not exercise.** Mode B submits each probe alone and waits for its pass to conclude (`ac5_campaign.py:893-895`). In production, cards will queue behind a probe's 6 s pass by the same mechanism.

## 2. Which knobs are ruled, and where
**(i) `card_landing_seconds` 4.5.**
- The per-card deadline itself is his ruling: "RULING 2 — KEEP 6.0, OPEN THE D-082 ARC NOW: the per-card deadline decouples the landing from the budget" (`fix_plan.md:20134-20135`; `DECISIONS.md:4709-4711`).
- The value was derived by the hand: "`BUDGETS["card_landing_seconds"] = 4.5` (DERIVED from AC-5's 5.0 floor − landing overhead/CI margin)" (`fix_plan.md:20139-20140`; `pipeline.py:98-107`).
- The value is now canon text: `ARCHITECTURE.md:247`, "(`card_landing_seconds` = 4.5 s, D-135) is what lands the card raw in `triage_review` inside the ≤5s promise". It was carried there under ruling 98 (`RULINGS_2026-09-24.md:1427`), and "`ARCHITECTURE.md` is edited by no one but him" (`RULINGS_2026-09-24.md:504`). The register's PS-2 reads "carried into canon under ruling 98; not separately ratified" (`PROVISIONAL_SETTINGS.md:8`).
- **The value is his. The point the clock starts from (pass start, `pipeline.py:1667-1673`) is named by no text I read** — D-135, D-137's option text (`fix_plan.md:20323-20332`) and `ARCHITECTURE.md:247` all say only "at 4.5 s". So in my reading the start point is engineering.

**(ii) First progress 6.0 s.** His:
- "RULING 1 — THE BUDGET RISES: 4.0 → 6.0 s … FOUNDER-RATIFIED 2026-08-26" (`fix_plan.md:20126-20130`; `pipeline.py:96`; his text at `ARCHITECTURE.md:246`).
- What turns it into a blocking tail is D-137 ruling 1: "the pass no longer concludes early: calls run to their own budgets (liveness 6s re-arming on reasoning, hard 30s)" (`fix_plan.md:20283-20290, 20323-20332`).

**(iii) The breaker.**
- **Window 10, error rate 0.5, minimum samples 4, open 30 s.** The code says "Four INVENTED, one FOUNDER-RATIFIED" (`pipeline.py:124-135`). They are registered as PS-22: "calibrated by HON-1, then set at seating (deferral D-4)" (`PROVISIONAL_SETTINGS.md:34`). They stand on ruling 209 (`:26`). They are the hand's, under ruling 72 (`RULINGS_2026-09-24.md:447-454`).
- **The 20 s latency threshold is his:** "Ratify 20 s" (`evals/records/door-wh1-the-window-hour-2026-08-28.md:9`). No candidate touches it.
- **A deadline landing is not a failure.** It records nothing. The slot records once, at its own resolution (`pipeline.py:573-595`). The D-137 door enforced that: "a witness caught the sentinel-time breaker record double-sampling a hung slot; … each call samples once, at its own resolution" (`fix_plan.md:20311-20313`).
- **An extreme-latency timeout counts as one failure** (`:589-595`; a client abort, `:598-605`).
- **Half-open:** after `open_seconds`, exactly one probe is admitted (`pipeline.py:447-467`; durable compare-and-swap at `health_store.py:152-194`). The probe holds a 120 s lease (`pipeline.py:155-165`). A probe that fails re-stamps `opened_at` (`:428-435`).
- **The onset trigger.** D-082 docketed "an onset-sensitive breaker trigger (consecutive failures beside the rolling rate) or a per-card deadline" (`DECISIONS.md:4706-4708`). He took the per-card branch: "The onset-sensitive-breaker half of D-082's docket **stays open, his same-night word**" (`fix_plan.md:20164-20165`; `DECISIONS.md:4719-4720`). Presumed ruling PR-216 assigns it: "PF-1b owns onset breaker behavior" (`exchange/PRESUMED_RULINGS.md:1958`). He may strike that.
- Canon's sentence on what opens the circuit is "rolling error + latency window" (`ARCHITECTURE.md:248-250`). An added trigger would make that sentence incomplete, and aligning its words is his act.

**(iv) The serial beat and its interval.**
- **`BEAT_SECONDS = 30`.** The code calls it "Unratified and deliberately a knob: no canon names a dispatch cadence" (`worker.py:342-344`). It is PS-1 (`PROVISIONAL_SETTINGS.md:7`) and stands on ruling 209: "PS-1, PS-2, PS-4, PS-9 and PS-11 stand on that basis" (`:26`).
- **`CARDS_PER_BEAT = 10`** is PS-21 (`:33`; `worker.py:334-340`).
- **One pass at a time: no ruling found.** The code states it as a deployment fact, with a residue owed: "With one worker (`run_forever` sleeps only after the synchronous beat returns) … MULTI-worker residue … owed WITH that deployment" (`worker.py:462-470`).
- My search of ARCHITECTURE, GROUNDWORK, DECISIONS, `RULINGS_*` and `SETTLEMENT*` for "one worker", "single worker", "serial beat" and "cadence" found no governing text. **So both the serial beat and the interval are engineering, the hand's.**
- The floor's own sources are `GROUNDWORK.md:238, :274` and Registry row 2, "Degraded path to raw triage ≤ 5 s", ratified with all 26 rows (`GROUNDWORK.md:770-779`).
- Every `RULINGS_*` file was grepped for AC-5, `BEAT_SECONDS`, breaker, `card_landing` and first progress. The only hit is ruling 255's $200 spend "breaker" (`RULINGS_2026-10-11.md:85`), which is a different breaker.

## 3. Candidates
- **C1a — cut the pass at the landing and abandon the U1 wait.** `_run_pass` returns right after `_land_the_card` (`pipeline.py:1744-1759`).
  - This reverses D-137 ruling 1.
  - To keep the breaker fed it would need D-135's sentinel-time record, which the D-137 door retired.
  - Alone it still fails: the serial worker is held for setup + 4.5 s per card, more than the 3.2 s spacing. Estimate: card k ≈ 4.7 + 1.5(k−1) s.
- **C1b — release the beat at the landing; the rest of the pass runs on its own thread and connection.**
  - What changes:
    - an optional `on_landed` callback in `run_pipeline`/`_run_pass`, called right after `pipeline.py:1753-1755`;
    - `walk.understand_and_route` passes it through (`walk.py:19-23, 63-67`);
    - `_understand` runs each card's walk on a thread with its own connection (`_connect`, `worker.py:375-401`), and waits only until the card has landed or the pass is done.
    - The DSN has to be passed in: `conn.info.dsn` omits the password (`worker.py:2100-2103`). The precedent is the connection factory in `durable_health` (`worker.py:1906-1907`).
    - If the pass is done, today's code runs as it does now; if the card has landed, the worker takes the next card.
  - What it keeps:
    - D-137's run-on;
    - the lease, for the pass's whole life on its own connection (`pipeline.py:1265-1284`);
    - one breaker sample per call;
    - the single-picker invariant. Work off the beat exists only for cards already on `triage_review`, which `_pending_cards` never selects (`worker.py:474-475`).
  - Alone it still fails: estimate card 2 ≈ 6.2 s, then +1.5 s per position.
- **C2 — an onset-sensitive trip.** N consecutive timeout-class failures from a closed breaker open it, beside the rolling rate (D-082's own words).
  - Where: `ProviderHealth.record` and `DbProviderHealth.record` (`pipeline.py:399-439`; `health_store.py:97-138`), kept identical.
  - Counting the landing as a failure instead would bring back the double sample the D-137 door refused.
  - **Only N=1 helps in this shape.**
  - Estimate (`est.py`: card 1's end ≈ card 2's `landed_record_at` − 4.5 − 0.185; plus the open-path latency, median 0.308 s, maximum 1.241 s): card 2 would land in 3.15–4.70 s. That is 0 of 36 over at the median open path, 3 of 36 at the worst.
  - With N=2, card 2 still lands by the deadline: 7.57–9.14 s, measured.
  - It leaves untouched the 5 of 36 first-card overruns, the 7 of 60 probe overruns and the production probe queue.
- **C3 — concurrency off the beat.** Every pass runs on its own thread and connection, and the organ waits for none of them.
  - It needs an in-flight set excluded from the picker, a cap, and shutdown semantics.
  - A beat that waits for N concurrent passes still holds new arrivals for about 6 s, so the waiting itself must go.
  - Alone, every card becomes a "first card": by the record, about 14% over (5 of 36) under this load.
- **C4 — a shorter first-progress budget.** To help, it must fall below about 3.0 s (the 3.2 s spacing minus setup).
  - At that value no card lands by the deadline; each concludes degraded at about 3 s. The margin is thin and drifts: G − 6.0 is median 0.31 s, maximum 2.97 s.
  - It would cut healthy calls. D-135's probe measured p90 1,640 ms and maximum 4,371 ms (`fix_plan.md:20122-20123`), and "the three tranche stops starved at 4.0" (`pipeline.py:88`).
- **C5 (added) — arm the card clock at durable receipt.**
  - What changes: add `now() − min(r.received_at)` to `_pending_cards`' select (it already joins `spine.reports`, `worker.py:442-447`), and pass the deadline into `_run_pass` in place of `pipeline.py:1673`.
  - `reports.received_at`, `cards.created_at` and the sealed `report.received` all share one intake transaction's `now()` (`intake.py:145-175`; `worker.py:412-414`). So this is the instrument's own receipt.
  - A deadline already past makes the card land at once (`pipeline.py:535-536`).
  - Alone it cures only the margin. It does not cure the queue: estimate card 3 ≈ 6.3 s.
- **C6 (added) — lower `card_landing_seconds`.** This is a canon value (`ARCHITECTURE.md:247`), and it addresses only the margin.

I considered and set aside three more:
- more worker processes: the duplicate guard is owed (`worker.py:465-470`), and every organ would run twice;
- a landing sweeper on its own clock: a card landed from `received` is never picked again (`worker.py:474-475`), so its pass never runs and mechanism 2 becomes permanent;
- making `received` ratifiable: the statespec's bases are his (`worker.py:517-521`), and it races `enter_understanding`.

**Combinations, all estimates.**
- **C1b + C5.** The worker is held only until each card's receipt + 4.5. The next card's deadline comes 3.2 s later, and its setup (at most 1.088 s measured) finishes first. Every extreme-latency card then lands at about 4.5 s + landing + poll, which is ≤ ≈4.8 s by the record's own margins. Mode B probes behave the same way.
  - Refusal, 5xx and open-breaker cards conclude before 4.5 s, so the worker waits for "done" exactly as today.
  - The onset rule is untouched.
  - **Ceiling:** in a burst of j simultaneous admitted reports the j-th lands at about 4.5 + (j−1)(setup + landing), so I estimate j ≥ 3 goes over. Also, the interval plus the other organs plus setup must stay under about 3.2 s.
- **C3 + C5.** The same figure per card, and robust to bursts up to the cap.
- **C2 (N=1) + C5.** Within for this shape, but it keeps C2's false-open cost and the production probe queue.

| candidate | what changes | mode A bar alone | with C5 | mode B, other shapes, onset rule | ruled? | witness, red first | cost / risk |
|---|---|---|---|---|---|---|---|
| C1a abandon at landing | `pipeline.py:1744-1759` | no (≈4.7+1.5(k−1) s) | yes for paced arrivals | breaker sample must move to the landing | **collides with D-137 r1, his** | FM-1 below | reverses his ruling; ungraded mind |
| C1b release at landing | pipeline (callback), walk (pass-through), `worker._understand` (thread + connection) | no (≈6.2 s for card 2) | **yes for paced arrivals (≤≈4.8 s est.)** | unchanged; onset untouched; probe queue cured | engineering | FM-1..FM-5 | threads and connections per tail (healthy-slow tails can live ≤90 s; needs a cap); post-landing errors leave the beat report |
| C2 onset trip, N=1 | `pipeline.py:399-439`, `health_store.py:97-138` | no (margin: 5/36, 7/60) | yes for this shape (card 2 3.15–4.70 s est.) | refusal and 5xx open sooner; probes unchanged; onset rule kept, but `ONSET_PER_EPISODE` and "none rides an open breaker" (`ac5_campaign.py:50-53, 178-179`) must be re-derived (the hand's distribution, `FLOOR-ENUMERATIONS.md:45`) | engineering under PS-22, PR-216 and D-082's open docket; the `ARCHITECTURE.md:248-250` words are his | an onset witness asserting open after the first timeout; red on main | one 6 s silent first byte (21–23 s router delays measured, `fix_plan.md:20276-20277`) opens the provider's circuit for 30 s and lights the 911 interstitial (`health_store.py:4-6`), the false open that `min_samples` prevents (`pipeline.py:130-133`) |
| C3 concurrency off the beat | worker picker, in-flight set, cap, shutdown | no (≈14% over) | **yes, also robust to bursts** | unchanged; onset untouched | engineering | FM-1..FM-6 | breaks `worker.py:462-470`'s invariant; the spend gate is checked once per pass (`pipeline.py:1640-1647`) and races; must be measured with the worker inside the box (§6) |
| C4 budget below 3 s | `pipeline.py:96` | marginal, drifts | n/a | healthy path harmed | **his** (D-135 r1; `ARCHITECTURE.md:246`) | n/a | false breaker failures |
| C5 arm at receipt | `worker.py:442-447`, `pipeline.py:1673` | no (≈6.3 s for card 3) | — | cures the first-card and probe margin | engineering, in my reading | FM-2 | DB-clock age into a monotonic clock |
| C6 lower 4.5 | `pipeline.py:107` | no | n/a | margin only | **his** (`ARCHITECTURE.md:247`) | n/a | less time for the mind before landing |

**Witnesses for C1b + C5.** The doctrine puts the end-to-end run first, with named failure modes written before the code.
- **End-to-end:** the full AC-5 campaign re-run on the cured tip, three runs, worst graded.
  - The cure claims only the floor clause. The inversion clause stays RED until item 49 is ruled.
  - The instrument's `worker_main` builds its own `Understanding` (`ac5_campaign.py:331-336`), so it must receive the connection factory, or the cure is never exercised.
  - It must run at the shipped interval, or say plainly that it did not.
- **FM-1 — "the next card of an onset waits behind the previous card's U1 tail."** Three cards 3.2 s apart through `worker.beat`/`run_forever` with a hanging call; assert each is actionable in `console.queue` ≤ 5.0 s after `reports.received_at`. Red on main (card 2 measured 7.57–9.14 s). Sabotage: join the tail thread before moving on; it goes red.
- **FM-2 — "the clock starts at pass start, so pickup and setup spend the margin."** Hold the worker 2 s after receipt; assert `card_landed` is staged ≤ receipt + 4.5 + ε. Red on main (about receipt + 6.5). Sabotage: arm at pass start again; it goes red.
- **FM-3 — a failure mode the cure itself introduces.** The tail must still record exactly one breaker sample per U1 and stage `pipeline_degraded`, and the lease must still refuse a second pass (the existing lease witnesses start at `test_pipeline.py:2519`). Sabotage: drop the re-await's record, or record at the landing as well; either goes red.
- **FM-4:** a tail that raises after landing is named in the worker log with the card id and the exception type. Today the beat carries that (`worker.py:675-680`).
- **FM-5:** a SIGTERM while a tail is in flight either waits for it up to a bound or counts the strand. Today a stop finishes the current organ (`worker.py:1725-1732`).
- **FM-6, for C3 only:** five simultaneous reports, all ≤ 5.0 s. Red on main **and** red under C1b + C5. It is the witness that tells the two designs apart.

## Recommendation
- **First: C1b + C5.**
  - It removes the blocking tail without touching any ruled number or D-137's run-on law.
  - It keeps the single-picker invariants, because work off the beat exists only for cards that have already left the bases the picker selects.
  - It keeps one breaker sample per call.
  - By the record's own margins it puts every extreme-latency card and every probe at about receipt + 4.5 + ≤0.3 s.
  - Its two ceilings should be marked `ponytail:`: bursts of 3 or more, and a pickup cadence that must stay under about 3 s.
- **Second: C3 + C5.** It has the same per-card figure and is also robust to bursts, at the cost of the single-picker invariant, an in-flight set, a cap and new shutdown semantics.
  - Take it instead if the hand reads the per-individual promise as covering admitted bursts: the damper admits 20 unverified per 60 s per channel (`damper.py:84-85`).
  - Or take it once FM-6 is written.
- **Not recommended:**
  - C2: it is engineering, but it meets this shape only with N=1, leaves the margin and the probe queue, and turns one stall into a 30 s outage signal.
  - C1a, C4 and C6: each is a founder fork. If the hand routes one under ruling 236, note that ruling sits in `RULINGS_2026-10-11.md`, which is untracked in H.

## 4. Mechanism 2 under each candidate
**Measured today** (`inv.py`, classifying the record's `inverted` lists against the rows):
- 32 inverted, which is all 32 deadline-landed LEP cards:
  - mode A extreme latency by position: 1 → 7, 2 → 2, 3 → 4, 4 → 4, 5 → 6 (23 in all);
  - mode B half-open probes: 9.
- The 27 deadline-landed tripwire cards: 0 inverted.
- Every inverted card stood behind an earlier ordinary warm card. Warm cards are declined to `triage_review` and not disposed before the timed cards (`ac5_campaign.py:838-840`; for example r0-192 behind r0-190). Each stood there for 20–27 polls, which is about the time from landing to conclusion.

| candidate | still inverted | how established |
|---|---|---|
| C1b, C3, C5 and their combinations | **32** | Reasoned. Each card still lands by the deadline and concludes at its 6.0 s. The window stays about 1.5 s, and under C5 it lengthens for a card picked up after its deadline. |
| C2, N=1 | **16** (the 7 first cards + the 9 probes) | Reasoned, with a measured analogue. Positions 2–5 take the open path: U1 is refused, and `pipeline_degraded` with `breaker_open` seals and moves the card in one transaction (`pipeline.py:1720-1723, 1854-1855, 1874-1878`). There is never a `card_landed`; all 240 `open_breaker` rows are unlanded and 0 of them inverted. With N=2: 18. |
| C1a with D-135's shape | **0** | Reasoned. `card_deadline` in the conclusion is floored by 0113 when U1 is gated (`0113:15-20`). This reverses D-137. |
| C4 (budget below 4.5 s) | **0** | Reasoned. Cards conclude degraded before the deadline, like refusal and 5xx, which show 0 inversions in the record. This is his fork. |

**No lawful engineering cure of mechanism 1 removes mechanism 2.** C2 halves it as a side effect. Only the founder's options remove it.

## 5. The shipped worker interval
- **Not ruled:** it is PS-1, provisional, the hand's, strikable by him under ruling 209.
- **At 30 s the floor cannot be met.** A card's pass starts up to about 30 s plus a beat after receipt (`worker.py:2319-2327`). So it lands at ≥ ~34.5 s, or at pickup under C5, which is still up to about 30 s.
- **What the bar implies:** pickup within about 4.5 s minus setup of receipt. For 3.2 s paced arrivals under C1b + C5, the interval plus the other organs plus setup must stay under about 3.2 s (estimate). **This is engineering**, done by appending a PS row that amends PS-1 and goes to his batch.
- **Two cautions:**
  - A GREEN at `--interval 0` does not describe the shipped worker.
  - Some provisional numbers are derived from the beat. PS-11's "at most two `_seal` calls per beat per worker" gives ≤ 5,760 a day only at 30 s (2 × 86,400 / 30 — my arithmetic), against ruling 191's 1,200 stamps a day (PS-14, `PROVISIONAL_SETTINGS.md:23`). PS-4 says "must exceed a beat widely" (`:10`).
- Giving understanding pickup its own cadence avoids those knock-on effects. Shortening `BEAT_SECONDS` everywhere means re-checking them.

## 6. What the ratified box forbids
- **The pinned small box:** "one container on the build machine with pinned CPU and memory, the pins recorded in every run's record"; a separate load generator, warm-up, preloaded data at scale, and three runs with the worst complete run graded; "No floor number changes" (`MERGED_FLOORS_PROPOSAL.md:108-120`; `RULINGS_2026-09-24.md:1339-1347`).
  - The campaign pinned only the database container (cpus 2.0, 8 GiB). It ran the API, worker, generator and observer unpinned (the record's `environment.host.unpinned`).
  - The 2 vCPU / 8 GiB figures come from AC-12's sealed column (`MERGED_FLOORS_PROPOSAL.md:64`), not from ruling 96's words.
  - A cure must not lean on host cores the box would not give. C3 in particular must be measured with the worker inside the box.
- **The numbers:** 5.0 s, as a **maximum per report** and not p95. Lowering a floor needs his recorded amendment (`:45-47`).
- **The modes and counts:** "100 healthy-to-blackhole submissions and 100 already-open-breaker submissions under the degraded network profile". The profile is "400 kbps down / 400 kbps up / 400 ms RTT / 1% packet loss". The five shapes are "refusal, 5xx, extreme latency, open breaker, half-open re-trip" (`FLOOR-ENUMERATIONS.md:43, :45`).
  - Their distribution across the modes is the hand's derivation. A cure must not re-derive it, or the episode size, to dodge the failure.
- **The onset rule:** "The blackhole must begin after the first group's breaker is healthy; a pre-opened breaker cannot stand in for outage onset" (`:43`). Also "AC-5 must begin breaker-CLOSED and time the first failure" (`ARCHITECTURE.md:251-252`).
- **The endpoints:** "from durable intake receipt to the raw report becoming visible and actionable in the operator queue" (`:43`). The start may not move later (to pass start or the generator's acknowledgement), and "actionable" may not be redefined.
- **The other clauses:** zero silent loss, and zero inversion of "tripwire or low-confidence-language priority" (`:43`).

## NOT ESTABLISHED
- No candidate was built or run. Every figure for a cured system is an estimate from the record's margins.
- Whether the first-card and probe overruns are driven by load: the host load average went from 11.3 to 32.1, with 5 other containers running.
- How long the landing transaction itself takes. It is bounded only inside "observed minus record", at most 0.278 s.
- How long the other organs take per beat on the box, and so the safe shipped interval.
- Burst behaviour under any candidate. No instrument shape exercises it.
- The production case of cards queued behind a probe's pass. It is unmeasured (`ac5_campaign.py:893-895`).
- Whether D-135's "stays docketed" needs his word to build. PR-216 cites `exchange/SETTLE-4836-DISPOSITION-2026-10-01.md`, which is not in H (`git ls-files` and `find` return nothing).
- Whether ruling 96's "one container" must contain the worker and the API.
- The damper's overflow path: for a queued report, receipt comes before the card exists. Not examined.

## Disclosures
- **FLOOR-ENUMERATIONS.md.** The read tool fetched lines 1–48, so I also read the file's header and the AC-1 to AC-4 lists. I quote only AC-5's bars.
- **Scratchpad.** I wrote seven files at the scratchpad root: `ac5_campaign.py`, `rec.json`, `subs.jsonl`, `ep.py`, `first.py`, `inv.py`, `est.py`. The scratchpad is shared with the hand's session (200+ entries), and I did not check those names for collisions before writing. Any same-named file of the hand's would have been overwritten.
- **Walled paths:** none opened. My searches excluded them, and none printed a line from a walled path.
- **Rules held:** no `cd` and no variable named `path`; no `gh`, no network, no container. `session.py` was not run.
- **One correction to the brief:** the cards arrive 3.2 s apart, not together.

The scripts and extracted rows are in `/private/tmp/claude-501/-Users-deepankerseth-Work-Libration-AI-Platform--claude-worktrees-libration-phase-1-784211/aa26989d-8186-45a9-ad0a-25bf7602d819/scratchpad/` (`ep.py`, `first.py`, `inv.py`, `est.py`, `rec.json`, `subs.jsonl`).
