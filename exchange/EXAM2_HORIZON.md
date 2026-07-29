# EXAM2 — The Horizon

**Question.** Does the architecture remain truthful and useful if model inference becomes orders of magnitude cheaper, model quality continues to improve, capable agents operate for days, multimodal generation becomes ordinary, and private local execution becomes widely available?

**Evidence posture.** This is a scenario examination, not a forecast asserted as fact. The direction is nevertheless visible: the [2026 Stanford AI Index technical-performance chapter](https://hai.stanford.edu/ai-index/2026-ai-index-report/technical-performance) reports rapid benchmark saturation, converging frontier performance, and large agent gains alongside persistent jagged failures; [METR’s task-horizon research](https://metr.org/blog/2025-03-19-measuring-ai-ability-to-complete-long-tasks/) reports a multi-year exponential increase in the length of tasks frontier agents can complete, while stating important external-validity limits. The findings below ask which present seams survive if that direction continues.

## Findings

### H-1 — P1 — The trust boundary has no representation for bounded agent delegation

**Claim.** The architecture safely contains today’s tool-less U1–U8 calls, but it has no typed object through which a future long-horizon agent could investigate an issue without receiving either no useful authority or dangerously broad authority.

**Evidence.** `ARCHITECTURE.md` §5.1 defines each U-step as one structured-output call. Section 7.4 relies on those calls being tool-less so hostile report content can produce only claims. That is a strong present control, but it leaves no `agent_work_order` concept carrying purpose, allowed resources, tool permissions, read/write boundary, action budget, deadline, approval checkpoints, revocation, or completion proof. METR’s observed task-horizon trend is not proof that campus agents will become reliable, but it is enough to make the missing authority seam a concrete architecture question rather than science fiction.

**Falsifiable consequence.** Ask a future model to investigate a fictional recurring elevator issue by reading a bounded set of CMMS records, comparing graph releases, and drafting a verification plan. The current contract either reduces the work to disconnected one-shot U-calls or grants a tool-bearing process credentials outside the three-plane firewall. Adding tools directly to U-steps makes a report-borne prompt injection materially closer to the action plane.

**Horizon-safe seam.** Define—but do not activate—a sealed delegation object: purpose; tenant and card; permitted tools and resource selectors; maximum reads, writes, spend, and elapsed time; forbidden effects; approval/commit points; model/executor identity; revocation epoch; append-only tool trace; and typed terminal result. External effects remain unreachable except through the existing action plane.

### H-2 — P2 — “One call per step” encodes inference scarcity into the semantic contract

**Claim.** A fixed single-model call at every U-stage prevents the runtime from spending abundant future inference where epistemic risk warrants independent disagreement, verification, or adaptive depth.

**Evidence.** `ARCHITECTURE.md` §5.1 specifies one pinned-model structured-output call for each of U1–U8. The offline cross-model check and upgrade replay protect model selection, but runtime high-stakes decisions still receive one model lineage’s answer and one confidence value. Stanford’s 2026 report shows both frontier convergence and persistent jaggedness: stronger average performance does not make failures uniform or self-reported confidence dependable.

**Falsifiable consequence.** Make inference one hundred times cheaper and supply three independently trained models. A subtle fictional multilingual emergency or person-implicating classification still receives one correlated opinion because the stage contract has no legal representation for disagreement, verifier votes, or adaptive escalation.

**Horizon-safe seam.** Replace the single-call semantic requirement with a versioned inference policy whose current value may remain `single`. Permit `single`, `independent_ensemble`, `generate_then_verify`, and `abstain_to_human` under explicit latency, cost, diversity, and risk envelopes. Record every constituent run and the deterministic aggregation rule; never let a majority vote cross a human-approval boundary.

### H-3 — P2 — Model identity is recorded, but execution locality and capability are not policy inputs

**Claim.** The package can replace a model version, but it cannot yet express a mixed future in which some stages run on-device, some in a campus-controlled environment, and others through a cloud provider under different data and reliability rules.

**Evidence.** D-004 and D-015 deliberately choose an Anthropic-primary, no-hot-abstraction launch and define the provider data flow honestly. `ai_runs` records model identity/version, prompt, output, and confidence. It does not name execution locality, residency boundary, model artifact/digest, capability profile, attestation, provider-retention class, or whether input left the controlled device. Apple’s current [Foundation Models documentation](https://developer.apple.com/documentation/FoundationModels) already exposes on-device, private-cloud, and custom-provider execution under one application framework; this is evidence that locality diversity is becoming ordinary, not that Apple is the required solution.

**Falsifiable consequence.** Move only U3’s fictional location resolution to a local campus model while leaving U6 in the selected cloud service. The run can name both models, but shield flow, DPA applicability, deletion proof, breaker behavior, and eval eligibility cannot be computed from the present metadata without provider-specific branches scattered through policy code.

**Horizon-safe seam.** Make a model-capability manifest and execution-boundary class first-class inputs to policy. Preserve the current provider as the sole launch implementation; the seam is for governance and evidence, not a premature universal adapter.

### H-4 — P1 — The media threat model handles hostile files, not synthetic evidence provenance

**Claim.** A perfectly safe file containing convincingly generated or materially altered evidence enters the same epistemic path as native capture because provenance is not represented.

**Evidence.** `ARCHITECTURE.md` §5.0 and §7.4 govern scanning, quarantine, type/size restrictions, EXIF handling, operator exposure, and typed vision input. Those controls address malware, location leakage, unlawful content, and prompt-boundary risk. They do not preserve or validate origin/edit credentials, distinguish native capture from generated media, or represent an unknown provenance state. The [C2PA Content Credentials specification](https://spec.c2pa.org/specifications/specifications/2.2/specs/C2PA_Specification.html) supplies one interoperable provenance signal and explicitly avoids declaring whether content is true; that distinction fits the platform’s “reports are signals” posture.

**Falsifiable consequence.** Submit two byte-safe fictional images, one native and one generated to depict the same condition. After EXIF processing, both can become indistinguishable evidence inputs. An operator or future vision model can therefore overweight a synthetic asset without the proof record preserving available origin and edit signals.

**Horizon-safe seam.** Preserve and validate available content credentials before transformation; record source, signer/trust state, edit lineage, validation errors, and `provenance_absent` as typed signals. Absence or invalidity must never be treated as proof of fabrication or used to exclude a reporter. Provenance informs corroboration and is sealed with the evidence path.

### H-5 — P2 — The issue-origin model is report-centric and cannot represent lawful proactive signals

**Claim.** The platform can react deeply to a report but cannot originate an issue candidate from permitted, non-person-directed institutional signals without inventing a reporter or bypassing the report proof path.

**Evidence.** The canonical loop begins with `report.received`; U1–U8, card creation, shielding, and emergency behavior are all report-shaped. The campus graph and CMMS projection make future synthesis of aggregate work-order recurrence, environmental telemetry, policy-document changes, or repeated condition patterns technically plausible. The architecture correctly keeps perception pointed at people as a missing capability, but it does not distinguish prohibited person surveillance from lawful condition-level detection.

**Falsifiable consequence.** A fictional building emits repeated allowed water-sensor alarms and associated work orders while no person files a report. A model may identify the pattern, but no canonical `signal` or `issue_candidate` type can carry source lineage, consent/purpose, confidence, corroboration status, and an explicit prohibition on direct reach.

**Horizon-safe seam.** Introduce a non-person `signal → issue_candidate → human-ratified card` origin path. Every connector must be purpose-approved and conditions-only; candidates cannot notify, discipline, locate, or alter graph truth. The founder’s perception gate remains binding for any source or inference pointed at people.

### H-6 — P1 — The institutional graph has facts but no quarantined hypothesis layer

**Claim.** Future models that generate counterfactuals, inferred dependencies, or predicted failure paths will either lose that work or contaminate the deterministic graph with unratified claims.

**Evidence.** `ARCHITECTURE.md` §6.2–§6.4 gives graph facts bitemporal validity, release discipline, and deterministic reach consequences. U3 may propose ranked matches but cannot guess an entity. No parallel namespace is defined for hypotheses or simulated edges that must never affect criteria until ratified. More capable world models make this boundary more important, not less.

**Falsifiable consequence.** Let a future model infer that a fictional accessible route is probably blocked during construction. If written as an ordinary graph edge, deterministic criteria may notify or exclude people based on conjecture; if kept only in an `ai_runs` blob, it cannot be compared, challenged, promoted, or disproven as a first-class claim.

**Horizon-safe seam.** Add an epistemic class to graph-shaped assertions: at minimum `asserted_fact`, `derived_fact`, and `hypothesis`, with provenance, method/model, confidence, expiry, disconfirming evidence, and promotion authority. Only a validated graph release containing eligible fact classes may drive reach.

### H-7 — P2 — A finite replay corpus will saturate before the safety problem does

**Claim.** Permanent golden cases are necessary regression evidence, but increasingly capable and benchmark-aware models can pass the fixed set while failing semantically equivalent or newly composed cases.

**Evidence.** D-005, D-018, and D-024 make every discovered miss permanent and replay the corpus on changes. That is sound regression practice. Stanford’s 2026 technical-performance review reports rapid benchmark saturation and substantial invalid-item rates in widely used evaluations. The package does not yet specify metamorphic properties, hidden holdouts, contamination canaries, generated composition tests, or coverage growth tied to graph/taxonomy releases.

**Falsifiable consequence.** Train or tune a model against the committed fictional cases, then alter language, ordering, irrelevant detail, locale, and graph-release timing without changing the expected invariant. The replay gate can remain green while the semantic behavior changes.

**Horizon-safe seam.** Keep the permanent corpus and add invariant-based generation: paraphrase and translation equivalence, irrelevant-detail stability, monotonicity where defined, permutation tests, state-machine composition, hidden temporal holdouts, and human-reviewed adversarial generation by a different model family. Generated cases become ordinary permanent fixtures when they expose a miss.

### H-8 — P2 — Abundant inference makes human-readable provenance, not compute, the limiting resource

**Claim.** Recording every model call is sufficient at nine calls per card; it becomes unusable when ensembles, simulations, and long-running agents produce hundreds or thousands of subordinate runs.

**Evidence.** `ARCHITECTURE.md` §5.1 and §6.7 record an `ai_runs` row for each call, while approval requires evidence-bearing human review. The proof design can seal arbitrary events, but it does not define a hierarchical run graph, committed summaries, selective disclosure, or a review budget that preserves the exact path while showing a human the decisive evidence. Cheap inference increases the risk that the platform substitutes machine volume for discernment.

**Falsifiable consequence.** Run a fictional 500-branch investigation. Showing every run makes timely approval impossible; showing only a model-authored summary makes the approval depend on unverified omitted reasoning; dropping subordinate runs breaks reproducibility and challenge.

**Horizon-safe seam.** Represent model work as a content-addressed run DAG with typed inputs, claims, tool events, verifier results, and deterministic parent commitments. Approval views should disclose decisive paths, disagreements, uncertainty, and omissions, while allowing drill-down to sealed leaves. Human attention and maximum evidence volume belong in the same capacity model as operator touches.

### H-9 — P1 — A proof meant to outlive the company lacks explicit cryptographic agility

**Claim.** Canonical bytes, dual timestamps, WORM storage, and an open verifier preserve evidence only if hash and signature algorithms can be identified, rotated, and re-anchored without rewriting history.

**Evidence.** `ARCHITECTURE.md` §5.7 pins RFC 8785 canonicalization, RFC 3161 timestamping, external anchors, and a checkpoint-signing key, but it does not specify per-artifact algorithm identifiers, accepted suites, deprecation state, cross-signing, or an append-only migration ceremony. NIST has finalized post-quantum signature standards and [urges administrators to begin transition](https://www.nist.gov/news-events/news/2024/08/nist-releases-first-3-finalized-post-quantum-encryption-standards), noting that integration takes time. The finding does not predict a quantum break date; ordinary algorithm deprecation already requires the same seam.

**Falsifiable consequence.** Implement the open verifier with one implicit hash and signature suite, then retire that suite. Either old evidence becomes unverifiable under the new policy, verification silently keeps accepting a deprecated primitive forever, or the chain must be rewritten and its original identity changes.

**Horizon-safe seam.** Put algorithm and parameter identifiers in every commitment and verifier result; define an append-only cross-sign/re-anchor ceremony, trust-policy version, deprecation state, and multi-suite verification fixtures. Old bytes remain untouched while new stronger commitments attest to their preserved lineage.

### H-10 — P2 — The continuity plan preserves a manual path but leaves future offline intelligence uncomposable

**Claim.** The platform correctly refuses to depend on AI or network availability, yet it has no signed offline intake envelope through which future on-device assistance could improve an outage without becoming a competing source of truth.

**Evidence.** `ARCHITECTURE.md` §8 keeps manual phone/coordinator paths and provider-side queues during database degradation. That is the right minimum. On-device language and image models are already exposed in mainstream platform APIs, as Apple’s documentation demonstrates, but the current design has no offline sequence identity, local shielding rule, device trust statement, encrypted queue, replay/merge contract, or “assistance unavailable” equivalence.

**Falsifiable consequence.** During a fictional campus-network outage, a device locally structures and translates a report. On reconnection, the system cannot prove which bytes the reporter supplied, which were generated locally, whether emergency guidance was current, or how duplicate online/manual submissions should merge.

**Horizon-safe seam.** Specify an optional, dormant offline envelope: immutable reporter bytes; separately typed local derivations; policy/template version; device and model attestation when available; encryption and expiry; monotonic local sequence; idempotent server receipt; duplicate-linking; and a UI that remains fully usable when no model is present.

## WITHSTOOD

- **HW-1 — Named-human accountability is not an overfit to weak models.** Better prediction does not acquire moral standing, institutional authority, or the duty to answer an appeal. The named human at sends and adverse effects remains a durable principle.
- **HW-2 — Models produce claims, not facts.** Stronger models make claims more useful; they do not erase provenance, uncertainty, conflict, or the need to distinguish an observation from a verdict.
- **HW-3 — Deterministic reach criteria.** Model-assisted interpretation followed by deterministic, versioned audience computation remains superior to opaque end-to-end recipient selection even if average model accuracy becomes exceptional.
- **HW-4 — The three-plane firewall.** Separating hostile-content interpretation from external action becomes more important as models gain tool competence.
- **HW-5 — The model-free emergency floor.** A reliable future model is still a network, provider, configuration, and supply-chain dependency. The affirmative control, standing emergency line, and deterministic floor remain necessary.
- **HW-6 — Append-only proof and open verification.** Generative abundance makes authentic history more valuable. H-8 and H-9 extend the mechanics; they do not challenge the proof commitment.
- **HW-7 — Bitemporal institutional truth.** More capable reasoning benefits from a graph that can answer what was believed and effective at a past moment. H-6 protects that strength from hypotheses.
- **HW-8 — Manual continuity.** Local intelligence may improve an outage, but no future-model bet justifies decommissioning the campus’s human path.
- **HW-9 — The anti-surveillance gate.** Cheap perception creates pressure to observe people continuously. Treating person-directed perception as an absent capability behind a founder gate is a future-facing restraint, not present-day timidity.
- **HW-10 — Runged authority.** Capability gains are not deployment evidence. Shadow, measured crossings, explicit revocation, and bounded authority remain the right progression.

## Staked verdict

The architecture does not fundamentally overfit to weak models: its deepest choices—human accountability, deterministic reach, typed claims, proof, degradation, and restraint—become more valuable as models improve. It does, however, overfit to **small numbers of short, cloud-hosted, one-shot calls**. The missing future seams are bounded delegation, adaptive inference, execution-locality policy, synthetic-media provenance, non-report signals, quarantined hypotheses, non-saturating evaluation, reviewable run hierarchies, cryptographic agility, and offline reconciliation. My stake is to preserve the current launch implementation while making these concepts representable before schemas harden. If the seams remain absent, future capability will arrive as privileged exceptions and parallel data paths—the precise way a sound trust boundary is usually lost.
