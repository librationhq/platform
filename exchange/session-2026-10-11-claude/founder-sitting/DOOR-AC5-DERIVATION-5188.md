# Private parent save — independent worker5188 report, verbatim.

T0, off-cliff, report-only. I recommend the **260-submission proposal**, subject to an explicit founder ruling on what earns failure-shape credit. Its arithmetic and separation of evidence are sound. Neither proposal presently establishes literal compliance with the adopted distribution clause, and neither earns AC-5 acceptance.

The registered brief, reviewed report, candidate extraction, MAIN tip and standard pins matched the supplied values. I used read-only static inspection. No files were written, product runtime or network used, or subagents spawned. The protected lane originals were not opened. The candidate extraction was read as a candidate, without authenticating its source.

Aliases below are those in the brief. `MERGED` means MAIN/exchange/MERGED_FLOORS_PROPOSAL.md; `ARCH` means MAIN/ARCHITECTURE.md.

**1. P1 — The distribution interpretation remains a founder decision.**

MERGED:57 adopts “200 runs” in the two modes, with the five failure shapes “distributed across both modes.” MERGED’s measurement law 7 permits exceeding minima, but additional tests do not automatically satisfy a distribution obligation attached to another denominator.

The report correctly exposes the physical conflict:

- An actively OPEN breaker denies provider admission.
- A half-open re-trip requires admission after the open interval expires.
- `is_open == true` covers both conditions in the durable implementation and cannot distinguish them.

Consequently, a direct half-open provider failure cannot occupy an active-open submission while preserving that submission’s stated semantics. The proposed later probe belongs to a separate report or a scenario containing multiple reports.

R156 requires independently checked derivation followed by founder ratification before building against a draft. R259 does not supply the missing interpretation. The report preserves this hold correctly. The founder’s decision should expressly settle the adopted phrase “distributed across both modes,” rather than merely approve running extra tests.

**2. The counts are correct as allocations; semantic independence remains unproved.**

| Proposal | Mandatory onset | Mandatory active-open | Additional submissions | Total per complete run |
|---|---:|---:|---:|---:|
| Direct witnesses | 100 | 100 | 20 refusal + 20 HTTP 5xx + 20 half-open | **260** |
| Scenario coverage | 20 mixed-refusal + 20 mixed-5xx + 60 silence | 80 open-only + 20 followed by later probes | 20 later probe reports | **220** |

The direct proposal supplies shape exposures of 100 silence/onset, 100 active-open, 20 refusal, 20 HTTP 5xx and 20 half-open. These counts overlap the mode axis and must not be added as disjoint parts of the mandatory 200.

The public sealed column supplies **20 × five shapes**. The adopted column does not independently repeat a minimum of twenty per shape. Retaining twenty is a conservative proposed allocation, as the report says; presenting it as a separately explicit adopted minimum would overstate the record.

MERGED’s measurement law 3 also requires semantically independent fixtures: IDs, paraphrases and reseeds alone do not establish 100 or twenty distinct cases. The report defines families and counts, rather than a completed individual fixture enumeration. That remaining construction must demonstrate the meaningful variation before counted compliance.

Across three complete runs, the first proposal yields **780 timed observations = 600 mandatory-mode observations + 180 supporting observations**. The second yields **660 = 600 + 60**. Repeating fixtures three times does not triple their number of distinct semantic fixtures.

**3. P1 — Preserve the refusal expectation despite the current production mapping gap.**

ARCH §5.1a(iii) requires a genuine provider `stop_reason: refusal` on non-tripwire text to route toward the emergency screen: reporter-facing emergency guidance and tripwire-first triage priority. This does **not** make every operation described as a “refusal” an emergency signal. TCP refusal, HTTP 503, schema rejection and local authorization refusal are different facts.

The report’s distinction is correct, but its production-readiness implications need one explicit addition:

- MAIN/packages/spine/understand/provider.py `_assemble` reads text and usage from `message_delta` but does not preserve `delta.stop_reason`.
- `make_anthropic_call` consequently turns an empty safety-refusal answer into empty text.
- MAIN/packages/spine/understand/runs.py `parse_response` then produces `invalid_output`, rather than the floor’s genuine-refusal cause.

The `pre_output_refusal` frames in MAIN/packages/spine/tests/test_client.py demonstrate a protocol shape. They do not establish its complete production semantic route.

Therefore the fixture must assert the **floor-required refusal and emergency-directed outcome**, and remain failing if the current production path loses that cause. An injected `Abstained(cause="refusal")` can test downstream handling, but cannot replace the wire-to-queue witness.

The same caution applies to the compact proposal’s refusal companion: its constructibility at a seam is not evidence that the real provider adapter currently carries the required refusal semantics.

**4. The timing and environment requirements are preserved correctly.**

The report’s `Q − D` measurement is faithful to H/exchange/FLOOR-ENUMERATIONS.md:43:

- `D`: durable intake receipt.
- `Q`: first independently observed moment the raw report is visible and actionable to the authorized operator.

Worker scheduling, earlier queued work, transport and necessary rendering belong inside that interval. The pipeline’s 4.5-second deadline starts at pass execution; it cannot substitute for the durable-receipt clock. MAIN/packages/spine/worker.py’s synchronous pending-card loop and thirty-second default beat make that distinction material.

A database landing event is corroborating evidence, not a complete operator-facing timing witness. Every required report must meet **≤5.0 seconds**; p95 cannot hide an individual failure. Supporting reports must not dilute mandatory-mode statistics.

The report also retains the complete measurement law: three runs, worst complete run graded, pinned small-box CPU/memory, separate load generator, warm-up and scale preload. The one-bar profile remains **400 kbps each direction, 400 ms RTT and 1% packet loss**. Shaping only the provider socket would not establish the operator-facing profile.

**5. Half-open evidence needs explicit window and lease boundaries.**

MAIN/packages/spine/understand/health_store.py supports the report’s distinction and transactional probe admission. A valid direct witness should show:

1. A genuinely OPEN durable history under the production provider key.
2. Actual expiry of its open interval.
3. A single admitted probe while its lease is live.
4. The failed probe’s real result and resulting OPEN restamp.
5. Denied competing admissions and denied admission before the new open interval expires.

“Exactly one probe” is scoped to a live lease; stale-lease reclamation deliberately permits another admission after lease expiry. A fabricated old OPEN flag or a manually injected failure result would not prove the full transition.

**Recommendation and remaining hold.**

Choose the **260-submission direct proposal**. It gives every shape its own attributable report, durable receipt and timing observation, while keeping the 100 onset and 100 active-open measurements intact. The 220-submission alternative is defensible only if the founder explicitly accepts scenario-level shape credit, mixed-fault attribution and the absence of direct half-open latency evidence within the original 200.

The ratification should state that the additional sixty direct specimens satisfy the five-shape coverage obligation alongside the mandatory two-mode 200, resolving the adopted distribution wording. Until that ruling, individual fixture derivation and the complete execution evidence exist, the result is a **checked engineering proposal with an unresolved contract interpretation**, not a ratified enumeration or measured acceptance.
