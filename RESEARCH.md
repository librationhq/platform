# RESEARCH — the evidence base

*Method: every market claim carries its date; every load-bearing claim carries a
source (URL + publisher + accessed-date) or is marked **[assumption]**. Facts are
distinguished from vendor marketing. Questions are written before answers (criteria
before verdict). Prior paid evidence in the vault is pointed at, never re-purchased.
Findings land per stream below; verdicts land only in DECISIONS.md / FORKS.md.*

*Today's date anchor: research opened 2026-07-18. Model knowledge cutoffs mean every
ecosystem fact below must be verified against 2025–2026 primary sources, not memory.*

---

## S1 · The spine language

**Question decomposition (criteria before verdict):**
1. AI/LLM ecosystem gravity 2026: which languages do the SDKs, eval harnesses, and
   agent tooling treat as first-class? (Claude SDKs; eval tools; observability.)
2. Claude Agent SDK / Anthropic SDK feature parity: Python vs TypeScript — versions,
   release cadence, gaps, dated.
3. Async + reliability story per candidate: maturity of structured concurrency,
   typed validation (pydantic vs zod lineage), durable-execution SDK support.
4. Correctness under audit obligations: static typing depth, schema-first
   development, property-testing ecosystems.
5. Operational maturity: deployment, observability, hiring pool, agent-written code
   quality (which languages do coding agents produce most reliably — any 2025–2026
   evidence).
6. Ten-year support posture: governance, LTS reality, ecosystem risk.
7. Rust honestly: where its guarantees would matter in THIS system (proof-log
   sealing? criteria engine?) vs. the campus-scale truth (hundreds of reports/day,
   not millions/sec); AI-SDK ecosystem state.
8. The honest hybrid shapes: (a) one language everywhere; (b) Python spine + TS
   surfaces; (c) TS everywhere + Python for evals/ML edges; costs of each seam.

**Findings:** *(pending — agent E dispatched 2026-07-18)*

---

## S2 · The AI runtime

**Question decomposition:**
1. Model strategy: current Claude 5 family capabilities/pricing (dated); pinning
   discipline (E7.3) vs provider default drift; multi-provider abstraction — what it
   buys, what honesty it costs; degraded-mode posture when the primary is down
   (defer behavior to S7, capability facts here).
2. Agent framework, judged against OUR shape — a policy state machine with AI
   stages inside it, not a free-running loop: Claude Agent SDK vs LangGraph vs
   OpenAI Agents SDK vs Pydantic-AI vs thin-client + own orchestration. Feature
   truth via Context7/primary docs, dated versions.
3. Orchestration at runtime: where does the *durable* loop live — a workflow engine
   (Temporal, Restate, Inngest, DBOS) vs Postgres-native state machine we own; audit
   affinity of each (history = proof?); operational weight for a tiny team; SDK
   maturity per language (feeds S1).
4. Structured outputs (E7.4): current best practice for schema-validated model
   output + refusal-below-threshold; tool-use vs JSON-schema modes; failure rates.
5. The eval harness: replay-past-cases as regression suite from day one — Braintrust
   vs LangSmith vs promptfoo vs inspect-ai vs build-on-own-proof-log; golden-set
   mechanics; CI wiring; cost of each.
6. Cost per report at scale: token-count model per loop stage (understand,
   duplicate-check, packet draft, impact estimate, guidance draft) × current prices;
   escalation-tier mix; monthly cost at 100/1k/10k reports.
7. Prompt-injection posture for model stages that read hostile reports (E5.2
   three-plane firewall is settled; what runtime enforcement exists in 2026
   frameworks — verify claims, not marketing).

**Findings:** *(pending — agent E dispatched 2026-07-18)*

---

## S3 · Memory — the hard problem

**Definition first (drafting in ARCHITECTURE.md §Memory; owned by the main mind,
not delegated):** Libration's memory is institutional, typed, auditable — NOT chat
recall: (a) the Decision Graph — compiled, versioned, ratified configuration +
topology; (b) the institutional world-model (people/roles/spaces/assets/systems);
(c) episodic incident memory (cards + proof log, replayable); (d) learned normals —
typed, versioned baselines, accumulating from pilot #1 week one; (e) temporal
validity — bitemporal: what was true when vs when we learned it ("what did the
system know at 2:14?"); (f) explainable recall — every remembered fact attributable
in the reasoned record; (g) per-institution isolation, absolute; (h) FERPA-grade
retention clocks per class.

**Survey decomposition (against OUR shape, not the chatbot shape):**
1. Current state (July 2026, dated): Mem0 · Zep/Graphiti · Letta · LangMem ·
   Cognee · Supermemory — data model, tenancy, provenance/attribution, temporal
   support, license, maturity, production evidence.
2. Graph substrates: dedicated graph DB (Neo4j, Apache AGE) vs relational graph
   (Postgres + recursive CTEs) at campus scale (thousands of nodes, not billions).
3. Bitemporal patterns on Postgres: proven approaches, extensions, cost.
4. Vector recall for similar-incident retrieval: pgvector state 2026 vs external
   stores; when a separate vector DB earns itself.
5. Buy/build/hybrid framings with reversal costs: what would we regret, when, and
   what would migration cost at 1/10/100 institutions.

**Findings:** *(pending — agent A dispatched 2026-07-18)*

---

## S4 · The integration surface

**Prior paid evidence:** vault `2_Strategy/6_Competitor_CMMS.md` (CMMS AI/product
posture, measured 2026-07-14) · `4_Competitor_RapidSOS.md` (emergency-side
geometry) · adapter reference pair locked (AiM + Asset Essentials). This stream
researches *integration mechanics*, not competitive posture.

**Question decomposition:**
1. CMMS integration mechanics, per system (AssetWorks AiM · Brightly Asset
   Essentials/SchoolDude lineage · TMA WebTMA · ServiceNow): API surface (REST/SOAP),
   auth model, webhook/event support vs polling reality, sandbox/partner-program
   access, rate limits, work-order object shape, attachment support, status-sync
   patterns. Dated, from vendor docs.
2. Higher-ed identity reality: InCommon/Shibboleth SAML vs OIDC adoption 2026;
   Entra ID prevalence; SCIM support reality; what a vendor must implement to SSO
   at most campuses.
3. "Affected people computable": where residence, registration, schedule, and
   role data actually live — Ellucian Banner/Ethos APIs, PeopleSoft Campus
   Solutions, Workday Student (2026 state); LMS (Canvas) as schedule source;
   typical integration patterns (API vs SFTP batch), data freshness, FERPA
   posture per source.
4. Intake paths engineering: inbound campus email (parsing, DMARC/authentication,
   provider options), operator console, member surface, coordinator relay, outage
   page — normalization target = one report schema (ARCHITECTURE).
5. BMS/BACnet for Perception's later rung: BACnet/SC state, Niagara/Metasys/Desigo
   integration reality, read-only condition access without new hardware — landscape
   note only (build is gated).
6. Mass-notification coexistence: Rave/Everbridge/Omnilert/Alertus integration
   openness (APIs?) for the §11 handoff *if* a pilot demands digital handoff;
   otherwise the direct-channel handoff design (posture locked, mechanics here).

**Findings:** *(pending — agent B dispatched 2026-07-18)*

---

## S5 · Reach and the criteria engine

**Question decomposition:**
1. SMS 2026 reality: 10DLC registration/vetting/throughput/cost vs toll-free vs
   short code for institutional continuity traffic; provider comparison (Twilio,
   Telnyx, Bandwidth) — deliverability features, DLR semantics, price, dated.
2. TCPA/consent posture for campus continuity texts: how universities lawfully
   text today (emergency exemptions vs informational consent); what consent we
   must capture at member onboarding. (Legal facts → S6 agent cross-checks.)
3. Per-channel delivery-state truth (the three honest states, *measured*):
   - SMS: submitted → carrier DLR (what "delivered" actually means, per carrier
     honesty) → read = only via link-tap/reply. What is knowable, what is not.
   - Push (APNs/FCM 2026): delivery receipts, background delivery, read = app open
     signal quality.
   - Email: SMTP accepted, bounce classes; opens unreliable (Apple MPP inflation)
     → what we may honestly claim.
   - Voice: answered/machine-detected semantics.
   - In-app: real read receipts.
   Output: the honest state-mapping table per channel for ARCHITECTURE.
4. Email sending posture: campus-blessed subdomain vs own domain; DMARC/DKIM/SPF
   2026 requirements (Google/Yahoo bulk-sender rules); provider options.
5. Digital signage integration landscape (Carousel, Rise Vision, Appspace): API
   reality — later-rung note.
6. Criteria engine (design, owned here — research only for data-source truth):
   deterministic, versioned, recorded-at-send criteria over typed graph data;
   doubt resolves toward the plausibly exposed; recipient resolution is
   deterministic from the graph (AI may estimate radius, never membership).
   Research questions: typical SIS data freshness (registration churn), residence
   data accuracy, and how existing campus alerting targets (their failure modes).

**Findings:** *(pending — agent C dispatched 2026-07-18)*

---

## S6 · The trust fabric

**Question decomposition:**
1. Append-only that actually delivers: hash-chained Postgres append-only tables ·
   external anchoring (RFC 3161 TSA; transparency-log/Merkle patterns — Trillian,
   Rekor lineage) · immudb · cloud ledger services (verify AWS QLDB status — was
   deprecated; Azure confidential ledger state) · WORM object storage
   (S3 Object Lock) for sealed exports. What can an *institution* independently
   verify without us (Gate 4)?
2. Named-human approval as invariant: patterns for state-machine-enforced
   authorization (approval token required by type + DB constraint + action-plane
   gate); signing approvals (what key infrastructure is proportionate).
3. RBAC/ABAC for campus roles + per-tenant scoping; tenant isolation: Postgres RLS
   vs schema-per-tenant vs DB-per-tenant — operational truth at 1/10/100 tenants;
   single-tenant option cost; on-prem reality check for university buyers 2026.
4. FERPA: "school official" posture mechanics (already in vault
   `3_Data_Governance.md` — engineering implications only: audit logs of person-data
   access, retention clock enforcement, crypto-shredding patterns E10.3).
5. **Clery Act, exact bearing:** 34 CFR 668.46 emergency notification vs timely
   warning; where non-emergency continuity sits; how our guidance must be visually/
   verbally distinct from emergency alerts; the handoff duty (Data-Gov §5 ⚠);
   primary sources (the regulation, the current Clery handbook edition — dated).
6. Procurement assurance program: HECVAT (current version, process), SOC 2 Type II
   timing norms for edu SaaS, VPAT/WCAG 2.1 AA (an accessibility vendor failing
   its own VPAT is disqualifying — this is identity, E15.3), cyber insurance
   norms, DPA rider expectations.
7. Secrets/supply chain: current best practice fit for tiny team (cloud KMS,
   short-lived creds, dependency pinning + provenance — E9.4 made concrete).
8. **Threat-model seed (§18 stub → this repo):** hostile reporter · compromised
   insider · state-level coordinated deception · notification-channel hijack ·
   prompt injection via reports · model supply chain · exfiltration ·
   founder-account compromise — each mapped to a control/test/drill in
   ARCHITECTURE.
9. Cliff/tier ladder onto the build: name the crossings (first synthetic-only →
   first real institutional config → first real person-data → first real campus
   (shadow) → first real send → Perception build) and the gate each demands.

**Findings:** *(pending — agent D dispatched 2026-07-18)*

---

## S7 · 2:14 AM reliability

**Question decomposition:**
1. SLOs derived from promises (E13.1): time-to-understand, time-to-owner,
   time-to-guidance, stale-notice rate, unreached-high-need escalation latency —
   propose values (§18 stub) with rationale.
2. The degradation ladder, engineered: per-dependency failure design (model down/
   slow/wrong · channels down · DB degraded · whole-system down) — each with
   detection, behavior, operator visibility, proof-log recording. Degrade toward
   the human inbox, never toward silence.
3. Model-down mechanics: timeout budgets per AI stage; raw-report-to-operator
   fallback; queue semantics; recovery replay.
4. Multi-AZ/DR posture proportionate to a pilot-stage system; backup-restore
   drills (E11.2); provider SLA truth (dated).
5. Observability: OpenTelemetry-first; alert inventory mapped to harms (E13.2),
   not CPU; page-worthy list.
6. On-call honesty for founder+agents: what support commitment can be truthfully
   made at pilot stage; status page; degraded-mode member experience.

**Findings:** *(pending — main mind + spot research)*

---

## S8 · The build path

**Question decomposition:**
1. Walking skeleton definition: one ADA/access-outage report through all eight
   steps honestly, on the synthetic campus — exact scope (which intake, which
   channel, which approvals) and explicit non-goals.
2. Phase ladder with acceptance criteria: skeleton → hardened core → integration
   round (SSO, CMMS) → shadow pilot (E12.2 — shadow-first is canon) → limited
   live → expand. Machine-checkable criteria per phase.
3. Design-partner campus requirements: what pilot #1 needs from us (HECVAT answers,
   DPA, named-human map, handoff channel config, exit path) — feeds from S6.
4. Team reality: founder + agent workforce (constitution §19-ready); what the
   factory must provide (S13) for the build to run at campaign cadence.
5. Perception sequencing: schema headroom now (baselines typed/versioned from
   week one), build gated on founder-judged wedge-proof; Judge-Agent charter
   trigger named before any person-judging feature.

**Findings:** *(pending — synthesis after S1–S7, S10–S13)*

---

## S10 · Product surfaces & experience

**Question decomposition:**
1. Surfaces inventory from the Goal + demo: operator console (queue, evidence-
   bearing approvals E7.7, corrections, proof reports) · member surface (report in
   ~30s, photo/video/audio, guidance receipt, declared dependencies, own-record
   access E10.6) · coordinator relay · outage page · manager views.
2. Member reach posture: PWA vs native (APNs push for PWA 2026 state — verify) vs
   wrapper (Capacitor/Expo); what "guidance lands on a dying phone, one bar,
   screen reader on" (E15.3) demands of the stack.
3. Operator console stack: framework truth 2026 (React/Next state, alternatives),
   fit with Libration Design System (`~/Work/Libration Design System` — reuse per
   founder law), SSR/realtime needs.
4. WCAG 2.1 AA as build law: tooling that enforces in CI (axe-core lineage),
   VPAT production path (feeds S6.6).
5. The demo as behavioral spec: which demo surfaces graduate (approval ceremony,
   three-state delivery display, correction banners, refusal wall) — mapped to
   real-system equivalents in ARCHITECTURE.

**Findings:** *(pending)*

---

## S11 · Data platform & infrastructure baseline

**Question decomposition:**
1. Primary store: Postgres (assumed strong prior — verify against requirements
   from S3/S6: bitemporal, RLS, pgvector, event tables); managed options
   (RDS/Aurora, Cloud SQL, Neon, Supabase) — operational truth for tiny team,
   compliance posture (BAA-not-needed, FERPA-fine), cost.
2. Event/proof store shape: same Postgres vs separate append-only store; feeds
   S6.1 verdict.
3. Queue/workflow substrate: feeds from S2.3 (Temporal et al vs Postgres-native);
   if Postgres-native — SKIP LOCKED/LISTEN-NOTIFY patterns, proven libraries per
   language (dated).
4. Hosting: cloud provider fit (AWS/GCP/Azure) for edu-SaaS posture, US region,
   single-region + DR to start; IaC (Terraform/OpenTofu state 2026); environments
   (dev/synthetic/staging/prod) and their data rules (synthetic-only below prod).
5. Cost baseline: monthly infra at pilot scale — order of magnitude.

**Findings:** *(pending)*

---

## S12 · Decision-graph compilation

**Question decomposition:**
1. Input corpus reality: what documents campuses actually have (org charts, SLAs,
   space inventories, shop assignments, emergency plans, ADA transition plans) and
   in what formats.
2. Compilation pipeline design: AI-assisted ingestion against a reference campus
   ontology → typed draft graph → human ratification (campus + Libration) →
   versioned release; provenance per node/edge (which document, which page);
   drift detection when source docs change.
3. The reference ontology: what the demo fixtures already encode (campus, buildings,
   zones, assets, roles, recipient groups) → formalization path.
4. "Weeks not semesters" instrumentation: onboarding cost as a first-class metric
   (Business §6's stop-rule made measurable).
5. Graph versioning/release mechanics: baselines are typed versioned data, never
   silently self-updating (Goal §7) — release ceremony, rollback, diff visibility.

**Findings:** *(pending)*

---

## S13 · The development factory

**Question decomposition:**
1. Repo shape: monorepo vs poly for spine+surfaces+evals; build tooling truth per
   S1 language verdict.
2. The oracle: §22 materialization plan — GATES wiring (tests/typecheck/lint/build),
   GATE_CHECKS staging (notice invariants, judgment invariants, action-plane
   typing, floors, PII lint, exit drill) as surfaces appear; CI as required check.
3. The synthetic campus: graduate the demo's fictional institution into the
   platform's permanent fixture world + simulation harness (report generators,
   incident scenarios) feeding evals (S2.5) and the walking skeleton; PII-lint
   discipline inherited (fictional-only registers).
4. Agent workforce mechanics: campaign-readiness (§19) for the build phase —
   worktree/branch discipline, maker≠checker wiring, eval-gated merges; what the
   factory automates first.
5. Dependency register (E5.7/§18): first entries begin with the stack verdicts —
   the register's home and format in the platform repo.

**Findings:** *(pending)*
