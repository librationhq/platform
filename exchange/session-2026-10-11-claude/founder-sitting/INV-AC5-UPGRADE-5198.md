Saved by the accountable Codex hand at 2026-10-16 16:00:14 IST; returned report below preserved verbatim.

# AC5 upgrade investigation 5198

T2, off-cliff, report-only. **First recommendation: upgrade the inherited instrument and reconcile the existing cures onto the actual source base.** Their useful behavior should survive. The founder-selected 260-report design requires a new counted qualification; the historical GREEN remains scoped evidence of its older instrument.

No repository files or frozen packages were changed. No product runtime, project imports, tests, Docker, network, provider calls, protected sources, old resources or subagents were used.

## Basis and reading disclosure

The registered brief matched:

```text
6e7d2cc85b6c15b1e845fc3da8857ac76eb59d50748ca6e2bb2577996069a37e
```

The supplied candidate r4 matched:

```text
7b2815b13eab723df9fb38c04dc07721f63497c5b364b5fd87da79f5b593dfa9
```

MAIN’s documented Card pin and Vision bytes produced:

```text
CARD_SHA256 = "e6859954cfd6defc38cb2a1768b70a55060fa63f6e8075175727b415ed23923a"
512407f882187748aefa54ac0fb413b154f8800224cfa559200f72bf0179fd21  -
```

Aliases:

- **MAIN:** exact commit `f97e1c88b4b3584b5dadf40bdeb7f2a28b3dd5e4`.
- **I:** inherited instrument commit `ffa1b90097d3272600ae0f631805789bd84b6565`.
- **C:** inherited timing cure `742552a29eae34d5e60d65b25797c26af225485c`.
- **O:** inherited ordering cure `f49fc4b61258fcd78c3206c4db2308d93cc00f56`.
- **R:** historical investigation 5114, read from the exact additional commit supplied by the parent, `ba108e3c260e360d433e660aaf931227168beaa4`.

I read the whole 5186 and 5188 reports, intake-3 decisions, candidate r4’s AC5 decision and limits, and R. I manually read all 1,215 lines of I’s `evals/ac5_campaign.py`, all 340 lines of its `test_ac5_model_down.py`, all 913 lines of C’s `test_ac5_floor1.py`, O’s migration and all 214 lines of `test_lep_landing_floor.py`. I read C’s changed worker functions `_pending_cards`, `_understand`, `_walk`, `_off_the_beat`, `_drain_tails`, `beat`, `_pick_up_between_beats` and `run_forever` in full; and the changed pipeline functions `run_pipeline` and `_run_pass`. MAIN’s provider adapter was read whole; other client, health-store and architecture reads were targeted, not whole-file manual reads.

Source paths were identified through the specified Git diffs. Each named frozen tip’s immediate parent diff contains only its concluding register note; a diff against exact MAIN exposed the relevant package paths. No tree was composed.

## Contract now settled

Intake-3 answer 3 expressly chooses 260 direct reports and resolves the distribution wording. Candidate r4:57–59 records that choice as decision 307; it is a candidate carry, not a claim that MAIN already contains it.

Per complete run:

| Group | Count | Direct condition |
|---|---:|---|
| Mandatory onset | 100 | Counted report receives healthy U1, then subsequent actual requests blackhole |
| Mandatory active-open | 100 | Admissions denied throughout relevant processing; zero provider calls |
| Supporting refusal | 20 | Native provider refusal over the wire |
| Supporting HTTP failure | 20 | Actual HTTP 5xx response |
| Supporting failed recovery | 20 | Actual expired-open admission, failed live-lease probe and re-trip |
| Total | **260** | Every individual retains `Q − D ≤ 5.0 seconds` |

Three complete runs produce **780 observations: 600 mandatory and 180 supporting**. They do not produce 780 semantically independent cases.

The earlier reports’ pending distribution question is superseded. Ordinary authoring, checking and freezing of meaningful fictional fixtures needs no newly invented founder permission. No execution, cost or provider grant follows from the selection.

## Reuse and gap matrix

Line numbers below refer to the named blob, not another checkout.

| Surface | Defensible reuse | Required correction |
|---|---|---|
| **I `evals/ac5_campaign.py:438–505`, `p95`, `histogram`, `grade_mode`** | Nearest-rank p95; individual maximum; explicit receipt/loss/unadmitted lists; detector-specific reasons | Five groups with exact expected counts and separate mandatory/supporting aggregates. Fail closed on missing realization evidence. At :476, a missing/falsey `realized` presently escapes mismatch detection. Reject negative/nonfinite timing and incomplete observations explicitly. |
| **I :194–219, :858–924**, mode constants and episode planners | Warm healthy traffic, durable breaker observation, actual wait for expiry | Replace old A=20 transport refusals+20 seam 5xx+60 silence and B=80 active-open+20 probes. All 100 new onset reports need their own healthy U1 before silence; all 100 active-open reports must deny admission. The 60 supporting reports have their own receipts and timing. |
| **I :674–689**, `_onset_gate` | Proves a full healthy durable window before starting an episode | It does not prove healthy U1 on each counted report. Add per-report wire and outcome witnesses; no call may borrow another report’s healthy precondition. |
| **I :268–303**, `FaultDouble` | Retain as a cheap diagnostic test double | It injects `ConnectionRefusedError`, `ProviderHTTPError` or sleep inside the worker. TCP refusal is not model refusal; an injected HTTP exception is not an HTTP response. Counted qualification must use the actual client/provider path against a local protocol fixture. |
| **MAIN `understand/provider.py:63–104, :149–165`** | Request construction, usage/model preservation, real transport factory | `_assemble` discards `message_delta.delta.stop_reason`; an empty refusal becomes empty text and invalid output downstream. Preserve native refusal cause and its emergency-directed consequences, with usage/model metadata intact. |
| **MAIN `understand/client.py:346–378, :498–500, :549–557`** | Native terminal parsing, provider error parsing, actual HTTP-status failure | The transport returning a native refusal stream normally is insufficient if the provider assembly loses its reason. Keep TCP refusal, HTTP failure, protocol error and safety refusal distinguishable. |
| **I :400–434, :742–757**, `Observation`, `_observe` | Independent observer loop, first-observation retention, repeated ordering observations, truncation counter | Present observer directly calls `read_queue`; rows contain no raw content or rendered actionability. Observe the authenticated operator surface, including necessary detail retrieval/rendering and available action. Keep DB polling as corroboration. |
| **I :417–429** | Detects priority behind an earlier ordinary report | Remove the earlier-created-only narrowing. Native-refusal priority now makes the previously unreachable rank arm relevant. Check the actual lawful rank relation across both earlier and later arrivals and same-tier ties, throughout landing, tail resolution and recovery. |
| **I :927–961**, `_seal_facts` | Receipt and landing-event correlation; final cause capture | Distinguish durable-commit `D`, conservative transaction-start bound, first operator `Q` and eventual conclusion. Add per-report actual call/admission and native fault evidence. Do not infer direct exposure from a final coarse cause alone. |
| **C `worker.py:451–541, :733–764`** | DB age read; receipt deadline for `received`; old received cards do not receive a fresh full window | Preserve. MAIN lacking this cure does not imply the inherited cure lacked it. Crash strands intentionally get a fresh pass window; preserve disclosure and recovery witnesses. |
| **C `worker.py:814–970`; `pipeline.py:1421–1444, :1772–1789`** | Landing callback after commit, separate pass connection, lease retention, one eventual sample, conclusion after landing | Preserve. Validate real wire cancellation and pending calls. Live tails are uncapped; the picker still holds until each card lands or finishes. Do not extrapolate paced results to admitted bursts. |
| **C `worker.py:2595–2689`** | Understanding pickup between full beats; default two-second pickup; other organs and beat mark retain cadence; reconnect and final drain | Count qualification at shipped cadence. The old campaign’s interval zero excludes this improvement’s actual scheduling behavior. |
| **O migration :69–108** | Landed LEP cards immediately feed the shared degraded signal; ordinary landings do not | Re-key onto actual migration sequence, preserving the SQL meaning. Preserve all current MAIN changes and update embedded migration/version references consistently. |
| **O `test_lep_landing_floor.py:174–210`** | Both shared floor readers; positive LEP and negative ordinary landing witnesses | Add the complete three-priority/refusal ordering relation and observations before and after conclusion. Its shortened clocks and seam provider are regression evidence, not counted timing evidence. |
| **I :566–637, :1153–1180** | Process liveness checks, incomplete verdict, cleanup, three-run aggregation | Give observer death equal liveness status. Check exact run/group completeness rather than trusting planner output. Preserve partial evidence even when start, stop or serialization fails. |
| **I :1007–1056, :1097–1149** | Environment metadata, artifact hashes, raw denominators and worker errors | Pin the whole application box. Present pin check covers DB only. Record real shaping, application/resource topology, observer uncertainty, wire ledger and fixture manifest hash. |

Two additional instrument issues deserve failure-first tests:

1. `mode_a` uses integer division at :888–893. A nonmultiple silently shortens the plan. Configuration validation must reject or account for every requested report.
2. `grade_mode` grades the supplied submissions; `_record` does not independently assert the contract’s expected group cardinalities. A shortened configuration could otherwise earn a locally GREEN verdict.

## Smallest implementation units and dependency order

**1. Freeze the new manifest and grade contract.** Add five explicit families, exact cardinalities, mandatory/supporting separation, a semantic-condition field, expected observable behavior and fixture version/hash. Repair fail-open realization and completeness grading before new execution machinery.

**2. Reconcile the existing cures onto actual MAIN.** Carry the timing behavior through `worker.py → walk.py → pipeline.py`, retaining the whole existing failure-mode suite. Carry O’s shared-view change as the next appropriate new migration, never by editing a shipped migration.

This is reconciliation, not a whole-file replacement. MAIN’s worker contains later AC10 dispatch recovery and ambiguity work absent from C: `_dispatch`’s resume/sweep/reconcile behavior and `_resume_stranded` must survive. The inspected MAIN migration sequence already includes distinct 0129–0132 files; O’s provisional 0129 and the historical scratch 0130 are not reusable landing numbers.

**3. Preserve native refusal semantics.** Add the smallest typed result propagation needed for the protocol reason to reach the existing abstention/emergency machinery. Do not encode a native safety refusal as transport failure or fabricate a refusal claim in the harness.

**4. Replace counted fault injection with the protocol fixture.** Keep `FaultDouble` for regression and historical comparison. The counted worker uses production request assembly, client watchdogs, progress parsing, durable health key and response handling, with a local fictional server and no external egress.

**5. Replace counted observation and environment control.** Establish authenticated operator observation and one application container under the pinned aggregate budget. Place the separate load generator/observer outside that budget and record its resources. Apply and verify the one-bar profile on the actual relevant paths.

**6. Run failure-first verification, then bounded diagnostic qualification, then the complete three runs.** A diagnostic is never promoted by renaming it. Fix discovered defects in small independently checked units, retain failed records, and qualify the final exact source/configuration afresh.

A new framework is unnecessary unless the existing lifecycle cannot safely express the resource/network topology. Even then, keep the current grading/evidence primitives and build a thin runner around them rather than create a second acceptance definition.

## Meaningful fixture independence

The present `content()` at I:374–388 changes signs, buildings and locations around three report templates. That defeats exact-repeat damping but does not establish semantic independence under MERGED:34–37.

Author a reviewed manifest whose rows explain a **different operational condition and discriminating expected behavior**. Useful axes include:

- U1 completes just before versus well before landing; blackhole begins at distinct real later-step boundaries; silence before headers versus after accepted request; progress then silence versus no later progress.
- Ordinary, model-free tripwire and low-confidence-language reports, including genuinely different emergency/condition meanings and expected priority consequences.
- Prior actionable queue composition and adverse arrival order; same-tier ties; existing live tails; pickup just after a full beat versus during an intervening pickup.
- Active-open age comfortably within the window versus near its boundary, with all relevant admissions still provably denied.
- Native refusal before output versus after protocol progress, with empty versus nonempty content and the required emergency consequence.
- HTTP 500/502/503/504 and distinct valid response framing/timing conditions, retaining each actual status.
- Failed probe before progress versus after progress, with live competitors and a separately registered stale-holder recovery witness.

These axes are construction material, not an automatic Cartesian-product certificate. Each fixture must state why its condition could fail differently and which assertion distinguishes it. Reject rows whose only difference is ID, wording, seed or decorative campus geometry. Freeze the 260 semantic fixtures, then repeat that same set three times.

Support setup traffic, concurrency competitors, healthy history and stale-lease recovery submissions receive separate roles and denominators. They never silently inflate the 260.

## Wire, clock, observer and environment evidence

For each counted report retain opaque join identifiers linking:

- Manifest entry and durable intake receipt.
- Conservative transaction-start timestamp and an honest durable-commit bound or witness.
- Worker pickup and pass start.
- Healthy U1 completion and blackhole activation for onset.
- Admission decision, provider key, open-window age and probe lease state.
- Actual request accepted, HTTP status, protocol reason, progress and terminal/abort timestamps.
- First independently observed raw-content/actionable operator surface.
- Landing event, tail resolution, samples and final continuing obligation.

Use a common documented timing reference or conservative bounds across DB and observer clocks. Observation uncertainty consumes the five-second budget; it is not silently subtracted. Preserve raw precision for grading before display rounding.

The profile is **400 kbps in each direction, 400 ms RTT, 1% loss**. Record exact interfaces/directions and measured configuration, plus proof that intake/operator paths are included. I’s application sleeps and unshaped queue sockets cannot establish this. Do not accidentally apply 400 ms twice and report a different RTT as the contract.

The app’s API, worker and DB must share the stated pinned whole-app envelope; merely giving each component its own full budget changes the box. Record actual image/source/dependency identities, limits and observed resource pressure. Keep warm-up and scale preload, with all setup traffic counted separately.

Use real authenticated operator access. Seeing a lawful base enum is insufficient: assert that the expected raw report is accessible and the relevant authorized action is enabled. Exercise the action on separately registered witnesses if destructive disposition would disturb continuing ordering observations.

## Failure-first tests

Add tests that fail for the specific missing property, independently of an already-RED overall verdict:

1. Missing one onset, replacing an active-open report with a probe, missing a run, missing realized cause, negative/nonfinite latency, or incomplete raw rows prevents GREEN.
2. A report whose U1 never succeeded cannot earn onset credit; healthy traffic on another report cannot substitute.
3. A native refusal sent over real HTTP/SSE retains `stop_reason: refusal`, reaches refusal cause, and produces the required reporter/emergency and triage-priority result on non-tripwire text. A mock `Abstained` earns no wire credit.
4. An actual 503 is transport degradation and does not invent a safety refusal; a raised seam exception cannot earn HTTP-shape credit.
5. Active-open reports produce zero server requests; an expired window or admitted probe invalidates their mode classification.
6. Concurrent admissions during a live probe lease admit one probe. A failed result re-stamps OPEN; subsequent early admissions fail. After actual stale-lease expiry, recovery can admit a new probe.
7. Receipt-to-actionable observation includes delayed pickup and detail/render transport. Database landing before five seconds with operator actionability after five seconds fails.
8. Priority inversion involving a later ordinary/native-refusal card is detected; same-tier tie order stays deterministic; LEP remains correctly floored before conclusion.
9. Retain C’s tests for one sample, lease refusal, one handoff, tail exception visibility, completed fast-pass result, pickup-only organs and beat marking.
10. Observer death, server death, worker death, network-shaper failure, resource-pin mismatch and cleanup exception preserve a partial record and cannot yield GREEN.
11. Controlled process death before landing, after landing and while holding a probe preserves durable receipts, honest missing seals and lawful recovery.
12. Stop during pickup, during a held card and during a live tail stays bounded; restart cannot silently duplicate a pass or erase an obligation.

## Stale ephemeral worker, stop and recovery

C improves stop handling but does not make daemon tails durable. At `worker.py:947–959` it expressly says a cut tail can lose remaining step rows, its conclusion and unsealed spend accounting; a held half-open token survives until its lease is reclaimable.

The successor runner should:

- Assign a unique run/resource identity and own only those newly created resources.
- Retain liveness and deadline watchdogs for every child and observer.
- On unexpected death, stop new counted submissions, record the incomplete state and snapshot durable receipts/leases before cleanup.
- Restart the same test application against its retained test database for explicit recovery witnesses, preserving original `D`.
- Demonstrate recovery of `received`, abandoned `understanding`, landed unfinished tails and stale probe ownership separately.
- Distinguish live worker ownership from a stale session; do not “recover” a lease merely by launching another worker.
- Preserve logs and pending-request facts before bounded cleanup. Parent-death monitoring alone is insufficient.

A restarted strand’s fresh pass clock does not reset its original AC5 latency. C intentionally arms `understanding` at pass start (`worker.py:676–717, :759–761`), potentially delaying younger received cards. Preserve the historical behavior and tests, but measure and disclose that exposure rather than count restart as a fresh receipt.

Do not broaden this investigation into a new spend-reservation redesign. Retain and expose the existing unsealed-tail accounting limitation; external paid calls remain outside this grant.

## Comparison with historical evidence

R reports a combined scratch tree with all three frozen components, 600 older timed observations and worst observed maximum **4.631174 seconds**. It also reports:

- Old allocation and transport-refusal meaning.
- Interval-zero worker.
- API/worker/generator/observer unpinned.
- DB-only resource pins.
- Application-level network emulation.
- Direct queue reads.
- Sleep during one run’s untimed preparation/warm-up.
- No measured shipped cadence, burst or production probe-queue qualification.

Those are claims retained in the historical report, not reverified by this investigation. I did not inspect its old temporary outputs or resources.

Preserve the old baseline as a labeled compatibility diagnostic. Compare the same old diagnostic on the reconciled successor to detect accidental regressions in loss, scheduling slope, receipt deadline and LEP ordering. Then present the new 260-report qualification separately. Differences in provider path, observation, profile and resource scope prevent an honest direct performance-equivalence claim.

The old combined result also cannot attribute the ordering improvement separately to C and O; R:177–179 explicitly says that attribution was not established.

## Acceptance gate and remaining decisions

A passing claim requires all of the following together:

- Exact reviewed source/configuration and frozen meaningful fixture manifest.
- Three complete runs, **260 reports each**, graded on the worst complete run.
- Every individual’s conservative `Q − D ≤ 5.0 seconds`.
- Mandatory onset/open statistics separately, supporting families separately, p95 and maximum both reported.
- Verified direct wire shape for every required exposure.
- Zero loss and zero priority inversion throughout relevant observation.
- Pinned whole-app box, separate generator, warm-up, scale preload and verified one-bar profile.
- Complete raw denominators, failures, retries, metadata and artifact integrity.
- Independent checker who built none of the change, plus the applicable green oracle.

A smoke test or diagnostic is useful evidence and cannot discharge those qualification requirements.

**No genuine missing founder decision was established within this read-only scope.** The distribution choice is settled. The remaining tasks are fixture construction, source reconciliation, instrumentation and verification. If actual measurements reveal that the product cannot satisfy admitted conditions without changing a ruled behavior, report the exact conflict then; do not anticipate that conflict as a new permission gate now.

**Recorded stop:** investigation complete; implementation, runtime qualification and any acceptance claim remain unperformed.
