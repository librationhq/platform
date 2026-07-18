# ARCHITECTURE — the system design and the mechanics spec

*Status: SKELETON (2026-07-18) — structure and settled constraints seated; stage
specs descend to engineering truth as streams land. Reading rule: choices are
argued in DECISIONS.md / FORKS.md; this file states the design and traces it.
The bar (founder's §V): a reader can trace one report from arrival to sealed
proof with nothing waved away.*

---

## 1 · What this system is

The Libration AI Platform runs the Current Goal's loop for real campuses:

> **report/perceive → understand → route → work order → assign → assess impact →
> notify → prove**

Three pillars (Perceive · Resolve · Protect) on one spine: the **decision graph**
(what the campus is, who owns what, who depends on what) and the **proof log**
(what happened, append-only against everyone). The atom is the **Campus Impact
Card** — a stateful, owned, provable object living from first signal to proven
resolution on every affected person.

**Card-atom requirements (settled; GROUNDWORK §1.10):**
- The card's state machine represents emergency-grade transitions losslessly from
  v1 — *"redirected is a state, never a disposal"* (Goal §11). Headroom, not
  features: no schema surgery when severity rises mid-incident.
- Every foreign-system interaction is a **typed, stateful, first-class linked
  projection of the card** with its own lifecycle: the CMMS work-order record
  (integrate-first, Goal §4.4), each notification's per-recipient delivery record
  (three honest states, Goal §4.7), the emergency handoff record (Goal §11). The
  systems of record keep their records; the card is the join object that owns the
  disruption.

## 2 · The five sacred principles → runtime enforcement points

In the demo these were CI guards; here they are properties of the machine. This
table names the enforcement point; the stage specs (§5) carry the mechanics.
*(Seeded; completed as stages land.)*

| Principle | Runtime enforcement (named) |
|---|---|
| **Honest AI** — presumed ≠ confirmed | Epistemic types on every datum (signal → claim → corroborated → ratified, E6.1) as schema, not convention; per-channel delivery states (dispatched / gateway-accepted / confirmed-read) as distinct machine states that never coerce upward; UI renders state names from the machine, and no aggregate ever counts a presumed state as a confirmed one |
| **A named human always in the loop** | Notice dispatch and adverse-effect transitions are type-unreachable without a recorded approval event (named identity, recorded reason); approval budget + evidence-bearing UI (E7.7); the appeal path resolves to a named human in the tenant's registry |
| **Proof that earns trust** | Every stage emits proof-log events on an append-only, hash-chained store; corrections are first-class events referencing what they correct; outage windows self-record; the log binds against everyone including the customer (Data-Gov §1) |
| **Care for the real person** | Doubt resolves toward the plausibly exposed (criteria engine); unreached high-need recipients escalate to a named human who works the last inch; guidance composed for a dying phone, one bar, screen reader on (E15.3); the affected person can see their own record (E10.6) |
| **The machine binds its own power** | The four floors compiled into the engine, fail-closed (E5.3); three-plane firewall — models that read hostile content cannot reach the action plane except through typed, validated, policy-checked boundaries (E5.2); blast-radius caps + kill switches on the notify channel (E9.2); Perception pointed at people is a missing capability, not a setting |

## 3 · Spine and non-spine (E20.6, classified at birth)

**Spine — built, versioned, migrated, never casually regenerated:** proof log ·
decision graph + floors · card state machine · notice/guidance paths · identity &
auth · approval machinery. **Non-spine — regenerable from spec:** console/member
UI surfaces, report intake parsers, dashboards, glue. Every component in this
document is classed at creation.

## 4 · Deliberate non-goals (v1)

Not a 911/emergency system (redirect + handoff only) · not a CMMS · not a
mass-notification replacement · no person-watching capability, structurally ·
US-first (no i18n in v1) · no Perception build until the founder judges the human
loop proven (schema headroom only).

## 5 · The loop, stage by stage — *the mechanics spec*

*Template per stage (§V bar): **Inputs** (schema) · **Steps** (named, ordered; for
AI steps: what enters, which model call, what leaves, the confidence gate, the
"I don't know" route) · **State transitions** (card + projections) · **Timeouts** ·
**Human gates** · **Failure & degradation** · **Proof events emitted**.*

### 5.0 Intake — report arrives / space reports (Perceive: headroom)
*(pending — S4 normalization schema; every intake path lands in one typed report
schema with provenance + verification tier)*

### 5.1 Understand
*(pending — S2; enumerated AI steps: relevance/disposition → classification →
asset/location resolution → urgency → duplicate candidates → missing-info →
confidence; emergency-like classifier fails toward 911 per Goal §11; below
threshold routes to operator raw — "I don't know" is honored)*

### 5.2 Route
*(pending — decision-graph resolution; ownership as a typed, accountable
assignment with acknowledgment clocks)*

### 5.3 Work order
*(pending — packet draft; CMMS projection lifecycle: draft → pushed → linked →
status-synced; integrate-first mechanics from S4)*

### 5.4 Assign / coordinate
*(pending — recommendation vs auto-assign under campus policy; acknowledgment
states; stale escalation)*

### 5.5 Assess impact
*(pending — radius estimation (AI-assisted) vs recipient resolution
(deterministic, criteria engine); declared dependencies; doubt → include)*

### 5.6 Notify

*(approval-invariant mechanics, composition redaction, caps/kill-switch, stale
sweep: pending with S6 trust-fabric verdicts. The delivery-honesty core is
settled below — evidence RESEARCH §S5, landed 2026-07-18.)*

**5.6a The delivery-honesty law, per channel.** Every notice fans out into
per-recipient-per-channel **delivery projections** (typed sub-objects of the
card). Each projection advances through the three honest states only on the
evidence that channel can actually give; states never coerce upward, and no
aggregate counts a lower state as a higher one. What each state may be grounded
in — the machine's evidence table:

| Channel | dispatched | gateway-accepted | confirmed-read | Honesty ceiling notes |
|---|---|---|---|---|
| In-app inbox | server write | client sync ACK | **first-party read event** | the only channel where confirmed-read is fully measurable; "opened detail" is the read bar, not "rendered in list" |
| SMS | provider API accept | carrier DLR `delivered` (carrier-asserted; handset-level only where available) | **never** — link-tap proxy only, bot-filtered, branded short domain | read does not exist on SMS; DLR fidelity varies by carrier — measured empirically at pilot |
| Push (APNs/FCM) | API submit | service accept (APNs 200 = Apple's server only) | app-side receipt via our NSE/SDK instrumentation + open event | no per-device receipt exists without our own instrumentation |
| Email | ESP accept | recipient MX SMTP 250 (bounces demote) | **never claimed** — opens are structurally corrupted (MPP ≈49% of opens); link-click = engagement floor, bot-filtered | the honest ceiling is "accepted by their mail server" |
| Voice | call initiated | answered (AMD-qualified) | **DTMF acknowledgment** — the strongest affirmative confirm of any broadcast channel | reserved for high-need escalation |
| Web outage page / signage (CAP) | published | — | — | broadcast surfaces: no per-person state exists, and none is ever invented |

**Consequences wired into the machine:** a recipient with no projection at
gateway-accepted-or-better within the channel-timeout is **unreached** — a
failure to drive, logged as such; an unreached **high-need** recipient opens an
escalation task routed to a named human who works the last inch (Goal §4.7).
The per-channel evidence grounding for every state transition is recorded in
the proof log with the raw callback/receipt reference — "sent" can never
quietly mean "reached."

**Compliance posture carried by this stage** (evidence S5): 10DLC under the
standard Higher-Education/Account-Notifications use classes, institution-blessed
sending identity, branded short domain; enrollment-time informational consent
(never the emergency exception — routine notices are expressly not emergencies
per the FCC's school ruling); opt-out honored ≤10 business days by automation;
campus-subdomain email sending under the 2024+ bulk-sender rules.

### 5.7 Prove
*(pending — event taxonomy; sealing mechanics from S6; correction events;
member's own-record access; proof report generation)*

### 5.8 Cross-cutting: the emergency-like path, degraded mode, corrections
*(pending — S6/S7)*

## 6 · Memory — what Libration remembers and how

*Verdict: built on Postgres as typed, versioned, bitemporal relational schema —
no memory product in the spine (D-002; evidence RESEARCH §S3). Five stores, one
database, one law of attribution.*

**6.1 The Decision Graph — compiled, ratified, versioned.** Typed entity and edge
tables (buildings, spaces, assets, routes, roles, owners, escalation rules,
recipient groups, dependency edges) with real referential integrity (FKs, CHECKs);
campus-scale traversals are bounded-depth recursive CTEs. The graph changes only
through **releases**: S12's compilation pipeline produces a draft; humans ratify;
the release is an immutable version with per-node/edge provenance (source
document, page, ingestion run). Nothing in the graph is accreted from
conversation — it is configuration with a history, like infrastructure state, not
chat memory. A drifted graph is a detectable event, never a silent one (Goal §7).

**6.2 The institutional world-model.** The same graph's entity layer: people
(minimized per §10 — role, affiliation, reach handles, declared dependencies;
never dossiers), organizational structure, systems of record and their adapters.

**6.3 Episodic incident memory.** The cards and the proof log ARE the episodic
store: append-only typed events, replayable by construction — each closed case is
eval-harness input (S2), each miss a permanent regression case (E7.2). No second
"memory product" copy of reality exists (E5.6: one source of truth).

**6.4 Learned normals.** Typed, versioned baseline tables from pilot #1's first
week: (space × condition-class × time-window) → distribution parameters, each
row carrying its computation provenance and version. Baselines never silently
self-update — a shift is a recorded release, queryable and reversible. Perception
later *reads* these; nothing here waits for Perception to exist.

**6.5 Semantic recall.** pgvector embeddings over episodic memory (and guidance
templates) for similar-incident retrieval at understand-time. **Explainable
recall law:** any recalled fact that enters an AI stage's reasoning is cited in
the reasoned record by id + version + timestamp — influence we cannot show is
influence we do not use.

**6.6 The bitemporal law.** Proof-bearing and graph tables answer both questions
— *what was true at T* (valid time: PG18 `WITHOUT OVERLAPS` keys / `PERIOD` FKs
where applicable) and *what did the system know at T* (system time: append-only
rows, `recorded_at` / `superseded_by`; supersession, never destruction).
Reference design for the four-timestamp shape: Graphiti's edge model (RESEARCH
§S3). "What did the system know at 2:14 AM?" is always answerable, mechanically.

**6.7 Isolation and clocks.** Per-institution isolation and per-data-class
retention clocks are trust-fabric mechanics (§7, S6 verdict pending); every
memory store above inherits them. Retention deletes content and keeps proof
(hash-preserving crypto-shredding, E10.3).

## 7 · The trust fabric
*(pending — S6: approval/authz, tenancy, sealed proof store, secrets, threat-model
seed mapped to controls, cliff/tier crossings)*

## 8 · Reliability — 2:14 AM behavior
*(pending — S7: SLO proposals, the degradation ladder per dependency, model-down
mechanics, observability, on-call honesty)*

## 9 · Deployment & integration topology
*(pending — S4/S6/S11: tenancy posture, hosting, integration adapters, environment
ladder with synthetic-only-below-prod data rule)*
