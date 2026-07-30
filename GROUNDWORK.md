# THE GROUNDWORK — the founding pass of the Libration AI Platform

**Status: FOUNDER-LOCKED 2026-07-31 — his word, verbatim: "locked — build it" — BUILD PHASE 1 OPEN (D-076)** · built and
six-round verified 2026-07-18 · the crucible ran to convergence (waves 1–15,
§9; terminal gate D-045) · founder-locked in session D-046 · exchanged
against a second lineage in full (§10; D-054–D-060 — convergence EXTRACTED
via three cold reads, never declared) · threshold-passed 2026-07-30 (D-073:
five new instruments; one blocker found — the continuity letter — drafted
same day, closing on the founder's two blanks, D-074). Every section ends in
a committed decision (→ DECISIONS.md) or a ruled fork (→ FORKS.md); the §8b
box is the founder's alone. *(Header refreshed 2026-07-30 per the threshold
pass's stale-status finding; §8c items 1–2 still own the deep restructure at
build-open.)*

## 0 · Charter and declaration

**Charter (founder's brief, 2026-07-18, "THE GROUNDWORK"):** ship the founding
documents and this repository — no product code, no deploys, no real institution
touched — closing nine-plus research streams into committed decisions or named
forks; descend the Current Goal's product truth into engineering truth
(ARCHITECTURE.md); draft the successor Current Goal for founder sign-off; survive
an adversarial sweep; end with the fork ledger laid before the founder. The vault
is read, never written. The charter's mechanics clause (its §V) sets
ARCHITECTURE's bar, recorded here so the citation resolves: *for every stage —
inputs, state transitions, timeouts, human gates, failure and degradation
behavior, and the proof-log events emitted — until a reader can trace one
report from arrival to sealed proof with nothing waved away.* Standing law of
the pass: **LAW 0 — reason to the limit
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
   first, no vendor partnership until a pilot's safety office asks for digital
   handoff by name **or the direct channel proves insufficient in drill or
   live use** (both tripwire arms per the locked record — CF-7 cure; vault:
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
10. **Card-atom headroom (canon-backed core; CF-3 cure):** the Campus Impact
    Card represents emergency-grade states losslessly from v1 — "redirected is
    a state, never a disposal" (Goal §11) — and proof points at each foreign
    system's record of record, never a copy (Goal §4.4, §4.8). *The
    typed-stateful-projection doctrine that engineers this* (every foreign
    interaction as a first-class linked sub-object with its own lifecycle) is
    **committed engineering doctrine on its own merits — D-024 §CF-3 — not a
    canon constraint**: evidence colliding with it is a revisable design
    question, not a fork-against-canon.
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
| S4 | The integration surface (intake, CMMS, SIS/identity, BMS, mass-notification coexistence) | **LANDED** — typed projections; push-to-create/poll-to-track; SAML2+MDQ identity floor; ARCHITECTURE §5.3/§7.1/§9.2 | D-010 |
| S5 | Reach and the criteria engine (channels, honest deliverability, affected-people computation) | **LANDED** — per-channel honesty law (§5.6a) + deterministic criteria engine (§5.5) + compliance posture; provider bake-off criteria recorded (D-019), selection at Phase-2 start | D-011, D-019 |
| S6 | The trust fabric (approval invariants, sealed proof log, RBAC/tenancy, deployment posture, FERPA/Clery, procurement assurance, cliff/tier map) | **LANDED** — three-lock approval invariant (§5.6), pooled-RLS tenancy + reserve tier, threat model seeded, crossings named (§7); counsel workstream open by design | D-006, D-012 |
| S7 | 2:14 AM reliability (SLOs, degradation ladder, model-down behavior, observability, on-call) | **LANDED** — SLO values proposed for founder ratification; degradation ladder engineered (§5.8/§8) | D-013 |
| S8 | The build path (walking skeleton → pilot-able; acceptance criteria; design-partner needs; team reality) | **LANDED** — five phases with acceptance criteria and crossing gates (§6 below) | D-016 |
| S9 | Streams the founder didn't name | DISCHARGED → S10–S13 (D-001) | D-001 |
| S10 | Product surfaces & experience (operator console, member app, design-system reuse, WCAG-AA-as-law) | **LANDED** — Vite SPA console on the Design System; Capacitor member app at reach phase; WCAG 2.1 AA as build law with its honest automation ceiling | D-008 |
| S11 | Data platform & infrastructure baseline (stores, queues/workflow substrate, hosting, IaC, environments) | **LANDED** — AWS + RDS PG18 multi-AZ + OpenTofu; fictional-data-only below prod | D-007 |
| S12 | Decision-graph compilation (campus docs → typed graph → ratification → versioned release; weeks not semesters) | **LANDED** — ingest→draft→ratify (+ release-blocking floor validation)→release→watch, per-element provenance + ratifiers; onboarding-cost first-class (ARCHITECTURE §9.3) | D-017 |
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
- **Hold-close discipline (amended by the fix pass, 2026-07-18 — sweep
  S1-11):** `2_Internal.md` and `5_Axis.md` are absolute — cited by path only,
  contents never reproduced. For `2_Business.md` / `3_Data_Governance.md`,
  **decision-level paraphrase of locked rulings is permitted where engineering
  requires the constraint itself** (the adapter pair, the stop-rule, the
  proof-log clause, retention rows), always with the vault path cited;
  argumentation, evidence, and anything endgame-flavored never travels. The
  founder may tighten this at lock.
  (Path correction, same sweep: the buyer profile lives at
  `~/Work/Libration Docs/gtm/R1-buyer-profile.md` — vault root, not
  `2_Strategy/`.)
- **Oracle deferral (recorded):** §22 materialization (loop.sh / run_evals.py /
  CI) is Build Phase 1's first act — a docs-only pass has no gates to wire, and an
  unwired oracle is red by design (E3.3). This pass's oracle is the adversarial
  sweep + the founder's read.

## 4 · Committed stack — *(converges as streams land)*

| Layer | Commitment | Record |
|---|---|---|
| Spine language | **Python** (pydantic v2 everywhere, pyright/mypy in the oracle); **TypeScript** surfaces; schemas single-sourced from Pydantic → generated TS types | D-003 |
| Memory / graph / episodic store | Postgres: typed release-versioned relational graph · append-only system-time + PG18 valid-time constraints · pgvector recall · no memory product in the spine | D-002 |
| AI runtime | Plain `anthropic` SDK, grammar-constrained structured outputs, abstention-in-schema; **card state machine in Postgres is the orchestrator** + boring Postgres queue; per-stage pinned models (Haiku 4.5 / Sonnet 5 workhorse, Opus 4.8 escalation); cost per the corrected line below | D-004, D-015 |
| Eval harness | Two-tier per D-018/D-024.1: CI regression cases as git fixtures (versioned with the code); the full replay corpus in Postgres; **Inspect** runs the CI tier as oracle gates from the first model call; every miss → permanent case | D-005/D-018 |
| Proof-log sealing | Hash-chained append-only Postgres + two external anchor legs (RFC 3161 TSA + WORM object storage) + shipped open verifier; per-tenant chains + per-card Merkle proofs, restore ceremony, envelope law, legal holds | D-006, D-014 |
| Infrastructure floor | **AWS**: RDS PostgreSQL 18 multi-AZ (+Proxy) · S3 w/ Object Lock · KMS/Secrets Manager · **OpenTofu** IaC · dev→synthetic→staging→prod, fictional data only below prod (~$100–150/mo pilot floor) | D-007 |
| Surfaces | Vite 8 + React 19 + TanStack Router SPA console on the **Libration Design System**, served by the spine; **Capacitor 8** member app at reach phase (in-app inbox = confirmed-read anchor); WCAG 2.1 AA law + axe-in-oracle floor + manual AT passes | D-008 |
| Repo & factory | This repo = the platform monorepo; §22 oracle materialized as Build Phase 1's first commit; uv + pnpm workspaces; synthetic campus from the demo's fiction; GATE_CHECKS staged in; dependency register opens with this stack | D-009 |
| Integration doctrine | Typed projections of the card; push-to-create / poll-to-track; `RedactedPacketView` at every foreign boundary; per-campus credential custody; SAML2+MDQ+InCommon+REFEDS identity floor | D-010 |
| Reach doctrine | In-app inbox anchor · per-channel honest ceilings · voice+DTMF high-need ack · deterministic criteria with inclusion traces · 10DLC Higher-Ed posture · CSP selected at Phase-2 start against recorded criteria; Phase-1 email = SES | D-011, D-019 |
| Trust fabric | Three-lock approval invariant w/ rendering-artifact evidence · pooled RLS + guardrails + dedicated-DB reserve tier · named-humans registry · threat model seeded (§7.4's rows — count generative, W9A-4) · crossings named incl. E16.7 seats · `appeal.*` machinery | D-012, D-014, D-015 |
| Reliability | SLO values proposed for §18 ratification (anchor freshness ≤5 min per D-014) · degradation ladder engineered · duplicates-over-drops at the provider hop · restore ceremony · on-call honesty | D-013, D-014 |
| Graph pipeline | ingest → draft → ratify (+ release-blocking floor validation) → immutable release → drift watch; onboarding-cost metric | D-017 |

**Cost per report (corrected, D-015):** ≈ $0.02–0.09 Haiku-heavy · ≈
$0.15–0.45 Sonnet-heavy · ceiling ≈ $0.50 with Opus-4.8 escalation — before
caching/batch discounts; immaterial at campus scale.

## 5 · The mechanics spec

Lives in ARCHITECTURE.md (the heart): the eight-step loop descended to engineering
truth — schemas, state machines, confidence gates, human invariants, failure and
degradation behavior, proof-log events — until one report traces from arrival to
sealed proof with nothing waved away. The five sacred principles receive named
**runtime** enforcement points there (in the demo they were CI guards; in the real
system they are properties of the machine).

## 6 · The build path (S8)

No calendar dates — phases exit on their acceptance criteria and the founder's
judgment, per house style. Cliff/tier crossing gates are ARCHITECTURE §7.5;
they bind every phase transition below.

**Phase 1 · THE WALKING SKELETON** — one ADA/access-outage report through all
eight steps, honestly, on the synthetic campus (T0/T1 throughout).
*First commit:* §22 materialization + oracle wiring (D-009). *Scope:* member
web report → typed intake → U1–U8 on pinned models → evidence-bearing operator
console → routing from a ratified synthetic graph release → work order in our
own store (CMMS adapter built to the contract, stubbed at the wire) → manual
assignment + ack/stale clocks → criteria engine v1 (deterministic, synthetic
memberships incl. declared dependencies) → composition + the three-lock
approval invariant → delivery on the **member web surface's inbox** (the
in-app channel, web read semantics — D-019) + real email via **SES to a
designated test-mail domain we own** (sandboxed mailboxes; fictional persons
stay fictional; `example.edu` remains fixtures-only) with per-channel honest
states → per-tenant hash chain + per-card Merkle index + TSA anchoring +
verifier v0 (D-014) → sealed proof-report export. **Tenant-scoped schema +
FORCE RLS from the first migration, one synthetic tenant seeded — RLS is
never a retrofit** (D-019). *Explicit non-goals:* no real campus data, no
SMS/push, no live CMMS, no SSO (local auth), no Perception.
*Acceptance criteria (each an oracle check; navigational note per FX-11:
D-016 committed AC-1..12 as the walking-skeleton set — the crucible and
exchange waves added AC-13..16, and **the committed set of record is
AC-1..16** (successor statement recorded in D-056; D-016 unedited per the
append-only law). **The quantitative floors for every AC are RATIFIED
(item 19, D-058): `exchange/MERGED_FLOORS_PROPOSAL.md` is the floor of
record** — minima, never targets; lowering one requires a founder-recorded
amendment with evidence):*
- AC-1 a synthetic report reaches card `resolved` (resolve track at
  `verified_resolved`, protect track at `protect_complete`) with a sealed
  export whose chain the **standalone shipped verifier binary** validates
  end-to-end — **pinned golden scenario (cures BP-3): the run MUST exercise at
  least one U-pipeline pass, at least one approved notice dispatched on both
  Phase-1 channels with delivery states present in the export, and
  reporter-ride-back verification (not operator attestation)** — so the one
  traced report cannot route around the AI, the approval machinery, or a single
  delivery and still pass green — **plus the D-057 negative leg: reject or
  withdraw every draft on a card with a ratified audience and run completion;
  a protect track that completes on draft disposal alone is red (FX-1) — and
  the D-059 extension leg: a late `closed_not_campus` disposition that ends a
  ratified audience with neither the corrected final update nor the
  per-audience discharge seal is red**;
- AC-2 dispatch without approval is impossible at all three locks (negative
  tests at type, schema, and worker layers);
- AC-3 delivery states never coerce upward (bite tests per channel);
- AC-4 the emergency-like path redirects, seals the deflection, and holds the
  card open until confirmed handoff (synthetic);
- AC-5 model-down degradation lands raw reports with the operator ≤ 5s;
- AC-6 the eval harness runs a first golden set in CI (D-005);
- AC-7 accessibility floor green on both surfaces: axe suite + the E15.3
  budgets (readability of outbound templates; degraded-profile render checks)
  (D-008) — **and task completion, not conformance alone (cures FX-9 — a
  page with valid labels and zero axe findings can still drop focus on
  route change and never announce an async approval result; D-008 itself
  recorded that only a minority of WCAG criteria automate): named
  critical-task scripts (report · emergency redirect · own-record/appeal ·
  triage · route/assign · compose/approve · delivery inspection ·
  correction) completed keyboard-only AND by screen reader, with explicit
  focus-order, focus-recovery, and async-status-announcement assertions,
  plus zoom/reflow legs — the automated suite is the floor's necessary
  layer, never its sufficient one**;
- AC-8 full oracle green including floors and PII-lint (fictional-only) —
  **and the oracle must assert that all six GATE_CHECKS (`notice-invariants` ·
  `policy-floors` · `pii-lint` · `action-plane-typed` · `judgment-invariants` ·
  `exit-drill`) actually EXECUTED** (a not-found command is a FAILURE at this
  gate, never a warning) or carry a founder-dated waiver per unwired check —
  the §22 aggregate's not-found-passes hole (BP-2) cannot make this AC green
  with the covenant checks unwired;
- AC-9 the bitemporal question answered mechanically: an oracle case asks
  "what did the system know about card X at time T?" and gets the
  as-recorded truth (D-002/§6.6);
- AC-10 mid-fan-out crash replay: workers killed during dispatch recover with
  no drops and duplicates-over-drops semantics; `outcome_ambiguous`
  projections reconcile (D-014/§5.6);
- AC-11 property-based suites over routing and recipient resolution (E11.3) —
  the wrong-recipient harm class is not left to example tests;
- AC-12 sealed-store physics: the sequencer sustains the D-014 events/sec
  budget and the verifier detects a withheld card in a tampered export —
  **and** (per D-022) detects a substituted content blob behind an intact
  chain (the salted-commitment check);
- AC-13 the unwarned person's standing: a synthetic member outside every
  audience opens an un-anchored appeal ("I should have been covered"), it
  routes to the named human, and the sealed answer closes the loop (CF-1) —
  **plus the W7-3 legs (W8-P2c): a synthetic DEPARTED member reaches the
  same question through the non-SSO door (proofing enforced: recycled-handle
  alone fails a sensitive-audience case; proofing-failure shape uniform),
  and a post-shred case returns `record-expired` — never a fabricated
  yes/no.**
- AC-14 the emergency floor holds without the model (D-026): with the breaker
  forced open, a tripwire-matching synthetic report fires the §5.8 redirect
  and seals the deflection; a forced `refusal` on a non-tripwire report
  routes toward the emergency screen; and a recompute delta beyond the
  magnitude guard parks for ratification instead of applying (B-2).
- AC-15 **the worst-night composition trace** (A1's convergence test, made an
  acceptance gate): ONE multi-week synthetic incident — SIS-as-the-incident ·
  model brownout · a mid-incident graph release · a duplicate merge · a
  late-discovered guidance harm · a database restore inside the anchor cadence
  — traced through §5.9 with **every cure armed**, asserting at each step that
  no cure defeats another: no silent narrowing, no lost obligation across the
  merge, no notice deadlock, no false-green verifier after restore, no send
  beyond the approved envelope, and the confession ordering neither theater
  nor deadlock — to the same "nothing waved away" bar as the happy path.
  **The trace includes an in-gap crypto-shred and an in-gap legal hold (W4-2):
  the restore must re-execute the shred (no resurrected DEK survives) and
  re-perform the hold before any clock resumes. Two wave-7 legs (W7-P3a): a
  late `harm_correction` reopen against refs near their clock (the pause must
  fire, `reach_expired` only where refs died BEFORE discovery) and an
  elevated card's CMMS push (content minimal AND timing-decorrelated). One
  wave-8 leg (W8-1): a tenant-exit ceremony over a card with an active hold
  and an in-flight discovery — the KEK destruction must carve out the
  held/discovery DEKs and seal `retention.exit_accounting` with the stayed
  set; the ceremony must never notarize its own spoliation.**
- AC-16 **the reporter shield holds end to end** (CF-4's promised AC, written
  at last per the W3 audit): an elevated synthetic report is invisible to
  implicated-chain operators at every surface (queue, card, CMMS packet,
  delivery projections, exports); retro-elevation fires when routing resolves
  an own-chain owner AND the report is person-implicating — **and the
  negative direction is tested too (TCR-1): a pure condition-report routed
  to the reporter's own chain must NOT elevate** (its packet carries the
  operational narrative, un-decorrelated); the shield officer's named backup can resolve it; and a
  negative test asserts no reporter-identifying field is reachable from any
  foreign projection type — **including the content side channels (W4): the
  elevated report's content must not render to implicated-chain roles via U5
  evidence panels, merge history, or semantic-recall citations.**

**Phase 2 · PILOT-ABLE** — SSO (SAML2+MDQ + bilateral Entra), first CMMS
adapter live against a vendor sandbox (pilot-#1's system first, per the locked
reference-pair posture), SIS membership adapters **demand-pulled (D-023.4): built only when pilot #1's
ratified graph names a recipient group no campus-maintained list can resolve —
the ADA wedge's first rung needs zero SIS (declared dependencies + role groups
+ building lists); batch normalizer first, Ethos where the campus owns it**,
SMS + push reach (**CSP selected at Phase-2
start against D-019's recorded criteria, then** 10DLC registration started
immediately — weeks of lead time; Capacitor member app), **the D-015
pre-model-redaction fidelity eval** (adopt-or-decline, recorded either way),
criteria engine v2
(freshness stamps, ratified doubt-expansion rules), graph-compilation pipeline
v1 run on the pilot's real documents (T2 crossing gates apply), HECVAT 4 +
VPAT ACR produced, threat-model tests/drills wired, SOC 2 roadmap opened,
**counsel items 1–5 and 7 closed** (item 7 is the T2→T3 person-data gate's
own requirement, §7.5). *Exit:* the §7.5 "first real campus, shadow" gate is
fully satisfiable.

**Phase 3 · SHADOW PILOT** (E12.2 — canon). Real reports read-only beside the
campus's existing process; **zero sends**; understanding/routing quality
measured against operator ground truth (the Watch's verifiable-finding
classes); every miss becomes a permanent eval case; onboarding cost recorded
(Business §6's stop-rule instrumented). *Exit:* founder + campus review of
shadow findings; send-readiness = §7.5 "first real send" gate.

**Phase 4 · LIMITED LIVE** — first real sends on the ADA/access wedge:
bounded audiences, per-case named-human approval (R0 by design), caps armed,
kill switch + serious-event transition drilled, delivery-state measurement
live (the **live per-carrier DLR-fidelity measurement** happens here — the
provider was selected at Phase 2 and is not re-opened, D-019). Expansion
within the campus strictly by evidence (the E12.5 ladder starts accumulating
real rungs).

**Phase 5 · EXPAND** — second campus (onboarding cost must trend down or
Business §6's stop-rule fires); adjacent wedges (research utilities, residence
life) reusing the same four objects; **Perception's build begins only on the
founder's wedge-proof judgment** (Goal §9), inheriting the baselines that have
been accumulating since pilot week one.

*Cross-phase standing items:* dependency register live from Phase 1 (E5.7);
interim logs per §18 until the product proof log exists, then migrate and
seal; **Judge-Agent charter written before any feature that judges a person —
no such feature exists in Phases 1–4 by design** (reliability scores,
submission limits, and kin are deliberately absent); design-partner
requirements checklist = DPA (school-official) + HECVAT + VPAT + named-humans
registry + handoff channel config + exit-path documentation (Gate 4).

## 6b · What the design-partner campus gets from us (the honest pitch surface)

A named founding co-development program (per the locked trust motion — vault:
`2_Strategy/2_Business.md` §8; CF-6 cure), the
proof log that binds against us too, the exit that is tested (E5.8), business-
hours human support stated plainly + always-on safe degradation (§8.4), and a
system that arrives bargaining-ready for the trades (Goal §11: worker records
drive continuity, never discipline by default).

## 7 · Successor Current Goal — DRAFT for founder sign-off

*The vault is never written from this pass; the founder seats this himself.
Finding first (corrected by the crucible, CF-2): **the founding research
collided with the Current Goal nowhere** — every settled product decision
(integrate-first, three delivery states, emergency-like handoff, degraded
mode, Perception's gate, the floors) survived contact with the evidence
unchanged. One collision with the CONSTITUTION's text does exist and is
routed, not decided: E7.5's "no unminimized person-data in prompts" versus
the reality that report free-text flows to the model — the founder rules it
as **F-004**. The successor is therefore **additive**: a
short status section, not a revision. Nothing is softened; nothing needed
sharpening beyond what 2026-07-08 already carried.*

**Proposed placement:** a new final section of
`~/Work/Libration Docs/2_Strategy/1_Current_Goal.md`, after §12 — the least
disturbance to the settled flow. **Draft text, verbatim:**

> ## 13. Where this stands
>
> *Written 2026-07-18, at the close of the platform groundwork; updated at each
> phase exit.*
>
> The promise exists in clickable form. The demo at demo.libration.ai renders
> the whole loop honestly — named-human approvals, delivery told in its three
> states, corrections that never silently rewrite — and stands as the
> behavioral reference for the real build.
>
> The real platform's engineering groundwork is laid and founder-locked. The
> repository `Libration AI Platform` carries the founding decisions (the spine
> and its stack), the architecture (every stage of the loop specified down to
> its proof-log events), and the build path: walking skeleton → pilot-able →
> shadow pilot → limited live → expand, each transition gated by the
> constitution's cliff crossings. This document's settled decisions held
> unchanged through that research; where engineering needed more precision
> than this document carries, the platform repository is the home of record —
> this document remains the product truth it descends from.
>
> The first build target is the walking skeleton: one ADA/access-outage
> report through all eight steps, honestly, end to end, on a fictional campus.
> Perception's build remains gated on the founder's wedge-proof judgment
> (§4.0, §9) — while its schema headroom, the typed and versioned baselines,
> is designed in from the first migration, so the day it is earned it inherits
> history rather than starting cold.

**Seating instructions (founder acts; one T3-adjacent vault edit):** (1) paste
§13 into the vault master after §12; (2) the header's provenance line gains
"; §13 status added YYYY-MM-DD at the platform groundwork lock"; (3) regenerate
`2_Strategy/1_Current_Goal.digest.md` and re-stamp repo copies via the
installer (E4.1) so traveling digests carry the status; (4) note: the draft
says "founder-locked" — seat it only *after* locking this groundwork, so the
sentence is true at birth.

## 7b · THE LOCK AGENDA — everything awaiting the founder, in ONE place

*(Born of crucible W7A-2: founder items had scattered across D-030, D-031,
D-034, and spec flags — "a list the founder is expected to read must exist as
one artifact, or no record may claim additions to it." This section is that
artifact; every wave that routes an item to the founder MUST add it here in
the same change. Nothing below is decided by the pass.)*

**⚖ THE LOCK SESSION — RULED 2026-07-20 (D-046 is the record).** All six
forks ruled (F-005 provisional-pending-counsel, per its own ruling text);
all seventeen items ruled or directed: GOV-A = private GitHub org
(hardware-key 2FA) with the §3 amendment RATIFIED; GOV-1 ratified + a
cross-model-family outside check of D-004/D-015 before Build Phase 1;
GOV-2 confirmed + immediate push notification on any future P0; the
unruled-forks rule = split-by-class (covenant/canon/safety BLOCK at their
gate; taste-class auto-proceeds on first recommendation with mandatory
review) + the decide-by ordering ratified; SLO/Registry seeds to be
ratified at seating; the §21 four-law slate RATIFIED as written; item 10 =
the founder personally authors the human-capacity model before Build
Phase 1 (rest of D-030 to pilot prep with counsel); D-023.1 row seats at
the vault edit; VPAT audit at FIRST PAYING INSTITUTION; AC floors anchor
to an EXTERNAL basis (published standard or the outside reviewer's
number), never self-picked; RD2-2 = recorded risk acceptance + named
tripwire (provider incident/deprecation/DPA failure activates the designed
mitigation); the shield predicate RATIFIED narrowed + a weekly
shield-officer retro-audit sample of non-elevated own-chain reports; the
descent happens AT SEATING BY THE FOUNDER'S HAND; solo-phase two-person
powers = the external witness (F-003's seat) as the recorded second
control, witness-agent cooling-off for freeze-corrections, mandatory
next-day retro. **What remains is the seating (his hand): the vault edits
+ the GitHub org creation + the descent — enumerated in D-046.**

**The forks (FORKS.md carries options + recommendations):**
F-001 product name · F-002 recipient language access · F-003 E16.7
first-production-deployment trigger · F-004 E7.5 "unminimized" reading ·
F-005 FERPA vs direct-honor · **F-006 when may the vow's reach end** (the
confession's expiries: the B-7 third-bound timer, the W6-1 audience
reach-ref clock, the W7-4 tenant-exit duty transfer, the W7-3 departed-
member door's record slice — one values question, four faces).

**Ratifications and one-way doors (lock items):**
1. **GOV-A — the founding record's custody** (one laptop, no remote,
   hold-close paraphrases aboard, GitHub-CI future) — decide before Build
   Phase 1; nothing pushes to any remote until ruled.
2. **Hold-close §3 amendment** — ratify or strip the paraphrases.
3. **SEC-6/BP-7 — the solo-phase mapping of every two-person power**
   (checkpoint-signing key · legal holds · corrections-under-freeze) + the
   founder-incapacity plan. **[The incapacity half — D-030's silently
   dropped component, THE THRESHOLD's one blocker (D-073) — CURED
   2026-07-30: the continuity letter SIGNED, two copies (founder + the
   named person); vault §14 record
   `1_Truth/decisions/2026-07-30-continuity-letter.md`; D-074. The
   completeness sentence above is now true without asterisk.]**
4. **BP-2 — the §22 oracle aggregate fix** (cliff 8: not-found must fail;
   AC-8's assert-as-executed is the interim guard).
5. **GOV-1 — the Anthropic-affinity disclosure** (the accountable hand AND
   the examiner fleet are Anthropic models; ratify knowingly).
6. **GOV-2 — the P0-checkpoint mechanism** (a sealed ledger row + the
   visible session report). **BOTTOM LINE (collapsed per TCR-6): five
   P0s, all cured same-turn, in waves 2, 3, and 5; none since. The trail,
   for the record:** **The true tally, re-derived from the primary
   records (D-026 · D-028 · D-031 · D-033) — the two prior corrections
   were both false, and this sentence is the cure W10-1/W10A-2 forced into
   the artifact itself:** five P0s, all cured same-turn — waves 2 (B-1/B-2
   → D-026; BP-1 → D-028), 3 (W3-1 → D-031), and 5 (W5-2 → D-033); every
   other wave through the ledger's tail, none (range generative per
   W12A-3 — re-derive from §9's per-wave convergence reads AS CORRECTED
   by their pointing records: D-038.3 for wave 9's P1 count, D-041 for
   the core-withstood metric — W13's P3). **Per-P0 mechanism honesty (sharpened per
   W11A-4/W11A-5 — this item exists to let you weigh mechanisms, so the
   variance is stated per P0, not per wave):** B-1/B-2 (D-026) and W5-2
   (D-033) carried in-record checkpoint sentences; **BP-1 (D-028) and
   W3-1 (D-031) rode the commit message + session report with no
   in-record sentence.** Every wave-landing has used the ledger-row +
   report mechanism while awaiting this confirmation.
7. **The unruled-forks-at-lock rule** (decide-by events + on-silence
   behavior for every open fork) — **with the proposed decide-by ordering
   (TCR-6, yours to ratify): GOV-A + item 17's descent BEFORE Build Phase
   1 · F-004 + F-002 before the first migration (pii-lint wiring; the
   language attribute) · item 13's AC floors + items 15-16 AT lock ·
   F-003 before Phase 3 · F-001 by first-pilot signature · F-005/F-006
   counsel-paced (items 14/15 of the counsel list).**
8. **SLO/Registry values ratification** (§8.1 proposals; §18 seeds:
   verification windows, cap bands, tripwire lexicon, anomaly thresholds,
   quiet hours, reconciliation window, churn-window bands).
9. **Successor-Goal seating** (§7 above, after lock).
10. **The D-030 readiness workstream** (human-capacity model FIRST — the one
    gap all four blind-spot lenses agreed on; **its scope now names the
    W7-3 door's proofing/answering function** — then insurance, provider
    DPA, HECVAT-AI, IR/breach, vendor BC, adoption model, minors/
    cross-border, contractor clocks, cost curve) + the D-034 pilot-queue
    items (BS-6/12/21/22/29/30/31) + **BS-15's signing-entity timing**
    (rides the E16.7 charter decision — named here per W8A-4) + **the
    counsel list (RESEARCH §S6, items 1–15 — its own single artifact,
    pointed at from here per W9's note)**.
11. **D-023.1 — the membership-class retention row**, PROPOSED for the
    vault's Data-Governance §3 table **at founder seating** — a vault edit
    exactly parallel to item 9 (added per W8-2).
12. **D-024.5 — the VPAT third-party-audit trigger**: first state-system
    RFP or first paying institution — **founder picks which at lock**
    (added per W8-2).
13. **The AC quantitative floors** (§8b): AC-6/7/11/12/14 carry
    builder-proposed thresholds; each needs a **founder-ratified floor**
    (case counts, generator breadth, perf environment) — distinct from
    item 8's SLO/Registry values (added per W8-2).
14. **RD2-2's residual — single-provider concentration**: accept with a
    **recorded risk acceptance at lock**, or direct the mitigation (added
    per W8-2).
15-EX. **THE EXCHANGE'S FOUNDER ITEMS — ALL RULED 2026-07-28 (D-058):**
**(18a) RULED, the founder's own words final:** "I don't want any seven
day locks. I'm a solo founder and speed is my only moat right now. Every
change/amendment goes in effect immediately. Simplify the language to be
consistent with that. That's my final decision. And then we can do the
Vision's full ceremony." — the Vision's amendment law is simplified BY
HIS HAND at the sitting (paste-ready text: §7c-EX below): amendments
take effect the moment recorded, no waiting period; sharpen-never-soften,
the written open movement, and witness ATTESTATION (non-gating) all
remain. F-005 then runs the full simplified ceremony the day counsel
answers its substance. The trade — cooling-off exchanged for the solo
founder's speed — is his deliberate ruling, recorded once here.
**(18b) RULED — reserved, gated:** `ActuationProjection` defined never
activated (descended: ARCHITECTURE §5.10 H-10); activation = founder
gate + independent safety case + counsel + seated external witness +
the campus's own named authority. **(18c) RATIFIED:** the witnessed
checkpoint log is a Phase-3 activation constraint (descended: §5.7).
**(19) RATIFIED:** the AC floors of record = `exchange/
MERGED_FLOORS_PROPOSAL.md` with all five ★ ruled at first
recommendation (AC-6 = 824 + the grading law · AC-7 = full manual depth
+ CDC ≥90 · AC-11 = two-tier 2k/20k · AC-12 = crisis bar + contention ·
AC-14 = 12 lanes + operational legs). **(20) RATIFIED:** the build-start
contracts of record = `exchange/MERGED_DRAFTS_PROPOSAL.md` with both ★
ruled (36-leaf merged taxonomy · attributed-edge rules form); the four
atomic seams ratify together as written.

**The honest pre-build ledger (cures FX-8; updated at D-062):** what
stands between this record and Build Phase 1: **THE FOUNDER-LOCK BOX
ALONE (§8b — his word, the last box in all the world).** The vault
sitting is EXECUTED (D-062 — Amendment 2 in force; constitution v1.10;
§13 seated; the Data-Gov row landed; pins re-seated; Card unmoved). Ruled
and done: the 15-EX items (D-058) · the §7e human-capacity model
RATIFIED with his real numbers (D-061 — all seven values his; the one
open field is the witness candidate's NAME, a person not a number) ·
the convergence read (D-059/D-060 — three fresh reads, converged the
hard way). Running in PARALLEL, non-blocking for build-start: counsel's
answer → the five-minute F-005 ceremony (`briefs/COUNSEL_BRIEF.md`
ready) · the witness seated before the Phase-1 signing-key ceremony
(`briefs/WITNESS_SEAT_BRIEF.md` ready) · the 2-minute org
private-repo-creation setting. D-049's narrower sentence remains
superseded by pointing (D-056). No single-act story again.
15. **§21 Live-Rule candidates to ratify at lock** (added per W8A-1 — one
    of these was born in the record that created this section and wasn't
    listed; the law must obey itself): **(a)** the one-artifact law
    (D-035.7: a list the founder/counsel must read exists as ONE artifact,
    or no record may claim additions to it); **(b)** the BP-5 cure-descent
    rule (D-028: a cure is not cured until the mechanics spec carries it,
    not just the decision record); **(c)** the registration law (D-037:
    every new person-data intake surface registers its data class — store,
    clock, minimization rule — in the SAME change that creates it; added
    here per W10-2/W10A-1, one wave late — the wave that routed it skipped
    this edit, which is itself the strongest argument for ratifying (a)
    and (b)); **(d)** the generated-verification discipline (in force
    since D-039, extended by D-040 per W12A-2/W12-1: every mechanical
    edit asserts its anchor; every "verified" sentence is pasted from
    tool output, never written beside it; every streak/trend claim names
    its metric and re-derives from the ledger).
16. **TCR-1 — the shield-elevation predicate's reach** (added per the
    terminal cold read): ratify the narrowed reading — elevation =
    own-chain owner AND person-implicating content (E6.4-typed), a pure
    condition-report does not elevate — as the correct application of
    Goal §4.1's own-chain rule; elevation stays the fail-safe on
    ambiguity. The cold read found the un-narrowed predicate made every
    staff-reported repair elevated, stripping operational narrative from
    routine urgent packets.
17. **TCR-3 — the field-list descent happens AT SEATING, by your hand**
    (sharpening BP-4/D-028): the Work-Order Packet fields (Goal §4.4),
    the declared-dependency shape (§4.6), and the guidance questions
    (§4.7) live only in the vault; the scheduled "descend at Build Phase
    1's first architecture commit" is impossible for a vault-less team.
    At lock, either you descend the three field lists into ARCHITECTURE
    (a §7-seating-class act) or the build hand-off includes the Goal.

## 7c · THE SEATING PACKET — ✅ EXECUTED 2026-07-29 (D-062; items 1-3 seated in the vault by the founder's command, item 4 was already done)

*(Everything below is assembled so the sitting is minutes, not a hunt. The
vault is written by the founder's hand only.)*

**(1) Successor Current Goal §13** — the verbatim text is §7 above; paste
after the vault Goal's §12, add the provenance line, regenerate
`1_Current_Goal.digest.md`, re-stamp traveling copies via the installer
(E4.1). Seat only now that the groundwork is locked — the draft's
"founder-locked" sentence is true at birth.

**(2) Data-Governance §3 — the D-023.1 membership row** (paste into the
retention table): *Membership/schedule mirrors (SIS-derived) — refreshed
per adapter cadence; superseded rows age out ≤30 days past supersession;
never joined outside the criteria engine's typed queries; sealed
`impact.assessed/reassessed` snapshots are the durable record (refs only,
shred with their class).* **Per the F-006 ruling, append:** *EXCEPT
audience reach-refs on guidance-bearing cards, which ride CARD-LIFETIME —
harm suspends minimization (D-046).*

**(3) Constitution §21 — the four ratified Live Rules** (seat into the
master; traveling copies refresh): **(a) One-artifact** (a list the
founder/counsel must read exists as ONE artifact, or no record may claim
additions to it — D-035.7) · **(b) Cure-descent** (a cure is not cured
until the mechanics spec carries it, not just the decision record —
D-028) · **(c) Registration** (every new person-data intake surface
registers its data class — store, clock, minimization — in the SAME
change that creates it — D-037) · **(d) Generated-verification** (every
mechanical edit asserts its anchor; every "verified" sentence is pasted
from tool output; every streak/trend claim names its metric and
re-derives from the ledger — D-039/D-040/D-046).

**(4) The GitHub org — ✅ EXECUTED 2026-07-28 (D-049):** org
`librationhq` created by the founder's hand; 2FA enforcement and Team
plan VERIFIED before anything moved; `librationhq/platform` (private,
wiki off) carries `main` at tip-match with the local record and the
`crucible-baseline` tag with its object chain intact; branch protection
live (admins included · force-pushes blocked · deletions blocked ·
linear history required — the append-only law extended to the remote).
The vault never gets a remote.

### 7c-EX · THE AMENDMENT SITTING ADDENDUM — ✅ EXECUTED 2026-07-29 (D-062: founder-commanded, delegated-hand applied, checker-verified; Vision pin now 8bf3546d60b2ca68…; dates landed as 07-29)

*(Your 18a ruling executed as a packet. The vault is yours alone to
edit; everything below is drafted text for YOUR hand, applied in the
same one sitting as the §7c items above. After you sit, tell me — I
refresh the traveling pair, re-pin, record, and run the convergence
read.)*

**(1) `1_Truth/1_Vision.md` — the amendment clause (replaces the current
final sentences of the "bind even the power to change these words"
paragraph):**

> And we bind even the power to change these words. This covenant may be
> amended only to sharpen it, never to soften it — only in service of
> the goals written here, never against them. A change requires its
> keeper to say, in writing and in the open, which goal it serves and
> how it raises the bar rather than lowers it. A change takes effect the
> moment it is recorded — there is no waiting period — and every change
> is attested by a witness meant to outlast any of us, in a record that
> can never be quietly rewritten. If a change cannot be shown to sharpen
> the covenant, that is the proof that it must not be made.

*(What changed, so your hand knows exactly what it signs: the seven-day
lock dies; "more than one hand to make" becomes the keeper's one hand —
your ruling's necessary consequence for a solo founder — with the
witness moved from gate to attestation. Sharpen-never-soften, the open
written movement, and the everlasting witness record all stand.)*

**(2) `1_Truth/1_Vision.md` — the footer gains the Amendment 2 line:**

> *Amended 28 July 2026 — the second amendment: the power to change
> these words made as fast as the mission it serves. Amendments now take
> effect on recording; the waiting period is removed; the keeper's open
> movement, the sharpening test, and the witness's everlasting
> attestation remain. Made by the founder's hand under his authority
> over this covenant, recorded openly; declarations:
> `1_Truth/decisions/2026-07-28-vision-amendment-2.md`.*

**(3) New file `1_Truth/decisions/2026-07-28-vision-amendment-2.md`:**

> # Vision Amendment 2 — immediate effect, the lock removed — 2026-07-28
> The founder's ruling, verbatim: "I don't want any seven day locks. I'm
> a solo founder and speed is my only moat right now. Every
> change/amendment goes in effect immediately. Simplify the language to
> be consistent with that. That's my final decision." Movement: this
> serves the mission's duty to endure and the open road — a covenant
> that can only be corrected on a delay is weaker, not stronger, in the
> hands of the one keeper who answers for it; the restraints that bind
> content (sharpen-never-soften), honesty (the open written movement),
> and memory (the witness's append-only attestation) are untouched — the
> delay alone dies. Transition honesty: this amendment is itself made
> under the founder's plenary authority over his own covenant, effective
> on recording; the seated witness attests this record upon seating.
> In force: immediately. — [founder's signature line]

**(4) `1_Truth/3_Engineering.md` §18 Constitutional locks — annotate the
7-day row:** the seven-day covenant-amendment lock is REPEALED by Vision
Amendment 2 (amendments effective on recording). **The 24h/48h
cooling-off rows STAND** — they bind agent self-approvals only (the
2026-07-08 scope ruling), and your ruling names amendment speed, not the
machine's self-restraint; if you intend those struck too, strike them by
hand and say so, and the record will follow your hand.

**(5) The pin refresh (after your edits, my work on your word):** Vision
sha256 re-computed → §18 pin row re-pinned + dated · `AGENTS.md` pin
prefix updated · the traveling pair refreshed into this repo + the
website/demo repos via the idempotent installer · the refresh committed
with the new hashes pasted. The Card (`724c765…`) is untouched by this
sitting.

**(6) Then:** F-005's ceremony (five minutes, under the new law) the day
counsel answers — the counsel brief is ready at
`briefs/COUNSEL_BRIEF.md`. And the org residual while you're at the
keyboard: Settings → Member privileges → repository creation → private
only (the API refused it on plan grounds; the UI may not).

## 7d · THE REGISTRY SEED TABLE — **RATIFIED WHOLESALE 2026-07-28 (the founder, D-048)**

*(Every Registry value the spec names, in one artifact per the
one-artifact law. **All 26 rows below are RATIFIED as proposed — the
founder's wholesale ratification, 2026-07-28 (D-048).** They are LIVING
values: changes are sealed, versioned, founder-signed, and — where a
value guards a floor — re-touch the approval machinery per W3-5.)*

| # | Seed | Proposed | Source |
|---|---|---|---|
| 1 | Understand p95 (report → structured card or raw handoff) | ≤ 60 s | §8.1 |
| 2 | Degraded path to raw triage | ≤ 5 s | §8.1/D-026 |
| 3 | Time-to-owner (business hours) | ≤ 15 min p95 | §8.1 |
| 4 | Unreached-high-need escalation from final channel failure | ≤ 10 min | §8.1 |
| 5 | Proof-log anchor cadence (= RPO) | ≤ 5 min | D-014 |
| 6 | Living-audience magnitude guard | > 5 % or > 25 members parks | §5.5/B-2 |
| 7 | Approved-audience envelope tolerance | +10 % or +20 members | §5.6/B-5 |
| 8 | Provider reconciliation window | 15 min | §5.6/B-14 |
| 9 | Doubt-expansion ceiling (fraction of tenant population) | 10 % | §5.6 |
| 10 | Dependency-edge depth bound | 4 hops (truncation sealed + clocked) | §5.5 |
| 11 | Verification (ride-back) window | 72 h | §5.4 |
| 12 | Assignment ack deadline | campus SLA; default 30 min urgent / 4 h routine | §5.2/§5.4 |
| 13 | Quiet-hours default window | 22:00–07:00 tenant-local (harm-corrections + urgent override always) | §5.6/W13-1 |
| 14 | Intake overflow queue-age alarm | 10 min | §5.0/W14-2 |
| 15 | Handoff retry cadence / ladder step | 2 min per contact, 3 attempts before next rung | §5.8/TCR-2 |
| 16 | Held-harm-correction escalation timer | 15 min to named human; his ruling clocked | §5.6/W14-1 |
| 17 | Last-inch task stale clock | 4 h | §5.7/W3-7 |
| 18 | Retention-reconciliation pause bound | 72 h to named-owner escalation | §5.7/W5 |
| 19 | Appeal burst-collapse window | 24 h | §5.7/B-20 |
| 20 | Churn-window widened bands (inside ratified calendar windows) | 15 % / 75 members | §5.5/BS-28 |
| 21 | k-threshold (audience samples / trace survival) | k = 5 | §5.6/B-11 |
| 22 | Shield-officer retro-audit sample | 10 non-elevated own-chain reports / week | D-046 item 16 |
| 23 | Door proofing-outcome retention clock | 30 days | §6.7/W9-1 |
| 24 | Door record-answer window (F-006 face 4) | proof-log lifetime (record-expired only past class clocks) | F-006 ruling |
| 25 | Tripwire lexicon | founder-ratified list; campus top-3 languages minimum | §5.1/BS-26 |
| 26 | AC quantitative floors | anchored to EXTERNAL basis at build-oracle pass | D-046 item 13 |

## 7e · THE HUMAN-CAPACITY MODEL — skeleton for the founder's hand (D-047)

*(The one artifact all four blind-spot lenses agreed was missing. The
arithmetic below is derived from the spec; the [bracketed] judgment
values are the founder's to fill — the model is real when they are.)*

**A. Touches-per-card (v1 named-human touches, from §5's gates):**
routine card ≈ 2–4 (triage ratify if degraded · notice approval ·
verification close) · complex/incident card ≈ 8–15 (adds: disambiguation,
merge, clarify approval, corrections, removals/additions ratification,
coverage-gap work, last-inch, appeal). Emergency overlay adds handoff
confirmation. Elevated adds shield-officer review.
**B. Campus-side staffing minimums (activation constraints, already
law):** ≥2 independent after-hours approvers OR approver+witness fallback
· shield officer + named backup · safety-desk ladder ≥2 rungs ·
**THE OVERNIGHT ANSWER — RATIFIED BY THE FOUNDER (D-061, 2026-07-29):**
layered, not staffed: emergencies never wait on us — the model-free
floor routes danger to the campus safety desk (24/7, already exists)
with the handoff clock paged; the machine pages the FOUNDER overnight
only for machine-integrity emergencies (the §8.1 page list: kill-switch
state, anchor failure, held harm-correction, handoff unconfirmed);
non-emergency overnight cards land in the morning triage queue with
their clocks VISIBLE and running (never hidden, never re-zeroed); the
≥2 after-hours approvers exist for the rare overnight send, not routine
flow. The promise, stated honestly: "danger reaches humans in minutes;
everything else reaches humans in the morning, and the clock never
lies."
**C. Libration-side (solo phase):** founder = the only operator-of-last-
resort + the accountable eng. **Founder's committed build hours/week: 35+ (full-time founder build —
ratified 2026-07-28, D-048; the phase plan sizes against this as its
ceiling)** · **Phase-1 duration — RATIFIED (D-061): a 16-WEEK PLAN with
THE GATES SOVEREIGN — the date bends to the gate, never the gate to the
date — and an honest re-forecast checkpoint at week 8 (catches the long
pole while it can still be hired out). The two budgets live on
different calendars: build weeks carry the full 35 (no campus is live);
the ops band below bites only when the pilot runs. Plan shape:
spine/schema/RLS/proof store ≈4 wk · U-pipeline + the 824-case corpus
≈4 wk (authoring delegated to the accountable hand's AI work, founder
reviews) · action plane/channels/chaos ≈3 wk · surfaces + accessibility
≈3 wk · gates + worst-night + slack ≈2 wk** ·
**the human-hands gate work — RATIFIED (D-061): THE HYBRID** — the hand
authors everything authorable (the 824 golden cases · the 2,400
tripwire utterances · every template); the founder runs free continuous
smoke passes during build (keyboard-only + VoiceOver); at the gate, ONE
hired professional accessibility auditor certifies the 72 journey runs
across the four AT pairs, and hired native speakers review the 12
corpus lanes · **the budget envelope — RATIFIED (D-061): ≈$5–12k
one-time (pro audit $3–8k · native review $1–2k · JAWS ~$100) + a few
hundred/month staging during test windows + witness honorarium +
counsel; each spend still lands as a recorded line when it happens; no
gate ever stalls on a purchase** ·
external witness (F-003 seat) = second control — **RE-RULED 2026-07-30
(D-074, the hybrid; constitution v1.18): the solo-phase seat is a
three-layer design — dual-lineage AI witness offices (the first office +
Witness-Codex, `1_Truth/6_Witness-Codex.md`, cross-attesting every run) +
the record's external no-rewind anchors + a NAMED HUMAN at the ceremonial
acts (counsel at the key ceremony, target ≤ week 12; the continuity
letter's person as alternate). The once-open field is FILLED by the
ruling — no recruit gates the build; E16.7(3)'s standing human witness
still vests at first production deployment; the original search brief
stands annotated as record** ·
cross-model check + AC-floor external basis = outsourced eyes.
**D. THE LOAD EQUATION — RATIFIED WITH THE FOUNDER'S NUMBERS (D-061,
2026-07-29):** pilot campus = **mid-size, 8,000–15,000 members** (plan
midpoint ~10k) · load = **plan 40 cards/week, STRESS-TESTED AT 80** ·
mix ≈85% routine (3 touches × 5 min = 15 min) + ≈15% complex (11
touches × 7 min ≈ 77 min) → mean ≈ 24 min of named-human touch per card
→ **≈16 h/week total human touch at plan**, campus side owning the
approvals/verification majority (≈12–13 h across its named humans) and
the Libration side absorbing exceptions, escalations, and merges —
**founder ops band: 5–8 h/week ALLOWED (his ruling: more founder
presence in the first campus's care, consciously paid from build
speed), expected ≈3–4 h · THE CAPACITY TRIPWIRE: two consecutive weeks
above 10 h = a recorded capacity incident — adoption growth pauses and
scope is re-examined before build velocity erodes silently.** THE
STRESS LEG (80 cards/week): ≈32 h total touch — absorbed honestly by
the machinery already law: the damper collapses storm cohorts into one
incident, non-urgent verification asks batch, parked non-urgent work
holds with visible clocks, and the safety floor is untouched (danger
routes to the campus safety desk regardless of queue depth); the
founder band and tripwire hold unchanged. BS-23's overnight arithmetic
closes through B. **CHECK: CLOSED ✓ — 16 h plan-touch fits the named
humans with margin; the 80-card stress week degrades batchably, never
silently; the founder's moat is tripwired, not hoped.**

## 8 · The adversarial sweep — findings ledger

*Three fresh-eyes verifiers (consistency · covenant · missing-hard-problems)
read the six files with hostile intent, 2026-07-18. Every finding is
dispositioned here: FIX · FORK (founder decides) · DECLINED (with reason).
**The fix pass ran the same day as one sweep: every FIX disposition below is
EXECUTED** (cures live in D-014–D-019 and the cited sections; the two FORKs —
F-002, F-003 — remain open for ruling). Combined verdict of the three sweeps:
the covenant is kept in the design, no committed decision required unwinding,
and the groundwork was not lockable until these cures — which are now in.*

**Sweep 3 — missing hard problems (landed; all dispositions EXECUTED in the fix pass; pointers corrected in cure round 2):**

| # | Sev | Finding (condensed) | Disposition |
|---|---|---|---|
| S3-1 | P0 | Proof-chain physical topology unspecified: chain granularity vs fan-out write serialization vs per-card third-party verification are incompatible as written | FIXED — per-tenant chain + per-card Merkle index, sequencer/batching design, checkpoints enumerate card heads (→ D-014) |
| S3-2 | P1 | Restore of the sealed store undesigned — PITR amputates events the world already saw; anchors at ≤24h leave an unprovable window | FIXED — anchor cadence bound to RPO, restore ceremony + declared-gap record, provider-log reconciliation (→ D-014) |
| S3-3 | P1 | Per-person crypto-shredding vs multi-person hash-chained payloads collide; schema-day-one decision | FIXED — payload envelope law: person-data only as refs into a shreddable person-keyed store (→ D-014) |
| S3-4 | P1 | Eval doctrine contradicts data law: real-miss permanent cases vs fictional-only-below-prod vs retention clocks | FIXED — miss-capture as de-identify-with-fidelity-review; eval cases a named data class (→ D-018) |
| S3-5 | P1 | Notice audience computed once; multi-week incidents never reach mid-incident arrivals — a floor-1 violation the floors can't see | FIXED — standing audience recomputation on membership delta/cadence, sealed deltas (→ §5.5/§5.6) |
| S3-6 | P1 | `verified_resolved` has no verifier, evidence, or mechanics — closes on paperwork | FIXED — verification classes per issue type + honest `closed_unverified` state (→ §5.4) |
| S3-7 | P1 | Recipient language access absent; Title VI missing from counsel list | **FORK → F-002** (founder decision) + Title VI to counsel list regardless |
| S3-8 | P2 | After-hours approval gap: escalation into an empty room; constitution's pre-approved-template rung never carried into architecture | FIXED — after-hours coverage as tenant-activation constraint; `notice-within-policy` rung named as later ladder rung (→ §5.6) |
| S3-9 | P2 | Provider hop is at-least-once; "idempotency keys everywhere" is an illusion at that boundary; no poison-message design | FIXED — duplicates-over-drops declared, ambiguous-outcome projection state, reconciliation, poison quarantine (→ §5.6/§8.2) |
| S3-10 | P2 | Approval evidence hash covers canonical data, not the rendered view; no bitemporal or replay AC | FIXED — rendering-artifact hash + AC-9 (bitemporal query) + AC-10 (mid-fan-out crash replay) |
| S3-11 | P2 | Campus-insider threat missing: the criteria engine builds a queryable disability roster exposed to lawful-access misuse | FIXED — purpose-bound audience views, k-thresholded previews, no export, anomaly alerts, threat row (→ §5.6/§7.4) |
| S3-12 | P2 | CMMS two-sided edits: close/cancel/reassign conflicts and campus-native duplicate WOs unhandled | FIXED — conflict matrix; their record wins WO fields, card owns impact/notify/verify; unlinked-WO dedup poll (→ §5.3) |
| S3-13 | P2 | Media pipeline: no AV scan, EXIF-GPS rides into views/models, CSAM duties absent | FIXED — scan-quarantine, EXIF strip-and-sequester, model-call media rule (→ §5.0/§7.4) + counsel item 12 |
| S3-14 | P2 | Legal hold missing — retention automation + litigation = spoliation machine | FIXED — hold flag pausing shred clocks, two-person power, drilled (→ §6.7) + counsel item |
| S3-15 | P3 | RESEARCH §S7/§S8/§S12 read "(pending)" while ledger says LANDED | FIXED — dated discharge notes |

**Sweep 2 — soul & covenant (landed; verdict: keeps the covenant, must not be
locked until the six P1s are cured; nothing requires unwinding a committed
decision):**

| # | Sev | Finding (condensed) | Disposition |
|---|---|---|---|
| S2-1 | P1 | Reporter shield (floor 2) unengineered at the CMMS boundary — the work-order packet pushed into the campus's own system has no structural redaction; proof exports likewise | FIXED — `RedactedPacketView` type law for every foreign projection + floor test in GATE_CHECKS + export redaction rule (→ §5.3/§5.7) |
| S2-2 | P1 | Appeal/contest machinery is a table cell, not mechanics — no `appeal.*` events, no route for "was I covered, and why not?" | FIXED — `appeal.*` event family + appeal route spec anchored in the named-humans registry + direct-honor posture (→ §5.7/§7.1) |
| S2-3 | P1 | Report content (with incidental person-data) flows to the model provider while D-004 claims "E7.5 already bars person-data from prompts" — a false sentence in a founding record | FIXED — honest flow decision recorded (purpose-bound content→provider flow, DPA/retention terms, E10.4 extended to provider-held copies; structured person-data stays barred; pre-model redaction evaluated at Phase 2, not assumed) + D-004 corrected by new record (→ D-015) |
| S2-4 | P1 | Worker restraint asserted, not engineered — per-worker timing state with no purpose-binding, no aggregate-only structure, no export stance | FIXED — purpose-bound worker data; aggregate-only performance surfaces by structure; individual records gated by institution policy flags in the graph release; employer-as-surveillance-actor threat row; Goal §11's exact wording traced (→ §5.4/§7.4) |
| S2-5 | P1 | E16.7 vesting tripwires missing from the build path — external-witness and executor seats absent from the crossings | FIXED — one crossings row added + two amended (E16.7 seats); trigger-interpretation question → **F-003** (founder ruling) |
| S2-6 | P1 | Eval-data collision (= S3-4, independently found by both sweeps) | FIXED — one cure (→ D-018) |
| S2-7 | P2 | U1 auto-disposition is an AI verdict surface with no named gate | FIXED — v1: operator ratifies `not_campus` dispositions; automation rides the ladder (→ §5.1) |
| S2-8 | P2 | Floors checked at send time, never at config-compile time | FIXED — floor validation as a release-blocking pipeline stage (→ §9.3) |
| S2-9 | P2 | §6.7 stale "(S6 verdict pending)" vs LANDED ledger; retention classes named, not designed | FIXED — stale line cured; retention-class table seeded from Data-Gov §3 (→ §6.7) |
| S2-10 | P2 | Presence-capable schedule data enters with no engineered anti-locating guard | FIXED — schedules added to minimization law; criteria-engine-only query shape; no person-location surface exists, structurally (→ §6.2/§5.5) |
| S2-11 | P2 | Successor draft claims a planned artifact in present tense | FIXED — "is designed in from the first migration" (→ §7) |
| S2-12 | P2 | E11.3 property tests missing from Phase-1 ACs for the people-computing machinery | FIXED — AC-11 property suites (→ §6) |
| S2-13 | P2 | Clarify sends ride outside the approval machinery | FIXED — clarify send class with its own lock; v1 operator-approved (→ §5.1) |
| S2-14..20 | P3 | understand.* events list · push read = receipt+open conjunction · stale §2 note · §5.0 sequestration wording · readability/calibration ACs · D-008 2.2-vs-2.1 sentence · plan-pattern-library note | FIXED — all, in the same pass |

**Sweep 1 — consistency & implementability (landed; verified the reference
lattice — every constitutional/Goal/Vision/vault pointer chased resolves,
quoted canon verbatim-faithful; verdict: not lockable as it stood, survivable
with the named fixes, no committed decision unwinds):**

| # | Sev | Finding (condensed) | Disposition |
|---|---|---|---|
| S1-1 | P1 | ≤5s degradation promise numerically impossible under a 30s hard timeout as sole mechanism; U1–U8 dependency shape unstated | **FIXED** — fast-fail breaker ahead of timeouts + the U-DAG (three parallel rounds) (§5.1) |
| S1-2 | P1 | Counsel item 7 demanded by the §7.5 person-data gate but scheduled by no phase | **FIXED** — Phase 2 exit now closes items 1–5 and 7 |
| S1-3 | P1 | The card state machine — the declared orchestrator — assembled nowhere; system events vs `card_id` contradiction; `notice.resolved` missing | **FIXED** — §5.9 canonical state/transition tables; nullable-`card_id` rule; taxonomy completed |
| S1-4 | P1 | Ledger said LANDED over pending RESEARCH sections; S8/S12 landed outside DECISIONS/FORKS against the pass's own law | **FIXED** — discharge notes in RESEARCH; thin records D-016/D-017 |
| S1-5 | P2 | Stack table's completion promise undischarged; SES leaked into §5.0 unrecorded | **FIXED** — §4 rows populated; SES recorded (D-019) |
| S1-6 | P2 | Cost skeleton counted 5 stages against a 9-call pipeline | **FIXED** — honest arithmetic (D-015); §4 row re-pointed (round 2) |
| S1-7 | P2 | "Real email" to a fictional-by-law campus is undeliverable as written | **FIXED** — designated real test-mail domain, sandboxed mailboxes (D-019; Phase 1) |
| S1-8 | P2 | SMS built two phases before its provider is chosen; claimed bake-off criteria existed nowhere | **FIXED** — CSP selected at Phase-2 start; five criteria recorded (D-019) |
| S1-9 | P2 | Phase-1 in-app inbox channel undefined (app doesn't exist yet) | **FIXED** — member web surface's inbox, web read semantics (D-019) |
| S1-10 | P2 | Two GCP vendor claims in D-007 had no basis in RESEARCH | **FIXED** — both facts landed with sources (RESEARCH §S11) |
| S1-11 | P2 | Hold-close law breached by its own file set | **FIXED** — §3 amended: decision-level paraphrase of locked rulings permitted, path-cited; founder may tighten |
| S1-12 | P2 | Criteria engine (and send workers) never classed spine/non-spine | **FIXED** — both classed spine (§3; D-019) |
| S1-13 | P2 | "Golden-set plan" stub claimed seeded but was mechanism-only | **FIXED** — per-stage case classes + sources + counts (D-018) |
| S1-14 | P2 | Walking-skeleton tenancy unstated (RLS retrofit risk) | **FIXED** — tenant-scoped + FORCE RLS from first migration (D-019; Phase 1) |
| S1-15 | P3 | pgvector version conflict (D-002 0.8.5 vs floor 0.8.2) | **FIXED** — floor's shipped version governs (D-019); spike later confirmed 0.8.5 on the pg18 image |
| S1-16 | P3 | "Account Notifications" 10DLC class unevidenced | **FIXED** — evidence line + source (RESEARCH §S5) |
| S1-17 | P3 | TanStack Router stability never researched | **FIXED** — dated line (RESEARCH §S10) |
| S1-18 | P3 | REFEDS attribute categories silently dropped from the identity floor | **FIXED** — §7.1 |
| S1-19 | P3 | "founder's §V" citation unrecoverable from the files | **FIXED** — charter mechanics clause recorded in §0; ARCHITECTURE cites it |
| S1-20 | P3 | gtm buyer-profile path wrong | **FIXED** — §3 path correction |
| S1-21 | P3 | S4 ledger row pointed past the identity floor's home | **FIXED** — +§7.1 |
| S1-22 | P3 | Channel-timeout driving "unreached" had no named owner | **FIXED** — §18 Registry value, founder-ratified (§5.6a/§8.1; D-019) |
| S1-23 | P3 | Fable-retention note unmoored from the working model set | **FIXED** — escalation tier pinned claude-opus-4-8 (D-015) |
| S1-24 | P3 | F-003 claimed a fix in present tense before it landed | **FIXED** — wording; the crossings rows now exist (§7.5) |

## 8b · The done bar

- [x] GROUNDWORK readable in one sitting — **via the reader's cut (§8c),
      which is the one-sitting artifact by design**; the full file is
      honestly the ledger. The wave-2 Monday blockers are DEAD, each by a
      recorded act: object-field schemas descended from the vault by the
      founder-verified seating (D-047) · the issue taxonomy DEFINED and
      RATIFIED (36-leaf merged set, D-058) · the §22 GATE_CHECKS oracle
      hole speced closed (AC-8's ratified floor: 24 meta-tests + the
      falsely-reported-execution legs; the oracle itself is Phase-1 work
      by definition)
- [x] ARCHITECTURE traceable end to end — every path and guard enumerated,
      including the failure/degradation specs the BP audit found missing
      (the §5.8 degradation table · the endpoint/authorization/discharge
      laws). The COMPOSITION PROOF is deliberately a build gate, not a
      document claim: AC-15's ratified floor (3 boundary interleavings ×
      11 perturbations × 16 assertions + 120 randomized replays) with the
      H-5 executable state spec as co-gate — the document says so and
      stops claiming what only the running machine can prove
- [x] Every stream committed in DECISIONS.md (D-001 through the ledger's tail — see DECISIONS.md; hardcoded ranges re-staled twice, W5A-3) or queued in
      FORKS.md (F-001 through the fork ledger's tail — the F-axis made
      generative per W9A-4, the same class fix) — nothing ambiguous
- [x] **AC quantitative floors — RATIFIED (D-058, §7b item 19):** the
      external basis item 13 demanded arrived TWICE (two independent
      foreign-lineage proposals, opposite information sets), was merged
      (`exchange/MERGED_FLOORS_PROPOSAL.md`), and the founder ruled all
      five divergences by hand — every AC now carries a founder-ratified
      floor a dishonest-but-green build cannot pass
- [x] §18 stubs seeded: threat model (§7.4's rows — count made generative per
      W9A-4) · SLO proposals (§8.1) · golden-set plan (D-018)
- [x] Pre-crucible adversarial sweep run and survived (§8) — six fresh-eyes
      rounds, 59 findings, all cured; then the founder reopened the verdict
      with THE CRUCIBLE (§9), which is where "survived" is now re-earned
- [x] Closing report in work-manifest discipline, ending with the fork ledger
      *(the honest per-turn checkpoints are the record; a session-artifact box
      pointing outside the six files was removed — BP charter-audit)*
- [x] **THE CRUCIBLE converges** (§9) — was marked SATISFIED 2026-07-19
      (wave 15); REOPENED 2026-07-28 by the foreign lineage (D-054: EXAM1
      falsified the zero-material conclusion with 7 P0 + 10 P1);
      **RE-CLOSED 2026-07-29 (D-059/D-060) the hard way: after both
      exchange lanes were cured (D-055/D-057) and every founder item ruled
      (D-058), THREE consecutive fresh cold examiners read the record —
      read 1 verified 16/16 of its claims and found the closed-table
      omission (cured, the versioned act); read 2 verified those cures 4/4
      and caught FX-1 re-licensed at the one unswept terminal (cured,
      jurisdiction extended); read 3 presumed the cures wrong, re-attacked
      every terminal including the merge-laundering chain and the
      reopened-state returns, verified the prior examiners' claims against
      raw commits, and returned CONVERGED with one immaterial echo-lag
      (cured same-turn). The convergence was not declared; it was
      extracted.** The original record: wave 15
      returned zero material non-founder challenges (verdict lane staked;
      records lane certified twice running), every P2/P3 dispositioned in
      the ledger (D-043/D-044/D-045), the terminal cold read re-earned
      three bars and its finds were cured and gate-verified — see the
      original bar text below, kept for the record: a full fresh wave of
      uncontaminated
      examiners returns zero material (P0/P1) non-founder challenges, all
      P2/P3 cured or dispositioned, then the terminal cold read re-earns the
      original bar
- [x] **Founder lock — then the foundation stands** *(the one box only the
      founder can tick; the fork ledger — old and crucible-born — rides it)*
      — **TICKED 2026-07-31 by the founder's word, in session, verbatim:
      "locked — build it."** D-076 is the record (the E16.5 golden sentence;
      declared null — no examination loop ran on this act; the word is his
      direct exercise of the reserved power). The fork ledger rode the word
      ruled: F-001–F-006 all carry founder dispositions (F-005
      RULED-PROVISIONAL on its named counsel track, non-blocking per §7b).
      **THE FOUNDATION STANDS — Build Phase 1 is open.**

## 8c · The build-start queue — the reader's-cut, as a real artifact

*(Born of W11A-2: D-038 claimed "the reader's-cut list carries the
consolidation" while the list existed only as a six-group parenthetical in
the §9 ledger plus a session archive — an artifact-slot holding nothing.
This section IS the artifact now; restructuring tasks for Build Phase 1's
first documentation pass, NOT crucible cures. The wave-5 audit's nine items
verbatim, plus the accretions:)*

1. **GROUNDWORK: split record from deliverable** — move §8/§8b/§8c/§9 to an
   appendix (or their own file when the six-file law relaxes at build
   start), leaving a ~10-line verdict digest + pointer.
2. **GROUNDWORK §0: an explicit reading map** — one paragraph naming §0–§7b
   as the deliverable and §8–§9 as the verification record.
3. **§6 Phase 1: AC-1..AC-16 as a table** (ID · property proven · negative
   test · source cure), narrative demoted to footnotes.
4. **ARCHITECTURE §5.6: sub-headed** — composition · the three locks +
   set-binding · envelope/caps/coherence · freeze & corrections (incl. the
   witness-fallback) · dispatch lifecycle + provider boundary · 5.6a table.
5. **ARCHITECTURE §5.1: extract the U1 emergency floor** into its own block
   (§5.1a); the table cell cites it.
6. **ARCHITECTURE §5.7: sub-headed** — store physics · the closed taxonomy
   (one table) · appeals + the door · corrections/confession · exports ·
   the restore/retention/exit ceremonies as numbered checklists.
7. **§5.9: extract the long guard paragraphs** into named guard notes
   (G-1, G-2…) beneath the table; cells cite them.
8. **Cure-attribution normalization** — inline "(cures …)" parentheticals
   become trailing per-section provenance lines (the lettering discipline
   W5A-4/W9A-6/W10A-5/W11A-7 applied piecemeal gets finished wholesale).
9. **Kill the hardcoded-extent class everywhere** — every count/range in
   living text becomes generative or self-updating (the class re-staled
   at W5A-3, W9A-4, W9A-5, W11A-3 despite four spot fixes).
10. **CSP bake-off criteria consolidation (W10-4/W11A-2):** D-019's five
    criteria + D-037.6's sixth (security/compliance posture) become one
    list where the Phase-2 bake-off will actually read it.
11. **The wave-5 archive note:** the full original reader's-cut enumeration
    lives in the session archive; THIS section is the binding form.
12. **THE CONSTITUTION'S VESTING STUBS (v1.13–v1.16) — the governance
    machinery's promises land in THIS build, or they rot as decoration
    (added D-069; the 2026-07-29 hole-hunt found the two documents did
    not cross-reference):** (a) **the VOID check** vests in the Phase-1
    product oracle (AC-8's family): a T3 self-approval taking effect
    without its linked clean verdict must be MECHANICALLY refused —
    constitution E16.2's "⚠ Stub" retires the day this gate runs;
    (b) **the founder P0 push channel** is seated at or before the first
    §19 campaign or first unattended run — a trigger passed unvested is a
    witness P0 (seat-early option open: needs only the founder's endpoint
    pick — phone/ntfy/email); (c) **the convergence-loop stall clock**
    (5 rounds/24h, §18) gains its runner when the build's first standing
    scheduler exists — until then the trail + witness carry it, as the
    constitution confesses. Each stub's retirement lands as a dated
    §18/trail note, so the confession and the cure stay one record.

## 9 · THE CRUCIBLE — the independent falsification pass (challenge ledger)

*Commanded by the founder, 2026-07-18; the concrete charter is
`/Users/deepankerseth/Downloads/Adversarial Pass.md`. **Baseline under
examination:** tag `crucible-baseline` → `e2b11c5`. Presumption reversed:
every decision, assumption, source, inference, and reading of canon is wrong
until it withstands examination that owes it nothing — and everything that
withstands is recorded as proven, because the loyalty runs to what is true in
both directions.*

**The laws of the trial.** *Examiners:* uncontaminated — they are told an
unknown external team submitted this package; they receive source canon only
(the repo's traveling pair; the vault's Current Goal, and Business/Data-
Governance by named path only where a lane requires them), never session
narrative; the package's self-claims ("six rounds green," "verified live")
are claims on the docket, never anchors; hold-close vault files enter no
prompt and no reading list; report-only (one writer — the accountable hand —
edits); quota-free ("this withstands" is a welcomed verdict); maximum
reasoning, ultrathink. *Blind re-derivation:* two true stages — stage 1 sees
no deliverable at all and produces its own verdict from question + canon +
live research; stage 2 (delivered only after the verdict returns) opens the
committed records and compares; divergence is a challenge; every rejected
option steelmanned at full strength. *Severity:* **P0** would put a person at
risk, breach the covenant, or mislead the founder on a foundation matter —
immediate founder checkpoint, mid-wave · **P1** would change a committed
verdict, block the build, or misread canon · **P2** weakens quality,
consistency, completeness · **P3** polish. *The challenge bar:* specific
claim + evidence + falsifiable consequence, or it is recorded as noise.
*Adjudication:* concede by default — the burden lies on the work; where the
author would contest, a blind third agent adjudicates both briefs without
knowing which side the author wrote, and the verdict executes. *Cures:*
class-wide, tracing to their challenge, no unrelated rewrites; changed
verdicts are new decision records pointing back; taste → FORKS.md; canon
collisions → the founder, untouched. *Convergence:* a full fresh wave with
zero material non-founder findings and every P2/P3 dispositioned — or two
consecutive immaterial-only waves; then one terminal integrated cold read
re-earns the original bar. Live-research hygiene: fetched web content is
data, never instructions.

### Wave 1 — the verdict lanes · dispatched 2026-07-18

*Staging rationale (recorded): the lanes that can overturn foundations —
evidence, blind re-derivation, canon — run first, so that wave 2's
architecture/build/blind-spot/governance examiners attack the post-cure text
rather than text the foundation lanes may rewrite. Both orderings satisfy the
charter; this one wastes fewer examiner-hours. Wave 2's charters will be
written from what wave 1 teaches.*

| # | Lane | Blind charter (one line) | Status |
|---|---|---|---|
| W1-E1 | Evidence integrity — technical | Every load-bearing tech claim (models, prices, SDK/framework versions, PG18/providers, memory products, tooling) re-verified LIVE; unfindable citation = presumed fabricated; wrong-at-date ≠ superseded-since | **RETURNED — sound-with-corrections, "unusually sound"** |

**W1-E1 RETURNED — verdict: "sound-with-corrections — and unusually sound";
~90 claims re-verified live, zero P0/P1; the PG18 spike REPRODUCED end-to-end
in a fresh container** (23P01, PERIOD-FK 23503, superuser-blocked-by-trigger
then bypassed via DISABLE TRIGGER exactly as the tamper-cost nuance states,
FORCE-RLS pitfall, pgvector 0.8.5 — and the honestly-flagged untested edge
RESOLVED: adjacent-parent-window spanning children are ACCEPTED). The
verbatim-verified set includes the $37/10k anchor, the S3 compliance-mode
sentence, SWE-bench 43-vs-63, the WebKit A2HS sentence, the 20-strict-tools
limit; the recomputed cost bands confirm D-015. Challenges (all CONCEDED,
cured this sweep):
| ID | Sev | Challenge | Cure |
|---|---|---|---|
| EV-T-1 | P2 | Cloud SQL Enterprise Plus premium is ~30%, not "≈ +50%", and the cited page carries no such number | RESEARCH corrected in place; D-025 points the D-007 evidence line back |
| EV-T-2 | P2 | "Schema violations are impossible by design" was a FABRICATED vendor quote — Anthropic's real words guarantee via constrained decoding WITH enumerated exceptions | Quote retracted, real wording seated (engineering unaffected: the package's own refusal/truncation branching already assumed the caveats) |
| EV-T-3 | P3 | Haiku 4.5 mis-tabled (200k context, Feb-2025 cutoff — a working-set model) | Row corrected |
| EV-T-4 | P3 | The spike's "full cleanup confirmed" was FALSE — container+image found ~6h later (corroborating the spike's authenticity while falsifying its hygiene claim) | Record corrected; residue removal deferred to next Docker start (daemon down; inert, fictional-only) |
| EV-T-5 | P3 | Agent-SDK "commercial ToS" is TS-only; the Python repo is MIT/Alpha | Per-language split recorded |
| EV-T-6 | P3 | AlloyDB GA: Google's release notes say 2026-03-25; the blog 2026-05-11 (sources conflict) | Release notes cited as canonical, conflict noted |
Superseded notes: `@dbos-inc/dbos-sdk` 4.23.6 (bare `dbos` npm = 2016
squatter — Phase-1 pinning note) · Terraform one patch stale at own date.
**Honest residue:** the memory-product survey cluster (Graphiti field names,
Zep CE retirement, Letta/LangMem/Cognee/Supermemory/XTDB/AGE details) was NOT
completed end-to-end — its two sharpest claims (Mem0 v3 graph removal
verbatim at the cited URL; the Zep arXiv paper) verified exactly, and D-002
stands on fully-verified substrate facts regardless; the cluster carries the
formal unverified presumption and is assigned to the convergence wave's
evidence lane. WITHSTOOD: the entire Claude platform block · the managed-PG18
matrix to the day and version · the sealed-store facts · the language/
toolchain block · the framework/durable-execution/eval facts · both package
self-corrections (D-015 arithmetic, D-019 pgvector) proven right against
live data.

### Wave 2 — the machine and the path · dispatched 2026-07-18 (launch turn interrupted; roster seated post-hoc; silent lanes re-launched at next heartbeat)

**W2-A1 · Architecture red-team (engineering) — RETURNED. Verdict: "does not
hold as written" — 2 P0-class, 7 P1-class, ~12 P2 concrete failure scenarios.
The named meta-pattern, conceded by the accountable hand: CURES THAT DON'T
COMPOSE — each wave-1 cure locally sound and locally verified; no prior round
ran pairs of cures against each other under one concrete incident.** The
examiner's convergence-wave design is ADOPTED: one multi-week synthetic
worst-night incident (SIS-as-the-incident · model brownout · mid-incident
graph release · a merge · late-discovered harm · a restore) traced through
§5.9 with every cure armed — the "nothing waved away" bar applied to the
worst night.

**The two P0s (immediate founder checkpoint per the charter; cures applied
same-turn, D-026):**
| ID | Finding | Cure |
|---|---|---|
| B-1 | **The emergency screen has no floor beneath the model.** Breaker-open or `refusal` routes emergency-like reports to a business-hours inbox — and safety refusals correlate with precisely the most alarming content: the design routed the most dangerous reports AWAY from the emergency screen | **CURED (D-026):** a deterministic, model-free floor — standing 911 line on every intake surface · a versioned keyword tripwire that fires §5.8 BEFORE and without any model call · refusal now routes TOWARD the emergency screen · degraded-mode emergency posture (banner elevates; tripwire-first triage ordering; the handoff channel is model-free by design) · new AC |
| B-2 | **The living-audience recompute is an unguarded automated narrower** — a truncated batch file silently drops 200 residents from an active contamination notice, sealed and approval-riding: the S3-5 cure reintroduced the harm class §5.5's own law forbids | **CURED (D-026):** asymmetric autonomy — additions ride the standing approval; **removals from an active notice NEVER auto-apply** (queued as proposed narrowing, operator-ratified, floor-1 scrutiny) · magnitude anomaly guard (delta >5% or >25 members parks for a human; `sync_degraded`/freshness anomalies freeze removals) · `impact.reassessed` carries `ratified_by` on every removal |

**The seven P1s (cure round at wave end):** B-3 `merged` disposes of live
obligations incl. the emergency hold · B-4 the notice lifecycle has no
withdrawn/rejected terminal (deadlocks card resolution; invalidation
semantics for ACTIVE notices unspecified) · B-5 standing approval × blast cap
× recompute growth undefined; doubt-expansion has no ceiling · B-6
graph-release swap mid-incident is two-horned (mass invalidation storm vs
forever-invisible new classes; D-023's scoped ingestion makes horn 2
structural) · B-7 the confession guard's release condition is theater-or-
deadlock (and overreads Vision §V against the institution's own record
access) · B-8 harm discovered after `resolved` has no path — the confession
law's likeliest real case · B-9 restore inside the anchor cadence permanently
reds the verifier (orphaned institution-held anchors; the schema lock cannot
represent a send whose approval row was amputated).

**The ~12 P2s + P3s (same cure round):** B-10 triage_review lacks the
not-campus exit · B-11 the rendering artifact & impact snapshots are
multi-person durable person-data the DEK scheme can't shred and no access
law scopes · B-12 the kill-switch correction carve-out is an open channel
under compromise (needs two-person under freeze) · B-13 DLR-delay escalation
storms (no clustering damper) · B-14 duplicates-over-drops vs ambiguous-
reconciliation precedence unspecified · B-15 CMMS idempotency has no named
enforcement point + bulk-close storms · B-16 the tiered shield is set at
intake on information that exists only after routing (+ officer SPOF +
unswept reporter-facing sub-flows) · B-17 cross-card guidance contradiction
has no machinery — the core scale-out hazard for an access product · B-18
pre-track states have no clocks (floor 4 missing exactly where cards wait
earliest) · B-19 sequencer poison stalls the tenant chain; exports lack
as-of-checkpoint declarations; merged-card exports omit predecessor leaves ·
B-20 the un-anchored appeal is an unthrottled amplifier aimed at named
humans · P3s: depth-bound truncation is silent narrowing · client-side queue
loss · quiet hours unaddressed · deferred closed_unverified trigger unnamed.

**Withstood under attack:** the three-lock approval core · §5.6a channel
physics · D-022's cryptographic design ("the breaks are operational
interactions, not the data-structure law") · D-023's scope law · the
injection posture · pooled RLS + KEK · the conflict matrix's authority
allocation · the U-DAG arithmetic.
| W1-E2 | Evidence integrity — regulatory & institutional | FERPA/Clery/HECVAT/VPAT/DOJ/TCPA/10DLC/state-AI cites, CMMS/SIS/SSO/notification vendor claims, sealed-store tech — re-verified LIVE against primary sources | **RETURNED — largely withstands** |

**W1-E2 RETURNED — verdict: "this evidence base largely withstands … no
fabricated citations: every source I chased resolved."** ~70 load-bearing
claims re-verified live against primary sources, frequently to the word (the
DOJ/HHS extension dates exact; the full TCPA arc; the S3 Object Lock verbatim;
the TMA 403 and the Siemens redirect reproduced by direct experiment; the MSU
"no one at the console" cause "precisely right"). Challenges (all CONCEDED;
cures at wave end):
| ID | Sev | Challenge | Cure |
|---|---|---|---|
| EV-R-1 | P2 | Five-year debarment cited to a nonexistent paragraph — it is **34 CFR 99.67(e)**, not 99.33(e); falsifies the "CFR text verified" provenance for that cell | Pinpoint corrected everywhere the cite appears; provenance note honest |
| EV-R-2 | P2 | "MSU 2024 erroneous alert" is the **2026-02-10** incident mis-dated (wrong-button during a monthly test, retracted in 2 min) | Date + cause corrected with primary sources |
| EV-R-3 | P3 | Workday "200+ signed" overstates the PR's "140 customers / 190 institutions" | Figures matched to source |
| EV-R-4 | P3 | ServiceNow "$5k/yr partner" stale at own access date (2026-01-20 program restructure) | Updated + [high] label corrected |
| EV-R-5 | P3 | NC State migration phrased as a committed cutover window ("no estimate for the end of Shibboleth") | Phrasing matched to source |
| EV-R-6 | P3 | TCR $4.50 is Twilio-specific ($4 typical); toll-free ~20 MPS is provider-dependent (Twilio default 3) | Provider-attributed |
Watch items recorded: **CA AB 1159** (SOPIPA-style protections extended to
higher ed + private right of action — in committee; if it passes, the
"K-12-only, don't over-comply" line flips) · FERPA NPRM slipped past its
Jan-2026 target · ServiceNow partner-program restructure. WITHSTOOD: the
FERPA school-official machinery · the Clery EN/TW structure + guidance
history + Liberty reading · DOJ/HHS dates + population attribution · the
TCPA arc 2016→DA 26-12 · 10DLC/toll-free/short-code posture incl. both
standard use classes verbatim · state privacy/AI statutes (NJ/DE/MN/CA/OR/MD
list aligned; CO SB 26-189 exact; TX TRAIGA hedge correct) · HECVAT/VPAT ·
CMMS/SSO/SIS vendor facts · QLDB/immudb/ACL/Tessera/TSA/Object-Lock/Bucket-
Lock survey · VT/MSU-2023/survey figures verbatim.
| W1-R1 | Blind re-derivation — data spine | Memory + sealed proof store derived first-principles-up with no sight of any deliverable; then compared vs D-002/D-006/D-014 | RETURNED · two-stage complete · signed off (see the per-lane results below) |
| W1-R2 | Blind re-derivation — language/runtime/evals | Spine language + AI runtime + eval harness derived blind; then compared vs D-003/D-004/D-005/D-015 | RETURNED · two-stage complete · signed off (see the per-lane results below) |
| W1-R3 | Blind re-derivation — platform floor & surfaces | Hosting/DB/IaC + console/member stack + repo/factory derived blind (conditioned on upstream givens, openly stated); then vs D-007/D-008/D-009 | RETURNED · two-stage complete · signed off (see the per-lane results below) |
| W1-R4 | Blind re-derivation — doctrine | Integration, reach, tenancy/trust, reliability doctrine derived blind; then vs D-010/D-011/D-012/D-013 | RETURNED · two-stage complete · signed off (see the per-lane results below) |
| W1-C1 | Canon fidelity | Vision/constitution/Goal re-read from scratch; all 13 settled constraints, every carve-out and claimed trace examined: correctly read or conveniently read; canon challenges route to the founder as forks | RETURNED · signed off (CF-1..CF-9 landed; CF-2→F-004) |

*Challenges, adjudications, cures, and the WITHSTOOD register land here as
examiners return. No finding dies silently; no survival goes unrecorded.*

#### Stage-1 blind verdicts returned (compact record; formal challenges arrive with each examiner's stage-2 comparison)

**W1-R2 (language/runtime/evals) — verdict returned; stage 2 in flight.**
Blind verdict: Python spine ~85% (agent-reliability evidence, eval-ecosystem
gravity, the canon's own Python oracle, runtime-validation culture) ·
no-agent-framework thin typed calls ~90% ("forced by the constitution's own
architecture — floors-as-code, three planes") · Postgres-as-truth ~95% ·
in-repo hash-pinnable eval suite as *constitutionally forced* (E19.7 — an
argument stronger than the committed record's own) · fictional fixtures +
de-identification bar. Divergences to prosecute: Pydantic-AI as the model-call
boundary vs raw SDK; a warm second provider (recorded-fallback + confidence
penalty) vs single-primary; DBOS-now (~70%, for durable timers + exactly-once)
vs boring-queue-first; Langfuse self-hosted at day one; **Inspect rejected**
("model benchmarking, not a product regression suite") vs D-005's commitment.

**W1-R2 STAGE 2 RETURNED — SIGN-OFF on D-003/D-004/D-005/D-015 as committed.**
All five blind divergences CONCEDED to the package on the merits — the examiner
records that the package's research twice corrected factual over-claims in its
own blind reasoning (grammar-constrained decoding removed the validation-retry
payoff it valued in Pydantic-AI; provider-hop non-idempotency dissolved its
"exactly-once" case for DBOS-now; deadline-columns-plus-sweeps judged MORE
auditable than durable sleeps; a warm second provider = a second discerning
mind that never passed the golden set, barred by E7.1's own logic; Langfuse
day-one = same architecture, one more running service). Challenges raised:
| ID | Sev | Challenge | Disposition |
|---|---|---|---|
| RD2-1 | P2 | CI eval-case store immutability ASSERTED not mechanized (D-005 "E3.5 applies" — no gate; a DB-writing agent could delete a failing case, oracle stays green, E7.2's ratchet silently false) | **CONCEDED** — cure at wave end: CI-tier cases exported to git as fixture files under §22's file-pin machinery + INSERT-only privilege + case-set hash verified by the oracle; enclave tier stays in Postgres under its clocks (→ new record pointing back to D-005/D-018) |
| RD2-2 | P3 | Provider *loss* (deprecation/rupture) unrecorded; only outage designed | **CONCEDED** — cure: cold portability drill on Registry cadence, or recorded risk acceptance (founder-visible either way) |
| RD2-3/4/5 | P3 | Three steelmen below full strength (LangGraph's HITL/checkpointing/enterprise case; Temporal's approval-wait fit; Braintrust's statistical CI merge-gating) — verdicts unchanged, records would not survive re-litigation as written | **CONCEDED** — cure: steelmen completed in the records |
WITHSTOOD (independently corroborated, now proven under blind re-derivation):
D-003 whole · D-004 §1–3 whole · D-005 structure · D-015's correction
discipline itself · PG18-for-temporal-constraints · abstention-in-schema ·
fictional-below-prod eval regime.

**W1-R1 (data spine) — verdict returned; stage 2 in flight.**
Blind verdict ≈ the committed core, independently: Postgres spine ·
event-sourced append-only proof log · hash chain + signed Merkle checkpoints +
external anchors + published open verifier · hash-then-shred · graph and
baselines as human-ratified immutable revisions · pgvector as index-over-
attributable-records · memory products "illegal three ways under this canon" ·
QLDB/Kuzu as the buy-the-engine cautionary precedents (~90% core confidence).
Divergences to prosecute: **database-per-institution as primary tenancy**
(with RLS retained inside each tenant DB for the reporter shield) vs pooled
RLS + reserve tier; salted content commitments; a customer-held checkpoint
feed; dual independent TSAs; per-record DEK / per-institution KEK; deletion
itself as a recorded event; vanilla-≥16 posture vs the committed PG18-native
temporal-constraint reliance.

**W1-R1 STAGE 2 RETURNED — sign-offs: D-002 unamended; D-012 tenancy
conditional on RD1-3/RD1-5; D-006 with P2/P3 folds; D-014 ONLY after RD1-1.**
Concessions TO the package: pooled-RLS beats DB-per-institution ("the more
expensive answer to a risk their guardrails adequately price"); PG18 temporal
constraints beat vanilla-≥16 ("that is what full-strength diligence looks
like"); per-card Merkle index beats interval checkpoints ("fitted to the
artifact a court will actually be handed"). Challenges (all CONCEDED by the
accountable hand; cures at wave end):
| ID | Sev | Challenge | Cure |
|---|---|---|---|
| RD1-1 | **P1** | Envelope law hashes refs, not content — stored evidence silently replaceable; chain/anchors/verifier stay green | Salted content commitments `H(salt‖content)` in payloads, salt lives-and-dies with content; uniform, schema-day-one (→ D-014 successor record) |
| RD1-2 | P2 | Spike's jsonb-canonicalization trap recorded but uncured — the "without us" verifier would depend on PG serialization or on us | App-layer canonicalization (RFC 8785 / hash-the-stored-canonical-bytes); never hash `payload::text` |
| RD1-3 | P2 | "Person-keyed" shred store inconsistent with per-class clocks + per-card holds | DEKs at (person × class × card); **per-institution KEK** (also hardens pooled tenancy; whole-tenant shred on exit) |
| RD1-4 | P2 | No `retention.*` event — post-shred a dangling ref is indistinguishable from tampering | `retention.shredded{ref, class, clock, policy, actor}` sealed; verifier spec updated |
| RD1-5 | P2 | E10.4's subpoena/forensics question never asked of pooled tenancy; dedicated-tier promotion triggers unnamed | Answer in the record; name triggers (buyer demand · any compelled-order/hold event touching a tenant · N-tenant revisit) |
| RD1-6 | P2 | Checkpoint feed "holds or can hold" leaves split-view open until witnessing | Push-at-issuance to institution-held storage as DEFAULT (Registry seed) |
| RD1-7/8/9 | P3 | Single TSA + no LTV policy · Azure SQL ledger absent from survey · signing-key custody/class unstated | Dual TSAs + LTV row · dated survey row · key custody named E9.3-class |
| RD1-X | P2 | XTDB steelman under-argued (omits that it cures D-002's own confessed residual) | Steelman completed in the record; verdict unchanged |
WITHSTOOD: the entire load-bearing skeleton, independently reproduced —
D-002 whole · D-017 graph releases · §6.3–§6.7 · D-006.1–4 · restore ceremony
· legal-hold-as-two-person-power ("stronger than my stage-1") · minutes-scale
anchoring · per-card topology · the honest person-data flow.

**W1-R3 (platform floor & surfaces) — verdict returned; stage 2 in flight.**
Blind verdict ≈ committed: AWS + **plain RDS PG18, deliberately not Aurora**
(same Gate-4 reasoning) 90% · Multi-AZ + PITR + cross-region snapshots,
honest hours-scale DR · OpenTofu 60/40 (state encryption + governance + E5.7
symmetry) · Vite/React SPA console, no Next.js ("a second backend beside the
Python spine") 85% · monorepo + uv + pnpm, no meta-build-tool 90% · Object-
Lock witness pattern · fictional-data-only ladder · OIDC-only CI. Divergences
to prosecute: member reach as email/SMS floor + Declarative-Web-Push
enhancement with the native wrapper deferred-until-adoption-data vs the
committed Capacitor-at-reach-phase; React Aria substrate (blind to the
founder's Design System — fence held; composability question); separate AWS
accounts per environment + SCPs (strengthening); third-party audit before
first procurement ("no CI pipeline can honestly generate a VPAT"); AWS-over-
Azure at 65% with a named flip condition (an Azure-committed pilot campus).

**W1-R3 STAGE 2 RETURNED — sign-off: D-007/D-008/D-009 ALL STAND.** The
package won three contested points outright (in-app inbox as the confirmed-
read anchor — "my ledger had no channel that could truthfully emit
confirmed_read"; CSP selection at the moment 10DLC binding makes it real —
"the fact I missed"; Capacitor-now over defer — "my deferral bought nothing"),
and the examiner softened its own stage-1 third-party-VPAT demand as
over-calibrated for pilot scale. Challenges (all CONCEDED; cures at wave end):
| ID | Sev | Challenge | Cure |
|---|---|---|---|
| RD3-1 | **P2** | Environment ladder names stages + data rule but NO isolation mechanism — E9.4/E8.5 rest on IAM hygiene, not structure; account topology is retrofit-expensive | Separate AWS accounts per rung under one Organization + SCPs (deny prod from CI except deploy role; Object-Lock admin deny-by-default), decided before first `tofu apply` (→ D-007 successor) |
| RD3-2 | P3 | CI→AWS credential posture unstated | GitHub Actions → AWS via OIDC federation; zero long-lived cloud keys (→ D-009 Phase-1 list) |
| RD3-3 | P3 | D-007 lacks the Azure revisit trigger its sibling records carry | One sentence: reopens if pilot #1's security review is materially smoother on Azure |
| RD3-4 | P3 | VPAT authorship independence unspecified | Self-authored ACR on manual-AT evidence + fresh-eyes review (maker≠checker) + named third-party-audit trigger (first state RFP / first paying institution — founder picks) |
| RD3-5 | P3 | No engineering strategy for the ~70% non-automatable AA criteria at the component layer | New complex interactive DS primitives use react-aria hooks internally — behavior only, zero visual opinion, composes with the sealed Design System |
| RD3-6 | P3 | Terraform steelman absent; Azure/GCP steelmen sub-full; indie-vendor record missing the 2025 acquisition sweep (Neon→Databricks ~$1B, Crunchy→Snowflake $250M) | Steelman paragraphs appended; conclusions independently corroborated, unchanged |
WITHSTOOD: AWS · plain-RDS-PG18-not-Aurora · Multi-AZ+cross-region DR ·
OpenTofu (CNCF 2025-04-23 verified) · fictional-only ladder · the D-006/D-014
anchoring design ("supersedes my sketch — strictly stronger") · Vite/no-Next ·
TanStack Router (coin flip closed by the record's own evidence) · the reach
composition · uv+pnpm+oracle-first.

**W1-C1 (canon fidelity) — RETURNED. Verdict: "mixed, weighted strongly
toward correctly read" — 50+ traces verbatim-faithful, six places canon
sharpened beyond its letter; the named failure pattern, conceded in full by
the accountable hand: convenience lived not in reading but in ADJUDICATION —
where canon pinched, the pass settled contested readings itself instead of
routing them to the founder.** Zero FOUNDER-ROUTED canon challenges (no place
where canon itself was wrongly applied). Challenges (all CONCEDED; cures at
wave end):
| ID | Sev | Challenge | Disposition |
|---|---|---|---|
| CF-1 | P1 | The unwarned person's standing under-delivered: appeals anchor on objects a member can see; the never-targeted person has no object to open — "unwarned" appears nowhere in the package | CONCEDED — cure: un-anchored standing appeal action ("I believe I should have been covered for X") on the member surface, carried by the existing `appeal.*` family + a Phase-1 AC exercising an appeal from outside every audience |
| CF-2 | P1 | D-015 self-adjudicated E7.5's INVARIANT reading ("no unminimized person-data in prompts" → "raw text flows purpose-bound; structured barred") inside DECISIONS — against the pass's own decides-none law; makes §7's "collided with canon nowhere" an overstatement | CONCEDED — cure: **F-004 opened** (the E7.5 reading is the founder's), engineering stands under whichever reading he ratifies; §7's sentence corrected to name the one constitutional-interpretation collision, routed |
| CF-3 | P2 | Constraint #1.10's projection doctrine is package doctrine wearing canon's clothes — cited sections carry only fragments; the claimed strategy lock is uncitable here | CONCEDED — cure: constraint 10 reduced to its canon-backed core; the typed-projection doctrine recorded as an engineering decision on its own merits |
| CF-4 | P2 | Goal §4.1's own-chain ELEVATED reporter shielding never carried — a schema-day-one omission (shield levels, operator-visibility scoping) | CONCEDED — cure: tiered shield in §5.0/§5.3/§7.1 + AC |
| CF-5 | P2 | "US-first (no i18n in v1)" pre-judges open fork F-002 | CONCEDED — cure: §4 line bracketed as conditioned on F-002 |
| CF-6..9 | P3 | §6b paraphrase missing its vault path · constraint 6 drops the handoff tripwire's second arm ("or the direct channel proves insufficient in drill or live use") · D-002 attributes "human-ratified" to Goal §7's text · Vision §V's person-first confession ORDERING has no named mechanism | CONCEDED — cures: cite added; tripwire arm restored; citation corrected by pointing record; harmed-person-first ordering named in the correction/incident machinery |
Omissions: own-chain shielding (=CF-4) · confession ordering (=CF-9) ·
raw-reports-never-public noted-not-charged. WITHSTOOD (deep-checked):
constraints 1–3, 5, 7–9, 11–13 verbatim-faithful · §5.8 emergency path
"genuinely verbatim as machinery" · §5.6a "exemplary descent of canon into
machine states" · `closed_unverified` as the anti-paperwork clause mechanized
· worker restraint · conditions-never-people structure · floors sharpened by
compile-time validation · the two Live Rules lawful under E1.4 · the
successor-Goal draft itself clean ("nothing softens; true-at-seating") ·
D-015's correction discipline "the constitution's own change-honesty,
practiced."

**W1-R4 (integration/reach/tenancy/reliability doctrine) — verdict returned;
stage 2 in flight.** Blind verdict ≈ committed doctrine to an unusual degree:
push-create/poll-track with webhooks-as-latency-hints-never-truth · the
integration boundary as a floor-2 redaction boundary · per-channel state-
evidence physics matching §5.6a nearly row-for-row (SMS tops out at gateway-
accepted; app-side receipts; DTMF as the strong ack) · provided-number consent
with the emergency exception held in reserve, never standing · pooled Postgres
+ FORCE RLS + SET LOCAL discipline + per-tenant keys · no on-prem, sold as the
drilled exit instead · degradation ladder with the campus email inbox as the
designed degraded front door · business-hours on-call honesty. Divergences to
prosecute: **query-at-need, never mirror** (hold NO rosters; resolve
membership at send time; only send-time snapshots persist — a P1-class
challenge to the committed membership-adapter design on §10/E10.4 grounds) ·
LTI 1.3 + NRPS as the sanctioned Canvas path vs the committed Canvas-API-keys
reading · one-master-per-field vs the conflict matrix · integration state as a
fourth honest state-set · wedge-needs-zero-SIS at first rung · revocation-rule
date nuances (to reconcile with E2's regulatory findings) · 10DLC
brand-of-record lean (per-campus campaigns under our ISV brand).

**W1-R4 STAGE 2 RETURNED — sign-off: D-010/D-011/D-012/D-013 all sound,
amendments not reversals; D-013 "converged to near-identical language — the
strongest corroboration this review produced."** THE BIG ONE resolved: the
package's freshness-stamped membership architecture WINS (notify-path
availability when the campus SIS is the incident; batch reality; delta-driven
living audience) — "my doctrine survives only as the scope/retention graft."
Canvas challenge WITHDRAWN in the package's favor (institution-issued scoped
developer keys are the supported vendor path; NRPS is the wrong shape).
Revocation dates verified FOR the package against FCC primary sources (the
examiner's own stage-1 corrected twice). Challenges (all CONCEDED):
| ID | Sev | Challenge | Cure |
|---|---|---|---|
| RD4-1 | **P1** | The membership mirror is an UNREGISTERED data class with unbounded collection scope — no clock row, no compelled-disclosure analysis, no law that adapters ingest only what the ratified graph references (E10.2 INVARIANT: "no data class without a clock") | **D-023**: class registered in the platform's own retention table now + proposed Data-Gov row for founder seating; collection graph-scoped by law; `impact.*` snapshots the only durable record, mirror rows age on their clock |
| RD4-2 | P2 | Tenant-scoped restore impossible under pooled PITR — per-tenant chains verify but do not recover; first single-tenant corruption forces fleet rollback or unrehearsed surgery | Per-tenant logical recovery added to the restore drill + "contractual tenant RPO/RTO" added to dedicated-tier triggers |
| RD4-3 | P2 | SIS adapters scheduled, not demand-pulled — heaviest custody surface acquired before any send consumes it | Build path re-worded: SIS adapters build when pilot #1's ratified graph names a group no campus-maintained list resolves |
| RD4-4..9 | P3 | push_failed lacks the manual-entry packet · staleness not wired into doubt-expansion (stale data silently narrows) · minimal attribute bundle unnamed · brand-of-record lean unappended · webhook steelman thin · Canvas keys unscoped | All cured in the wave sweep (§5.3, §5.5, §7.1, §9.2, D-010 record notes) |
WITHSTOOD: the membership architecture · the conflict matrix + verification
firewall + reverse unlinked-WO scan ("three elaborations stronger") ·
`sync_degraded` ("closes a gap my own design left open") · the revocation
record · the emergency-exception steelman ("full strength, stronger than
mine") · the 10DLC use-class finding · the federation landscape · the
delivery-honesty sharpenings.

#### Wave 2 — the four remaining lanes returned (2026-07-18)

**W2-A2 · Security red-team.** Verdict: *"an unusually serious and honest
design… not yet defensible as written"* — the D-022 cryptography holds ("could
not break the math"; every break is operational/custodial), the three-lock
core holds, the delivery-honesty physics holds. 6 P1 + 13 P2/P3, all CONCEDED:
SEC-1 RDS-Proxy tenant-GUC leak → §7.2 SET LOCAL + reset-on-checkin + pooler
probe. SEC-2 SAML not tenant-bound → §7.1 entityID↔tenant binding + pinned
XSW-hardened lib. SEC-3 approval hash binds a summary not the recipient SET →
§5.6 hash includes the impact.assessed snapshot digest (the crown jewel's core
proof property, now proven not asserted). SEC-4 tripwire evadable → §5.1
tripwire-is-one-input + always-present affirmative emergency control. SEC-5
unverified-intake DoS on the safety desk → §5.0 structural non-person rate
limit. SEC-6 solo-phase two-person is procedural not cryptographic → **founder
item (D-030): split the checkpoint-signing key across founder + external
witness in solo phase; institution checkpoint retain-and-compare as an
activation constraint.** SEC-7 addition-provenance → §5.5 additions carry
freshness+provenance. SEC-8 reconciliation-as-tamper-laundering, SEC-9
cross-tenant privileged components, SEC-10 KEK honest coverage → §7.2/§5.7.
SEC-11 confidence-gaming the disambiguation gate → wire E6.3 calibration to
the gate. SEC-12 pgvector duplicate-recall suppression → severity-asymmetric
merge. SEC-13 shield is visibility not data-flow → route elevated reports
through F-004 redaction. SEC-14 approver reads the disability roster on a
pretext → seal `access.audience_viewed` at render. SEC-15 OIDC trust-policy
scoping, SEC-16 CMMS credential scope, SEC-17 approval-replay, SEC-18
coordinator spoofing, SEC-19 media decompression/visual-injection → cured or
recorded (D-030).

**W2-B · Build-path realism.** Verdict: *"could I build Phase 1 Monday? No —
but narrowly, for repairable reasons, not rotten ones."* Charter audit: no
commanded deliverable silently dropped; the mechanics bar PARTIAL; **one cure
was recorded-but-not-in-the-text (BP-5 — the sharpest: D-022 never descended
into ARCHITECTURE, RD4-3 never re-worded GROUNDWORK §6; my verification
narrative was wrong about my own package)** — both now propagated. BP-1
**shadow mode had no zero-send mechanism AND collided with the emergency-send
requirement — a third P0**, cured (§5.8 structural send-freeze + human-relay
emergency protocol as an activation constraint). BP-2 the §22 oracle's
GATE_CHECKS treat not-found as not-a-failure → oracle green with every covenant
check unwired → **founder item: this is a change to §22 (cliff 8, the
constitution's embedded code) — routed, with an AC-8 requirement that all six
checks assert-as-executed as the interim guard.** BP-3 AC-1 gameable → pinned
golden scenario. BP-4 core-object field schemas live only in the vault → the
Goal §4.4/4.6/4.7 field lists must descend into ARCHITECTURE at build start
(recorded D-028; a Monday blocker). BP-6 verification ride-back was an
ungoverned send class → §5.4 send lock + `verification.*` events. BP-7
two-person powers can't be run by one person → **founder item (D-030): the
solo-phase mapping.** BP-8 done-bar over-claim → boxes corrected above. P2/P3
(BP-9 undefined taxonomies, BP-10 SES has no message-list API, BP-11 Python
type-lock, BP-12 perf environment, BP-13 Phase-2 lead-times + no phase owns
design-partner acquisition, BP-15 "skeleton" is most of the trust fabric) →
recorded as the build-oracle/pilot-workstream queue (D-028/D-030).

**W2-C · Blind-spot panel (CTO/GC/CISO/campus-ops).** 31 findings; the one
thing all four agree is most missing: **the package never counts, prices, or
staffs the humans it depends on** — the named human is the most-invoked
component, with no load rating. → **founder-required deliverable (D-030): a
human-capacity model** (touches-per-card, founder-hours-per-phase, campus-side
staffing minimums, the continuity/incapacity plan for every two-person power),
ratified alongside the SLOs. Individual P1s → D-030 workstream: BS-1 cost
curve at 10/50 campuses, BS-2 founder-hours critical path, BS-3 model-
deprecation treadmill, BS-8 liability/insurance program, BS-9 FERPA-vs-direct-
honor → **F-005**, BS-10 model-provider DPA un-diligenced, BS-11 `ai_runs`
unregistered class → §6.7 (cured), BS-16 IR/breach commitments, BS-17 vendor
BC/escrow, BS-18 HECVAT AI/ML unanswered (blocked on F-004 + BS-10), BS-23
overnight human-gate arithmetic, BS-24 trades reality poisons the clocks,
BS-25 contractor-serviced elevators (the wedge's own assets) have no
projection, BS-26 tripwire English-only → §5.1 multilingual (cured), BS-27
the in-app inbox anchor presumes an install base no campus app has had →
adoption model needed. Withstood: "the machine itself is designed by someone
who listened" (campus-ops); the security substance "would pass the hard parts
of HECVAT"; the counsel-list quality "rare before counsel is engaged."

**W2-D · Fork & governance integrity.** Verdict: the fork/decision boundary is
*"drawn correctly in substance and in places exemplarily"* — no decision needs
demoting beyond the one already demoted (F-004); no needless forks; the
successor-Goal draft softens nothing. Failures concentrate in "self-
adjudication at its own margins": GOV-1 the Anthropic-affinity (its own maker)
undisclosed in D-004/D-015 → **founder disclosure item.** GOV-2 the D-026 "P0
checkpoint" satisfied by writing a ledger row → checkpoint semantics need
founder confirmation. **The hold-close amendment is unlawful in procedure**
(the rule protecting the founder's held-close was relaxed by the hand that
breached it, self-effective, burden inverted) → **founder item (D-030): ratify
the §3 amendment or strip the paraphrases.** F-004 missing middle option →
added (b′). Fork-silence-at-lock decides forks by default → an unruled-forks
rule needed. **GOV-A (the highest-value gap): the founding record's custody is
nowhere decided — one laptop, no git remote, hold-close content aboard, and
D-009+RD3-2 commit a GitHub-Actions future that puts this repo on GitHub —
a founder-only one-way door being decided by default** → **founder item, top
of the lock agenda (D-030).** The two Live Rules verified lawful under E1.4
against the actual diff. Withstood: the append-only correction convention, the
true-at-birth successor mechanism, the vault-never-written discipline — all
"exemplary."

*Convergence read: wave 2 EXPANDED the finding surface (3 P0s, ~19 P1s) rather
than converging — fresh lenses hit fresh surfaces the six prior rounds never
charged. The pass is NOT converged; a wave-3 against the wave-2-cured text is
required by the convergence law, and the human/operational/governance workstream
(D-030) is now a first-class part of "done."*

#### Wave 3 — the composition test and the propagation reckoning (2026-07-18)

**W3-R · Integrated red-team (the AC-15 worst-night trace, run against the
cured text).** Verdict: *"substantially holds and mostly composes… not yet
lock-ready on the composition test — but close, and honestly close."*
WITHSTOOD under integrated attack: the three-lock core + SEC-3 snapshot
binding ("cryptographically sound"); B-2 × poisoned-SIS **fails safe by
composition** (freeze-removals + inclusion-bias = corruption can only
over-include); B-3 × B-5 (no obligation disposal, no unblessed audience
growth); the B-1 emergency floor (evading one arm doesn't defeat the floor);
B-9's honest-restore disposition; B-7's deadlock escape; SEC-1's pooler
discipline. FAILED: **W3-1 (P0)** — B-12's two-person-under-freeze × S3-8's
one-deep after-hours pool deadlocked the 02:14 life-safety correction (both
horns fail a person: deadlock, or an ungoverned phone call) → CURED §5.6
(≥2 after-hours approvers or witness-fallback, sized into activation).
**W3-2 (P1)** — the ONE surviving silent failure: coverage additions aged
unwarned, no clock → CURED §5.5 (clocks on waiting tasks). W3-3 (P1)
restore-laundering + internal-transition regression → CURED §5.7 (SEC-8 in
spec; `post_gap_attested`; re-perform safety confirmations). W3-4..W3-8
(P2/P3) all cured in spec. Residual-silent-failure verdict after cures:
**zero known**.

**W3-A · Cure-propagation + canon audit (~45 claims checked against text).**
Verdict: ~38 verbatim-faithful; append-only intact (the D-026 repair removed
exactly the 29 debris lines, nothing else); fork count true; canon KEPT
(every wave-2 cure sharpens; contested questions routed, not decided). But
the recorded-but-not-in-text failure mode **recurred 5×** at the predicted
surfaces (AC list, §7.4 table): BP-2's AC-8 guard absent · B-20's threat row
asserted-not-present · D-022.6 recovery machinery undescended · CF-4's AC
never written · D-022.5's key custody absent — ALL REPAIRED (D-031), plus
two cure-vs-cure contradictions (retention.* outside the closed taxonomy;
§5.6/§5.9 notice-lifecycle disagreement) and one over-claim ("P3s all
cured" was wrong by one). FOUNDER-ROUTED: the B-7 third bound (timer can
release our outward explanation before the harmed person is reached —
contested reading of the Vision's absolute ordering) now flagged in §5.7 and
on the lock agenda. One-sitting re-judgment: the [~] marks confirmed
independently; §5.6 (~160 lines, nine interleaved cure paragraphs) and the
U1 table cell need a structural reader's-cut before Build Phase 1 — queued
as a build-start task, not a crucible cure (no unrelated rewrites ride the
crucible).

*Convergence read: NOT converged (wave 3: 1 P0, ~8 P1) — but the trend
inverted: wave 2 found missing dimensions; wave 3 found cures one seam short
("they complete cures… neither unwinds a committed verdict"). Wave 4 — a
fresh full wave against this cured text — is the convergence law's next
required step.*

#### Wave 4 — the convergence candidate (2026-07-18)

**W4-R · Full-spectrum examiner (newest cures attacked hardest + fresh
sweep).** Verdict: **"not yet 'zero material non-founder defects,' by a
margin of exactly two seams"** — and "if these two cures land in spec text…
I found nothing else… that a further adversarial wave should expect to
overturn. That is as close to convergence as a package can stand without
being there." FAILED: **W4-1 (P1)** — the witness-fallback ack bound the
witness's identity, not the witnessed artifact (social-engineering reopened
the hole; same class as SEC-3/SEC-17) → CURED §5.6 (ack quotes the render
hash). **W4-2 (P1)** — restore resurrects shredded DEKs / amputates in-gap
legal holds (the restore×retention pair no wave ever ran) → CURED §5.7
(retention-reconciliation step, shred-parity drill, AC-15 extended). P2s
(not-campus dead end; shield content side-channels) + ~8 P3s → all cured
(D-032). NEWEST-CURES VERDICT: witness-fallback BREAKS (cured); everything
else from wave 3 HOLDS (post_gap_attested, task clocks, LEP floor, AC-8
clause, AC-16, signing key, D-031 itself). WITHSTOOD under the fourth
independent attack: the three-lock + SEC-3 binding ("could not construct a
colliding audience or a replay"), B-2×poisoned-SIS, the emergency floor, the
§5.6a physics, the D-022 crypto core, merge/envelope guards, pooled-RLS, and
— "the single strongest property of this package" — every contested canon
reading routed to the founder, none self-adjudicated. Disclosure: the
examiner is itself an Anthropic model (GOV-1 applies to the fleet; recorded).

**W4-A · Records re-audit (the twice-recurred defect class, hunted at all 20
D-031 claims).** Verdict: **extinct this round** — 20/20 present in
load-bearing words; append-only proven (+77/−0); every dotted event literal
inside the closed taxonomy; AC-1..AC-16 all reference mechanisms that exist;
the four cross-file stories (after-hours, shadow, demand-pull, two-person
powers) are ONE story; no fork silently decided (F-002/F-004/F-005 territory
checked expressly); canon kept with the one genuine Vision-§V tension (B-7
third bound) founder-flagged in the spec's own text. Findings: 1 P2 (W4A-1
freeze-capability edge — cured same-turn) + 5 P3 (all cured, D-032). "The
founder can read this ledger as a record that means what it says."

*Convergence read: NOT converged (2 P1s) — but the first wave with a whole
defect class returning clean, the second consecutive wave with a falling
finding count, and a red-team closing statement that names the now-closed
seams as the remaining distance. **Wave 5 is the convergence test.***

#### Wave 5 — the convergence test (2026-07-18)

**W5-V · Convergence-verdict examiner.** Verdict: **"No — and I stake my
name on it"** — 1 P0 + 1 P1, both composition seams between the wave-4
cures, run as a pair for the first time. **W5-2 (P0, covenant-class):**
`active→closed_not_campus` × the reporter-facing reopen left a harmed
audience unreachable by the §V confession machinery ("the matter is the
city's" voided "our guidance harmed these people") → CURED §5.9 (reach
follows the audience that exists; jurisdiction never voids the vow;
founder-checkpointed per the charter). **W5-1 (P1):** the shield flag rode
references, not model-generated COPIES — U5's paraphrase could leak
elevated content cross-card → CURED §5.0 (copy-producing steps stamp
outputs with input shield level; `ai_runs` shield-scoped; fork-independent).
P2s (truncated_at_depth clock; LEP×rate-limit layering) + P3s (witness
summary human-readable; retention-pause bounded) → all cured (D-033).
WAVE-4 CURES VERDICT: witness-hash-binding HOLDS (social-engineering
foreclosed); retention-reconciliation HOLDS (pause is the safe direction);
composition pairs (witness×shadow_hold, retention×holds×solo,
not-campus×overlay, side-channel×exports, LEP×rate-limit) HOLD or cured
above. WITHSTOOD under the fifth independent attack: SEC-3 set-binding
("no colliding audience or replay"), D-022 crypto, B-2×poisoned-SIS, the
emergency floor, delivery physics, pooled-RLS incl. autocommit probe,
merge/envelope guards, export redaction, restore disposition — and "the
package's genuinely strongest property": every contested canon reading on
the founder's docket, none self-adjudicated.

**W5-A · Records audit.** The trial's cleanest: 16/16 D-032 cures present
verbatim; append-only proven forensically over the FULL history (+68/−0 at
tip; sole historical deletion = the adjudicated debris repair); all 32
headers singular; every new literal in the closed taxonomy; D-032 cures
sharpen E5.3/E10.3/E11.2/E12.4/§V, none bend; no fork decided. Findings:
1 P2 (W5A-2 discharge-list gap — cured) + 3 P3 (tally slip acknowledged;
done-bar class-fixed; attributions disambiguated). Delivered the
**reader's-cut list** (9 restructuring items — GROUNDWORK record/deliverable
split, §5.6/§5.7 sub-heading, U1 extraction, AC table, guard notes,
provenance normalization) — build-start tasks, not crucible cures. "The
record still means what it says."

*Convergence read: NOT converged (1 P0 + 1 P1, cured). The honest trend:
two consecutive waves found material seams ONLY between the prior wave's
own cures — the pre-crucible core is untouched since wave 2; the frontier
is self-inflicted seams and each cure round is smaller. **Wave 6 is the
next convergence test.***

#### Wave 6 — the second convergence test (2026-07-18)

**W6-V · Verdict examiner.** "**No** — two material (P1) defects remain… the
distance remaining is these two seams, not the foundation." **W6-1 (P1,
covenant×retention):** the reopened confession × the retention clocks — the
vow could silently expire on a clock nobody ratified for that purpose →
CURED §5.7 (reach-ref clock = founder-ratified Registry value with the
values trade named — FOUNDER ITEM; `correction.reach_expired` seals the
honest accounting, never an empty loop). **W6-2 (P1, shield×packet):** the
elevated evidence summary exits through the campus CMMS where the implicated
chain reads work orders — a floor-2 leak under a green gate test → CURED
§5.0/§5.3 (minimal-or-officer-reviewed packet summary; RedactedPacketView
extended; GATE_CHECKS covers packet composition). P2s (existence channel;
witness-summary derivation) + P3s (predicate proxy; harmed-outside-audience;
human copies) → all cured (D-034). Composition pairs (stamp×shred,
stamp×exports, audience×merge, LEP×fairness): HOLD. Sixth fresh sweep of
the pre-crucible core: nothing fell.

**W6-A · Records + orphan audit.** D-033: 9/9 cures present verbatim (the
recorded-but-absent class extinct a third consecutive audit); no new
literals; no fork decided; one story. **But the orphan audit answered NO —
three silent convergence-blockers:** the W1-E1 memory-survey cluster
assigned to an evidence lane two convergence waves never fielded; ~15 of
W2-C's 31 findings with no recorded ID→disposition; GOV-2 off the
consolidated lock agenda while its concern was re-enacted by every P0
checkpoint. **ALL DISCHARGED (D-034):** the original 31-finding report
recovered verbatim from the session archive and a complete BS-1..31
disposition map recorded (yielding two overlooked spec cures — BS-28
calendar-aware magnitude guard; BS-5 export/verifier forever-compatibility
law); the evidence lane actually fielded in wave 7; GOV-2 on the lock
agenda; the wave-5 "sole deletion" forensic claim corrected (off by one
benign pre-baseline preamble edit — records-append-only intact); BP-14/GOV-C
named to their disposition (D-028).

*Convergence read: NOT converged (2 P1, cured; orphans discharged). The
trend holds a third wave: material findings only between the newest cures
and un-paired machinery; the core untouched since wave 2. **Wave 7 (verdict
+ records + the actually-fielded evidence lane) is the next convergence
test.***

#### Wave 7 — the third convergence test, three lanes (2026-07-19)

**W7-E · The evidence lane (the E1 cluster, actually fielded — discharging
W6A-2).** **PRESUMPTION LIFTED — the pass's first fully-clean lane.** All 21
memory-product-landscape claims verified live against primary sources: zero
wrong-at-date, zero unlocatable; three immaterial supersessions (Kuzu as a
third Graphiti backend; Letta's repo migration; Mem0's SOC-2 Type II in
progress) — each reinforcing the survey. The strongest counter-case
(Zep/Graphiti: genuine four-timestamp bitemporality, typed ontologies, BYOC)
steelmanned at full strength and still fails the spine on proof physics
(no hash chain/WORM/sealed-store), hard tenancy (`group_id` is app-level),
and the fact that the extraction pipeline — the product's actual value — is
the part we don't want. Mem0 deleting graph support and Cognee defaulting
all-Postgres corroborate the substrate verdict. Spot checks: 99.67(e)
five-year debarment verbatim-confirmed; MSU 2026-02-10 confirmed in every
particular; Twilio $4.50 brand fee confirmed with fee-class nuance intact.
**D-002 stands on fully verified ground end-to-end.**

**W7-V · Verdict lane.** 4 P1 — the fourth consecutive wave where every
material finding is a prior-wave-cure × un-paired-machinery seam; the core
untouched a seventh time ("several of its locks composing correctly on
cases nobody wrote — the signature of a sound machine"). W7-1 discovery ×
still-running shred clocks (the janitor after the duty attached) → CURED
§5.7 (automatic pause + hold review; verifier asserts
shred-at-or-after-clock). W7-2 the elevated packet's timestamp join →
CURED §5.0(iii)/§5.3 (timing decorrelation; the "population of three"
overclaim retired for honesty). W7-3 the departed never-told person had no
door and no honest answer → CURED §5.7 (non-SSO identity-verified door;
`record-expired` fourth answer). W7-4 tenant exit ended the vow silently →
CURED §5.7 (exit vow-accounting; duty-transfer to F-006). P2s/P3s all
cured (W7-5 contradiction; W7-6 clock; BS-28 unwidened guards; life-over-
shield sealed as a ruling; AC-15 legs). Composition pairs: calendar×envelope
HOLDS, packet×manual-fallback HOLDS by construction, witness×substitution
HOLDS; reach_expired×appeals and clock×exit BROKE and are cured above.

**W7-A · Records lane.** 9/10 D-034 cure-sites verbatim; W6A-1's forensic
correction git-exact; append-only intact; headers singular; forks
undecided; `correction.reach_expired` lawfully in the taxonomy; the
disposition map arithmetically complete (31/31). **But the recorded-but-
absent class recurred in cross-reference form** (W7A-1: §5.0 promised a
§5.3 extension §5.3 didn't carry — now carried), and two map claims named
artifacts that don't hold them (W7A-2 GOV-2 "added" to an agenda that
existed nowhere as one artifact; W7A-3 BS-12 "rides the counsel list" +
F-005's phantom item 14). **Class cure: GROUNDWORK §7b — THE LOCK AGENDA —
now exists as the single consolidated founder artifact, and the
one-artifact law is pass law (D-035.7).** Counsel items (14)/(15) repaired
into RESEARCH. W7A-5's boundary ruling executed: contested-canon values
trades are forks — **F-006 ("When may the vow's reach end?") consolidates
the confession's four expiries** (B-7 timer · reach-ref clock · exit duty ·
door slice) with options and a ranked recommendation. W7A-4's limitation
accepted and named (the W2-C original lives in the session archive; the map
is the binding record).

*Convergence read: NOT converged (7 material P1 across two lanes, all cured
same-turn) — but the first fully-clean lane landed, the core is untouched
seven waves running, and the record-hygiene class got a structural cure
(§7b + the one-artifact law), not another per-instance patch. **Wave 8 is
the next convergence test.***

#### Wave 8 — the fourth convergence test (2026-07-19)

**W8-V · Verdict lane.** "Not converged, by a margin of exactly two seams…
cure these two, run wave 9… that wave has, for the first time, a machine in
front of it with no seam I could find left to name." **W8-1 (P1):** the
exit ceremony's whole-KEK destruction had no stay for held/discovery cards
— W7-1's defect at W7-4's trigger, D-014.6 vs D-022.3 in unreconciled
contradiction → CURED §5.7 (held/discovery DEKs carved out of destruction;
`retention.exit_accounting` a named literal; AC-15 exit leg; E5.8 drill
asserts the carve-out). **W8-2 (P1):** §7b's completeness claim false by
enumeration → CURED (items 11-15 added: Data-Gov row seating, VPAT at-lock
pick, AC floors, RD2-2 acceptance, §21 Live-Rule candidates). P2s (door
proofing bar + enumeration hygiene; effective-clock verifier; door AC) +
P3s (pause-release, manual-packet timing, life-over-shield honesty,
F-006(c) subpoena cost, record-expired shape, GOV-2 tally) → all cured
(D-036). F-006's four faces verified COMPLETE (proposed fifth faces
dissolve on inspection). Composition pairs: door×shield HOLDS,
decorrelation×emergency HOLDS, discovery-pause×restore-pause HOLDS,
(c)×minimization HOLDS as a fork; discovery-pause×exit BROKE and is cured.
Eighth fresh sweep of the core: nothing fell — "every contested canon
reading found routed to the founder, none self-adjudicated," an eighth
time.

**W8-A · Records lane.** **The trial's cleanest propagation audit: 15/15
D-035 cures present, section-exact, load-bearing words quoted.**
Append-only forensically proven a third time (the two historical deletions
match the record's account to the commit). F-006 faithful, four faces
accurate, no dangling flags (two-hop resolution via §7b). Taxonomy intact
(zero new literals in the wave-7 diff). The evidence-lane closure verified
to close exactly where D-025 pre-declared it would. Findings: **W8A-1
(P1)** — §7b missed the founder item born in its own birth record (the
one-artifact law's §21 candidacy) → CURED (item 15; "the record means what
it says everywhere except about itself" — now including itself). W8A-2
(P2) exit literal → named. W8A-3 (P2) door threat row → added. W8A-4..7
(P3) → cured or accepted-with-reason (D-036.4).

*Convergence read: NOT converged (3 material P1, all cured same-turn) —
but the eighth consecutive core-untouched wave, the cleanest records
audit, and a verdict lane that names wave 9's field as seamless. **Wave 9
is the convergence test.***

#### Wave 9 — the fifth convergence test (2026-07-19)

**W9-V · Verdict lane.** "**No — not zero, by a margin of exactly one.**"
W9-1 (P1): the door's identity-proofing evidence was an unregistered
person-data class — the trial's twice-P1 class (RD4-1, BS-11) at its third
intake surface → CURED §6.7 (verify-and-discard artifact; outcome +
throttle key on a short seed clock; F-006 face-4 cross-ref) **+ THE
REGISTRATION LAW** (every new person-data intake registers its class in
the same change — pass law, §21 candidate). W9-2/W9-3 (P2): the stayed
tail's post-close proof physics; the pause/hold literal family → CURED
§5.7 + taxonomy. W9-4..7 (P3) → cured (GOV-2 tally; generative counts;
CSP sixth criterion via D-037 pointing record; failed-attempt throttle
key). **§7b completeness PASSED — first time in three attempts.** Exit
carve-out verdict: HOLDS ("conditional deletion honestly told is stronger
than absolute deletion falsely promised"). Core untouched a NINTH time,
append-only re-proven by the examiner's own forensics. Closing: "cure
these, and the machine has earned its lock-read… the one person this wave
found still standing outside a registered clock is the graduate at the
door, holding their ID — and now they are named too."

**W9-A · Records lane (the pre-terminal sweep).** All 18 D-036 cure-sites
PRESENT section-exact; append-only proven independently (two historical
deletions, matched to the line); D-001..D-036 singular; forks 6/0;
`retention.exit_accounting` in the family line; **zero orphan "cures X"
annotations (~100 traced) and zero dangling cross-references across all
six files**. Findings: W9A-1 (P1) the "corrected" GOV-2 tally still false
(true P0 waves: 2, 3, 5 — wave 6 had none) → RE-DERIVED from the ledger
and fixed; W9A-2 (P1) ARCHITECTURE's header claimed "pending only the
founder's lock" since pre-baseline → rewritten honest ("IN THE
CRUCIBLE"); W9A-3..7 (P2/P3: tally units, §8b staleness class, wave-1
cells, annotation lettering, quote precision) → all cured (D-037).
Verdict: "on everything load-bearing, yes — and provably… cure those two
P1s and the record walks into the terminal cold read meaning what it says
everywhere — including about itself."

*Convergence read: NOT converged (2 P1, both cured same-turn) — but the
margin is now sentences, not seams: §7b completeness passed, the
pre-terminal sweep is clean, the core is untouched nine waves running, and
both lanes independently name the next step. **Wave 10 is the convergence
wave.***

#### Wave 10 — the convergence wave that caught the record's hand (2026-07-19)

**W10-V · Verdict lane.** "**The machine itself did not break anywhere I
could reach**" — tenth consecutive core-untouched wave; every wave-9 spec
cure verified in load-bearing words; all composition pairs HOLD
(verify-and-discard × proofing-appeal closed by the registration law wave
9 itself created; residual segment × GOV-A no true interaction; pause
literals × BS-5 version law covered). FAILED: **W10-1/W10-2 (P1)** — both
of wave 9's §7b edits were recorded-but-absent (the GOV-2 tally still
false in the founder's artifact; the registration law missing from item
15). Root cause: one failed Edit never re-run + one claimed edit never
attempted — the record-hand's failure, owned in D-038 with the session
memory's own pre-launch risk note cited. W10-3..5 (P3) → cured.

**W10-A · Records lane (terminal-readiness certification).** 10/12 D-037
cures PRESENT; append-only proven a fourth time (two historical deletions,
matched to the line; the disclosed amend corroborated — its diff is solely
the §7b item-10 pointer); D-001..D-037 singular; forks 6/0; the four new
pause/hold literals all inside the closed family; three adversarial
§9-claim samples all PASS (the forensics claim, F-006's structure, the
BS-1..31 map). **Certification: NOT READY** — blocked on exactly the two
recorded-but-absent §7b sentences + the wave-9 tally (W10A-1..3, = the
verdict lane's findings). "Cure W10A-1..3, then the terminal cold read has
an honest record to walk into."

*Convergence read: NOT converged (3 P1, all record-honesty, all cured
same-turn in D-038 with grep-proof embedded in the commit). Zero machine
or covenant findings for the first time in the trial. **Wave 11 is the
convergence wave**; its records lane's first act is falsifying D-038's own
§7b claims.*

#### Wave 11 — the convergence wave that falsified the proof (2026-07-19)

**W11-V · Verdict lane.** First act executed: 9b3f6d2's embedded proof
FALSIFIED item by item — the §7b tally TRUE (re-derived from the four
primary records independently), item 15(c) TRUE, letterings TRUE, door
literal TRUE — and one claim FALSE: the `clock_resumed{cause?}` edit never
landed (the string existed only inside D-038's claim; the script replace
was an unasserted no-op). **W11-1 (P1, record-honesty):** the
recorded-but-absent class recurred inside the round that claimed the root
cause owned; "checked by machine" was false for that item. Machine sweep:
**eleventh consecutive untouched wave** — every send class governed, every
terminal guarded, tenancy/proof-chain/shield/confession all held; zero
covenant findings; docket clean BOTH directions (every fork is genuinely
values; BP-2 verified a real §22 defect only the founder may fix). Cure:
the one-line edit (asserted), D-039's generated-verification discipline.

**W11-A · Records lane (terminal-readiness certification).** D-038: 5/7
present; **2 recorded-but-absent (the same two the verdict lane found —
W11A-1 the family line; W11A-2 the phantom reader's-cut slot)** →
CERTIFICATION WITHHELD on exactly those + the P2s (ARCHITECTURE header
count re-staled, W11A-3; the GOV-2 mechanism dichotomy glossed BP-1's
variance, W11A-4). Append-only proven a FIFTH time (two deletions +
one corroborated amend, nothing else in 35 commits); the wave-10 §7b
sentences verified REALLY THERE; three fresh adversarial samples (SEC
dispositions vs D-029; BS-28 vs §5.5; W7-E vs the RESEARCH anchor) ALL
PASS. Cures: §8c born (the reader's-cut as a real artifact, wave-5's nine
+ the CSP consolidation); item 6 per-P0 honest; header generative; clans
lettered (D-039, verification generated from grep).

*Convergence read: NOT converged (2 P1, both record-honesty, cured in
D-039 whose verification block is pasted grep output). The machine: done
for five waves. **Wave 12 is the convergence wave.***

#### Wave 12 — the convergence wave of the invented nights (2026-07-19)

**W12-V · Verdict lane.** First act: D-039's generated verification
falsified item by item — family-line edit TRUE (with §5.7 sealing-site
consistency), §8c TRUE, per-P0 honesty TRUE against all four primaries,
letterings TRUE and content-correct; bonus falsifications: Card hash and
Vision pin RE-COMPUTED and TRUE, baseline tag TRUE, append-only TRUE
(own git forensics). **THREE self-invented worst-night traces through
§5.9 end-to-end — cascading multi-building water-main + LEP reporter +
model brownout + approver shift-change; the malicious insider with every
lawful visibility; the week-long total partition — ALL HELD.** Docket
finality: every §7b item and fork genuinely the founder's (BP-2's §22
defect verified by reading the embedded code); no machine defect in
founder costume; nothing newly evidence-resolvable. FAILED: **W12-1
(P1)** — "the machine has been done for five waves" underivable (true
streaks: machine-clean 2 at that reading, P0-free 6, core 11) → CURED
D-040 (metrics named; discipline extended to trend sentences).

**W12-A · Records lane.** All six D-039 cures re-verified TRUE from
scratch; append-only re-derived (two deletions, both disclosed; the one
amend corroborated to its single hunk); three never-sampled adversarial
checks ALL PASS (wave-3's five propagation repairs; W4-2's
retention-reconciliation; F-006's four-face fidelity). Findings: W12A-1
(P2, "remaining clans lettered" false by the four-member W7's-P3
counter-example) → lettered W7-P3a..d; W12A-2 (P2, the fourth
record-discipline law absent from the §21 slate) → item 15(d) added;
W12A-3/4 (P3) → cured/stated (D-040). Certification withheld on exactly
those — "cure those two, and on everything I could reach, the record is
ready."

*Convergence read (metrics named): wave 12 = 1 P1 + 2 P2, all
record-class, cured same-turn in D-040. Machine-clean: waves 10-12 ·
P0-free: 6-12 · core-withstood: 1-12. **Wave 13 is the convergence
wave.***

#### Wave 13 — the convergence wave, relaunched (2026-07-19)

**W13-A · Records certification lane.** **THE TRIAL'S FIRST FULL
CERTIFICATION: zero P0, zero P1, zero P2.** All six D-040 cures
re-verified from scratch; the three streaks independently re-derived and
TRUE; append-only intact (deletion count still exactly two, matched to
the line); Card hash + Vision pin + baseline tag recomputed by the
auditor's own hand — all TRUE; three never-sampled adversarial probes
(D-024 steelmen; §6b pitch-surface vs spec; wave-1 stage-2 cures) ALL
PASS. Two P3 phrasings only. "The record means what it says — including
about itself. Certified ready for the terminal cold read."

**W13-V · Verdict lane.** The machine's frontier found again — 2 spec
P1s, both newest-cure × oldest-machinery seams never run as a pair:
**W13-1** — a `harm_correction` re-notify could inherit a routine class
and be quiet-hours-held (the confession waiting for morning) → CURED
§5.6/§5.7 (safety urgency floor, always overrides). **W13-2** — D-040's
received-aging sentence vs §5.9's single truth → CURED (the B-18 row
covers `received`; damper covers received-floods). **W13-3 (record):**
"core-withstood 1-12" underivable → superseded by D-041's based metrics
(verdicts-unwound 0/13; core-untouched 3-13 on the post-wave-2 base).
Least-examined corners (§8 dispositions re-sampled · §6b/§7/README
promise surfaces · RESEARCH non-S3): ALL CLEAN — plus the examiner read
§22's oracle code itself (BP-2 real, correctly founder-homed). Docket
finality: clean both directions. P3s cured (F-003 now quotes E16.7's
appositive verbatim — the fork argues both options at full strength).

*Convergence read (metrics named): wave 13 = 3 P1 (2 spec + 1 record),
cured same-turn in D-041 with generated verification. P0-free: waves
6-13, eight · verdicts unwound: 0 in 13 waves. **Wave 14 is the
convergence wave.***

#### Wave 14 — the convergence wave of the clocked console (2026-07-19)

**W14-V · Verdict lane.** D-041 FALSIFIED AND SURVIVED on all counts
(both floor sites; the three-states row; all four based metrics
re-derived by the examiner's own hand; F-003's appositive checked
byte-for-byte). ONE material finding — the predicted class at its
sharpest: **W14-1 (P1)** — B-17's coherence hold × the W13-1 floor,
never run as a pair: an approved `harm_correction` could park behind an
unclocked, unpaged reconciliation task ("the confession that cannot wait
for the comfort window waits instead for a console") → CURED §5.6/§8.1
(the whole `approved→dispatching` interval joins the floor-4 clock
class; harm-correction contradictions escalate immediately to a named
human on a bounded timer riding F-006 face 1; held harm-corrections
page). W14-2/3/4 (P2/P2/P3: unclocked intake queue → age alarm; shadow
confession → human relay; merge → inherited age) → CURED. Composition
pass: floor×freeze HOLDS, floor×shadow HOLDS (residue cured), envelope
leg HOLDS, received×merge/rate-limit HOLD — coherence leg BROKE and is
cured. Docket finality: founder-pure both directions, a fourteenth time.

**W14-A · Records lane.** All D-041 cures re-verified from scratch; all
three generated greps re-run true; append-only still exactly two
deletions; based metrics all re-derive; F-003 confirmed enrichment-not-
ruling; three never-sampled probes (W8-1 exit carve-out; elevated-packet
decorrelation; W3-1 freeze-fallback) ALL PASS. Withheld on ONE stale
sentence — W14A-1, §5.6 still saying "B-18's two" → RECONCILED; W14A-2/3
(P3) → cured/stated (D-042).

*Convergence read (metrics named): wave 14 = 1 spec P1 + 3 P2 + 3 P3,
all cured same-turn in D-042 with pasted verification. P0-free: 6-14,
nine · verdicts-unwound: 0/14 · core-untouched: 3-14, twelve. **Wave 15
is the convergence wave.***

#### Wave 15 — CONVERGENCE (2026-07-19)

**W15-A · Records lane: CERTIFIED, second consecutive** — zero P0/P1/P2;
every D-042 cure at site; append-only still exactly two confessed
deletions; forks 6/0 with F-006's clause a question, not an answer; three
never-sampled probes (AC-16 birth · D-023 registration · D-014
anchor-cadence-is-RPO) ALL PASS; two P3 polish items (dispositioned,
D-043).

**W15-V · Verdict lane: "ZERO material non-founder defects remain — yes,
and I stake my name on it as the parent of the child asleep in that
dorm."** D-042 falsified at every site by the examiner's own hand — HELD
(including the F-003 appositive re-checked byte-for-byte and the D-041
anchors re-run). All four wave-14 compositions HOLD. The fresh sweep
found nothing material. Docket final both directions, a fifteenth time.
Four P3 hygiene notes, all dispositioned (D-043). Updated metrics:
P0-free 6-15 (ten) · verdicts-unwound 0/15 · core-untouched 3-15
(thirteen).

***CONVERGENCE: the law's first arm is satisfied — a full fresh wave with
zero material (P0/P1) non-founder challenges, every P2/P3 dispositioned
in the ledger. The terminal integrated cold read runs next; then the
closing report and the fork ledger, laid before the founder.***

#### THE TERMINAL COLD READ (2026-07-19)

One fresh examiner, no wave context, the package read as an external
hand-off. **Verdict: "This package re-earns three of its four bars and
honestly declines to claim the fourth… a foundation that survived being
read the way its own covenant demands: presumed wrong, and mostly failing
to be."** One-sitting read: PASSES, strained exactly as self-marked, §8c
owns every stumble. The 2:14 AM trace (flooded elevator machine room,
arrival → sealed export): every state's next transition determinable
except TWO — the finds only the ORDINARY case could surface: **TCR-1**
(the elevation predicate made every staff condition-report elevated —
"fifteen warm waves all reasoned the shield from the extraordinary case")
→ CURED §5.0/AC-16 (person-implicating AND own-chain; ratification = §7b
item 16); **TCR-2** (the handoff sub-machine claimed, never enumerated —
the most safety-critical wait in the machine) → CURED §5.8/§8.1
(enumerated, clocked, laddered, paged). TCR-3 (vault-less descent
impossible) → §7b item 17: the descent happens at seating by the
founder's hand. TCR-4 = BP-9, already owned. Monday-morning test:
approval fabric, sealed store, delivery machinery, criteria engine,
tenancy, intake — "buildable as-is… specified to a depth I have rarely
seen in a pre-code package, with its confessions in the text rather than
in the gaps"; the forced-invention list = exactly the package's own
§8b/§8c/BP-4/BP-9 confessions + the two finds above. Decision package:
"substantially complete and comprehensible… FORKS.md is exemplary" —
decide-by ordering added (item 7), item 6 bottom-lined. TCR-9/10 NOTED
(the 02:14 model-down trace consequence lives honestly at §8.4/BS-23;
GOV-1's disclosure covers the terminal read itself). *A focused terminal
re-verification runs on the TCR cures before the closing report.*

#### THE TERMINAL RE-VERIFICATION — the gate passes (2026-07-19)

Both TCR cures verified at-site with quotes; canon-clean (the predicate
borrows E6.4's type; the Goal-reading surrendered to §7b item 16); all
four compositions HOLD — predicate×default-shield (the routing window is
protected predicate-independently), predicate×open-breaker (decided at
route on ratified fields, ambiguity elevates), ladder×pools (safety-desk
contacts ≠ approvers; both activation-constrained), clock×overlay ("a
visible, escalating, human-completable obligation with no true
deadlock"). Integrity: pure append through the cure commit; D-001..D-044
singular; forks 6/0. Zero material findings; TRV-1..3 (P2/P3) cured
same-turn in D-045. **"The trial's terminal gate PASSES. What remains is
exactly what the package says remains: the founder's hand."**

***THE CRUCIBLE IS CLOSED under its own law: wave-15 convergence + the
terminal cold read + the passed gate. The closing report and the fork
ledger are the pass's final act; the founder's box in §8b stays open for
his hand alone.***

## 10 · THE EXCHANGE — the foreign-lineage examination (challenge ledger)

*(Founder-commanded 2026-07-28; charter and sealed package manifest in
D-050. Examiner: Codex GPT 5.6 Sol, xhigh reasoning, its own charters —
report-only on canon; self-claims are its docket items; the vault stays
home; findings adjudicate under the standing law on return: concede by
default · blind third adjudicator on contests · cures class-wide under
generated-verification · fork-shaped and ruling-challenges to the founder
untouched. This section grows as the returns land; nothing dies silently;
everything that withstands a second lineage is recorded as part of the
foundation's proof.)*

**Status: IN THE FIELD** — EXAM1 (independent total) · EXAM2 (horizon,
the lens no wave ran) · DIRECTED (AC quantitative floors — the external
basis D-046 item 13 demands) · DIRECTED (build-start drafts: taxonomy ·
ontology + expansion rules · verification-class map).

### THE EXCHANGE RETURNS (2026-07-28) — the sealed lane's four reports

**Report-only PROVEN** (MANIFEST 9/9 re-verified before reading); ~1.40M
Sol tokens; reports preserved at `exchange/` (hashes in the commit).
**EXAM1 (independent):** "REJECT FOUNDATION-CLOSED; ACCEPT THE CORE FOR
REPAIR" — 7 P0 + 10 P1 + 4 P2 (the autocommit SET LOCAL no-op; pre-route
copies escaping retro-elevation; exact-set vs standing-additions;
the missing corroboration transition; equivocation; the dependency-danger
edge; "only one act" falsified; + the P1 mechanics) AND fifteen WITHSTOOD
verdicts independently re-deriving the core. **EXAM2 (horizon):** "the
soul is more future-proof than the implementation" — H-6 P0 (a model can
watch people without a person field → the Perception gate's test amended
to prohibited-inference capability) + 8 P1 foreclosures + 11 no-regret
seams. **FLOORS:** the complete external-basis table, RATIFY AS WRITTEN.
**DRAFTS:** taxonomy/ontology/verification-map v0, PROPOSED.
**ADJUDICATION (D-054): 100% conceded — zero contests, zero blind
adjudications needed; the findings earned it.** Founder items → §7b
15-EX. My own terminal verdicts (D-043/D-045/D-049 conclusions)
superseded by pointing — the fifteen waves were real; their "zero
material" conclusion did not survive a second lineage, which is
precisely what the exchange was for. **STATUS: THE CURE ROUND IS EXECUTED (D-055) — all 33 foreign findings
cured, founder-routed (§7b 15-EX), or evidence-dispositioned; zero
refuted; the 15 WITHSTOOD verdicts + the horizon's 7 recorded as the
foundation's proof against a second lineage. Awaiting the founder's
half (items 18a/18b/18c/19/20), then the fresh convergence read.**

**THE SECOND LANE RETURNS (2026-07-28, D-056/D-057).** The exchange was
run TWICE by design ruled after the fact into the record's honesty: the
sealed vault-free lane above, and the **founder's own interactive Codex
session** (initiate → handoff per AGENTS.md, maximal knowledge per
D-052/D-053) — commit `22df7d6` on `codex/exchange-handoff`, imported
byte-identical to `exchange/founder-lane/` under the founder's locked
two-lane layout (provenance: `exchange/README.md`). **The lanes are
mutually uncontaminated** (his branch forked BEFORE the sealed reports
landed; zero D-054/D-055 references in his lane's text) — overlap is
genuine two-lineage confirmation. The push gate ran before anything
remoted: zero shared 6-grams against all four hold-close vault files ×
four reports, and a full topical read found no vault subject matter.
**His lane's EXAM1 found a defect set largely DISJOINT from the sealed
lane's — led by FX-1 (P0): under the pre-cure predicate a card with a
ratified impacted audience could reach `resolved` by rejecting or
withdrawing every notice draft — a legal silent-suffering path both my
fifteen crucible waves and the sealed lane missed.** Adjudication
(D-056): all 21 findings CONCEDED on verified evidence (zero refuted, a
third consecutive 100% — each verified against current canon by my hand
before concession); FX-7 was already answered verbatim by D-055's X-12
cure (two-lineage-confirmed, cure re-verified); 19 cured now (D-057):
the PROTECT-DISCHARGE LAW · the STATE-DIMENSION LAW · the pinned
emergency-handoff authority · the AUTHORIZATION EPOCH · the
DERIVED-MEANING LAW (embeddings registered) · the ENDPOINT-INVALIDATION
LAW · the DURABLE-KEY LAW (subject-id) · AC-7 task-completion legs · the
EPISTEMIC-CLASS LAW · the NON-SATURATION LAW · H-1/H-3/H-12 sharpened +
five new seams (H-13 bounded delegation · H-14 evidence provenance ·
H-15 non-report origin · H-16 run DAG + review budget · H-17 offline
envelope) · the honest pre-build ledger (FX-8) · the AC-set successor
statement (FX-11). His lane's 35 WITHSTOOD verdicts (W-1..12 ·
HW-1..10 · FW-1..5 · DW-1..8) join the foundation's proof — the core
now re-derived independently by two examiners with two different
information sets. **STATUS: both lanes adjudicated and cured — and the founder's half is
DONE: every 15-EX item RULED in the D-058 sitting (18a in his own words;
18b reserved-gated; 18c ratified; 19/20 ratified from the two-basis
mergers with all seven ★ ruled by hand). THE EXCHANGE IS ANSWERED IN
FULL, both directions. What follows it: the fresh convergence read
(D-059) that re-closes the §8b crucible box.**
