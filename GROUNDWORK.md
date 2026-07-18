# THE GROUNDWORK — the founding pass of the Libration AI Platform

**Status: IN FLIGHT** · opened 2026-07-18 · this header section tracks the live pass
and converges to the final record when the founder locks it. The finished document
reads in one sitting and is implementable as-is; every section ends in a committed
decision (→ DECISIONS.md) or a named fork (→ FORKS.md).

## 0 · Charter and declaration

**Charter (founder's brief, 2026-07-18, "THE GROUNDWORK"):** ship the founding
documents and this repository — no product code, no deploys, no real institution
touched — closing nine-plus research streams into committed decisions or named
forks; descend the Current Goal's product truth into engineering truth
(ARCHITECTURE.md); draft the successor Current Goal for founder sign-off; survive
an adversarial sweep; end with the fork ledger laid before the founder. The vault
is read, never written. Standing law of the pass: **LAW 0 — reason to the limit
before every answer; never hand over an unearned conclusion.**

**Declaration (E2.1/E8.1):** documents + one new repository → none of the eight
cliffs is touched. **Off-cliff, Tier T0**, executed at gated-lane rigor because
what it designs is T3 machinery.
- *Vision:* this groundwork founds the machinery that will help decide who is
  warned and who is not — truth-before-action and power-paired-with-restraint are
  laid into the structure, not the prose.
- *Constitution:* E8.2 (files are the memory) and E3.7 (evidence, never
  assertions) govern; every claim dated and sourced; every true fork to the named
  human; forks are recommended here, decided by the founder only.
- *Current Goal:* its settled decisions are constraints, not research questions —
  this pass converts them into buildable engineering groundwork.

## 1 · Settled canon = constraints (never re-decided by research)

Anything below colliding with research evidence becomes a **fork with the
evidence**, never a silent re-decision.

1. **The loop, canonical eight steps:** report/perceive → understand → route →
   work order → assign → assess impact → notify → prove (Goal §1).
2. **Three pillars, one spine:** Perceive · Resolve · Protect on the shared
   decision graph + proof log (Goal §1).
3. **Four core objects:** Campus Impact Card · Work-Order Packet · Proof Log ·
   Decision Graph (Goal §7).
4. **Integrate-first:** the campus CMMS stays the work-order system of record;
   Libration drafts, pushes, references — never competes to be the CMMS (Goal
   §4.4). Adapter reference pair already locked at strategy level: AssetWorks AiM +
   Brightly Asset Essentials, built in pilot-#1 order (vault: `2_Strategy/2_Business.md` §5, 2026-07-14).
5. **Delivery honesty, three states never conflated:** dispatched /
   gateway-accepted / confirmed-read; unreached is logged as a failure to drive;
   unreached high-need escalates to a named human (Goal §4.7).
6. **Emergency-like fails toward 911** — redirect is an action inside the loop
   (card opened, deflection sealed, named safety contact notified with delivery
   confirmation, card held open); the pre-configured handoff channel is a hard
   go-live blocker. Handoff posture locked: pluggable handoff, direct channel
   first, no vendor partnership until a pilot demands digital handoff (vault:
   `1_Truth/decisions/2026-07-14-emergency-handoff-posture.md`).
7. **Degraded mode is a designed state** — queue-and-forward, visible degradation,
   outage windows enter the proof log, the campus's manual path is never
   decommissioned (Goal §11).
8. **Perception is gated** behind the founder-judged proven human loop; its first
   rung uses only what buildings already sense; conditions, never identity —
   engineered as a missing capability, not a policy (Goal §4.0, §9, §11).
9. **The floors** (E5.3, non-configurable at any price): no silent suffering ·
   reporter shield · no unbounded verdicts · stale-silence escalation. Plus the
   protection floor beneath campus policy and the proof log that binds against
   everyone, including the customer (Goal §11, §4.8; vault
   `2_Strategy/3_Data_Governance.md` §1).
10. **Card-atom headroom (locked at strategy level, engineering form):** the
    Campus Impact Card represents emergency-grade states losslessly from v1 —
    "redirected is a state, never a disposal" (Goal §11) — and every
    foreign-system interaction (CMMS work-order record, each notification's
    delivery record, the §11 handoff record) is a **typed, stateful, first-class
    linked projection of the card** with its own lifecycle (Goal §4.4, §4.8).
11. **Learned normals accumulate from pilot #1's first week** out of what the
    continuity loop already records — conditions-only, typed, versioned; Perception
    inherits years of normal, not a cold start (vault: `3_Data_Governance.md` §3).
12. **Declared dependencies are declared, never inferred** from behavior or
    movement; solicitation only at honest moments of relevance (Goal §4.6; vault
    `3_Data_Governance.md` §3).
13. **B2B2C with a floor:** the institution pays, operators drive, campus members
    are protected even from the payer; AI accelerates judgment, campus policy
    controls authority — above the floor, never beneath it (Goal §5, §11).

## 2 · The streams

Founder-named S1–S8, S9 discharged as S10–S13 (reasons in DECISIONS.md D-001).
Question decompositions live in RESEARCH.md; landings in DECISIONS.md / FORKS.md.

| # | Stream | State | Landed |
|---|---|---|---|
| S1 | The spine language | **LANDED** — Python spine + TypeScript surfaces; schema seam single-sourced | D-003 |
| S2 | The AI runtime (models, framework, orchestration, eval harness, cost) | **LANDED** — SDK-thin, card state machine in Postgres is the orchestrator; evals = replay-from-proof-log via Inspect in CI | D-004, D-005 |
| S3 | Memory — definition first, then buy/build/hybrid | **LANDED** — built on Postgres, no memory product in the spine; definition + mechanics in ARCHITECTURE §6 | D-002 |
| S4 | The integration surface (intake, CMMS, SIS/identity, BMS, mass-notification coexistence) | EVIDENCE LANDED — push-to-create/poll-to-track truth, SSO/SIS reality mapped; integration doctrine lands with ARCHITECTURE §9 | RESEARCH §S4 |
| S5 | Reach and the criteria engine (channels, honest deliverability, affected-people computation) | EVIDENCE LANDED — per-channel honesty law seated in ARCHITECTURE §5.6a; criteria-engine spec + reach record pending | RESEARCH §S5 |
| S6 | The trust fabric (approval invariants, sealed proof log, RBAC/tenancy, deployment posture, FERPA/Clery, procurement assurance, cliff/tier map) | EVIDENCE LANDED + sealed store **DECIDED**; tenancy/approval/compliance verdicts land with ARCHITECTURE §7; counsel list drafted | D-006, RESEARCH §S6 |
| S7 | 2:14 AM reliability (SLOs, degradation ladder, model-down behavior, observability, on-call) | OPEN | — |
| S8 | The build path (walking skeleton → pilot-able; acceptance criteria; design-partner needs; team reality) | OPEN | — |
| S9 | Streams the founder didn't name | DISCHARGED → S10–S13 (D-001) | D-001 |
| S10 | Product surfaces & experience (operator console, member app, design-system reuse, WCAG-AA-as-law) | **LANDED** — Vite SPA console on the Design System; Capacitor member app at reach phase; WCAG 2.1 AA as build law with its honest automation ceiling | D-008 |
| S11 | Data platform & infrastructure baseline (stores, queues/workflow substrate, hosting, IaC, environments) | **LANDED** — AWS + RDS PG18 multi-AZ + OpenTofu; fictional-data-only below prod | D-007 |
| S12 | Decision-graph compilation (campus docs → typed graph → ratification → versioned release; weeks not semesters) | OPEN — pipeline spec lands with ARCHITECTURE | — |
| S13 | The development factory (repo shape, the oracle, CI, synthetic campus, agent workforce mechanics, eval-in-CI) | **LANDED** — this repo becomes the monorepo; oracle materializes first at Build Phase 1; synthetic campus graduates the demo's fiction | D-009 |

**§18 stubs this pass must seed** (the Registry says "at the first product repo" —
this is that repo): the threat model (S6) · proposed SLO values (S7) · the golden-set
plan (S2) · the dependency register obligation (named in the build path). The
Judge-Agent charter trigger ("before the first feature that can judge a person")
is named in the build path so it cannot be missed.

## 3 · Method of the pass

- **Files are the memory.** Every load-bearing fact, decision, fork, open question
  lands in these six files the moment it exists. Commit as you go.
- **Evidence discipline:** every market claim carries its date; every load-bearing
  claim carries a source or is marked an assumption. Vault dossiers
  (`2_Strategy/4_Competitor_RapidSOS.md`, `6_Competitor_CMMS.md`,
  `7_Competitor_Axon.md`, `gtm/R1-buyer-profile.md`) are prior paid evidence —
  reused by pointer, never re-purchased.
- **Agents:** a handful of deep researchers (Fable 5, real context, disclosed in
  checkpoints), never a swarm; evidence gathered by agents, judged and landed by
  the accountable mind; adversarial verification by fresh eyes before the lock.
- **Forks:** logged the moment they appear, with ranked (first + second)
  recommendations and confidence. Settled canon colliding with evidence is itself
  a fork. The founder decides all; this pass decides none.
- **No product code.** A decision hinging on a runnable fact gets a scratch spike;
  only the numbers come back (→ DECISIONS.md evidence).
- **Hold-close discipline:** vault-internal documents (`2_Internal.md`,
  `5_Axis.md`, Business/Data-Governance) inform judgment and are cited by path
  only; their contents are never quoted or paraphrased into this repo.
- **Oracle deferral (recorded):** §22 materialization (loop.sh / run_evals.py /
  CI) is Build Phase 1's first act — a docs-only pass has no gates to wire, and an
  unwired oracle is red by design (E3.3). This pass's oracle is the adversarial
  sweep + the founder's read.

## 4 · Committed stack — *(converges as streams land)*

| Layer | Commitment | Record |
|---|---|---|
| Spine language | **Python** (pydantic v2 everywhere, pyright/mypy in the oracle); **TypeScript** surfaces; schemas single-sourced from Pydantic → generated TS types | D-003 |
| Memory / graph / episodic store | Postgres: typed release-versioned relational graph · append-only system-time + PG18 valid-time constraints · pgvector recall · no memory product in the spine | D-002 |
| AI runtime | Plain `anthropic` SDK, grammar-constrained structured outputs, abstention-in-schema; **card state machine in Postgres is the orchestrator** + boring Postgres queue; per-stage pinned models (Haiku 4.5 / Sonnet 5 workhorse, Opus-class escalation); ≈$0.01–0.25/report | D-004 |
| Eval harness | Cases in own Postgres, seeded from proof-log replays; **Inspect** runs them as CI oracle gates from the first model call; every miss → permanent case | D-005 |
| Proof-log sealing | Hash-chained append-only Postgres + two external anchor legs (RFC 3161 TSA + WORM object storage) + shipped open verifier; upgrade path: witnessed transparency log / confidential ledger | D-006 |
| Infrastructure floor | **AWS**: RDS PostgreSQL 18 multi-AZ (+Proxy) · S3 w/ Object Lock · KMS/Secrets Manager · **OpenTofu** IaC · dev→synthetic→staging→prod, fictional data only below prod (~$100–150/mo pilot floor) | D-007 |
| Surfaces | Vite 8 + React 19 + TanStack Router SPA console on the **Libration Design System**, served by the spine; **Capacitor 8** member app at reach phase (in-app inbox = confirmed-read anchor); WCAG 2.1 AA law + axe-in-oracle floor + manual AT passes | D-008 |
| Repo & factory | This repo = the platform monorepo; §22 oracle materialized as Build Phase 1's first commit; uv + pnpm workspaces; synthetic campus from the demo's fiction; GATE_CHECKS staged in; dependency register opens with this stack | D-009 |

*Remaining rows populate as S4–S6 doctrine, S7, S12 close.*

## 5 · The mechanics spec

Lives in ARCHITECTURE.md (the heart): the eight-step loop descended to engineering
truth — schemas, state machines, confidence gates, human invariants, failure and
degradation behavior, proof-log events — until one report traces from arrival to
sealed proof with nothing waved away. The five sacred principles receive named
**runtime** enforcement points there (in the demo they were CI guards; in the real
system they are properties of the machine).

## 6 · The build path — *(S8; converges)*

*Pending: walking skeleton (one ADA/access-outage report through all eight steps,
honestly) → pilot-able → shadow pilot → limited live → expand; acceptance criteria
per phase; Perception sequenced behind the proven loop; cliff/tier crossings named
(first real data · first real campus · first real send) with the gate each demands.*

## 7 · Successor Current Goal — DRAFT for founder sign-off — *(pending)*

*Drafted here at synthesis; the founder seats it in canon himself. The vault is
never written from this pass.*

## 8 · The done bar

- [ ] GROUNDWORK.md readable in one sitting, implementable as-is
- [ ] ARCHITECTURE.md traceable end to end (one report, arrival → sealed proof)
- [ ] Every stream committed in DECISIONS.md or queued in FORKS.md — nothing ambiguous
- [ ] §18 stubs seeded: threat model · SLO proposals · golden-set plan
- [ ] Adversarial sweep run and survived (contradictions, unproven claims, soul
      violations, missing hard problems) — fresh eyes, never the writing hand
- [ ] Closing report in work-manifest discipline, ending with the fork ledger
- [ ] Founder lock — then the groundwork stands
