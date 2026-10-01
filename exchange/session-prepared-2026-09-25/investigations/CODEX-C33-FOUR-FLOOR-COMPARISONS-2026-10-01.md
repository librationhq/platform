# C33 — FOUR FLOOR COMPARISONS AND MEASUREMENT CONTRACTS

## Basis and status

**T0, off cliff, report-only preparation under founder219/220.** This report completes the four C33 comparisons requested by PR226. It does not enact a floor amendment, implement an instrument, measure timing or cost, authorize a provider call, or accept a product.

The C32 dependency-register report remains separately preserved at:

`P/investigations/CODEX-DEPENDENCY-REGISTER-READINESS-PREPARATION-2026-10-01.md`

Its inventory and conclusions are not reconsidered here.

Paths:

- `C = /Users/deepankerseth/Work/.libration-platform-worktrees/claude-continuation-20260923`
- `P = C/exchange/session-prepared-2026-09-25`
- Product and canon basis: `origin/main`, verified as `f05c1bc6be77437b03643cf3e9b7aac83a8eb36b`.
- Current exchange records were read directly.

Requested model and effort: **GPT-6.1 Sol High**. The available tool outputs do not expose served-model or served-effort telemetry; requested settings are not presented as observed settings.

Observed UTC checkpoints for this continuation:

| Event | Observed UTC |
|---|---|
| C33 continuation checkpoint | 2026-10-01 21:36:42 |
| AC10 precedence read completed | 2026-10-01 21:40:07 |
| R96 operative clause read completed | 2026-10-01 21:41:42 |
| Final preparation checkpoint | 2026-10-01 21:43:40 |

I authored prior LED/HON planning and ACT erratum2. Those artifacts, C32 and this report require different checkers. No independent acceptance is supplied here.

## 0. Common authority and evidence rules

### Authority index

| Key | Exact source and operative scope |
|---|---|
| A1 | `origin/main:exchange/MERGED_FLOORS_PROPOSAL.md:23–47`: shared measurement law. Lines38–40 require a separate load generator, production-shaped staging, warm-up, scaled preload and three runs, grading the worst complete run. Lines45–47 make floors minima and reserve lowering to a founder-recorded amendment. |
| A2 | Same source:53,56,57,62,64: the AC1, AC4, AC5, AC10 and AC12 merged rows. Lines88–97 establish that ratification adopts the **MERGED FLOOR column** as the Phase1 minimum. Adjacent lane columns are evidence and incorporated where the merged language actually incorporates them. |
| A3 | Same source:99–125; `origin/main:exchange/RULINGS_2026-09-24.md:1319–1347`: R96’s Phase1 environment amendment. Its operative enumeration is AC5, AC12 throughput/freshness and AC15 restore. It retains the measurement disciplines and changes no floor number. |
| A4 | `origin/main:GROUNDWORK.md:238,274,777–785`: raw-report-to-operator degradation ≤5s; Registry degraded-path seed ≤5s, proof-log anchor cadence ≤5min and provider reconciliation window15min. |
| A5 | `origin/main:ARCHITECTURE.md:235–254`: `triage_review` with gathered material shown as claims; 4.5s card landing, 6.0s first progress, 30s hard per-call backstop; AC5 begins breaker-CLOSED and times the first failure. The text records D135 and R72’s correction. |
| A6 | `origin/main:ARCHITECTURE.md:806–829`: external acceptance/local-record ambiguity and its precedence. Lines819–829 retain the15min bound even when reconciliation evidence is degraded, then require resend, failover where available, bounded retries and an operator task. |
| A7 | `origin/main:ARCHITECTURE.md:1353–1415`, particularly1378–1398; `origin/main:GROUNDWORK.md:237,272–274,792`: emergency overlay, valid standing-artifact reference, confirmed handoff, retry/ladder and overdue page. Registry retry seed is2min/contact and3attempts before the next rung; this is not an established numeric first-fire seed. |
| A8 | `origin/main:GROUNDWORK.md:255–268`; merged floors:53: AC1’s actual loop, separate-process export/public-material verifier, U-pass, both channels, delivery honesty and reporter ride-back; eight scenarios and ≥30 total clean repetitions, zero flakes; negative completion legs remain. |
| A9 | `origin/main:exchange/investigations/capability-map-INV-4526.md:583–593,650–656,686`: historical component/floor distinctions and the four disputed readings. It supplies historical evidence, not current timing or implementation acceptance. |
| A10 | `I/CODEX-AUDIT-ROOT-RESIDUAL-RESOLUTIONS-5-DRAFT-2026-10-01.md:39–52`; `D/CODEX-SETTLEMENT-CLOSURE-STAGE7-DOOR-2026-10-01.md:413–443`: qualified C33 preparation and independent limits. |
| A11 | `C/exchange/PRESUMED_RULINGS.md:2093–2108`, particularly2102: PR226 assigns these comparisons to FM1/PF4, actual AC owners and INS1, with EXAM before an affected claim. It selects no minimum, blanket strictest reading, threshold or paid fire. |
| A12 | Original `SETTLE-4828-plans-intake-emergency-member.md:349`, with its exact scope-brief reference `phase1-scope-decisions-INV-4736/DECISION-BRIEF.md:734–760`: historical SB Q11. Its old recommendation is not retroactive adoption. |

Here and below, `I=P/investigations` and `D=P/doors`.

### Short controlling quotations

These are the load-bearing words; the full cited rows retain their other obligations.

- Law4: **“Timed/load tests: separate load generator, production-shaped staging, warm-up, preloaded data at scale, three runs with the worst complete run graded.”** [A1]
- AC5: **“≤5.0s maximum per report (the promise is to the individual)”** and **“onset begins breaker-CLOSED”**. [A2]
- AC12: **“Sealed’s hot-tenant bar (2,000/s × 60 min on the pinned small box…”**, the contention leg **“while3 other tenants hold their target rate”**, and **“anchor freshness ≤5 min throughout.”** [A2]
- AC4: **“fires within seed clock AND seals a valid standing-artifact reference”**. [A2,A7]
- AC10: **“15-minute `outcome_ambiguous` reconcile-or-escalate assertion.”** [A2]
- AC1: **“8 distinct scenarios … clean-seed repetition to ≥30 total runs, zero flakes”**. [A2]
- R96: **“No floor number changes.”** [A3]

### Common proposed instrument contract

The following is authored preparation, not an existing mechanism or measured property.

1. **Public binding sheet.** Before implementation, the actual AC owner names the precise production entry, transition, persistence, read and presentation selectors relevant to the claim. It includes source SHA, API/schema versions, Registry seed source, actual fault seam and clock source. Unresolved selectors remain explicit.
2. **Independent evidence maker.** INS1’s witness author is different from the production/source maker. The independent checker is different from both. The witness cannot obtain its expected outcome merely by importing the producer’s classifier.
3. **Clock evidence.**
   - UTC timestamps identify the run and events in the audit record.
   - Elapsed durations use a monotonic clock whose implementation, nominal resolution, observed resolution and calibration method are recorded.
   - Nominal nanosecond representation does not establish nanosecond accuracy.
   - Different clock domains require recorded synchronization/error bounds. Unbounded subtraction across hosts is invalid.
   - A proposed simplest arrangement is a separate generator/observer process outside the product container on the same measured host, using a verified common monotonic domain. Host contention and generator resource consumption are still recorded; this arrangement is not claimed to be already verified.
   - Boundary results whose uncertainty crosses the applicable limit cannot receive PASS.
4. **Complete run record.** Preserve code/schema/release hashes, dependency and image identity, seeds, UTC boundaries, box pins, producer/observer identities, counts, failures, retries, cancellations, distributions and raw individual records. Every denominator and exclusion is explicit.
5. **No survival bias.** Timeout, lost observation, observer refusal, crash, missing artifact or incomplete workload remains in the manifest. A rerun appends evidence; it does not erase the earlier result.
6. **Result grammar.**
   - `PASS`: complete evidence satisfies every applicable predicate.
   - `FAIL`: an observed result violates a predicate.
   - `UNKNOWN`: a necessary observation or binding is missing.
   - `REFUSED/INVALID`: the setup or evidence contract was not lawful or adequate.
   - These states cannot be pooled into a smaller clean denominator.
7. **Worst complete run.** For a Law4 measurement, each of the three runs must carry the complete workload and every applicable individual bound. Passing an average or selecting a favorable run is insufficient. A hard-safety failure is not offset by a faster run.
8. **Limits before implementation.** Any newly proposed workload allocation, duration, warm-up, process limit, resource pin or tolerance goes into the applicable R209/PS proposal record before implementation. Canonical floor numbers are identified as such; exercise numbers are identified separately. This report claims no measured resource envelope and supplies no silent exemption.
9. **Environment.** No container is run here. R96’s future container measurement and the later staging repetition remain owed. The stopped Docker219 inspection is not retried or replaced with a guard-bypass route.

## 1. Exact four-comparison index

The following four entries are the complete comparison rows. Their subcases and acceptance contracts follow under the same row numbers; there is no fifth comparison.

| Row | Comparison | Existing-law conclusion | Remaining specific qualification |
|---|---|---|---|
| C33-1 | AC5 raw-report→operator versus pipeline-pass→operator | The individual ≤5s promise retains the raw report, queue, processing, read and operator-visible presentation. A pipeline component alone cannot prove it. The4.5/6/30s values govern different events. | Bind the current production operator read/render selectors and clock endpoints; the permitted static sources do not establish that current implementation. This is ordinary preparation, not a new policy choice. |
| C33-2 | AC5 five faults, CLOSED onset and OPEN steady | Preserve200 trials in the two modes, all five fault shapes, ≤5s each, p95, zero silent loss and priority inversion. Deterministic faults may prove mechanism behavior through the real path; they do not prove actual provider behavior. | Bind actual breaker transitions, adapter seams and legal half-open timing; distinguish branch exercised from configured-but-skipped fault. No paid-provider requirement is derived from AC5’s cited clause. |
| C33-3 | AC12 merged hot bar and adjacent public numbers | Hot2,000ev/s×60min, three-other-tenant contention and anchor freshness≤5min are explicit. R96 changes where these are measured, not their numbers. | “Sealed’s hot-tenant bar” leaves a specific incorporation question for adjacent burst/latency/visibility/backlog/preload/background values. Prepare a broad diagnostic and an exact possible clarification; do not silently adopt every lane number. |
| C33-4 | Law4 on AC4 seed timing, AC10 ambiguity and AC1 zero flakes | AC4 timing and authority are conjunctive. AC10’s deadline survives degraded evidence and entails the specified expiry action. AC1 is eight scenarios with≥30 total clean repetitions, zero flakes. Timed/load tests retain Law4; pure untimed functional tests do not acquire it merely because elapsed time was logged. | No cited simulation waiver or extension of R96 to AC4/10 is established. Numeric first-fire seed and actual timing bindings remain prerequisites. Existing law controls; a broader environment amendment would be a separate reserved act. |

## 2. Row C33-1 — AC5 total and component clocks

### 2.1 Scope, authority and actual claim

**Sources:** A2, A4, A5, A9–A11.

The floor is raw-report-to-operator degradation, with an individual maximum of5.0s. The historical capability-map component example does not change that promise: a pipeline pass below4.5s cannot establish the total if queueing, the read path or presentation consumes the remainder.

The four values have separate meanings:

| Value | Governing event | What it cannot establish |
|---|---|---|
| ≤5.0s | Raw report reaches the operator under the degraded-path floor. | A database commit or pipeline function return alone. |
| 4.5s | Per-card landing deadline, `card_landing_seconds`, for raw `triage_review` landing. | Permission to exclude earlier queueing or later presentation from the5s observation. |
| 6.0s | First token/streaming progress budget of a U-step call. | Permission for the individual raw handoff to wait6s. |
| 30s | Hard per-call backstop. | First-failure detection or operator-visible landing within5s. |

A report can land raw while a call’s own lifecycle has a different bound. The witness must observe that independence; it cannot infer it from constant names.

### 2.2 Producer, observer and endpoint predicate

**Producer:** a fictional reporter submission through the actual production report entry.

**Observer:** a separately authored authorized-operator client/read-and-presentation witness. Provider acceptance, server persistence and human reading are distinct observations.

The exact proposed endpoint predicate is:

> The intended tenant’s authorized operator view has successfully obtained the report through its actual production read path and has visibly rendered the raw report plus the correct `triage_review`/degraded state, with gathered model material labeled as claims, so the operator can act on the report.

The predicate also requires correct identity, tenant isolation and lawful projection. A response for another report, a queue count, an empty shell, a spinner, a database row, or material only accessible through a privileged fixture shortcut is insufficient.

This is **operator-visible availability**, not proof that a person read, understood or acted on it.

The named permitted sources establish that semantic requirement. They do **not** establish the exact current backend query/API selector and frontend render selector for raw operator triage. The historical public map’s reporter POST and unrelated case/notice views do not fill that gap. Its excluded identifier-bearing line was not recovered or inferred.

**Finite prerequisite:** FM1 and the actual AC5 owner supply the public binding sheet with the real ingress, queue, consumer, projection, read and render selectors. A different witness author binds to those interfaces. This ordinary missing implementation/binding is not a founder fork.

### 2.3 Start, end, origin and components

The instrument retains these events separately:

1. Fictional reporter begins submission.
2. Production ingress receives the raw report.
3. Durable admission/queue record.
4. Pipeline worker obtains the report.
5. Degraded/raw projection commits.
6. Authorized operator read returns the correct projection.
7. Operator view renders the endpoint predicate.

The proposed broad person-facing observation starts at submission and ends at event7. It therefore retains ingress transport as well as all later waits. The accepted raw-report→operator interval is recorded separately from event2 to event7. This broad diagnostic does not declare a new legal network-origin definition; it prevents a narrower implementation endpoint from hiding time.

Required components include admission/queue wait, worker wait, degradation decision, persistence, read transport and rendering. Component attribution never replaces the total.

**Clock origin:** one verified monotonic observer domain for the broad interval, with production event times independently correlated. Where production clocks differ, use the common contract’s recorded mapping/error bounds.

**Resolution:** actual observed clock and event-detection resolution are recorded. No25ms or other undocumented tolerance is added.

### 2.4 Queue, workload, preload and environment

- Every admitted report remains in the denominator.
- Backlogged intake, worker contention, read polling and frontend rendering remain inside the total.
- A10min queue-age alarm is a separate Registry duty; it is not a5s grace period.
- Law4 applies to this timed floor.
- R96 permits Phase1 measurement in the pinned container on the build machine, retaining separate generation, warm-up, scaled preload and three complete runs.
- Production-shaped staging repeats the floor at Phase2 exit before real use.
- Actual CPU/memory/image/database/dependency pins and generator reservations must be recorded before execution. No box is certified by this report.
- AC5’s cited merged row provides a trial count and faults, not a numeric arrival-rate floor. The proposed generator records an explicit offered schedule, burst pattern and queue conditions before implementation. A serial diagnostic cannot be represented as contention qualification.

### 2.5 Acceptance and independent controls

Each complete run carries the200-trial corpus defined by row2. Under the proposed complete-run interpretation, three such runs produce600 individual trial records; the worst complete run is graded. This repeats the full minimum rather than spreading200 cases over incomplete runs.

For every trial:

- Total endpoint predicate ≤5.0s.
- Correct raw/degraded state and claims labeling.
- No silent loss.
- No tripwire/LEP priority inversion.
- p95 is reported alongside the maximum and raw results.
- A timeout or missing endpoint remains failure/unknown, as appropriate.

Independent controls must make the witness refuse or fail when:

- A raw row commits but the operator read omits it.
- The read returns it but the view remains loading or renders a different report.
- A worker begins its timer after queueing.
- A component passes while total latency exceeds5s.
- A6s progress or30s call timeout is substituted for raw landing.
- An unauthorized or wrong-tenant view is used.
- A lost report is removed from the denominator.
- A near-boundary result relies on unbounded clock skew.
- A fast ordinary report overtakes protected priority contrary to the floor.

**Current state:** no total timing, current route binding or instrument pass is claimed.

### 2.6 First and second roads

**Recommended first road:** retain the complete person-facing interval and components, using the actual operator read/render predicate. Cost: source binding, browser/read observation and attributable timing work now; benefit: the affected person’s wait is not hidden in an unmeasured component.

**Second road:** keep a component diagnostic explicitly labeled as such while the total remains unproved. Cost: readiness and learning delay. It cannot receive the AC5 floor label.

Existing law chooses the full promise. No new founder question is prepared for choosing a component-only floor.

## 3. Row C33-2 — AC5 failure shapes and breaker modes

### 3.1 Controlling floor

**Sources:** merged floors:57, ARCHITECTURE:239–252, A1,A3,A11.

Preserve:

-200 trials.
-100 healthy-to-blackhole onset trials.
-100 OPEN-steady trials.
-Onset starts genuinely breaker-CLOSED and times the first failure.
-All five shapes: refusal,5xx, extreme latency, open breaker, half-open re-trip.
-≤5s for every report, p95 reported.
-Zero silent loss and priority inversion.

The merged wording distributes the five shapes across the two modes. It does not expressly enact a ten-cell `shape×mode×20` matrix. Such a matrix may be a diagnostic expansion, but cannot be presented as a discovered authoritative allocation.

### 3.2 Deterministic fixture boundary

**Producer:** fictional report through the real production entry.

**Fault producer:** a fixed fictional transport/provider fixture at the actual production adapter boundary, exercised through the production degradation and breaker path.

**Observer:** row1’s operator-visible observer plus an independent trace witness for adapter calls, breaker transitions, cancellation, queue state and priorities.

The fixture is data and behavior supplied to a lawful test seam. It must not replace the decision path with a test-only “return raw inbox” function.

| Shape | Deterministic fault and required observation | Scope outside the fixture |
|---|---|---|
| Refusal | The actual adapter presents the production-recognized refusal form. Observe the production classification and raw routing. | Whether the real provider emits that exact form under its current model/version and serving behavior. |
|5xx | A fixture endpoint returns a controlled5xx through the actual HTTP/adapter path. Observe production retry/degradation/breaker handling. | Current provider/proxy statuses, retry headers, networking and operational distributions. |
| Extreme latency | A fixture withholds progress/response using real elapsed time. Observe the first failed CLOSED call, independent4.5s landing and call cancellation/backstop behavior. | Real DNS/TLS/network stalls and provider timing distributions. |
| OPEN breaker | Reach OPEN through a lawful production transition, then submit while it is OPEN. Observe skipped provider calls and prompt raw landing. | Real incident frequency, actual health inputs and provider recovery. |
| Half-open re-trip | Reach a lawful OPEN state, let the production clock naturally permit the half-open probe, supply the controlled failure and observe re-trip plus raw visibility. | Real recovery eligibility and real provider behavior during probing. |

A fault configured behind an OPEN breaker is not an exercised provider-fault branch if the breaker correctly skips the call. Both facts must be recorded.

### 3.3 Finite proposed allocation and half-open guard

The proposed complete-run allocation is:

| Counted mode | Allocation | Total |
|---|---|---:|
| CLOSED onset |34refusal,33controlled5xx,33extreme-latency first failures |100 |
| OPEN steady |50OPEN-skip cases;50legal OPEN-to-HALF_OPEN re-trip cases |100 |
| Complete run |All five named shapes, both modes |200 |

These numbers within the two100-trial modes are **authored exercise allocations**, not newly recovered floor numbers. Enter them in the proposal record before implementation.

For a counted half-open case:

1. The production breaker is verifiably OPEN at the report’s start.
2. Its genuine production eligibility clock reaches the half-open condition before the relevant adapter claim.
3. The transition is observed, not inferred from a case label.
4. A real production probe reaches the fixture and fails.
5. The breaker re-trips.
6. Row1’s complete operator-visible bound still holds.

A legal setup may age an OPEN state during preparation using real elapsed time and submit near its natural eligibility boundary. It may not silently shorten the production cooldown or advance a benchmark clock.

**Binding prerequisite:** the actual breaker implementation must support and expose this sequence. If its current production path cannot realize it, the case is `UNKNOWN/INVALID`, and the complete five-shape claim remains unproved. A standalone half-open companion test can establish useful structure but cannot impersonate a counted OPEN-steady case. The source/witness authors must resolve this ordinary mechanism binding before acceptance; no new founder policy is inferred from that implementation gap.

This contract makes the allocation falsifiable rather than assuming a legal half-open path exists.

### 3.4 Clock, queue, load and repeated environment

- Start/end and operator predicate are row1’s complete interval.
- Preparation time and genuine breaker aging are disclosed separately from report latency.
- The measured interval cannot be advanced, paused or replaced with a fixture clock.
- Warm-up may exercise the production path, but every onset case must verify CLOSED at its own start. Warm-up does not authorize pre-opening onset cases.
- The first hung call remains part of the onset observation.
- The complete offered schedule, queue occupancy, tenant priority mix and scaled preload are recorded.
- Three complete runs retain all200 trials each; do not discard a slow/failed trial or reconstruct a “complete run” from favorable fragments.
- R96 governs Phase1’s box and the Phase2 staging repeat.
- A fixture refusal is an expected degraded-path stimulus. Observer refusal or absent evidence is a different result and cannot be counted as a successful refusal trial.

### 3.5 Actual-provider qualification and cost

The cited AC5 floor does not specify a paid provider as the necessary source of these deterministic faults. It explicitly names deterministic failure shapes and production degradation behavior. Therefore:

- Deterministic fictional faults through the production path may support that mechanism claim.
- They do not establish the current provider’s refusal schema, blackhole behavior, retry semantics, streaming timing, serving version, or real-world reliability.
- A real provider exercise is not inferred merely because a fixture cannot prove those external facts.
- If a later unit claims a specific current-provider property, its author must identify the exact controlling qualification or product claim, current public contract/version evidence, needed observation, expected measured cost and separate fresh authorization.
- No live run, paid question or authorization is prepared here.
- Current cost remains unavailable; fixture timing is not a substitute for ruler143/Q22’s cost obligation.

### 3.6 Independent controls and alternatives

Required witness controls include:

- Pre-opened “onset.”
- Fixture shortcut bypassing the production adapter or degradation path.
- Wrong refusal shape.
- A5xx branch never reached because OPEN skipped it.
- “Half-open” label without the production state transition and probe.
- Virtual-clock cooldown during a real-clock claim.
- Cancellation absent while the inbox appears timely.
- A provider call made despite OPEN.
- Priority inversion, lost report or dropped denominator.
- An actual-provider claim attached to fixture-only evidence.

**Recommended first road:** the complete deterministic real-path contract, with separate external-provider qualification only where a real claim requires it.

**Second road:** preserve all five unmet predicates explicitly while source binding is completed. This delays AC5 readiness; it does not weaken the floor.

No new founder question is ready merely to require a paid call or to waive a difficult half-open fixture.

## 4. Row C33-3 — AC12 incorporation, workload and freshness

### 4.1 Public numbers and precedence

**Sources:** merged floors:64,88–120; GROUNDWORK:782; A9–A11.

All relevant public values are retained:

| Dimension | Sealed-column public value | Founder-column public value | Express merged wording |
|---|---|---|---|
| Hot load |2,000ev/s×60min |1,000ev/s×4simultaneous tenants×30min |2,000/s×60min hot-tenant bar |
| Burst |5,000/s×5min |2,000/s hot burst×5min while other tenants hold |The contention leg says the burst runs while3other tenants hold their target rate; it does not repeat an unambiguous burst value |
| Background tenants |7 |3other simultaneous tenants |3other tenants hold their target rate |
| Preload |10M events |No separate value in this column |Scaled preload retained through Law4; exact10M incorporation is not repeated in the merged parenthesis |
| Append latency |p99≤250ms |p99≤500ms |Not repeated numerically in the merged prose |
| Visibility |≤2s |No separate value in this column |Not repeated numerically |
| Backlog drain |Zero≤10min |No separate value in this column |Not repeated numerically |
| Anchor freshness |Not the founder-column freshness value |≤5min |≤5min throughout |
| Original environment |Pinned2vCPU/8GiB Multi-AZ |Concurrent-tenant leg |Pinned small box; R96 now substitutes the Phase1 container and preserves later staging |
| Store/restore |600crash runs |No identical count |Not automatically imported by the throughput wording |
| Verifier |30families×(4+1)=150 |100withheld-card,100blob-substitution,30valid controls |30-family corpus, families11and17deepened to100negatives each;342fixtures total |

The342verifier total is express merged law, not a proposed strictest-number substitution. The600store/restore figure is preserved as public evidence without declaring it part of the merged throughput minimum.

**Precedence:** the ratified merged column controls. Law4 supplies measurement conditions. R96 supplies its exact environment substitution. Adjacent columns do not all become minimum law merely by proximity.

### 4.2 What is already unambiguous

Current law expressly requires:

1. Hot-tenant rate2,000events/s for60min.
2. A contention leg with3other tenants maintaining their target rate while the hot burst runs.
3. Anchor freshness≤5min throughout.
4. Separate generator, warm-up, scaled preload and three complete runs, worst complete run graded.
5. Phase1’s pinned-container measurement and repetition on production-shaped staging at Phase2 exit before real use.
6. No numeric lowering through R96.
7. The expressly merged verifier corpus, separately from throughput timing.

The founder-column target rate is1,000/s per tenant. That is the public source for the proposed three other tenants’ target; it is not replaced with an invented lower “background” rate.

### 4.3 Precise incorporation qualification

The exact remaining issue is the referential phrase **“Sealed’s hot-tenant bar”** together with its narrower parenthetical and the incorporated founder contention leg.

The public text does not repeat all of:

-5,000/s×5min burst.
-p99append≤250ms, versus the other lane’s500ms.
-Visibility≤2s.
-Backlog-zero≤10min.
-10M-event preload.
-7background tenants.

Two readings remain distinguishable:

- **Complete-bar reading:** the referenced sealed hot-tenant bar carries its associated service-level and load qualifications, supplemented by founder contention/freshness.
- **Express-number reading:** the merged prose chooses the stated2,000/s×60min, contention and freshness, while omitted lane sublimits remain supporting recommendations rather than independently adopted minima.

Neither R96 nor PR226 resolves this by saying “take every stricter number.” Nor does silence authorize dropping the omitted qualifications. A report that claims the complete bar must establish its incorporation or retain this qualification.

This is a specific legal-incorporation issue, not a missing implementation relabeled as a founder choice.

### 4.4 Proposed complete diagnostic workload

The recommended diagnostic deliberately retains the broader public workload without claiming it already amends the minimum:

- Preload10M fictional events.
- One hot tenant at2,000offered events/s for60min.
- Three other active tenants at1,000offered events/s throughout that period.
- Four additional fictional background tenants, giving seven background tenants in total.
- Proposed exercise rate for each additional background tenant:1event/s, entered as an exercise choice before implementation.
- A separate5min hot phase at5,000offered events/s while the other tenants continue their recorded schedules.
- Report the founder-column2,000/s×5min contention predicate within the60min hot phase; do not mistake the separate5,000/s diagnostic for automatic adoption of a new burst minimum.
- Measure p99append against both250ms and500ms.
- Measure visibility against2s.
- Measure backlog drain against10min.
- Measure anchor freshness against5min throughout all measured phases.

The additional1event/s background rates and the65min combined measured schedule are proposed diagnostic choices. They are not measured capacity, authoritative floor values or exemptions from proposal/cap recording.

The sixty-minute hot phase and later burst phase are separately graded. Pooling their distributions could hide a failure in either phase.

### 4.5 Producer, observer and exact predicates

**Producer:** separate load generator emitting uniquely indexed fictional events at the recorded offered schedules. A production adapter/append path consumes them.

**Observer:** independent append, authorized-read, backlog and proof-anchor witnesses.

Required events and predicates:

| Predicate | Start | End or observation |
|---|---|---|
| Offered rate |Generator’s scheduled emission boundary |Actual emissions and lateness, including client-side queueing |
| Durable append latency |Recorded submission/production admission, with both components retained |Actual durable append acknowledgment supported by the production contract |
| Visibility |Durable append event, plus a submission→visibility total |An authorized independent read returns the correct committed event/projection |
| Backlog drain |End of the specified offered-load phase |Outstanding submitted work reaches zero, with no dropped/dead-lettered work silently treated as drained |
| Anchor freshness |Age of the latest valid covering anchor at each observation |Continuous bounded freshness, not merely a final anchor at run end |

The actual production append, visibility and anchor selectors remain to be named in the public binding sheet. An in-memory fixture counter does not prove durability; an internal database row does not prove authorized visibility; a timestamp emitted by an anchor worker does not prove a valid covering anchor.

### 4.6 Clocks, workload integrity and faults

- Use common verified monotonic timing for elapsed observations and recorded UTC for audit identity.
- Preserve event IDs, scheduled/actual emission times, admission/ack/read times and clock mapping.
- An offered rate is not demonstrated by configuring a nominal rate. Actual emissions, generator backlog and lateness are evidence.
- Record achieved durable throughput and each tenant’s received/processed counts.
- Generator incapacity makes the load qualification invalid; application loss makes the application result fail.
- Warm-up and preload are outside measured windows but fully recorded. Do not delete slow initial measured periods as “more warm-up.”
- No fault is required merely because this is a throughput comparison. Baseline throughput uses a functioning fictional path. Deterministic failure diagnostics are separate, labeled workloads.
- Backlog measurement retains work that remains outstanding, failed or dead-lettered; “zero” cannot be obtained by deleting the denominator.
- Anchor age is checked throughout, including burst and drain. A final successful anchor cannot erase an earlier freshness breach.
- Three complete runs preserve every phase, tenant and predicate; the worst complete run is graded.

R96 does not authorize importing Multi-AZ into Phase1 or silently choosing a different load rate. Actual box CPU/memory and image pins remain explicit preparation inputs.2vCPU/8GiB is preserved as the original public lane size; this report does not certify that a current container has those pins.

### 4.7 Finite possible clarification and person consequences

The recommended ordinary preparation is the complete diagnostic above. It can proceed after lawful plan review without falsely declaring an amended minimum.

If the incorporation issue must be settled before a complete AC12 claim, the following is a **possible ruling**, not an adopted one:

> **AC12 incorporation clarification.** For the Phase1 throughput/freshness leg, “the sealed hot-tenant bar” includes the2,000events/s×60min hot load, the5,000/s×5min burst, p99append≤250ms, authorized visibility≤2s, backlog-zero≤10min,10M-event preload and seven background tenants. The founder contention leg additionally retains three other tenants at their1,000/s target while the burst runs; anchor freshness remains≤5min throughout. R96 continues to change the Phase1 environment only, with the same qualification repeated on production-shaped staging before real use. This clarification does not silently adopt the separate600store/restore recommendation or alter the expressly merged342-fixture verifier corpus. Its measured event definitions, environments and complete independent controls must be reviewed before a claim.

This text would resolve the specific omitted qualifications; it must receive the applicable reserved-law review and enactment. It is not ready to be treated as founder approval merely because it appears here.

**First recommendation:** retain the complete public performance bar for preparation and seek only the exact incorporation clarification if the independent law comparison still finds it necessary. Cost: larger fictional preload, longer measurement and stronger visibility/backlog instrumentation. Benefit: people on quieter tenants and people waiting for visible evidence are not hidden behind a headline throughput number.

**Second road:** grade only the unambiguous minimum while explicitly withholding the complete hot-bar/service-level claim until incorporation is resolved. Cost: narrower readiness evidence and delayed learning; the missing claim is not counted as complete.

No option lowers the explicit2,000/s×60min, three-other-tenant contention or5min freshness obligations.

## 5. Row C33-4 — Law4, AC4, AC10 and AC1

### 5.1 Law4’s actual scope

**Sources:** A1–A3,A6–A8,A11.

Law4 is keyed to **timed/load tests**. It is not a blanket rule that every functional state-machine trace must become a load benchmark. Equally, calling a timed assertion “functional” does not waive its measurement conditions.

R96 expressly lists:

-AC5.
-AC12 throughput and freshness.
-AC15 restore.

It does not name AC4 or AC10. This report therefore supplies no automatic R96 exemption or extension for their timed legs.

The original production-shaped-staging requirement remains the established basis for a timed/load qualification not covered by the amendment. A pinned-box functional or timing diagnostic can be useful without being falsely labeled the unamended staging qualification.

Logging a duration in an otherwise untimed AC1 reliability test does not, by itself, introduce a new numerical timing floor.

### 5.2 Subcase AC4 — seed timing and authorization together

**Exact obligations:** the32product-matrix traces, the specified obligations outside that matrix and the paired seed-clock/artifact leg remain. The approximate “≈40” is not an authoritative enumerated case list. The source publicly names the twelve obligation types; no new definitive corpus is invented here.

**Producer:** fictional emergency-like report through the production tripwire/affirmative-control/dependency-danger path.

**Observer:** independent redirect, handoff-attempt, standing-artifact and state-transition witness.

**Start:** the production event engaging the applicable handoff obligation, retaining earlier intake/queue time separately.

**End:** actual handoff-fire event within that obligation’s applicable seed, together with a valid standing-artifact reference. Operator task creation alone is not a handoff fire. A provider acceptance alone is not named-human confirmation.

Two acceptance dimensions are conjunctive:

1. The handoff fires within its actual seed clock.
2. The sealed attempt references currently valid standing authority of the selected scope.

A quick unauthorized attempt fails. A properly authorized late attempt fails.

The card remains open until the named human confirms handoff. Retry, ladder exhaustion, manual path and operator page retain their separate clocks. GROUNDWORK’s2min/contact and3attempts seed governs retry/ladder cadence; it is not used as an invented first-fire deadline.

**Specific missing prerequisite:** the permitted clauses do not establish a numeric first-fire seed and its exact current configuration selector. The actual AC4 owner must bind the lawful seed source and event origin. If there is no lawful configured seed, the claim remains unknown; a new value cannot be supplied by a test author.

**Clock and simulation:**

- A structural simulation may test guards, state ordering and artifact validity.
- No cited source authorizes accelerated fixture time as a substitute for the real seed-clock qualification.
- The timed witness retains actual elapsed duration and queue/wait.
- Restart/recovery must preserve the applicable obligation’s original event and deadline; it cannot create a fresh clock solely to obtain a pass.
- Any state setup, standing artifact and fictional handoff channel is disclosed. No real safety-desk contact is made here.

**Law4 and repetitions:**

- Untimed coverage retains the complete required matrix and outside obligations.
- The timed paired leg receives Law4 conditions and three complete runs, worst graded.
- Until an exact further amendment exists, R96’s container substitution is not assumed to cover this leg.
- Every individually applicable seed maximum is graded; a mean or p95 does not replace it.

Independent controls: late fire, absent/revoked/wrong-scope artifact, premature terminalization, duplicate confirmation, ladder exhaustion without manual/page consequence, reset deadline, and a fixture-generated attempt that bypasses the production authorization path.

**Claim:** authorization and latency together for the fictional production-path handoff. Neither real human receipt nor live campus readiness is established by a simulation.

### 5.3 Subcase AC10 —15min ambiguity and expiry action

The merged floor retains:

-12durable boundaries×250iterations =3,000.
-At least1,000per channel from the incorporated sealed matrix.
-Deterministic failpoints and randomized kills, retaining seeds.
-100concurrent CMMS search/create races on one correlation key.
-The15min `outcome_ambiguous` reconcile-or-escalate assertion.

No corpus or killpoint is inferred from held material. Exact production boundary selectors remain a public binding prerequisite.

**Producer:** fictional approved delivery through the production durable-intent/dispatch/recording path, interrupted at a named durable boundary.

**Observer:** independent durable-state, provider-fixture evidence, resend, failover, retry and operator-task observer.

**Start and clock:**

- Bind the actual transition/event from which the projection’s ambiguity window runs.
- Retain the external-issued/local-record-gap and recovery timestamps, so recovery cannot conceal earlier elapsed time.
- The cited clauses say that an `outcome_ambiguous` projection waits one Registry reconciliation window. They do not provide a complete executable timestamp-selection rule for every crash boundary.
- The public binding sheet must identify that rule. A conservative diagnostic also reports earliest possible external issue→resolution/action, without declaring that broader interval a newly ratified clock origin.
- If the origin cannot be established from durable evidence, report unknown; do not reset it to witness startup.

**End and required action:**

1. Valid correlated evidence reconciles the projection; or
2. At window expiry, the duplicates-over-drops rule fires.
3. Resend uses failover where one exists and seals `delivery.resent_on_ambiguity`.
4. Bounded retries then lead to an operator task.

ARCHITECTURE819–829 expressly says degraded provider-list evidence does not suspend the bound for ordinary recipients. An indefinite visible hold is not an acceptable outcome.

The15min window is therefore not permission to wait indefinitely, and not a promise that a human will confirm receipt within15min. Nor is an arbitrary “escalated” flag sufficient if the governing expiry action was skipped.

**Queue/wait:** reconciliation polling, evidence-source degradation, retry scheduling, recovery and task creation remain observable. A retry’s own applicable bound cannot be replaced with another fresh15min ambiguity window.

**Legal faults:** deterministic production failpoints and randomized process kills against fictional transport, with seeds and actual boundaries recorded. Real provider receipt behavior remains outside fixture evidence.

**Clock and environment:**

- Boundary simulations can support structural assertions.
- A claimed real15min result needs actual elapsed time; accelerated virtual time is not presented as equivalent.
- Concurrent cases may share a test job, but each keeps its complete individual clock and result.
- The cited R96 amendment does not expressly substitute the box for this timed leg. Law4’s unchanged environment therefore remains the floor-qualification basis unless separately amended.
- Warm-up, relevant scaled preload, separate generation and three complete timed runs remain.
- No current box/staging measurement is claimed.

Independent controls: missing receipt, false accepted-as-delivered promotion, degraded evidence source, deadline reset after restart, unmatched late evidence, resend without the required seal, omitted failover, duplicate creates on one correlation key, and operator task substituted for the prescribed expiry action.

**Claim:** bounded, honest ambiguity resolution/action and crash recovery. It does not prove actual provider delivery or human receipt.

### 5.4 Subcase AC1 — eight scenarios,≥30total, zero flakes

The exact merged reading is:

-At least eight distinct scenarios covering the stated variation.
-At least30total clean-seed repetitions.
-Fresh fictional tenants.
-No manual edits.
-Zero flakes.
-Verifier in a separate process over only export and public material.
-Required negative completion legs remain.

It is **not** eight scenarios×30each as an automatic240-run minimum. An owner may propose that larger diagnostic, but it is not substituted for the actual merged count.

**Producer:** fictional report through the actual end-to-end loop.

**Observer:** independent process validating the produced export and public material, plus production-path observations needed for the U-pass, both-channel delivery states and reporter ride-back.

**Start/end:** fresh-tenant creation/submission through actual terminal completion and valid sealed export. An operator attestation cannot replace reporter ride-back. Draft disposal alone cannot satisfy `protect_complete`.

**Clock:** AC1’s zero-flake/repetition requirement has no separate numerical elapsed maximum in the quoted row. Record real execution durations and individual outcomes for audit. Do not manufacture a new time limit.

Where an AC1 scenario claims an embedded AC4/5/10timing obligation, that embedded claim retains its own clock and measurement conditions. AC1’s successful completion does not waive those floors.

**Load, preload and repetitions:**

- Preserve the eight distinct scenarios and≥30total consecutive clean repetitions.
- Record which repetitions belong to which scenario; all eight must actually occur.
- Rewording/reseeding a single case is not independent variation under the shared fixture law.
- A flake, retry, manual intervention or changed source breaks the claimed clean sequence; it remains recorded.
- A separate Law4 multiplier is not automatically imposed on a pure untimed end-to-end reliability suite.
- A timed/load qualification within the suite still needs its applicable Law4 complete runs.

**Legal faults and negative controls:**

- Reject/withdraw every draft on a card with a ratified audience: premature completion is red.
- Late `closed_not_campus` ending that audience without the corrected final update or per-audience discharge seal: red.
- Invalid export, missing public-material verification, absent U-pass, false delivery promotion, missing reporter ride-back and verifier dependence on private producer state: red.

**Environment and actual claim:** fictional end-to-end reliability with separate-process verification. This does not establish live channel receipt, human reading, real tenant activation, or a numerical performance floor.

### 5.5 First/second roads and possible environment amendment

**Recommended first road under current law:**

- Complete AC4 and AC10 structural controls now through lawful preparation.
- Keep their actual timed claims tied to Law4’s unamended environment.
- Keep AC1’s eight-scenario/≥30total zero-flake suite distinct.
- Treat pinned-box AC4/10timing as diagnostic unless an exact lawful substitution is established.
- Preserve all individual bounds and original clocks.

**Second road:** leave the specific timed claims unproved while their lawful environments, seeds and production bindings are prepared. Cost: delayed floor readiness and less measured learning; no obligation is erased.

Existing law therefore supplies a valid path. This report does not create a new founder question merely because that path is inconvenient.

If a later complete Phase1 plan establishes that the unchanged staging requirement creates a genuine phase-gate conflict, the following is the **exact possible additional amendment**, not a present grant:

> **Additional Law4 Phase1 environment amendment.** The timed seed-clock leg of AC4 and the real15min ambiguity/expiry-action leg of AC10 may be measured for Phase1 in the same pinned-container arrangement described by R96. They retain their actual production clocks, individual deadlines, authorization and expiry predicates, separate generator, warm-up, relevant scaled preload, three complete runs and worst-complete-run grading. The same timed legs are repeated on production-shaped staging at Phase2 exit before real use. No numeric seed, ambiguity window, corpus count or zero-flake requirement changes. Accelerated fixture time remains structural evidence only. This amendment does not impose an invented timing floor or three-run multiplier on untimed AC1 reliability tests.

First option’s person cost: prepare and review that bounded environment extension if necessary, then perform both qualifications. Second option’s cost: retain staging-only qualification and its readiness delay. Neither option authorizes Docker219’s stopped inspection, cloud spending, a provider call or a lower floor.

## 6. Finite source/witness preparation allotment

These are ordinary proposed report/build allotments. They are not file edits or dispatch.

| Proposed artifact | Future maker and purpose | Independent acceptance |
|---|---|---|
| `exchange/instruments/C33-BINDINGS.md` |FM1/PF4 with each actual AC owner: exact public production selectors, Registry seed origins, clock domains, durable boundaries and operator-visible predicate. |Different source checker verifies each cited selector against the then-current base; excludes held sources and refuses unresolved bindings. |
| `exchange/instruments/C33-WORKLOAD.json` |INS1 witness maker: exact case IDs, the two AC5 modes/five-shape allocation, AC12 phases/tenants, AC4/10coverage bindings and AC1scenario/repetition assignments. |Different witness checker proves no orphan, silent omission, false shape label or denominator reduction. Proposed exercise numbers enter R209/PS before implementation. |
| `exchange/instruments/C33-RUN-RECORD.schema.json` |INS1 witness maker: clock/provenance/environment/raw-result schema implementing section0. |Independent controls reject missing timing/error bounds, pins, complete-run identity and raw failures. |
| Actual ordinary test modules, paths selected from the verified public production tree |Production/source maker implements only the accepted bindings and ordinary test seams. The exact module allotment is deliberately unresolved until that tree is lawfully bound. |A different witness author controls mutants and expected outcomes; no acceptance from this report. |
| `exchange/instruments/C33-ACCEPTANCE.md` |PF4 compiles four claim-specific result predicates and the incorporation/environment qualifications from this report. |Independent EXAM checks the whole comparison before any floor claim; actual evidence subsequently receives its own gate and checker. |

A filename or schema cannot make a missing source selector complete. These artifacts must retain their explicit unknowns and review state.

### Named remaining prerequisites

| ID | Prerequisite | Owner/tier/trigger |
|---|---|---|
| BIND-5 |Actual raw-report ingress, queue, projection, operator read and render selectors. |Actual AC5 owner withFM1; underlyingP1 duty, before total timing implementation/claim. |
| BREAK-5 |Actual breaker state/cooldown/probe/cancellation path and lawful half-open sequence. |Actual AC5 owner withINS1; before complete five-shape acceptance. |
| LOAD-12 |Actual append, visibility, backlog, anchor and per-tenant accounting selectors. |Actual AC12 owner withFM1/INS1; before throughput/freshness claim. |
| INC-12 |Independent determination of the exact adjacent-clause incorporation; if still unresolved, the bounded possible clarification in4.7. |PF4/EXAM first; any genuine floor enactment remains reserved. |
| SEED-4 |Lawful first-fire seed and exact clock/configuration origin. |Actual AC4 owner; currentP1 protection duty, before timed paired-leg claim. No numeric seed invented here. |
| CLOCK-10 |Durable ambiguity origin and recovery-preserving timestamp rule at every named boundary. |Actual AC10 owner withINS1; before15min qualification. |
| ENV-4/10 |Follow unchanged Law4 for those timed legs, or establish an exact additional lawful substitution. |PF4/EXAM and actual AC owners; before qualification. Any amendment is reserved. |
| CASE-1 |Eight concrete scenario bindings and≥30total clean-sequence allocation, retaining all negative legs. |Actual AC1 owner and separate verifier maker; before end-to-end acceptance. |
| PIN-RUN |Actual build/container/staging identity, CPU/memory, dependency pins, clock calibration and generator reservations. |FM1 and actual run custodian; before every applicable run. |
| COST-EXT |If a later external-provider claim actually needs a live observation: exact claim, current public contract, measured expected cost and separate fresh authorization. |Actual provider/unit owner withHON/CP cost instrument; no present paid grant, current cost unknown. |

These are finite implementation/evidence prerequisites. Their existence is not itself a new founder question.

## 7. Source manifest

All product/canon sources below are at verified `origin/main f05c1bc6be77437b03643cf3e9b7aac83a8eb36b`. Hashes identify complete source blobs; reading was limited to the stated pertinent spans and searches, not asserted as a whole-history review.

| Source | Bytes | SHA256 | Read/use boundary |
|---|---:|---|---|
| Brief `P/briefs/CODEX-REGISTER-FLOOR-READINESS-PREPARATION-2026-10-01.md` |7660 |`a1918ec21c1a31e9cca50e72937e5a0c57228dc2abecb59decb73688ed94dedd` |Complete brief; C33only continued. |
| Root draft5 |12910 |`d5adbd8f0725da592e988d78344526bcf9703746f2f0aaf7bd38b6eab1cd6184` |Complete admitted draft; C33:39–52used. |
| Stage7door |30187 |`25c20b8ac65d0fe1a36d45481ebb218230c3b621e4e308daa395281abda3e5af` |§7:413–443; qualified preparation, no floor acceptance. |
| Original4828 report |74132 |`944c86e95682b12ae46e859a0aa7c74be54e44be7864ed7a6d8ebb03664a53ba` |SBQ11:349and exact preserved source reference. |
| Original scope decision brief |63852 |`f769b6547e44f2b54ed505d8bf7fbb7cd17da2893f9b656a8752510221fa2c7b` |734–760; old recommendation retained as historical. |
| `exchange/MERGED_FLOORS_PROPOSAL.md` |18678 |`a82123745586a55fa4476d06895274d45a9e3048bc6fc14615d603a45d513024` |Shared law, relevant rows and ratification/R96:23–68,88–125. |
| `ARCHITECTURE.md` |159670 |`d98e75456dc76f826bd062edeae056b62b0e46d9d655c27d09479fd72073b2de` |235–254;806–838;1353–1415. |
| `GROUNDWORK.md` |65621 |`85f844190a960897a0473076defbafb40bd08f68922bb795c022a6aaecac117c` |RelevantAC rows255–274; Registry777–799and existing admitted supporting spans. |
| `exchange/investigations/capability-map-INV-4526.md` |87747 |`4aa0ddfbdd3e77b85556865ba1734d03c44eaeacbcc29be744754f0f67941610` |583–593,650–656,686; bounded public UI reference366–374with excluded line unrecovered. |
| `exchange/RULINGS_2026-09-24.md` |116281 |`a7cf9277b0b5e27d08f793aaad69fc70bacfba62a79818f669ac90637a731a24` |R96:1319–1347. Adjacent unrelated rulings confer no grant here. |
| `3_Engineering.md` |261483 |`e305f312586468e3c459ac0142d92be40b5b572e233cb4dd5fe34ce9b2d7a82e` |Bounded admitted provisions and text-only timing/measurement term extraction; no simulation waiver established.2300lines verified. |
| Current `C/exchange/PRESUMED_RULINGS.md` snapshot |612960 |`ffa1c40705ec78da9be7b87262164dc405a26705fafbcc285b91bc2d62ca32fe` |PR226:2093–2108is the operative C33record. Adjacent bounded output was not used as a whole-ruling completeness claim. |

Current-record hashes are snapshot identities, not immutable-main identities. A later append requires a new current-record identity without changing the pinned product basis.

## 8. Closure and ordered final manifest

### Completed preparation

1. **C33-1:** complete total/component comparison, exact logical operator-visible predicate, clock/event chain, source-binding gap, load/environment/repetition and independent controls.
2. **C33-2:** all five shapes and both breaker modes, finite proposed200-trial allocation, legal half-open contract, deterministic-versus-provider boundary, real-clock controls and cost separation.
3. **C33-3:** complete public-number recovery, merged-column precedence, unambiguous minimum, precise incorporation residual, broad diagnostic workload, observer predicates and possible bounded clarification.
4. **C33-4:** AC4/AC10/AC1comparison, conjunctive timing/authority, actual ambiguity expiry action, eight-scenario/≥30total reading, simulation limits, Law4/R96scope and possible bounded environment amendment.
5. **Common contracts and finite prerequisites:** source/witness/checker separation, result grammar, per-run evidence and exact unproved bindings.
6. **Source manifest and holds:** pinned-main/current-record distinction, clocks, hashes and source limitations preserved.

### What remains unproved

- Current production bindings and their correct execution.
- Clock calibration and actual environment pins.
- Every timing, throughput, visibility, backlog and freshness result.
- Complete source-realizable half-open allocation.
- AC12’s disputed adjacent-clause incorporation.
- Any additional lawful environment substitution for AC4/10.
- Actual external-provider behavior.
- Measured current expected cost and Q22 readiness.
- Independent acceptance of this report or my earlier authored plans.

### Source/output discipline

Source output was routed through an explicit whole-line contact/identifier redaction step before display. The excluded metadata-bearing line was not recovered or inferred. A bounded tool response truncated adjacent current-ruling output; the operative PR226span was visible, and no whole-read or acceptance claim is made for the truncated adjacent text.

No held-source recovery, broad sweep, private/vault/account/configuration read, product import, runtime, test, install, network/provider/paid call, file write, container/Docker operation, worktree, commit or new agent was performed. No guard-refused step was retried.

This report stops at complete **preparation**. Root may preserve it and send it to a different checker. Any surviving reserved enactment must cite the complete independently reviewed comparison; an ordinary missing implementation remains assigned work, not a substituted founder question.