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

**Findings (landed 2026-07-18; delegated deep researcher, condensed; verdict → D-003):**

- *Anthropic SDK parity is a wash:* Python `anthropic` 0.117.0 (2026-07-16) and
  TS `@anthropic-ai/sdk` 0.112.3 (2026-07-17) are Stainless-generated from one
  spec, tracking within days; both carry Tool Runner, `messages.parse()`
  (Pydantic / zodOutputFormat), batch, caching, token counting [high]. Python
  extra: MCP conversion helpers. Official SDKs: Py/TS/Java/Go/Ruby/C#/PHP —
  **no official Rust SDK**; community Rust Claude clients are stale (2024-era)
  or tiny; Rust's real 2026 role is the infra layer under Python/TS apps
  (pydantic-core, uv/ruff, tokenizers, Qdrant/Lance) [high/med].
- *Typing/validation:* Python 3.14.x stable (free-threaded build supported but
  optional, PEP 779 accepted 2025-06-16); pydantic 2.13.4 (Rust core), mypy 2.3,
  pyright 1.1.411. **TypeScript 7.0 (Go-native compiler) went GA 2026-07-08**
  (8–12× build speed), TS 6.0 the last JS-based line; zod 4.4.3 [high].
- *Node:* 24 Active LTS (EOL 2028-04), 26 Current → LTS Oct 2026, one-major/year
  from 27 [high].
- *Agent-written-code reliability:* SWE-bench Multilingual — Claude 3.7 +
  SWE-agent resolves 43% across 9 languages vs 63% Python-only under the same
  harness (~20-pt Python advantage); Multi-SWE-bench and SWE-PolyBench agree
  directionally; confound: Python-tuned harnesses; **no current-generation
  (2026-model) Python-vs-TS production-code study exists** [high for the gap
  itself]. Directional Python lean, weak signal.
- *Libration-internal coherence facts:* the constitution's §22 oracle machinery
  is Python; the surface layer (console/member app, Libration Design System, the
  demo) is TypeScript/React regardless — so "one language" is only reachable as
  TS-only, never Python-only; the real choice is TS-only vs Python-spine +
  TS-surfaces, with the seam manageable by schema-first contracts (JSON Schema
  from Pydantic → generated TS types).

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

**Findings (landed 2026-07-18; delegated deep researcher, condensed; verdicts →
D-004, D-005):**

*Models & pricing (platform.claude.com, accessed 2026-07-18) [high]:* Fable 5
$10/$50 per MTok (GA 2026-06-09; thinking always-on; **requires 30-day data
retention — no ZDR**) · Opus 4.8 $5/$25 (Anthropic's recommended default for
complex agentic work) · Sonnet 5 $3/$15 (intro $2/$10 through 2026-08-31) ·
Haiku 4.5 $1/$5 (**200k context; reliable cutoff Feb 2025** — EV-T-3; the 1M
context and Jan-2026 cutoffs apply to the Fable-5/Opus-4.8/Sonnet-5 tier) ·
1M context at standard rates on the 1M-tier models · **newest
tokenizer counts ~30% more tokens** for identical text vs Sonnet-4.6-era —
re-baseline with count_tokens, never multipliers · prompt caching: writes
1.25×/2×, **reads 0.1×** · **Batch API −50% input AND output** · knowledge
cutoffs Jan 2026.

*Structured outputs are SOLVED at the API layer [high]:* GA on all current
models — `output_config.format` JSON-schema mode and `strict: true` tool use
are **grammar-constrained at decode time** — Anthropic's actual wording:
"guarantee schema-compliant responses through constrained decoding," with the
docs' own enumerated exceptions (refusals, max_tokens truncation, enum casing)
(crucible EV-T-2: an earlier quoted sentence here was not the vendor's and is
retracted); SDK `messages.parse()` with Pydantic/zod; residual failure surface
= `stop_reason: refusal` (structured `stop_details` on Opus 4.7+/Fable 5) and
`max_tokens` truncation; schema limits (no recursion, no min/max, enums of
primitives, ≤20 strict tools); grammar compile cached 24h. **Abstention must be
made representable in the schema** (unknown/cannot_determine members + confidence
fields) or constrained decoding will force a schema-valid guess — this is the
E7.4 "I don't know is honored" mechanism, concretely.

*Agent frameworks vs our shape [high facts, labeled assessment]:* for AI stages
inside an auditable DB-backed policy state machine, **every full framework
introduces a second source of truth** (LangGraph checkpoints, Mastra workflow
storage, AI SDK 7 WorkflowAgent store, OpenAI Agents sessions — each persists
framework-shaped state parallel to the policy DB). Non-imposing options: plain
Anthropic SDK orchestrated by our own machine; Pydantic-AI (typed call layer
delegating durability to Temporal/DBOS/Prefect/Restate — co-maintained
integrations); DBOS (durable state = rows in OUR Postgres). **Claude Agent SDK
= the Claude Code harness as a library** (near-daily 0.x releases; the TS
package under Anthropic's Commercial ToS while the Python repo is MIT and
self-classified Alpha — EV-T-5; no stability commitment found either way) — right for the dev factory, wrong
imposition for fixed product stages.

*Durable execution [high]:* Temporal — deepest replay, heaviest self-host,
Cloud history retention ≤90 days (audit horizon = your own export; $100+/mo);
Restate BSL 1.1; Inngest SSPL→Apache-future; **DBOS (MIT, library-only,
Py 2.27.0/TS 4.22): workflow state as rows in your own Postgres — structurally
closest to "orchestration truth in the audit DB", but 2023-era track record**.
Boring tier all actively maintained mid-2026: Python **procrastinate 3.9.0** /
**pgqueuer 1.2.0**; Node pg-boss/graphile-worker; Go river — queues/retries/
scheduling atop Postgres, state-machine semantics left to your schema (which is
where an audit-first design wants them).

*Eval harnesses [high]:* **Inspect (UK AISI, MIT, inspect-ai 0.3.248)** —
datasets/solvers/scorers, sandboxing, CI-native, institutional provenance ·
promptfoo (MIT, CI config-file runner) · Langfuse (MIT core self-host, v3.221)
· Braintrust ($0/$249+, hybrid at enterprise; trace→eval-case productized) ·
LangSmith (usage-priced). Replay-production-cases-as-regression is productized
but independent case studies are thin — vendor-authored literature dominates
[med]. Build-thin (cases in own Postgres + CI runner) has thin published prior
art but small marginal cost **given our episodic store IS a replayable log**
[med].

*Cost-per-report inputs [high]:* Anthropic's own anchor: ~3,700 tokens per
support-ticket conversation ≈ **$37 per 10,000 tickets on Haiku 4.5**;
tool-use system overhead 290–804 tok; 10kB page ≈ 2,500 tok. (Cost model
computed in D-004 from these inputs.)

*Open gaps carried:* no current-generation language-reliability benchmark; no
independent token-histogram studies; DBOS decade-scale evidence absent;
Anthropic 0.x Agent-SDK stability posture unpublished.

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

**Findings (landed 2026-07-18; gathered by delegated deep researcher, condensed by
the accountable mind — load-bearing claims retained with sources; verdict → D-002):**

*Survey verdict: the six products cluster into three shapes, none of which is our
shape.* Chat-recall engines (Mem0, Supermemory, LangMem) structurally lack a typed
ratified config graph, bitemporality, and audit-grade per-fact attribution. Agent
runtimes (Letta) answer context management, not institutional knowledge. Graph-memory
engines (Zep/Graphiti, Cognee) are nearest — but their graphs are **LLM-extracted
and accreted from text**, the inverse of our "compiled from campus documents,
human-ratified, versioned as configuration" requirement. No surveyed product has a
ratification workflow, typed versioned baselines, per-data-class retention clocks,
or sub-application tenant isolation (uniformly `group_id`/tag namespacing). FERPA
appears in **none** of the six products' public compliance surfaces (HIPAA is that
market's frame). No verified deployment as an institutional audit-obligated system
of record was found anywhere in the set.

- **Mem0** — v3 OSS (Apache-2.0, 61.1k★) *removed graph-store support entirely*
  (migration doc: docs.mem0.ai/migration/oss-v2-to-v3, accessed 2026-07-18);
  hosted graph is untyped co-occurrence; "temporal reasoning" is retrieval-time
  marketing, no valid-vs-system time (absence finding, med). SOC 2 Type 1. Born
  chatbot-shaped; moving *away* from graphs. [high]
- **Zep/Graphiti** — the one **genuine bitemporal** implementation found: four
  timestamps per edge (`valid_at`/`invalid_at` + `created_at`/`expired_at`),
  invalidation-not-deletion, point-in-time queries (arxiv.org/html/2501.13956v1;
  help.getzep.com/facts, accessed 2026-07-18) [high]. Typed Pydantic
  entity/edge ontologies with edge-type maps [high]. Episode-level provenance
  [high]. BUT: extracted-not-ratified graph; namespacing is app-level; **Zep
  Community Edition is dead** (self-host = Graphiti library + Neo4j 5.26/FalkorDB
  ops, or enterprise BYOC) [high]. → **Reference design, not a dependency.**
- **Letta** (MemGPT lineage, Apache-2.0, 23.9k★, Postgres/pgvector-backed
  self-host) — agent-runtime shape; no typed graph, no bitemporal, no fact
  provenance. Largest structural distance of the six. [high]
- **LangMem** (MIT, 1.6k★, pre-1.0, PyPI 0.0.30 of 2025-10-27) — a toolkit of
  extraction primitives over LangGraph stores; everything we need would still be
  built by us. [high]
- **Cognee** (Apache-2.0, 28.2k★, v1.4.0 2026-07-17, **all-Postgres default**
  incl. pgvector; $7.5M seed 2026-02) — closest posture to institutional infra;
  typed nodes/edges + ontologies; but single-timeline temporal **by its own docs**
  (docs.cognee.ai/guides/time-awareness), no ratification workflow, app-level
  tenancy, no SOC 2; vendor-claimed Bayer + University of Wyoming, unverified
  independently. [high facts / med maturity]
- **Supermemory** ($3M pre-seed scale, OSS server v0.0.5 of 2026-07-10) —
  dev-tool recall shape; fails the institutional requirements structurally;
  smallest-vendor risk of the set. [high]

*Substrate findings:*
- **Postgres 18** (released 2025-09-25) carries **native SQL:2011 valid-time
  integrity**: `PRIMARY KEY/UNIQUE … WITHOUT OVERLAPS`, `FOREIGN KEY … PERIOD`
  (postgresql.org/about/news/postgresql-18-released-3142, accessed 2026-07-18)
  [high]. **No system-versioned tables in core** — system-time is our own
  append-only layer; reference mechanism: pg_bitemporal's two-range +
  gist-exclusion pattern (63★, thin docs — pattern source, not a dependency)
  [high facts / med production-readiness]. No independent large-production
  bitemporal-on-Postgres case study surfaced [low as production evidence].
- **XTDB v2** (MPL-2.0, stable 2025-06-12) — bitemporal-by-default SQL engine;
  the "buy the bitemporal engine" alternative; costs: a second young engine,
  partial PG wire compat, whole-DB bitemporality where we need it per-table. [high]
- **Neo4j** — GPLv3 CE with enterprise-gated features; AuraDB $65/GB/mo pro tier;
  a second stateful JVM system three orders of magnitude above our node count
  [high pricing / med CE-limits — flagged for re-verification if ever relied on].
  **Apache AGE** healthy (v1.7.0 for PG18, 2026-01-21) — available later on the
  same Postgres if traversal complexity ever demands openCypher [high].
- **pgvector 0.8.5** (22.2k★): HNSW + IVFFlat, iterative index scans, halfvec;
  uncontested at tens-of-thousands of embeddings per tenant — every documented
  limitation activates orders of magnitude above our scale; the memory vendors
  themselves default to it (Letta, Cognee, Supermemory) [high]. Dedicated stores
  hold a p99 edge only at millions+ vectors / high QPS — not our requirement [med].

*Unknowns carried:* Neo4j CE current feature limits unverified live; Zep Cloud
physical tenancy undocumented; Cognee edu deployments vendor-narrated; Mem0
platform internals closed; SEO pollution heavy in this market (low-grade sources
excluded or corroborated).

*As-of 2026-07-19 (crucible wave-7 evidence lane; W8A-6's anchor):* every
load-bearing landscape claim above was re-verified LIVE — 21/21 confirmed,
zero wrong-at-date, zero unlocatable; three immaterial supersessions
recorded ledger-side (Graphiti gained Kuzu as a third self-host backend;
Letta's active development moved to a successor repo; Mem0's SOC-2 Type II
audit in progress), each reinforcing this survey's characterizations. The
formal unverified presumption D-025.4 carried is LIFTED (D-035; GROUNDWORK
§9 W7-E). Neo4j CE limits and pricing were confirmed in the same pass; Zep
Cloud tenancy remains undocumented, as stated.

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

**Findings (landed 2026-07-18; delegated deep researcher, condensed; verdicts →
integration doctrine with ARCHITECTURE §9):**

*CMMS — API-writable, event-deaf (the load-bearing pattern):* all four targets
expose REST work-order create/read/update; **none offers public outbound
webhooks** — sync model is **push-to-create, poll-to-track** [high].
- **AssetWorks AiM**: REST/JSON API suite (work orders, assets, service
  requests; 160+ asset fields); bearer token from named-user auth (no OAuth2);
  rate limits instance-configurable; deep docs behind AssetWorks Community
  login; campus docs (UConn) behind SSO; read path branded AiM IQ REST; current
  line v12.x; big public-university footprint (SUNY, UW-Madison, Texas State…)
  [high, with EAM-vs-AiM API-suite identity flagged med].
- **Brightly Asset Essentials**: public REST docs (v1/v2 `/workorders`,
  `/searches`, paginated), **API-user username/password → token** auth; "currently
  no rate limits"; help domain now redirects to Siemens
  (help.assetmanagement.siemens.com); legacy dudesolutions.com base URL; prod
  third-party connectors exist (CivicPlus SeeClickFix creates WOs) [high].
  SchoolDude/MaintenanceDirect legacy line: still operational, **no public API**
  [high].
- **TMA WebTMA 7**: "Platform API" (REST, Swagger) — **licensed Integration
  Suite feature**; named-user "Platform API role" bearer auth; KB 403s to
  non-customers (docs access itself is the moat); ships StarRez + Workday +
  Esri connectors (StarRez = housing signal) [med-high].
- **ServiceNow (Zurich line)**: Table API + OAuth2 (the only real OAuth2 in the
  set); rate limits in-instance configurable; **no native external webhooks** —
  outbound = campus-built Business Rules + RESTMessageV2; facilities lives in
  Workplace Service Delivery (`sn_wsd_core`, WSD API; FSM `wm_order` when
  installed); free PDIs; Store listing historically $5k/yr Technology Partner fee — **restructured
2026-01-20** (streamlined membership, Registered/Select/Premier/Elite tiers +
free Access Tier; EV-R-4 — stale at original access date, corrected) [med].

*Higher-ed SSO 2026:* InCommon 1,000+ orgs / 6,300+ SPs; **legacy metadata
aggregate retired 2025-01-20 — MDQ per-entity resolution now mandatory**;
vendor path = Sponsored Partner ($700 + $2,500/yr <$10M revenue tier; sponsor
letter from a member campus) [high]. **SAML2 is the federation substrate; OIDC
via OpenID Federation 1.0 is pilot-stage** (spec final vote Feb 2026; eduGAIN
12-mo pilot since 2025-07) — production OIDC is bilateral (Entra/Okta) [high].
Entra drift is real: Microsoft publishes a dedicated multilateral-federation
architecture series because **Entra cannot natively join InCommon** (preferred
fix: Cirrus Bridge); NC State is migrating Shibboleth→Entra (announced 2025-05; applications
transitioning gradually through summer 2026; **no announced end date for
Shibboleth** — phrasing matched to source, EV-R-5) [high].
SCIM is NOT a higher-ed norm — R&E provisioning runs midPoint/Grouper/COmanage
+ SIS batch feeds [med]. Vendor floor: SAML2 SP with MDQ + InCommon membership
+ REFEDS attribute categories + bilateral Entra/Okta SAML/OIDC [assessment].

*"Who is affected" sources:* **Ellucian Ethos** is the keyed front door — EEDM
resources cover exactly our need (`persons`, `sections`, `section-registrations`,
`instructional-events` w/ room+building, `housing-assignments` v16, `buildings`,
`rooms`); auth = per-app API key → 5-min JWT; **pub/sub change-notifications
consumed by polling** (≤1,000 msgs/call) = near-real-time without webhooks;
requires the campus to own Ethos + issue a key [high]. **PeopleSoft CS** = no
vendor-hosted REST; per-campus Integration Broker services (real-time once
built; Coursedog pattern documented) [high]. **Workday Student**: 85 live customers; 140+ customers representing 190
institutions (figures matched to the 2025-10-15 PR by the crucible, EV-R-3);
docs behind Community login [high].
**Canvas** = the one open door: public Enrollments/Sections/Courses APIs,
institution-issued OAuth2 developer keys, FERPA-gated by the campus; roster
freshness = whatever the SIS feed gives it [high]. Real-time vs nightly-SFTP
split: pattern menu documented, **distribution unpublished** — plan for both
[high/low].

*Inbound email intake (commodity):* Postmark (Pro $16.50/mo tier includes
inbound, parsed-JSON webhook) · SendGrid Inbound Parse (MX → multipart webhook,
30MB cap) · AWS SES receipt rules (S3/SNS/Lambda, ~$0.09/1k chunks) · Cloudflare
Email Workers (25MiB, DMARC-gated replies) [high]. Outlook enforcement live
since 2025-05-05 (SPF+DKIM+DMARC or SMTP 550 5.7.15) [high].

*Mass-notification handoff openness spectrum:* **Everbridge** most open (public
OAuth2 REST, documented throttling, self-serve credentials) > **Omnilert**
(public API v2, x-api-key scenario triggers, 1 rps) > **Alertus** (real
SOAP/REST + inbound CAP 1.1/1.2, docs customer-gated) > **Rave** (no public
API; Motorola partner program only — NDA territory; the higher-ed leader)
[high]. CAP is the alerting lingua franca (also signage, §S5).

*BMS note (gated later rung):* all three majors now sell **software-only read
paths** — Niagara Data Service / marketplace REST modules, Metasys REST API
(ADS/ADX + license), Siemens Building X APIs (data sheet 2026-03-25); BACnet/SC
real but early (cert onboarding = field's #1 pain). No new hardware confirmed
as a licensing problem, not a hardware problem [high/med].

*Open items:* AiM exact WO schema + API licensing (partner access needed);
TMA Platform API depth (customer credentials); Brightly full Swagger (>10MB,
parse with tooling at build); Ethos partner-program terms; brand-of-record
(→S5); Rave partner terms.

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

**Findings (landed 2026-07-18; delegated deep researcher, condensed by the
accountable mind; per-channel truth table graduated into ARCHITECTURE §5.6):**

*SMS path reality (all fees TCR/carrier pass-throughs, accessed 2026-07-18):*
10DLC — brand registration $4 one-time typical ($4.50 is Twilio's specific
pass-through; EV-R-6), campaign $1.50–$10/mo standard tiers, DCA review
3–7 business days (plan 3–4 weeks), throughput by Trust Score (~25–225 MPS
mid-tier), carrier surcharges ~$0.0035–0.0045/msg (Bandwidth/Aerialink/Twilio
docs) [high]. **"Higher Education" is a STANDARD auto-approved 10DLC use case**, and
**"Account Notifications" is likewise standard** (Bandwidth use-case list,
bandwidth.com/support 10DLC campaign use cases, accessed 2026-07-18) — our
lanes; "Emergency services" is a specialty class that is explicitly not our
lane [high]. Toll-free verified: throughput provider-dependent (Twilio default 3 MPS,
raisable; ~20–25 MPS at other CSPs' verified tiers — EV-R-6), EIN required
for new verifications from 2026-01-01 [high]. Short codes: $500–1,000/mo lease,
8–16 weeks provisioning — the incumbents' choice (Rave ships on shared codes
67283/226787) [high]. Unregistered US long-code traffic is now hard-blocked;
CTIA Oct-2025 rules restrict shared link-shorteners (branded short domain
expected) [high].

*Consent posture (facts; counsel flags carried to S6):* FCC Blackboard/Edison
ruling (2016-08-04, fcc.gov primary): number-given-to-school = deemed consent
for messages "closely related to the educational mission"; true
health/safety situations ride the emergency exception; **routine notices are
expressly NOT emergencies** [high]. FCC 2025 revocation regime (eff.
2025-04-11): opt-out by any reasonable means, honored ≤10 business days;
"revoke-all" sub-rule waived to 2027-01-31 with repeal proposed [high].
One-to-one consent rule vacated (11th Cir. 2025-01-24) and repealed [high].
⚠ NEEDS COUNSEL: third-party-vendor standing under the school ruling; state
mini-TCPAs; quiet hours. Enrollment/orientation opt-in is the dominant campus
mechanism (Campus Safety 2023/24 surveys) [med-high].

*Per-channel honest-state ceilings (the load-bearing table → ARCHITECTURE §5.6):*
SMS "delivered" = carrier-asserted DLR, handset-level only "where available"
(Twilio Message resource, verbatim); **read never exists on SMS** — link-tap is
the only proxy and is polluted by prefetch/scanner ghost clicks (bot filtering +
branded domain required) [high]. APNs 200 = accepted by Apple's server ONLY
(Apple: no error "will tell you about the ultimate delivery"); device-confirmed
receipt requires our own Notification Service Extension instrumentation
(vendor-observed ~80% iOS confirm rates, OneSignal, vendor-reported) [high/med].
FCM: real-time delivery receipts gone; batch BigQuery delivery data, 48h lag
[high]. Web push (PWA): push-service accepted is the ceiling; iOS requires
home-screen install; RFC 8030 receipts unimplemented by mainstream services
[med-high]. Email: honest ceiling = "accepted by recipient's mail server" (SMTP
250 + bounce classes); opens structurally corrupted (Apple MPP ≈49% of opens,
Jan 2025 panel) [high/med]. Voice: answered + AMD (~94% vendor-claimed) + **DTMF
ack = the strongest affirmative confirmation any broadcast channel offers**
[med-high]. In-app inbox: **the only channel where confirmed-read is first-party
measurable end-to-end** [assessment, sound]. Providers: Twilio $0.0083/seg,
Telnyx $0.004/part, Bandwidth quote-based — DLR semantics differ (Bandwidth
documents device-level receipts on toll-free "ok") [high].

*Email sending 2026:* Google/Yahoo bulk rules (support.google.com/a/answer/81126):
SPF+DKIM+DMARC aligned, one-click unsubscribe, spam rate <0.10% target / 0.30%
hard ceiling [high]. Campus-blessed subdomain (NS or CNAME delegation) inherits
.edu trust and DMARC alignment — the documented on-behalf-of pattern (dmarcian)
[high].

*Signage:* CAP-over-HTTP is the de-facto trigger lingua franca (Carousel native
CAP; Rise Vision CAP from Singlewire/Alertus/Rave et al.) [high]. Broadcast
surface — no per-viewer state exists; "content displayed" is the ceiling.

*Campus-alerting failure evidence (grounds the differentiation):* Virginia Tech
2007 — ~2h to first vague email, max Clery fine, produced the 2008
emergency-notification duty [high]. MSU 2023 — 12–13 min alert delay because
**no one remained at the console** (every officer responded physically) — the
2:14 AM staffing truth in one incident [high]. MSU **2026-02-10** — erroneous "ACTIVE VIOLENCE" alert sent during a
monthly test (wrong button at the Security and Operations Center), retracted
in two minutes, days before the shooting's three-year anniversary (date and
cause corrected by the crucible, EV-R-2; msutoday.msu.edu 2026-02) [high]. Campus Safety 2024 survey: email
used for non-emergencies by 91%, practitioner-stated fatigue risk, only 7% run
a single system, 19% test annually-or-never [med-high]. **No incumbent publishes
measured per-channel reach; no peer-reviewed campus-alert delivery study found —
measured three-state honesty is unoccupied ground on the public record** [high
as absence finding].

*Open items:* per-carrier DLR fidelity needs empirical measurement at pilot;
brand-of-record question (vendor vs institution brand for 10DLC) needs CSP
confirmation — crucible lean recorded (RD4-7): ISV brand + per-campus
campaigns (DLR custody end-to-end, per-institution blast isolation, clean
Gate-4 offboarding), flippable per-campus where a strong existing registered
number exists; **RCS A2P (the one carrier channel with real read receipts)
deliberately deferred — dedicated evidence pass when reach layer is built**;
state mini-TCPAs → counsel list.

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

**Findings (landed 2026-07-18; delegated deep researcher, condensed; sealed-store
verdict → D-006; remaining verdicts with ARCHITECTURE §7):**

*FERPA (CFR text verified via Cornell LII mirror + govinfo):* school-official
exception = **34 CFR 99.31(a)(1)(i)(B)**: institutional function + **direct
control** + 99.33(a) redisclosure limits; institution must scope access to
legitimate educational interest (99.31(a)(1)(ii)) and name the criteria in its
annual notification (99.7) [high]. Written agreement not strictly required but
ED-recommended — the DPA is how "direct control" is evidenced [high].
Recordation (99.32) is the institution's duty and school-official disclosures
are **exempt** — our disclosure log is value-add above the floor [high].
**the five-year debarment at 34 CFR 99.67(e)** (pinpoint corrected by the
crucible, EV-R-1 — earlier text cited a nonexistent §99.33(e); the substance,
debarment for improper redisclosure under §99.33, stands) = the existential
vendor risk; engineer redisclosure discipline (incl. what exported audit
summaries reveal) [high]. FERPA has **no breach-notification duty** — state
statutes (all 50 + DC + territories) and contracts fill it [high]. Watch item:
**FERPA NPRM targeted Jan 2026** (RIN 1875-AA15 — "education record" definition
may move) [med-high].

*Clery (34 CFR 668.46, current guidance = the 13-page Clery Appendix, 2016
Handbook rescinded 2020):* emergency notification = 668.46(g): confirmed
significant emergency, **immediate threat, on campus**, institution initiates
"without delay"; timely warning = (e), Clery crimes, Clery geography; EN issued
→ TW not required for same circumstances; **annual documented test** (g)(6)
(description, date, time, announced?) [high]. **Nothing in regulation or
guidance addresses third-party systems — every duty sits with the institution**
[med, absence]. Liberty $14M (2024-03-05): failures-to-notify + documentation
gaps are what program reviews punish [high]. Clean-lane doctrine → ARCHITECTURE
§7: never resemble the EN/TW channel; hard-route emergency-like out and record
the redirect; emit records mapping to auditor vocabulary (who confirmed, who
decided, when initiated, what content); never produce artifacts mistakable for
the institution's official EN/TW record [assessment, sound].

*Procurement stack:* **HECVAT 4** (reported 2025-02-10; v4.1.5; 321 questions;
AI/ML domain 32 q; accessibility section aligned WCAG 2.1 AA); **Community
Broker Index retired 2025-07-31** — direct vendor↔institution exchange now;
HECVAT expected **regardless of SOC 2**; reviews often expire after 12 months
[med-high]. SOC 2 Type II: $25–80k all-in at our size, kickoff→report ≈6–9
months; pre-SOC2 acceptance = HECVAT + pen test + roadmap/bridge instruments
[med]. **VPAT 2.5Rev (Apr 2025)**, four editions; ACR against **WCAG 2.1 AA**
is the procurement floor (2.2 = differentiation) [high]. **DOJ Title II
deadlines EXTENDED by IFR 2026-04-20: ≥50k population → 2027-04-26; <50k →
2028-04-26** (state universities generally ride the state's population → earlier
date); parallel HHS 504 extension to 2027/2028 [high]. Universities are buying
WCAG 2.1 AA conformance NOW because procurement controls already changed
[med-high].

*State layer:* SOPIPA + copycats are K-12-only — don't over-comply [high]
— **WATCH (crucible, E2): CA AB 1159 would extend SOPIPA-style protections to
HIGHER ED with a private right of action; passed two Assembly committees
(2026-01); if enacted, this posture line flips materially. Also: the FERPA
NPRM slipped past its Jan-2026 target — the date is not to be relied on.**
Comprehensive state privacy laws: most exempt higher-ed/nonprofits BUT
**NJ lacks a FERPA data carve-out; DE/MN cover nonprofits; CA/OR/DE/MD include
higher-ed** — we can be a covered processor where the customer is exempt
[med-high]. **Colorado AI Act: delayed to 2027-01-01 AND substantially narrowed
(SB 26-189, signed 2026-05-14)**; **Texas TRAIGA effective 2026-01-01** —
government-entity AI-interaction disclosure duty may reach public universities
deploying us (flow-down question) [high]. Recording consent: ~11 all-party
states + edge cases (CT/MI/OR/VT); standard product pattern = disclosure at
intake + strictest-standard default + **log the disclosure event as metadata**
[med — counsel matrix from statutes before audio launches].

*Sealed-store technology (the "verify without trusting us" survey):*
- **AWS QLDB is dead** (end of support 2025-07-31; AWS migration path = Aurora
  + pgAudit and **cryptographic verifiability is lost** — rebuild at app layer)
  — the cautionary fact about single-vendor managed ledgers [high].
- **Layered pattern with real prior art:** hash-chained append-only Postgres
  (trigger-guarded, REVOKE UPDATE/DELETE, canonical serialization; PostgreSQL
  wiki + production write-ups) + **external anchoring**: RFC 3161 TSA
  (FreeTSA/DigiCert/Sectigo free servers; Sigstore runs an OSS TSA;
  operationally a cron POST) and/or **WORM object storage** (S3 Object Lock
  compliance mode: "can't be overwritten or deleted by any user, including the
  root user", Cohasset-assessed; GCS Bucket Lock irreversible retention)
  [high].
- **Stronger-independence path when institutions demand it:**
  transparency-log Merkle patterns are now general-purpose
  (**Trillian-Tessera GA**; Rekor v2 GA 2025 on Tessera; witness networks
  co-sign checkpoints against split-view) and **Azure Confidential Ledger**
  (CCF enclaves, per-transaction Merkle receipts third parties can verify)
  [high]. immudb: alive (v1.11.1, 2026-06-26) but **BUSL 1.1** — legal review
  before any use [high].

*Tenant isolation:* pooled Postgres + **RLS with the documented guardrails**
(FORCE ROW LEVEL SECURITY — owner bypass is the classic silent failure;
BYPASSRLS roles; SECURITY DEFINER functions evaluate owner policies — the
common cross-tenant leak; non-owner app role; pooling GUC discipline) is the
AWS-reference-architecture default; ~1–5% overhead practitioner-reported
[med-high]. Schema-per-tenant: catalog bloat + N-way migrations, ceiling ~low
hundreds of tenants; DB-per-tenant = strongest boundary, fleet-ops cost;
**mature shape = pooled default + dedicated-DB tier for regulated/flagship
tenants** — which is also exactly the HECVAT question shape ("do you offer
dedicated single-tenant?") [med-high]. On-prem: trend evidence says cloud is
acceptable (Gartner 75% cloud-managed by 2028; HECVAT folded its on-prem
workbook), but "single-tenant-cloud is usually enough" is UNEVIDENCED as a
survey fact — treat per-RFP [med/low].

*NEEDS COUNSEL (aggregated, pre-pilot workstream):* (1) school-official DPA
language (direct control, permitted uses, redisclosure, audit-export
recordation); (2) whether the proof log itself is an education record + §99.10
access mechanics through a vendor; (3) Clery-adjacency copy/UI review + state
campus-alert statutes; (4) emergency-redirect liability/duty-of-care; (5) DOJ
Title II / HHS 504 deadline classification per customer + accessibility
warranties; (6) recording-consent matrix from statutes + BIPA-adjacency;
(7) state comprehensive-privacy applicability as processor (NJ/DE/MN/CA/OR/MD);
(8) CO AI Act (2027) + TX TRAIGA (2026) coverage of routing/guidance decisions
+ disclosure flow-down; (9) breach-notification matrix + GLBA Safeguards
flow-down (Title IV); (10) immudb BUSL if ever considered + public-records
retention flow-downs; (11) **append-only-binds-the-customer clause
enforceability + lawful-order pathway design** (a sealed store still needs a
court-order door that never becomes a customer door) — extended by the fix
pass to include **legal-hold/preservation interplay** (D-014: holds pause
shred clocks; spoliation is the twin risk of unlawful retention);
(12) **CSAM reporting & preservation duties** (18 U.S.C. §2258A) for
user-uploaded media — reporting mechanics, preservation windows, and their
interaction with crypto-shredding and legal holds (sweep S3-13);
(13) **Title VI meaningful-access obligations** for recipient-facing guidance
language (limited-English-proficiency populations at federally-funded
institutions) — bears on F-002's ruling either way (sweep S3-7);
(14) **the direct-honor path's FERPA mechanics** (F-005: whether §99.10
own-record access through the vendor dissolves the redisclosure conflict;
the debarment exposure of option (a)) — *F-005 already cited "item 14"; the
crucible's W7A-3 found that citation pointing at a list that ended at (13) —
repaired here*;
(15) **litigation-readiness of the proof log itself** (BS-12: buyer-side
counsel's view of a record that binds its own customer; authentication and
hearsay posture, FRE 902(13)/(14) self-authentication via the shipped
verifier, discovery scope of `ai_runs`) — rides beside items 4 and 9, and
F-006's four faces bear on it.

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

**Findings:** discharged by design (main mind) into **D-013** + ARCHITECTURE
§5.8/§8 — 2026-07-18. Honest evidence note (sweep S1-4): the DR-posture facts
carried into §8.2 (RDS PITR 1–35-day retention, cross-region copy mechanics)
are standard product knowledge at **medium confidence, not re-verified by this
pass** — flagged for verification when the OpenTofu module is written at Build
Phase 1; provider SLA truth is likewise a build-time verification item.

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

**Findings:** discharged by synthesis (main mind) into **D-016** + GROUNDWORK
§6 (five phases, ACs 1–12, crossing gates incl. the E16.7 seats) — 2026-07-18.
No external research findings; the evidence base is D-002..D-015 + canon.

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

**Findings (landed 2026-07-18; delegated researcher, condensed; verdict → D-008):**
- *Surface stack facts:* React 19 (19.2.7, 2026-06-01) stable floor; Next.js 16
  (Turbopack default) = the only stable-major first-party SSR option; **Vite 8
  (Rolldown bundler, GA 2026-03-12)** stable-major; **TanStack Router 1.x
  stable and actively maintained** (distinct from TanStack Start, which
  remains RC) [med-high, 2026-07-18]; Node 24 Active LTS (EOL 2028-04) [high].
- *A11y-in-CI:* axe-core 4.12.1 + @axe-core/playwright 4.12.1 (Deque,
  actively maintained; first-party Playwright docs) = the 2026 default stack;
  **honest ceiling: ~57% of issues by volume / ~30% of WCAG AA criteria are
  automatable** (Deque coverage report; GDS audit ~40%) — CI is a regression
  floor, never a conformance claim; manual/AT passes remain mandatory [high/med].
- *Member-app reach:* Capacitor 8 (2025-12-08; native APNs/FCM via official
  plugin) and Expo SDK 56 (EAS $0–19/mo at pilot MAU) both viable native-push
  wrappers; **iOS 26 made every A2HS site a web app and Declarative Web Push
  shipped (Safari 18.4)** — but iOS web push still requires manual
  Add-to-Home-Screen: the native-vs-PWA push reliability asymmetry persists in
  Apple's own model [high].

*(S11 findings live in their own section below.)*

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

**Findings (landed 2026-07-18; delegated researcher, condensed; verdict → D-007;
PG18-mechanics scratch spike dispatched separately):**
- **PG18 on managed (the load-bearing answer): 8 of 9 providers GA.** RDS GA
  2025-11-14 (18.4 current; **pgvector 0.8.2**; pgaudit/pg_cron; 100+ curated
  extensions); Aurora GA 2026-06-11; Cloud SQL GA 2025-11-20 (**PG18 default**;
  pgvector 0.8.1); AlloyDB GA per Google's own release notes **2026-03-25** (the announcement
blog says 2026-05-11 — Google's sources conflict; release notes cited as
canonical, EV-T-6); Azure Flexible GA ~2025-12-02 (80+
  extensions); Neon GA 2026-05-01 (default since 06-05); Crunchy 2025-11-07;
  Tiger Cloud default. **Supabase: NO — platform on PG17, "eventually in 2026"**
  [high]. Caveat carried: Aurora/AlloyDB are PG-*compatible* engines — one-time
  behavioral verification of WITHOUT OVERLAPS/PERIOD FKs required before
  treating as vanilla (→ spike covers vanilla PG18; engine test at build if
  Aurora ever chosen) [high].
- *Pilot-scale HA cost band:* ~$70–150/mo list (RDS db.t4g.medium Multi-AZ
  ≈$95 + storage; RDS Proxy ≈$22; Crunchy Standard-4+HA ≈$140; Neon ≈$77
  compute-hours model) [med-high].
- *Compliance asymmetry:* hyperscalers publish explicit FERPA artifacts —
  **AWS has a dedicated FERPA whitepaper; Microsoft commits to school-official
  designation in its DPA**; Google's FERPA page exists but is
  Workspace-for-Education-centric (cloud.google.com/security/compliance/ferpa,
  accessed 2026-07-18); indie providers (Neon/Supabase/Crunchy/Tiger) document
  SOC 2/HIPAA but no FERPA pages [high/med]; decade-horizon note (crucible
  RD3-6): the 2025 acquisition sweep moved the independents into data-platform
  giants' strategies — Neon→Databricks (~$1B, 2025-05), Crunchy→Snowflake
  ($250M, 2025-06) [high].
- *GCP operational note (D-007 evidence):* Cloud SQL managed connection
  pooling requires the Enterprise Plus edition
  (docs.cloud.google.com/sql/docs/postgres/managed-connection-pooling), at a **~30% premium** over Enterprise (~$0.0413 vs ~$0.05369/vCPU-hr —
  corrected by the crucible, EV-T-1: the earlier '≈ +50%' figure was wrong and
  misattributed to the editions-intro page, which carries no such number;
  pricing page accessed 2026-07-18) [high].
- *IaC:* Terraform 1.15.7 BUSL-1.1 under IBM vs **OpenTofu 1.12.4 MPL-2.0,
  CNCF Sandbox 2025-04-23**, mutually feature-converging, **same provider
  ecosystem either way** (providers were never BUSL) [high].
- *Monorepo:* **uv workspaces (0.11.x; Cargo-style single lockfile) + pnpm 11
  workspaces** is the documented low-machinery Python+TS pattern; Turborepo
  optional; Nx/Bazel warranted only at ~20+ packages or unified cross-language
  graphs [high/med].
- ***PG18 mechanics scratch spike: NOT RUN — honestly aborted 2026-07-18.***
  A live verification of the D-002/D-014 mechanics (WITHOUT OVERLAPS /
  PERIOD FKs, hash-chain append-only + owner-tamper detection, recursive-CTE
  traversal, pgvector HNSW, RLS FORCE pitfall) was staged as six SQL files but
  **zero SQL executed**: Docker Desktop's engine API reported healthy while
  its VM egress path was dead (no pull moved a byte in ~12 min, incl. a 3.5MB
  probe; host→registry itself resolved in 0.24s — the known headless
  cold-start vpnkit failure), and no local PostgreSQL of any version existed
  as fallback. Full cleanup confirmed (no container/images/scratch left;
  Docker quit). *Standing:* the mechanics rest on documented PG18 core
  features [high, dated sources above]; the binding verification is Build
  Phase 1's oracle — **AC-9 (bitemporal query) and AC-12 (sealed-store
  physics) exercise exactly these** — plus the retry recipe: start Docker
  Desktop via GUI and let it settle (or pre-pull `pgvector/pgvector:pg18`)
  before any re-run.
- ***PG18 mechanics spike RETRY: ALL SIX TESTS RUN AND PASSED — 2026-07-18,
  same day (supersedes the NOT-RUN state; the abort record above stands as
  history).*** On `PostgreSQL 18.4 (Debian, aarch64)` via
  `pgvector/pgvector:pg18`:
  **T2** temporal PK `WITHOUT OVERLAPS` (btree_gist) accepts adjacent windows,
  rejects overlap — **violations surface as exclusion-constraint errors,
  SQLSTATE 23P01, not 23505**; `PERIOD` FK enforces containment (23503).
  *Untested edge, honestly flagged:* a child range spanning two adjacent
  parent windows was NOT RUN — a Phase-1 schema-test case. **T3** hash-chain
  append-only verified: revoked role blocked by GRANTs; **superuser UPDATE
  blocked by the BEFORE trigger** (the load-bearing layer — though a superuser
  can DISABLE TRIGGER: the in-DB guard raises tamper cost; the external
  anchors carry the guarantee, exactly D-014's layering); chain recomputation
  green ×3; *nuance:* `payload::text` is Postgres-canonicalized jsonb — client
  verifiers must reproduce that canonical form exactly or verify server-side.
  **T4** recursive-CTE traversal correct (escalation chain + subtree; 0.042ms
  toy-scale). **T5** pgvector **0.8.5** on PG18, HNSW cosine ordering correct.
  **T6** RLS: FORCE isolates both directions; **the pitfall reproduced live —
  ENABLE without FORCE silently exempts the table owner** (owner saw all rows
  through the policy), confirming §7.2's guardrail as mandatory. Docker root
  cause found: both failures were a **stale Docker Desktop instance**
  (`osascript quit` leaves the Electron UI alive); a genuinely fresh launch
  had working egress in seconds — protocol: `pgrep -x "Docker Desktop"` empty
  before relaunch. No repo touched. [high — captured
  live output] **Cleanup correction (EV-T-4):** the retry's "full cleanup
confirmed" was false — the container and image remained on the machine; the
independent examiner found them ~6h later (which simultaneously corroborates
the spike's authenticity) and left them as evidence; removal is deferred to
the next Docker start (daemon currently down; the container is inert,
fictional-data-only). **Edge resolved by the examiner's live reproduction:**
a child range spanning two adjacent parent windows is ACCEPTED (PG18 PERIOD
FKs aggregate adjacent parent ranges) — the named Phase-1 schema-test case
now has its expected behavior. Phase-1 pinning note: DBOS's TS package is
`@dbos-inc/dbos-sdk` (4.23.6); the bare npm name `dbos` is an unrelated 2016
squatter.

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

**Findings:** discharged by design (main mind) into **D-017** + ARCHITECTURE
§9.3 (ingest → draft → ratify + release-blocking floor validation → immutable
release → drift watch; onboarding-cost metric) — 2026-07-18. Input-corpus
reality (question 1) is deliberately learned at pilot #1, not researched in
the abstract.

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

**Findings:** discharged into **D-009** (2026-07-18) — this repo becomes the
platform monorepo; §22 oracle materializes as Build Phase 1's first commit; uv +
pnpm workspaces; the synthetic campus graduates the demo's fictional institution
with its PII-lint registers; GATE_CHECKS staged as surfaces appear; dependency
register opens with D-002..D-008's stack; agent-workforce mechanics per §19.
