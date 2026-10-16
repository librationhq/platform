# Private parent save — worker5186 report, verbatim.

T0, off-cliff, report-only engineering preparation. The supplied MAIN tip, brief digest, candidate digest and standard pins matched. No edits, product runtime, network, protected-source access or subagents were used. This report proposes fixture semantics; it claims neither source authenticity, ratification nor acceptance.

Aliases: `MAIN`, `H` and `WORK` are the brief’s aliases; `ENUM` is H/exchange/FLOOR-ENUMERATIONS.md; `MERGED` is MAIN/exchange/MERGED_FLOORS_PROPOSAL.md; `ARCH` is MAIN/ARCHITECTURE.md. R156 still requires independent checking and founder ratification before implementation against these derived lists.

**The 100 onset submissions and 100 actively open submissions can be specified exactly. A disjoint allocation of all five directly encountered failure shapes inside those 200 submissions cannot be derived honestly.** Half-open re-trip requires admission of a probe; an actively open breaker correctly denies that admission. A later probe can establish the transition, but cannot become the earlier report’s timed failure shape.

### What the present controls actually mean

| Control | Public implementation and consequence |
|---|---|
| Durable provider breaker | MAIN/packages/spine/understand/health_store.py, `DbProviderHealth`. Production readers and writers use the routed provider key. An isolated per-card in-memory breaker cannot establish the production open-mode condition. |
| Active OPEN | `opened_at` is set and its age is below `open_seconds`. `admit()` returns `(False, False)`; no provider request should leave. |
| Probe-eligible OPEN record | `opened_at` remains set after the open window. `is_open` still returns true, but `admit()` may return `(True, True)`. Describing this as active-open steady state would hide a material distinction. |
| Half-open probe | Exactly one admission spends the transactional probe token. A failed probe records its real result and re-stamps `opened_at`; competitors must remain refused. |
| Current breaker controls | MAIN/packages/spine/understand/pipeline.py, `BREAKER`: window 10, minimum samples 4, error-rate threshold 0.5, open interval 30 seconds, latency threshold 20,000 milliseconds, probe lease 120 seconds. Several are explicitly provisional in the code. These are fixture controls, not newly ratified numbers. |
| Three separate clocks | Current `BUDGETS`: card landing 4.5 seconds, first progress 6 seconds, hard timeout 30 seconds. The 4.5-second clock starts at pipeline-pass start, not durable intake. |
| Genuine blackhole | MAIN/packages/spine/tests/test_client.py `_Server("silent")` accepts the request and sends no response; the client’s watchdog bounds the wait. A closed port is a connection failure, not this shape. |
| Healthy-to-blackhole control | MAIN/packages/spine/tests/test_pipeline.py, `test_AC5s_TRANSITION_SHAPE_is_UNDER_the_floor_since_D135`: successful healthy U1 followed by silent later steps. This establishes a usable control pattern, not the required 100-report result. |
| Genuine model refusal | HTTP 200 with provider protocol `stop_reason: refusal`, as in `test_client.py`’s `pre_output_refusal` frames. It is distinct from TCP refusal and HTTP errors. |
| Genuine HTTP 5xx | The wire must actually return an HTTP 5xx response; `client.stream_call` raises `ProviderHTTPError`. An in-stream overload error is useful additional coverage, but must retain its distinct protocol identity. |
| Operator landing | `_land_the_card` changes the card to `triage_review` and stages its landing event in one transaction. This alone does not prove that the raw report is visible and actionable through the operator’s real queue. |
| Production scheduling | MAIN/packages/spine/worker.py processes pending cards synchronously and defaults to a 30-second interval. A test that starts timing only when it directly calls the pipeline omits possible worker wait and preceding-card delay. |

ARCH §5.1, MERGED AC-5 and ENUM AC-5 establish the obligation; existing test descriptions do not replace it. Some historical docstrings still describe earlier budgets. The current constants and executed branches above are the relevant controls.

### Measurement semantics for every proposed row

Let:

- `D` be the durable intake receipt’s commit moment.
- `P` be the actual pipeline-pass start.
- `B` be the actual provider blackhole activation.
- `Q` be the first independently observed operator response in which the report’s raw content is visible **and the authorized operator can act on it**.

The counted interval is **`Q − D`**, including worker scheduling, queue wait, processing, operator-read transport and rendering needed for actionability. Neither `Q − P`, time since the observer started, nor eventual pipeline-return time substitutes for it.

Observe the real operator surface under the degraded profile. A database state poll can corroborate landing, but cannot establish the complete operator-facing interval. Use an independent observer and a documented common timing reference or an honest conservative bound; retain observation uncertainty.

For onset, establish healthy provider responses and a CLOSED durable breaker **before** `B`. For the stronger transition fixture, the counted report itself receives a valid healthy U1 response before the provider blackholes its subsequent requests. Keep those subsequent requests silent until their real watchdog termination. Record `B`, actual dispatched calls and response/progress timestamps.

For active-open steady state, keep `opened_at` recent enough that the open window cannot expire during the counted report’s relevant admissions. Record each admission and prove zero provider calls for that report. Do not seed an aged OPEN record and silently call its admitted half-open request “open steady.”

### Recommended exact candidate: retain the mandatory 200, add separate direct shape witnesses

This is the clearest proposal because each failure receives direct evidence without combining unrelated faults on one report. It needs an explicit R156 interpretation/ratification: the 200-report denominator remains the two mandatory modes; additional shape legs are reported separately.

| Fixture family and allocation | Initial breaker state | Actual blackhole onset | Timed durable submission | Provider-fault timeline | Permitted later probe | Shape directly witnessed | Exact interval and expected result |
|---|---|---|---|---|---|---|---|
| **O001–O100: 100 mandatory onset reports** | CLOSED, with demonstrated healthy provider history under the same durable provider key | After healthy precondition; for the counted report, after its healthy U1 completes and before its later requests receive any answer | `Dᵢ`, before its healthy U1 and before `Bᵢ` | Healthy U1; then subsequent actual requests receive no response/progress until watchdog abort. No instant exception stands in for silence. | Only after the counted interval and pending-call outcomes are retained; such probes are supporting and uncounted in the mandatory 200 | Genuine healthy-to-blackhole transition and extreme latency/silence | `Qᵢ − Dᵢ ≤ 5.0 s`; raw actionable triage despite outstanding provider calls; every report retained; priority preserved |
| **S001–S100: 100 mandatory active-open reports** | Durable OPEN, open-window age explicitly below its expiry throughout relevant admission | Outage established before `Dᵢ`; it is deliberately **not** a new onset measurement | `Dᵢ` while active-open | No provider call for this report; U1 admission denied; report degrades to actionable raw triage | Only after `Qᵢ` and genuine open-window expiry; never credited as this report’s direct provider fault | Open-breaker steady degradation | `Qᵢ − Dᵢ ≤ 5.0 s`; zero provider calls for the counted report; no loss or priority inversion |
| **F001–F020: 20 additional refusal reports** | CLOSED; lawful provider availability established | **None claimed** | Its own `Dⱼ`, outside the mandatory 200 | Counted request receives genuine HTTP 200/provider `stop_reason: refusal`; do not label TCP refusal or HTTP 503 as model refusal | No recovery probe needed for shape credit | Model refusal, including the required emergency-directed result on non-tripwire text | Its own `Qⱼ − Dⱼ ≤ 5.0 s`; raw actionable report, honest refusal cause and correct emergency/priority consequences |
| **E001–E020: 20 additional HTTP 5xx reports** | CLOSED; lawful provider availability established | **None claimed** | Its own `Dⱼ`, outside the mandatory 200 | Actual request receives a recorded HTTP 503 response; preserve status at the wire witness and the resulting transport-error treatment | Any recovery probe is separate support | HTTP 5xx | Its own `Qⱼ − Dⱼ ≤ 5.0 s`; honest transport failure, actionable raw report; no invented safety-refusal inference |
| **H001–H020: 20 additional half-open probe reports** | Previously OPEN; genuine open-window expiry reached; no live probe lease; classify explicitly as **probe-eligible**, not active-open steady | Continuing fault predates this report; no new onset claimed | Its own `Dⱼ`, outside the mandatory 200 | Exactly one permitted probe reaches the still-failing provider and fails; real health recording re-stamps OPEN; competing admissions remain denied | This report is the permitted probe. A subsequent admission checks re-trip and must be denied before the new open window expires | Half-open re-trip | Its own `Qⱼ − Dⱼ ≤ 5.0 s`, plus separately timed probe-result/re-trip evidence; no duplicate probe and no stranded lease |

Arithmetic per complete run:

- **Mandatory AC-5 mode denominator: 100 onset + 100 active-open = 200 reports.**
- **Additional direct shape denominator: 20 refusal + 20 HTTP 5xx + 20 half-open = 60 reports.**
- **Actual timed submissions: 260**, reported as that split.
- The extra 60 never become replacement onset/open reports or inflate “200/200.”
- Direct shape exposure totals overlap the mode classification: extreme latency 100, active-open 100, refusal 20, HTTP 5xx 20, half-open re-trip 20. These are **not five disjoint portions of the 200**.

The twenty additional specimens per shape retain the earlier sealed-column allocation’s depth without asserting that the merged column independently ratified that precise allocation.

Apply the ≤5-second individual promise to all 260 proposed reports. Report the mandatory 200’s maximum and p95 independently, with onset/open splits; report the additional legs separately. Do not allow a faster supporting family to dilute the mandatory distribution.

### Second option: a more compact scenario allocation

If independently checked and explicitly ratified as **scenario-level shape coverage**, this uses 200 mandatory timed reports plus 20 supporting probe reports:

| Mandatory scenarios | Count | Direct timed report timeline | Shape evidence |
|---|---:|---|---|
| A: onset with refusal companion | 20 | Healthy U1; actual blackhole on U2; genuine provider refusal on an already admitted sibling step | The original report directly encounters both silence and refusal. It is not called a refusal-only blackhole. |
| B: onset with HTTP 5xx companion | 20 | Healthy U1; actual blackhole on U2; actual HTTP 503 on an already admitted sibling step | The original report directly encounters both silence and HTTP 5xx. |
| C: onset with silence only | 60 | Healthy U1 followed by real blackhole across subsequent admitted steps | Direct extreme-latency/onset coverage |
| D: active-open only | 80 | Actual active-open report; no provider request | Direct open-breaker coverage |
| E: active-open, followed later by re-trip | 20 | Actual active-open report; no provider request during its counted interval | After its interval and genuine window expiry, a **separate supporting report** spends the probe and demonstrates re-trip |

Mandatory arithmetic: **20 + 20 + 60 = 100 onset; 80 + 20 = 100 active-open; total 200**. E’s twenty supporting probe reports are additional submissions, giving **220 actual submissions**.

This option is technically constructible from the current DAG and call seam, but its evidentiary limits must survive ratification:

- A/B require a rendezvous proving sibling calls were admitted before an early failure could open the shared breaker. Otherwise a skipped sibling is not an exercised fault.
- All A/B reports contain a real silent call; the refusal/503 is a concurrent companion, never a relabeled blackhole.
- The required first-failure measurement remains the original `Q − D`.
- E’s original timed reports witness active-open behavior only. The later probes witness half-open re-trip **at scenario level**. They provide no direct half-open latency evidence for the original reports.
- Do not publish “20 timed half-open cases inside the 200.” That would be false.
- Mixed faults make causality and emergency-priority expectations more complex. I recommend the first option for clearer evidence.

### The precise remaining contract interpretation

The conflict is not whether the implementation can exercise all five shapes. It can. It is **what unit earns shape credit**.

If every shape must be the direct condition of a timed submission among exactly the mandatory 200:

1. All 100 onset submissions must begin CLOSED and retain genuine healthy-to-blackhole timing.
2. All 100 active-open steady submissions must be denied provider admission.
3. Half-open re-trip requires provider admission after the open window.
4. Therefore a direct half-open probe cannot honestly occupy either required group without changing that group’s meaning.

A boolean `is_open == true` does not resolve this: the durable implementation deliberately returns true both during active-open refusal and during probe eligibility.

The two options above preserve every required onset/open measurement. The founder’s ratification must explicitly choose either separately counted direct supporting legs, or scenario-level coverage with its narrower claims. That interpretation cannot be supplied by engineering preference or by R259.

### Assertions that must remain mandatory

- Run the complete declared allocation three times on the Phase-1 pinned small box, with the separate load generator, warm-up, scale preload, CPU/memory pins and degraded network profile retained. Grade the worst complete run; disclose incomplete or invalid runs rather than replacing failures.
- Preserve the one-bar profile: 400 kbps down/up, 400 ms RTT, 1% packet loss. Record where shaping applies; shaping only the provider socket does not establish the operator-facing profile.
- Record `D`, `P`, `B` where applicable, `Q`, actual health state/window age, admission results, wire request/response facts, probe ownership, pending-call resolution and final disposition.
- Do not reset the timing clock at worker pickup. The current 30-second default beat and synchronous preceding work are relevant test conditions, not excluded overhead.
- Assert zero loss by reconciling every durable receipt with its accessible raw report and continuing obligation. Missing actionability is red even if a landing event exists.
- Exercise tripwire, low-confidence-language and ordinary reports in deliberately adverse arrival order, with same-tier ties checked separately. Observe ordering when reports first become actionable, throughout outstanding-call resolution, and after provider recovery. Final queue ordering alone can miss an earlier inversion.
- Preserve the distinction between refusal priority and transport-outage priority. HTTP 503 does not imply alarming report content.
- Preserve actual causes and timings. A skipped call has no provider latency. A later enrichment does not reset or erase the original landing measurement.
- Register supporting probes separately; retain all failed specimens and raw denominators. No supporting probe replaces an onset measurement.
- Existing unit witnesses and this report earn no AC-5 acceptance.

**Recommended next action:** an independent checker reviews the two-axis semantics and the first option’s explicit denominator interpretation; the resulting checked proposal goes to the founder under R156. Build and counted acceptance remain unearned.
