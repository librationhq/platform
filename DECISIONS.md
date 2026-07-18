# DECISIONS — committed choices

*Format: the constitution's §14 six-field record (Context · Options honestly
weighed · Decision · Consequences · Gate check · Prime Directive trace) extended
per the pass charter with **Evidence** (→ RESEARCH refs), **Confidence**, and
**Cost of reversal**. Records are append-only and dated; a reversed decision gets
a new record pointing back, never an edit. Committed here ≠ beyond the founder:
everything locks with him at pass end; genuine coin-flips and taste go to FORKS.md
instead.*

---

## D-001 · S9 discharged: four streams added (S10–S13) — 2026-07-18

**Context.** The founder's S9 commands finding the streams his brief didn't name.
The named eight cover spine, runtime, memory, integrations, reach, trust,
reliability, and path — but a world-class institutional system also stands on its
user-facing surfaces, its infrastructure floor, its onboarding pipeline, and the
factory that builds it.

**Options weighed.** (a) Fold these into the nearest named streams — rejected:
S4/S6 are already the widest streams, and burying e.g. the operator console or the
synthetic campus inside them guarantees shallow treatment of load-bearing work.
(b) Add more than four (naming, pricing/metering, i18n as streams) — rejected:
naming is a fork not a stream (→ F-001); pricing is `2_Business.md` territory with
only a metering note needed in the build path; i18n is a deliberate US-first
non-goal recorded in ARCHITECTURE. (c) Add exactly four — chosen.

**Decision.** Add S10 Product surfaces & experience · S11 Data platform &
infrastructure baseline · S12 Decision-graph compilation · S13 The development
factory. Extend S6's scope to include the procurement-assurance program
(HECVAT/SOC 2/VPAT/DPA/insurance) — buyer-facing assurance belongs with the trust
fabric it attests.

**Evidence.** Goal §7 ("compiled, not consulted into being") and Business §6
(onboarding cost stop-rule) demand S12 as first-class; E15.3 + VPAT procurement
reality demand S10's accessibility-as-identity; E3.2/§22 demand S13's oracle; the
walking skeleton cannot run without S11's floor. (→ RESEARCH.md sections for each.)

**Consequences & cost of reversal.** Four more streams to close before the lock —
accepted; the alternative is a groundwork with silent gaps. Reversal cost: ~zero
(streams can be merged or dropped by founder word at any checkpoint).

**Gate check.** Off-cliff, T0. No gate implicated; Gate 4 note — S12 and S13 both
strengthen exit-ability (documented onboarding, synthetic fixtures).

**Prime Directive trace.** The unglamorous streams (factory, floor, onboarding)
are where "truly help" survives contact with reality at 2:14 AM.

**Confidence.** High.

---

## D-002 · S3: the memory layer is built on Postgres — no memory product in the spine — 2026-07-18

**Context.** The Goal's memory disciplines are unusual and non-negotiable: a
decision graph *compiled and human-ratified, never accreted* (Goal §7); typed
versioned baselines that never silently self-update; bitemporal answerability
("what did the system know at 2:14?"); explainable recall; per-institution
isolation; FERPA-grade retention. The founder commanded: find out for real
whether an out-of-the-box answer exists, against OUR shape, not the chatbot shape.

**Options honestly weighed.**
1. *Adopt a memory product as the spine* (Zep/Graphiti and Cognee are the nearest;
   Mem0/Letta/LangMem/Supermemory structurally further). Rejected on evidence:
   every surveyed graph is LLM-extracted-and-accreted — the inverse of
   compiled-and-ratified; tenancy is uniformly application-level namespacing;
   no product documents ratification workflows, per-class retention clocks, or
   any FERPA posture (HIPAA is that market's only frame); Zep's self-host path is
   dead (Community Edition retired) short of enterprise BYOC; no verified
   institutional system-of-record deployment exists anywhere in the set
   (RESEARCH §S3, all claims dated 2026-07-18).
2. *Buy the bitemporal engine* (XTDB v2, bitemporal-by-default, stable 2025-06).
   Rejected: a second young database engine for a property we need on specific
   tables, with partial Postgres wire compatibility, in a stack a one-founder
   team must run for a decade.
3. *Graph database for the decision graph* (Neo4j; Apache AGE). Rejected at
   current scale: campus graphs are thousands of nodes with bounded traversals —
   recursive-CTE territory; Neo4j adds a second stateful system (GPLv3 CE /
   $65+/GB/mo managed); AGE remains available **on the same Postgres** if
   traversal complexity ever demands openCypher — a cheap future door, not a
   present need.
4. *Build on Postgres* — typed relational graph with FK/CHECK integrity,
   release-versioned ratified configuration, append-only system-time + PG18
   native valid-time constraints (`WITHOUT OVERLAPS`, `PERIOD` FKs, released
   2025-09-25), pgvector 0.8.5 for semantic recall (uncontested at
   tens-of-thousands of embeddings per tenant — the memory vendors themselves
   default to it). **Chosen**, with Graphiti's four-timestamp edge model adopted
   as a *reference design*, not a dependency.

**Decision.** All five memory stores (decision graph, world-model, episodic,
learned normals, semantic recall) are built on Postgres as typed, versioned,
bitemporal relational schema per ARCHITECTURE §6. No third-party memory product
in the spine. Standing re-survey trigger: a product shipping ratification
workflows + hard tenant isolation + education-records posture re-opens the
question **for non-spine slices only** (e.g., operator-assistant recall).

**Evidence.** RESEARCH §S3 (survey + substrate findings, dated 2026-07-18,
sources retained).

**Consequences & cost of reversal.** We own schema design and migration
discipline — which E20.6 already demands for the spine regardless (proof log and
graph are never casually regenerated). System-time is our own append-only
pattern (boring, no exotic extension dependency); the risk is discipline, not
technology, and the oracle's schema tests carry it. Reversal: adopting a product
later for a non-spine slice is cheap (typed interfaces); bolting AGE onto the
same Postgres is moderate; the avoided catastrophe is extracting a misfit
product from the spine at ten institutions.

**Gate check.** Gate 4 *strengthened* — plain-Postgres schemas are the most
exportable, independently-verifiable substrate available; an institution can
rebuild without us. Gate 2: no new power. Floors untouched.

**Prime Directive trace.** Memory that can testify honestly — what was true,
what we knew, when — is how help remains help under audit, and how the person
at 2:14 AM is served by a system that cannot quietly rewrite its own past.

**Confidence.** High for the spine verdict (the evidence is lopsided at our
scale and shape). Moderate on one sub-point: the DIY system-time layer's
long-term ergonomics — mitigated by the reference designs and by schema tests
in the oracle from day one.

---

## D-003 · S1: the spine is Python; the surfaces are TypeScript — 2026-07-18

**Context.** One language must carry the proof-bearing spine (state machine, AI
stages, criteria engine, proof log) for a decade, written mostly by AI agents
under founder review, under audit obligations. The surface layer (operator
console, member surface, Libration Design System, the demo lineage) is
TypeScript/React regardless — so the real choice was **TS-only vs Python-spine +
TS-surfaces**; "Python-only" never existed.

**Options honestly weighed.** *TS-everywhere:* buys one toolchain, shared zod
schemas, TS 7.0's Go-native speed (GA 2026-07-08); costs the weaker AI/eval
ecosystem seat (Inspect is Python; AI reference code lands Python-first), and
runtime validation by discipline rather than by culture. *Python spine + TS
surfaces (chosen):* buys the AI-ecosystem gravity where the hard work lives,
pydantic's runtime-validation-by-default culture (validation at runtime is what
audit obligations actually consume), the co-maintained typed-call→durable-
execution integrations, coherence with the constitution's own Python oracle
machinery (§22), and the directional agent-written-reliability lean (~20-pt
SWE-bench Multilingual gap — dated, confounded, weak); costs one schema seam.
*Rust spine:* rejected on evidence — no official Anthropic SDK, stale community
clients, campus-scale load is a correctness problem not a throughput problem;
Rust stays available for a future hot kernel if one ever exists. *(Evidence:
RESEARCH §S1, dated 2026-07-18.)*

**Decision.** Spine language: **Python** (3.13+/3.14, pydantic v2 everywhere,
pyright/mypy in the oracle). Surfaces: **TypeScript**. The seam is governed by
**one source of truth**: JSON Schemas emitted from the spine's Pydantic models;
TS types generated, never hand-mirrored (E5.6).

**Consequences & cost of reversal.** Two ecosystems maintained (already true of
any path with a web surface). Reversal before pilot: moderate (walking skeleton
re-platformable off typed contracts); after pilot: high — hence the named
**revisit trigger**: at the Phase-1 retro, if current-generation evidence shows
agent-written TS decisively more reliable for our repo shape, or the seam cost
proves heavy in practice, this record reopens.

**Gate check.** None implicated; Gate 4 note — Python+Postgres+JSON-Schema is
maximally rebuildable-without-us.

**Prime Directive trace.** The spine language is chosen for the property the
covenant consumes: verifiable correctness under audit, at the hands of the
workforce that will actually write it.

**Confidence.** Moderate-high — a consistent lean across criteria, not a coin
flip; the counter-case is recorded and its trigger is named.

---

## D-004 · S2: the AI runtime is SDK-thin — the card state machine in Postgres IS the orchestrator — 2026-07-18

**Context.** Our loop is a policy state machine with AI stages inside it, not a
free-running agent. Structured outputs are now grammar-constrained at decode
time (GA, all current models) — the API layer itself removed most of what agent
frameworks used to add for fixed-stage pipelines. (Evidence: RESEARCH §S2,
2026-07-18.)

**Options honestly weighed.** *Full agent framework* (LangGraph / OpenAI Agents
/ Mastra / AI SDK 7): each persists framework-shaped state parallel to the
policy DB — a second source of truth to reconcile under audit (E5.6 violation
in spirit); rejected. *Claude Agent SDK as product runtime:* it is the Claude
Code harness (0.x, near-daily releases, commercial ToS, no stability
commitment) — right for the **development factory (S13)**, wrong imposition for
product stages; rejected for runtime. *Temporal:* deepest replay but heaviest
ops, and its history is a bounded operational record (Cloud ≤90 days) — our
proof log is the record of record anyway; declined for now. *DBOS:* closest
structural fit (state in our Postgres, MIT) but young; named as first
escalation option. *Chosen:* **plain Anthropic SDK calls inside our own durable
state machine.**

**Decision.**
1. **Orchestration truth lives in Postgres**: the card state machine + typed
   stage tables ARE the workflow engine; retries/timers/crash-recovery via a
   boring maintained Postgres queue library (procrastinate 3.9 / pgqueuer 1.2 —
   final pick at build with a one-day spike); idempotent stage workers.
   Escalation path if choreography outgrows explicit queues (Perception-era
   fan-outs): evaluate DBOS first, Temporal second — a recorded trigger, not a
   drift.
2. **AI stages are plain `anthropic` SDK calls** with grammar-constrained
   structured outputs (`messages.parse()` + Pydantic), abstention represented
   IN every schema (unknown/cannot_determine + confidence — E7.4's "I don't
   know" made structural), `stop_reason` branching (refusal/max_tokens) as the
   only retry surface, prompt caching on the frozen campus-context prefix,
   Batch API for non-latency stages.
3. **Model strategy:** Anthropic primary; per-stage pinned model IDs (E7.3),
   upgrades only through the eval gate + §18's adoption bar (golden set +
   replay green + 1-week shadow). Working set: Haiku 4.5 / Sonnet 5 for
   workhorse stages, Opus-class for hard escalations. No hot multi-provider
   abstraction — provider failure is handled by S7's degradation ladder
   (queue + operator-first), never by silently swapping the discerning mind.
   Compliance note carried to the DPA: Fable-5-class models require 30-day
   provider retention; E7.5 already bars person-data from prompts — the
   criteria engine computes recipients from the graph, deterministically,
   outside any prompt.
4. **Cost skeleton** (computed from the landed price table + Anthropic's
   ~3,700-token/conversation anchor; estimate, labeled): ~5 AI stages/report ×
   ~2–6k tokens ≈ 10–30k tokens/report → **≈ $0.01–0.05 on Haiku, ≈ $0.10–0.25
   on a Sonnet-heavy mix, before caching (reads 0.1×) and batch (−50%)**. At
   200 reports/day: single-digit dollars/day. Cost is not a constraint at
   campus scale; the eval budget will dwarf the runtime budget, correctly.

**Consequences & cost of reversal.** We own the state machine (spine anyway,
E20.6). Queue-library swap: trivial. Adding DBOS/Temporal later: moderate,
localized to the worker layer. The avoided cost: framework state parallel to
the proof log.

**Gate check.** Gate 2 — the runtime adds no ungoverned power; Gate 5 — one
source of execution truth, auditable in SQL. E5.2's three-plane firewall is
architecture (§5/§7), not a framework feature we buy.

**Prime Directive trace.** At 2:14 AM the question is "what did the machine do
and why" — the answer must be rows we can show, not framework internals.

**Confidence.** High on SDK-thin + own-machine; moderate on the queue-library
pick (deferred to a spike by design).

---

## D-005 · S2: evals are replay-from-the-proof-log, run by Inspect in CI — 2026-07-18

**Context.** The Goal commands "replay past cases for evaluation"; E7.1 makes
evals the spec; E7.2 grows the suite from every miss; §18 stubs the golden sets
at the first model-touching feature — which this platform is.

**Options honestly weighed.** *Eval SaaS as system of record* (Braintrust /
LangSmith): productized trace→case flows, but the case store would sit outside
the tenancy/retention regime and beside — not inside — our episodic store;
declined as spine. *Build-thin on our own store (chosen):* our append-only
episodic memory IS a replayable log (D-002); cases are rows; the marginal build
is small. *Runner:* **Inspect (UK AISI, MIT)** — datasets/solvers/scorers,
CI-native, institutional provenance and longevity signal; promptfoo optionally
for quick template assertions; Langfuse (MIT, self-host) as the tracing layer
candidate at build, OTel-first either way.

**Decision.** Eval cases live in the platform's own Postgres (typed case tables
seeded from proof-log replays + hand-authored golden sets, fictional-data-only
below prod); **Inspect runs them in CI as oracle gates** from the first model
call; every production miss becomes a permanent case (E7.2) through a
one-command capture path; per-stage acceptance thresholds proposed to the
founder when the first golden set exists (§18's owner: founder). No SaaS in the
eval spine; SaaS tooling may be adopted later as a *viewer*, never the record.

**Consequences & cost of reversal.** We write the thin harness glue (small);
we forgo SaaS dashboards initially (acceptable; Langfuse self-host fills it).
Reversal: adopting a SaaS viewer later is additive, cheap.

**Gate check.** Gate 5 — the suite only grows harder; E3.5 immutability applies
to cases. Gate 4 — cases in plain Postgres are exportable evidence.

**Prime Directive trace.** The regression suite is how a lesson paid for by a
real person is never re-purchased at another person's expense.

**Confidence.** High.

---

## D-006 · S6: the proof log is hash-chained append-only Postgres, anchored outside our trust domain — 2026-07-18

**Context.** The proof log must be tamper-evident **to a third party who does
not trust us** — that independence is the requirement (Goal §4.8; Data-Gov §1:
binds against everyone, including the customer). Evidence: RESEARCH §S6
sealed-store survey, 2026-07-18.

**Options honestly weighed.** *Managed ledger DB:* QLDB is dead (EOS
2025-07-31, migration loses verifiability) — the cautionary tale about renting
the spine's integrity from one vendor; Azure Confidential Ledger is real
(CCF, third-party-verifiable receipts) but roots the whole record in one
cloud's enclave stack — kept as the **stronger-independence upgrade path**, not
the base. *immudb:* alive but BUSL 1.1 — legal review before any use; not
needed at base. *Chosen — the layered boring pattern with real prior art:*
1. **Append-only Postgres event tables** — INSERT-only enforced by privilege
   (REVOKE UPDATE/DELETE) + guard triggers; canonical serialization; each event
   carries `prev_hash`/`row_hash` (the demo's correction doctrine graduates:
   corrections are events referencing what they correct, never mutations).
2. **External anchoring, two independent legs:** the chain head is (a)
   timestamped via **RFC 3161 TSA** on a schedule (free/commercial servers;
   operationally a cron POST), and (b) sealed into **WORM object storage**
   (S3 Object Lock compliance mode / GCS Bucket Lock) as periodic signed
   checkpoint exports the institution holds or can hold.
3. **Verification story shipped as a feature:** a small open verifier tool (per
   Gate 4 / E9.7 open formats) lets an institution — or a court — check chain
   integrity + anchors with standard tooling, without us.
4. **Named upgrade path** when a buyer demands stronger independence:
   witnessed transparency-log (Trillian-Tessera/Rekor-v2 pattern) or Azure
   Confidential Ledger as an *additional* anchor leg — additive, not a rebuild.

**Decision.** As above; lawful-order pathway (court-ordered redaction) is
designed as annotate-and-crypto-shred-content-keep-proof (E10.3), never row
deletion — the counsel item (NEEDS COUNSEL #11) is flagged before first MSA.

**Consequences & cost of reversal.** Near-zero incremental infrastructure; the
discipline lives in schema + oracle tests (append-only invariants tested in
CI). Reversal/upgrade: anchor legs are additive by design.

**Gate check.** Gate 5 (proof cannot be quietly rewritten), Gate 4 (verifiable
without us), Gate 2 (the power to hold the record is paired with the
inability to edit it). E12.4: proof-log disablement has **no break-glass** —
carried into the no-break-glass list at build.

**Prime Directive trace.** "Prove, afterward, that it was handled" is only true
if no one — including us — can make afterward say otherwise.

**Confidence.** High.
