# ARCHITECTURE — the system design and the mechanics spec

*Status: CONVERGED — awaiting the founder's §8b lock word (header refreshed
2026-07-30 per the threshold pass's stale-status finding: the crucible's
suspension ended at D-043/D-045 and the exchange's convergence was EXTRACTED
at D-059/D-060; this line had outlived both because ledgers outrank headers —
now cured) — all stages, the trust fabric, the reliability posture, and the
topology specified; six pre-crucible fresh-eyes rounds plus the crucible's
waves plus two exchange lanes applied — count generative per W11A-3, the
ledger is the tally (GROUNDWORK §8 + §9 + §10) — every cure carried in this
text. Reading
rule: choices are argued in DECISIONS.md / FORKS.md; this file states the
design and traces it. The bar (the pass charter's mechanics clause,
GROUNDWORK §0): a reader can trace one report from arrival to sealed proof
with nothing waved away.*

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

| Principle | Runtime enforcement (named) |
|---|---|
| **Honest AI** — presumed ≠ confirmed | Epistemic types on every datum (signal → claim → corroborated → ratified, E6.1) as schema, not convention; per-channel delivery states (dispatched / gateway-accepted / confirmed-read) as distinct machine states that never coerce upward; UI renders state names from the machine, and no aggregate ever counts a presumed state as a confirmed one |
| **A named human always in the loop** | Notice dispatch and adverse-effect transitions are type-unreachable without a recorded approval event (named identity, recorded reason); approval budget + evidence-bearing UI (E7.7); the appeal path resolves to a named human in the tenant's registry |
| **Proof that earns trust** | Every stage emits proof-log events on an append-only, hash-chained store; corrections are first-class events referencing what they correct; outage windows self-record; the log binds against everyone including the customer (Data-Gov §1) |
| **Care for the real person** | Doubt resolves toward the plausibly exposed (criteria engine); unreached high-need recipients escalate to a named human who works the last inch; guidance composed for a dying phone, one bar, screen reader on (E15.3); the affected person can see their own record (E10.6) |
| **The machine binds its own power** | The four floors compiled into the engine, fail-closed (E5.3); three-plane firewall — models that read hostile content cannot reach the action plane except through typed, validated, policy-checked boundaries (E5.2); blast-radius caps + kill switches on the notify channel (E9.2); Perception pointed at people is a missing capability, not a setting |

**The demo as behavioral spec — the graduation map (discharging D-008's
promise):**

| Demo surface (behavioral spec) | Real-system mechanism |
|---|---|
| The approval ceremony (named human, recorded reason, evidence shown) | The three-lock approval invariant with canonical rendering-artifact evidence (§5.6) |
| The three-state delivery display (dispatched / gateway-accepted / confirmed-read, never conflated) | Per-recipient delivery projections rendered from machine states, per-channel honest ceilings (§5.6a) |
| Correction banners (corrections never silently rewrite) | `correction.*` events referencing what they correct; surfaces render corrected state with visible history; re-notify machinery (§5.7) |
| The refusal wall / perceive-binding ("refuses to watch people — enforced in code") | Conditions-never-people as missing capability: no person-location surface (§5.5/§6.2), Perception gated (§4), occupancy-revealing telemetry minimized at collection (Goal §4.0), the floors compiled (§5.6) |

## 3 · Spine and non-spine (E20.6, classified at birth)

**Spine — built, versioned, migrated, never casually regenerated:** proof log ·
decision graph + floors · card state machine · **criteria engine** ·
notice/guidance paths **and the delivery/dispatch machinery** · identity &
auth · approval machinery. **Non-spine — regenerable from spec:** console/member
UI surfaces, report intake parsers, adapter implementations (their contracts
are spine), dashboards, glue. Every component in this document is classed at
creation.

## 4 · Deliberate non-goals (v1)

Not a 911/emergency system (redirect + handoff only) · not a CMMS · not a
mass-notification replacement · no person-watching capability, structurally ·
US-first — with the recipient-language question **explicitly excluded from
this non-goal**: console i18n is deferred, but whether guidance reaches
members in their own language is open fork F-002 and this line is conditioned
on its ruling (cures CF-5) · no Perception build until the founder judges the
human loop proven (schema headroom only).

## 5 · The loop, stage by stage — *the mechanics spec*

*Template per stage (§V bar): **Inputs** (schema) · **Steps** (named, ordered; for
AI steps: what enters, which model call, what leaves, the confidence gate, the
"I don't know" route) · **State transitions** (card + projections) · **Timeouts** ·
**Human gates** · **Failure & degradation** · **Proof events emitted**.*

### 5.0 Intake — every path lands in one typed Report

**Inputs → one schema.** All intake paths — member surface, operator console,
coordinator relay, campus email, outage-page prompt (and, later, Perception's
self-reports, reserved in the enum now) — normalize into a single `Report`:
`{source_channel, reporter_ref, verification_tier, content{text, media_refs[]},
location_hints[], occurred_at?, received_at, provenance{source, chain, time}}`.
Verification tiers are explicit: `authenticated_member · operator · coordinator_relay
· email_domain_verified · unverified` — a tier is provenance, never a verdict
(Goal §4.1: unverified reports still enter, as low-reliability signals).
**Shield levels** (cures CF-4; Goal §4.1's own-chain rule; timing-hardened per
B-16): every report carries `shield_level: default | elevated`. The seam A1
found — the routed owner is unknown at intake, yet elevation depends on
"reporter-role vs routed-owner" — is closed by **default-shielding the raw
report from ALL operators until relevance + routing complete** (no operator
sees an identified raw report before the system knows whose chain it
implicates), then **re-evaluating shield level at route** — with the predicate NARROWED
per TCR-1 (the terminal cold read's catch: fifteen waves reasoned the shield
from the confrontation case; the ordinary case broke it): retro-elevation
fires when routing resolves an own-chain owner **AND the report is
person-implicating** (it carries accusation-bearing or conduct-describing
content about a person, determined at U1/U4 through the same E6.4-typed
fields the composer already excludes — a machine determination, operator-
correctable, sealed). A pure CONDITION report routed to the reporter's own
chain — the night custodian reporting the flood their own shop will fix —
stays default-shielded until routing completes but does NOT elevate: its
operational narrative rides the normal packet, un-decorrelated, because the
retaliation risk the shield exists for attaches to person-implicating
content, not to a wet floor. **The predicate's reach is a reading of Goal
§4.1's own-chain rule and rides the lock agenda (§7b item 16) for
ratification; elevation stays the fail-safe on genuine ambiguity — and
under an open breaker (TRV-2) the determination is supplied by the triage
operator's ratified claims at `triage_review → triaged`, the route-time
re-eval runs on those fields, and B-16's default shield holds the routing
window regardless.** `elevated` means reporter
identity is invisible to the implicated chain's operators (§7.1 role-scoping),
visible only to a designated **shield officer** in the tenant registry — who
has a **named backup** (an elevated report never deadlocks when the officer is
out). Every reporter-facing sub-flow on an elevated card — U6 clarify sends,
§5.4 reporter ride-back, any delivery projection whose recipient ref is the
reporter — inherits the elevated role-scoping, so the shield is structure, not
a single well-guarded door. **The shield covers content-bearing derived
surfaces, class-wide (cures W4-P2a — identity fields were structural, but
content re-identifies: "I'm the night custodian on 3rd shift…"):** an elevated
report's raw content renders only to shield-cleared roles on EVERY surface
that derives from it — U5 duplicate-candidate evidence panels on sibling
cards, merged-predecessor history and export leaves (B-19c), §6.5
semantic-recall citations — the elevated flag rides the content reference
itself, so a new derived surface inherits the restriction by construction
rather than by remembering to add it. **And the flag rides COPIES, not only
references (cures W5-1 — a model's paraphrase is new bytes, and a flag on the
source cannot follow bytes it doesn't touch):** every copy-producing step is
enumerated (a model call whose inputs include elevated content; a merge that
materializes predecessor text), and each **records its source refs and the
shield RESOLVES AT READ TIME from every ancestor's CURRENT level (cures
X-2 — the foreign lineage's temporal-aliasing P0: stamp-at-copy-time let
pre-route copies escape route-time retro-elevation; 'highest shield of
inputs at copy time' is replaced by 'current shield of every ancestor at
render time', so retro-elevation covers already-made copies by
construction; an AC-16 leg forces a pre-route `ai_runs` copy to go
invisible after route-time elevation)** — an `ai_runs` row derived from an
elevated report is itself shield-scoped, its evidence text withheld from
non-cleared viewers (U5 may show a candidate *reference* — id + hash — **only
to shield-cleared viewers**, per W6-3; the paraphrased evidence renders only
to shield-cleared roles — the earlier "to the owning operator" wording
contradicted W6-3 on a floor-2 surface and is corrected, cures W7-5). This is internal role-scoping of our own stores; it
depends on no fork (F-004 governs what reaches the *provider*; this governs
who reads the *output*). The GATE_CHECKS floor test extends: no
elevated-derived text reachable by implicated-chain roles from any store,
including `ai_runs`. **Three completions (W6):** (i) *even the existence
signal is scoped (cures W6-3):* an elevated duplicate-candidate REFERENCE
(id + hash, text withheld) renders only to shield-cleared roles — a withheld
candidate on the implicated supervisor's own card would itself announce "a
shielded report exists about this incident"; merges involving an elevated
card are shield-officer-ratified. (ii) *human copies inherit the class rule
(cures W6-7):* any content-bearing field authored in an elevated card's
context (operator notes, clarify drafts) inherits the stamp — the rule is
written before the first such surface exists, not after. (iii) *the outbound
packet is the boundary member of this class (cures W6-2 — the leak the gate
test cannot see because it exits through the VENDOR'S store):* an elevated
card's CMMS packet carries a **structurally minimal evidence summary** (issue
+ location + priority — no reporter-context narrative, no who-knew-what), or
a shield-officer-reviewed summary where minimal is operationally
insufficient (**the officer-review task carries the W3-2 floor-4 waiting-task
clock** — cures W7-6, the third new-waiting-task-born-outside-the-clock-class
recurrence); §5.3's `RedactedPacketView` law is extended to strip
elevated-derived narrative text, and the GATE_CHECKS floor test covers packet
composition. **And the metadata channel is named honestly (cures W7-2 —
content minimality cannot close it):** a work order for *that* closet,
created minutes after the confrontation, re-identifies through the
timestamp join no content rule touches — so **non-urgent elevated pushes are
timing-decorrelated** (batched to the campus's normal WO cadence, jittered
within the repair SLA; urgent ones fall to shield-officer judgment, where
speed-vs-shield is a recorded human ruling). What is engineered is content
minimality + push-timing decorrelation + officer judgment on the urgent
residual; **in a small-enough population with an irreducible location, the
residual risk is real and is named to the shield officer rather than
claimed away** — the earlier "can never re-identify in a population of
three" sentence overclaimed and is retired (W7-2's honesty leg).

**Steps.** (1) Channel adapter parses (email path: DMARC-checked; failing DMARC
→ `unverified` tier, never dropped); (2) media lands in the content store
(crypto-shreddable, E10.3), only hashes enter the proof log — **media security
law (cures S3-13):** scan-on-ingest with quarantine (AV + type/size
allowlists), **EXIF/GPS stripped and sequestered** into the same short-clock
metadata store (never rides into operator views or model calls), and media
enters a model call only as explicitly-typed vision input under D-015's flow
record — never by default; CSAM reporting/preservation duties are counsel
item 12 and their mechanics interact with the legal-hold design (D-014); (3) intake
metadata (device location, IP) is **sequestered** into a separate short-clock
store — used for verification and de-dup only, **never joined to any view
outside that purpose** (Data-Gov §3, structural not procedural); (4)
content-keyed throttles
apply (burst of near-duplicates → collapsed; per-§18's examples table this is
discernment — **no person-attached limit exists in v1 by structure**, because
any such limit is a judgment and its machinery is not yet built) — but a
**structural, non-person rate limit on `unverified` intake and on safety-desk
handoff issuance** damps the flood (cures SEC-5: unbounded unverified intake ×
per-tripwire handoff-with-human-confirmation is a DoS on the campus safety
desk, and varied-content reports evade the content-keyed throttle), overflow
visibly queued and never dropped — **with a Registry-seeded queue-age
alarm (cures W14-2: the quiet-veto clock regime starts at card birth, so
the pre-card queue needs its own age floor; sustained age past the seed
is a paged incident, per B-18's own rationale) — and the overflow queue orders
tripwire-lexicon and LEP/low-confidence-language candidates first (cures W5's
P2: the §5.1 LEP triage floor is post-intake; without this, an unverified LEP
report could starve at the intake layer beneath the floor built for it)**; (5) card opened, state `received`.

**Proof events.** `report.received` (provenance, tier, content hashes) ·
`report.media_stored`. **Failure/degradation:** an intake adapter down = its
provider queues (SES stores mail; the web surface queues client-side with
visible "queued" state — **and a client-side queue is honest about its own
mortality (cures the W2-A1 P3 the D-027 round missed): the queued banner says
plainly "not yet received — if this page closes, call/use [the manual path]",
because a browser tab is not durable storage and pretending otherwise is a
silent-loss path**); no report is ever silently lost — a dropped intake is
a P1 incident by definition. **Timeouts:** none — intake never waits on AI.

### 5.1 Understand — the enumerated AI pipeline

Eight named steps, U1–U8. Every step is one pinned-model structured-output call
(D-004): schema with abstention members, `ai_runs` row (model id+version,
prompt hash, input refs, output, confidence, tokens, latency), claims-not-facts
output (E6.1: everything here is a **claim** until corroborated or ratified).
No U-step has tools; no U-step output reaches the action plane except through
the typed decision layer (E5.2 — this is the injection firewall, by
architecture). Per-step timeout budget: 10s p95 / 30s hard; timeout or
`stop_reason: refusal` → the step yields `abstained` and the card routes to
**`triage_review`** with everything gathered so far shown to the operator *as
claims* — the system degrades to a good inbox, never to silence. **Fast-fail
breaker (the per-card landing deadline below cures the ≤5s promise; first-failure bound per X-12 — the foreign
lineage showed the FIRST hung call could ride the 30s backstop while the
breaker was still closed):** every U-step call carries a **first-progress
budget (Registry seed: 6.0 s — founder-ratified 2026-08-26, D-135; this line read 4 s until the founder's hand corrected it 2026-09-24, ruling 72; by the hand under ruling 98, his words adopted)** — no first token/streaming progress within it
⇒ the call aborts and the failure feeds the breaker; the first-progress budget bounds a single call's wait, while the per-card landing deadline (`card_landing_seconds` = 4.5 s, D-135) is what lands the card raw in `triage_review` inside the ≤5s
promise *(reconciled 2026-09-24 with D-135, ruling 72)*; a provider health state
(rolling error + latency window) opens the circuit *ahead of* per-step
timeouts — breaker open ⇒ U-steps are skipped immediately; the 30s hard
timeout is the per-call backstop, never the detection mechanism. **AC-5
must begin breaker-CLOSED and time the first failure.** **Execution DAG:** U1 gates everything; U2·U3·U4·U5 run
in parallel after U1; U6·U7·U8 run after those — three sequential rounds, so
the §8.1 p95 ≤ 60s budget holds at 10s-p95 steps with headroom.

| Step | What enters | Model work (structured output) | Gate & routes |
|---|---|---|---|
| **U1 relevance & emergency screen** | Report content + tier | `{campus_relevant, emergency_like, category_hint, person_implicating (TRV-1: the E6.4-typed accusation-bearing/conduct-describing determination the TCR-1 predicate consumes), rationale, confidence}` | **The emergency screen's deterministic floor beneath the model: §5.1a** (D-026). U1's model call then adds *recall on subtle cases* on top of the floor. **Recall-biased toward 911**: `emergency_like` at low threshold fires §5.8 immediately (and understanding continues — redirect is a state, not an exit). `not_campus` → disposition flow **operator-ratified in v1** (the AI proposes; a human owns the verdict; automation earns a ladder rung later): reporter told where it went or why not + `report.dispositioned{ratified_by}` sealed — rejection is a verdict too (Goal §4.2); a disposition is appealable (§5.7 `appeal.*`) |
| **U2 classification** | U1-passed report | Issue type from the fixed taxonomy + `unknown` member | `unknown` or low confidence → triage_review |
| **U3 asset/location resolution** | Report + graph release slice | Deterministic matcher first (IDs, exact names); model assists fuzzy text → ranked candidate graph entities + `no_match` | Ambiguity above threshold → operator disambiguation task; **never a guessed entity**. Resolution records the graph version used |
| **U4 urgency & sensitivity** | U1-screened report (founder ruling **P-2**, `A40-PROMPT-RAT 2026-08-15`: this cell read "Classified report", which the ratified DAG makes impossible — U2 and U4 run in the SAME round, so U4 can never see the classification. He amended the CELL and kept the DAG: moving U4 to round 3 would put `urgency` in the same round as U6, and the danger-silence law depends on U6 seeing it) | Bounded urgency enum + safety-adjacent flag + **person-implicating refinement (TRV-1: U4 may raise, never lower, U1's determination)** + rationale | Safety-adjacent flag raises approval scrutiny downstream; never auto-acts |
| **U5 duplicate candidates** | Card + pgvector recall over episodic store + rule keys (asset+type+window) | Ranked duplicate candidates with per-candidate evidence | Merge is **operator-ratified** in v1; auto-merge is a trust-ladder question for later, not a default |
| **U6 missing info** | Card so far | What's missing + a drafted clarify question | Clarify sends are their own send class with their own lock: reporter-only audience, template-bound, **operator-approved in v1** (pre-approved-template automation is a later ladder rung), evented as `notice.clarify_sent` — drafted ≠ sent |
| **U7 packet draft** | Card + graph slice | The Work-Order Packet fields — **descended from Goal §4.4 at the lock (D-047, cures TCR-3/item 17): high-signal issue description · exact location and/or asset · submitted proof · source + timestamp · responsible department/team · priority level · duplicate links · missing information · affected people/buildings/rooms/routes/services · recommended first action · policy flags · proof trail from intake** (on an elevated card the packet composes under the §5.0(iii)/§5.3 minimality law) | Draft only; operator may edit (edits recorded) |
| **U8 impact hypothesis** | Card + dependency edges | Radius *hypothesis*: affected entities + suggested recipient groups + reasoning | **A claim for §5.5's deterministic engine — never a recipient list.** |

Model mix (D-004): Haiku 4.5 for U1/U5/U6, Sonnet 5 for U2/U3/U4/U7/U8,
Opus-class escalation (claude-opus-4-8, pinned — D-015) on operator-flagged
hard cases; campus-context prefix prompt-cached. Every threshold is a Registry
value proposed at eval-set birth. **Proof events emitted by this stage:**
`understand.step_completed{step, ai_run_id}` · `understand.abstained{step}` ·
`understand.pipeline_completed` · `understand.pipeline_degraded{cause}` ·
`report.dispositioned{ratified_by}` (U1's ratified verdict) ·
`notice.clarify_sent` (U6's locked send class).

### 5.1a The U1 emergency floor — the deterministic screen beneath the model

**The emergency screen has a deterministic floor beneath the model (D-026, cures B-1):** (i) every intake surface renders a **standing 911/campus-safety line**, always, before any classification; (ii) a **versioned keyword tripwire** (fire·smoke·gas·trapped·unconscious·weapon·bleeding·… — **multilingual, the campus's top languages, not English-only**, cures BS-26: the 2:14 AM reporter is disproportionately LEP night-shift staff, and "fuego, María atrapada" must trip the floor) runs BEFORE U1 with **no model dependency** and fires §5.8 on match; the tripwire is one input, not the whole floor (cures SEC-4: keyword lists are evadable) — every intake surface also carries an always-present **"Is this an emergency?" affirmative control that routes to the safety-desk handoff regardless of keywords or model state**, and the tripwire lexicon grows from missed-emergency eval cases as an adversarial corpus; (iii) a `stop_reason: refusal` on a report the tripwire didn't catch routes **TOWARD the emergency screen** (reporter-facing 911 redirect + tripwire-first triage priority), never to a quiet inbox — safety refusals correlate with exactly the most alarming content; (iv) under an open breaker the intake surfaces elevate the 911 line to a prominent interstitial and triage orders tripwire-hits first — **and floors LEP-tier and low-confidence-language intake to tripwire-adjacent triage priority (cures W3-6): a subtly-worded report in an under-resourced language, model down, must not sort to the back of the queue at exactly the hour the model that would catch it is gone**; the §5.8 handoff channel is model-free by design.

### 5.2 Route — ownership resolved from the graph, explainably

**Deterministic.** `(issue_class, entities, urgency, calendar)` → the graph
release in force resolves owner, backups, and SLA clocks; the **rule path is
recorded** (which edges, which release) so every routing is explainable and
replayable. No owner resolvable → `routing_exception` → operator with the
partial path shown. **Ownership is a typed assignment**: `{owner_ref,
accepted_sla, ack_deadline}`; acknowledgment clocks start at assignment;
`route.resolved` / `route.exception` sealed. AI never routes — it classified;
the graph routes; a human can always override (override recorded with reason).

### 5.3 Work order — integrate-first as a typed projection

The packet becomes a **CMMS projection** (card sub-object, own lifecycle):
`draft → pushed → linked → status_synced(...) → closed`, or `push_failed` /
`sync_degraded` — visible states, never silent. Adapter law (evidence S4: the
field is API-writable but event-deaf): **push-to-create with idempotency keys;
poll-to-track** on per-campus cadence; a `push_failed` past its retry budget
surfaces a **formatted manual-entry packet** for the operator to key into the
CMMS by hand — **on an elevated card the manual packet inherits the §5.0(iii)
timing rule too (W8-P3b): it surfaces to the keying operator on the same
decorrelated cadence, or the timestamp join re-enters through human hands** — the never-decommissioned manual path applies to our own
integrations too, and the outage window seals as its own event (cures RD4-4); their work-order ID is the record of
record, ours the join object; retries with backoff; a poll gap past threshold
= `sync_degraded` shown to operators and sealed (`workorder.sync_degraded`).
Adapter credentials are per-campus custody (named API users are the field's
reality — vaulted, rotated on the campus's policy, access-logged). Campuses
with no CMMS use our own work-order store — same projection interface, so proof
never forks. Events: `workorder.drafted/pushed/linked/status_changed/closed`.

**The reporter shield at this boundary (floor 2, engineered):** every foreign
projection composes from a **`RedactedPacketView`** — a type that structurally
lacks reporter identity and raw-report content, exactly as the guidance
composer's view does (§5.6). What the campus CMMS receives is the issue, the
location, the evidence summary, the priority — never who reported it. **For an
elevated card the law tightens (W6-2/W7-2, carried HERE where every CMMS
projection is governed — cures W7A-1, the §5.0 promise this section didn't
keep):** the evidence summary is structurally minimal (issue + location +
priority — no reporter-context narrative, no who-knew-what) or
shield-officer-reviewed; `RedactedPacketView` strips elevated-derived
narrative text (the model's paraphrase is bytes the type must exclude, not
just fields); and non-urgent elevated pushes are timing-decorrelated per
§5.0(iii). A GATE_CHECKS floor test asserts no reporter-identifying field is
reachable from any projection type **and covers elevated packet composition
(content + the §5.0(iii) timing rule)**.

**Two-sided edit conflicts (poll-to-track means both sides move):** a conflict
matrix governs — **their record wins on work-order fields** (status, assignee,
close/cancel); **the card owns impact, notification, and verification** (a
CMMS `closed` advances the resolve track to `work_done` only — never to
`verified_resolved`, §5.4). Poll-detected divergence (canceled/merged/
reassigned WOs) raises an operator task, sealed as
`workorder.conflict_detected`. The tracker also polls for **unlinked campus
WOs matching open cards' assets** and feeds them to U5 as duplicate
candidates — the campus's own tickets and ours never tell divergent stories
silently. **Create mutual-exclusion + bulk damper (cures B-15; honest per X-14 —
search-then-create was a race, not idempotency):** a vendor create runs
under a **per-card create LEASE** (a Postgres advisory lock / unique
in-flight row: one writer per card, ever) with the pre-write search inside
the lease — but because a vendor API may not honor a client token, a crash
between vendor-create-success and our linkage write can still mint a duplicate
in *their* system; that residual window is covered by the unlinked-WO reverse
scan promoting to a `workorder.conflict` task. A **bulk-change damper** guards
the storm case: more than N foreign status changes on a tenant within a window
(fiscal-year-end mass-close; a bad campus batch) **holds the batch for operator
review** rather than firing N verification ride-backs and minting N
`closed_unverified` — a mass event is a signal, not a stampede.

### 5.4 Assign / coordinate — clocks that cannot rot silently

Where assignment lives in the campus CMMS, we mirror it (projection states);
where it lives with us: dispatcher assigns in v1 (recommendation engine is a
later rung — recorded, not built); assignee acknowledgment starts the work
clock; **stale machinery is constitutional**: `assigned` without ack past
deadline → visible escalation to backup owner + manager (`assign.stale_escalated`)
— the repair-side analog of floor 4: delay never becomes a quiet veto.
**States (per §5.9's canonical machine):** this stage runs the **assignment
sub-machine** (`unassigned → assigned → assignee-acknowledged`) inside the
resolve track's `acknowledged → in_progress` segment; the track itself moves
`owner_assigned → acknowledged → in_progress → work_done →
verified_resolved | closed_unverified`, each transition clocked and sealed.

**Verification — "handled is measured on the person served" (cures S3-6):**
`work_done → verified_resolved` requires a **verification class** per issue
type: *reporter ride-back* (the reporter is asked, on their channel, whether
the fix holds), *affected-sample* (for wide-impact cards, a sample of
recipients is asked), or *operator attestation with recorded reason* — the
floor, never the default where a person can be asked. **Ride-back and sample
asks are a governed send class (cures BP-6):** they carry their own send lock
(reporter/sample-scoped, template-bound, `verification.*` events), sit inside
AC-2's no-unapproved-send negative tests, and are never an ungoverned back
channel — every send in the system, without exception, is an approved,
sealed, testable one. No response within the
verification window → the card closes **`closed_unverified`** — an honest
terminal state the proof report names plainly; paperwork alone never mints
`verified_resolved`.

**Worker restraint, engineered (cures S2-4; Goal §11's exact law: continuity
data "exists to drive continuity, never discipline by default; performance
views are aggregate; individual-level records reach managers under the
institution's own policies and bargaining agreements"):** per-worker timing
data is **purpose-bound to continuity** in schema; the only performance
surfaces that exist are **aggregate** (shop/zone level); individual-timing
views exist solely inside a live card's context; cross-card per-worker
aggregation is a **missing capability, not a setting** — no query surface, no
export contains it; where an institution's own policy directs individual
records to managers, that flows through a graph-release policy flag the
institution ratifies (bargaining-ready by construction). Proof exports carry
per-card assignment facts (accountability, E13.4) and no cross-card worker
roll-ups.

### 5.5 Assess impact — the criteria engine, deterministic to the person

**The law of this stage: AI may hypothesize the radius; only the graph computes
the people; doubt resolves toward the plausibly exposed.**

**Inputs.** Ratified affected entities (U3 + operator), the impact window,
the graph release (spaces, typed dependency edges, recipient groups), declared
dependencies — **shape descended from Goal §4.6 at the lock (D-047): a
standing member-placed declaration `{member_ref, target (asset|route|
space|service), relation ("I depend on this elevator" / "cover me on
this route" / "this freezer holds my work"), placed_at}` — held
minimally (the dependency, NEVER the diagnosis), feeding the impact
radius directly, the member's own to see and revoke (E10.6); the Goal's
own reason recorded: institutional records systematically undercount
the people most at risk** — membership relations
from SIS adapters (residence, registration + meeting times/locations, roles),
each membership row carrying **source + as-of freshness** (bitemporal: resolved
as-valid-in-the-impact-window).

**Steps.** (1) Expand affected entities across typed dependency edges with
per-edge-type rules (elevator → its routes → route-dependent members; utility →
served spaces), bounded depth, all rule versions recorded — **hitting the
depth bound seals a `truncated_at_depth` marker and surfaces to the operator
— carrying the same floor-4 waiting-task clock as `coverage_gap` and
proposed-additions (W5's P2: a visible-but-unclocked narrowing is the same
silent miss W3-2 cured; the marker is named in that clock's class now, not
left to a broad reading)**
(cures B-P3a: a truncation is a visible narrowing at the margin, never silent). (2) Apply
**doubt-expansions** — versioned rules like "water intrusion: include floor
below," "route closure: include whole accessible route" — inclusion is the
default at the margin; **membership staleness is itself a doubt axis** (cures
RD4-5): data stale past its freshness threshold (batch campuses, adapters in
`sync_degraded`) triggers inclusion-bias — a day-old departure list may
never silently narrow the audience, because narrowing without an operator
act is forbidden here in every form. (3) Resolve entities → people through memberships valid
in the window. (4) Union declared dependencies (their holders are flagged
`high_need` where the declaration says the failure blocks them). (5) Dedupe →
the recipient set, **each recipient carrying an inclusion-reason trace**
(edge path + membership source + rule versions). (6) Snapshot everything —
criteria version, graph release, memberships-as-of — into
`impact.assessed`. An AI-proposed expansion beyond the rules is a claim the
operator ratifies (`impact.expanded{by, reason}`); a *narrowing* below the
computed set is an operator act with recorded reason and floor-1 scrutiny —
deciding who is *not* affected is a verdict too (Vision §V). `no_impact_beyond_repair`
is an explicit, recorded determination, never a default.

**The living audience (cures S3-5; guarded per D-026, curing B-2):** while a
notice is `notice_active`, the recipient set is **recomputed on membership
delta and on a standing cadence** — with asymmetric autonomy: **additions**
(the wheelchair user assigned to the affected dorm on day 4) ride the
standing approval and receive the current notice; **removals NEVER
auto-apply to an active notice** — a departure is a *proposed narrowing*,
queued for operator ratification under the same floor-1 scrutiny as any
narrowing, because a truncated batch file must never silently drop residents
from a live safety audience. A **magnitude anomaly guard** parks any single
delta > 5% of the audience or > 25 members (Registry seeds) in either
direction for a human; adapter `sync_degraded` or freshness anomalies freeze
removals entirely. **The guard is calendar-aware (cures BS-28 — move-in,
add/drop, and end-of-semester churn exceed the bands BY CONSTRUCTION):**
the tenant's ratified academic calendar declares expected-churn windows;
inside one, the anomaly bands widen to the window's ratified values (or
deltas route to a scheduled batch-review lane) so the registrar's normal
tides don't bury the operator in false parks — while OUTSIDE a declared
window the tight bands hold, and a mid-semester 30% swing is still exactly
the anomaly the guard exists to park. **What the window does NOT widen
(W7-P3b — the guards that make this safe are named as unwidened):** SEC-7's
addition-provenance checks and identity-diff re-touch, B-5's approved-
audience envelope band (§5.6, calendar-blind by design), and the
removals-freeze on `sync_degraded` all hold at full strength inside a churn
window — the window relaxes the false-park nuisance, never the approval or
provenance physics; the residual alarm load that shifts onto SEC-7's
re-touch during move-in is a named, accepted cost. **THE
ENDPOINT-INVALIDATION LAW (cures FX-6 — the founder lane found the
never-auto-remove rule guarding the wrong thing in one case: a REASSIGNED
or closed reach handle held active pending ratification is not protected
coverage, it is disclosure to the wrong receiver):** the D-026 rule governs
the **obligation** (who is owed reach), never the **endpoint** (where reach
currently lands). A handle invalidated by identity lifecycle — reassigned,
closed, confirmed-departed, channel-opt-out — is **suppressed immediately
and audibly** (`delivery.endpoint_suppressed{reason}`, no ratification
wait); the audience obligation **survives suppression untouched** and opens
a restore-reach waiting task on the W3-2 clock class (valid handle,
alternate channel, or coordinator relay — the person is still owed the
notice). Only narrowing the obligation itself takes the ratification path
above. Negative AC: a reassigned fictional handle receives zero further
protected sends while its member remains in the obligation set with an
open restore-reach task.** Each delta seals as `impact.reassessed{delta, cause,
ratified_by?}` — `ratified_by` mandatory on every removal — and inherits the
standing approval only within these guards; any criteria or content change
still invalidates per §5.6. The proof
log therefore shows reach against the audience *as it lived*, never against a
day-one snapshot.

**The anti-locating guard (cures S2-10):** residence + registration + meeting
schedules are a where-will-this-person-be map. Structurally: membership data
is queryable **only through the criteria engine's typed joins** (no ad-hoc
person-location query surface exists anywhere in the system); §6.2's
minimization law explicitly covers schedules; person-membership reads outside
an active card context are access-logged anomalies (§7.4).

**Graph release swap mid-incident (cures B-6):** a card's assessment **pins the
graph release** it ran against (recorded in `impact.assessed`); the living
recompute for an *active* notice keeps using the pinned release — a new
release is a criteria change and must never silently invalidate every active
notice campus-wide (horn 1 avoided). When a new release ADDS coverage relevant
to an active card (a recipient class the pilot ratified mid-incident), the
system surfaces a **proposed-addition** to the operator on that card — never a
silent auto-add, never a silent miss (horn 2 avoided). And because
graph-scoped ingestion (D-023.2) means a newly-added membership class begins
with an **empty mirror** (SIS backfill takes days), the criteria engine emits
a **`coverage_gap{class, since}` warning** for any referenced class whose
mirror is unpopulated — an empty class can never compute as a silent zero and
seal as "assessed"; the gap is visible, operator-owned, and biased toward the
manual fallback until the mirror fills. **"Never a silent miss" is a clock,
not a console entry (cures W3-2 — the one silent failure that survived every
prior cure):** the proposed-addition task and every `coverage_gap` warning
carry the **same floor-4 stale-escalation clock as waiting card states**
(B-18's principle generalized from waiting *states* to waiting *tasks*):
unworked past its window, the addition escalates up the tenant's named chain
exactly like a stalled card — a class that becomes endangered mid-incident
(residents relocated INTO the blast radius by a ratified release) can never
age unwarned behind a swamped operator with only a console warning as the
record.

### 5.6 Notify — the approval invariant, then honest delivery

#### Composition

**Composition.** The guidance composer consumes a **RedactedCardView** — a type
that structurally lacks reporter identity, raw report content, internal
reasoning, and accusation-bearing fields (E6.4 made unrepresentable, not
filtered). Templates answer the Goal §4.7 questions — **descended at the lock
(D-047): what changed · where it matters · who/what is affected ·
current status · the alternate (route, entrance, room, parking, pickup
point, service plan, or workaround) · what the recipient should do ·
when the next update or expiration is expected · whom to contact if
blocked** —; plain-language and
readability budgets are oracle-checked (E15.3: short sentences, no jargon,
screen-reader-clean). Every notice carries the triad as NOT-NULL schema:
**owner · approval · expiry/next-update** (E5.1).

#### The three locks + set-binding

**The named-human approval invariant — three locks, one truth.**
1. *Authorization lock:* the dispatch-plane entrypoints `claim_for_send` and
   `proceed_to_wire` (`packages/spine/notify/dispatch.py`) pin and re-verify
   §5.7's authorization epoch before any send, and an `ApprovalToken` is
   constructible solely by `load_token` from a persisted approval row —
   unreachable states over discipline. *(Amended by the founder's hand
   2026-09-24, ruling 77, to name the symbols the tree carries; by the hand
   under ruling 98, his words adopted; the AS BUILT note below keeps the
   words this replaced.)*
   > **AS BUILT (2026-08-21, Book II §8.4 D-3):** there is **no `def dispatch`
   > in this repository**. The lock binds one step EARLIER — at the
   > `ApprovalToken` constructor itself (`packages/spine/notify/token.py:62`),
   > whose only lawful producer is `load_token` (`token.py:333`), which joins
   > the persisted `spine.approvals` row. **That half is the stronger shape:**
   > this sentence guards ONE function's signature, while the tree guards the
   > TYPE, so no path — written or unwritten — can mint a token no approval
   > backs (the module states its own honest ceiling: a deliberate bypass such
   > as `object.__new__` remains possible, `token.py:11-17`). **The other half
   > is a real difference and is named, not smoothed:** the dispatch-plane
   > entrypoints `claim_for_send` (`packages/spine/notify/dispatch.py:682`)
   > and `proceed_to_wire` (`dispatch.py:716`) **take no token parameter**;
   > they pin and re-verify §5.7's authorization epoch instead, and that
   > module declares in its own header that lock 3 is not complete
   > (`dispatch.py:14-19`). Reconciling this sentence's words with the symbols
   > the tree carries is the founder's; the ratified words are untouched.
   > **Reconciled 2026-09-24 by the founder's hand (ruling 77; by the hand
   > under ruling 98, his words adopted):** lock 1 now names the epoch fence
   > at `claim_for_send`/`proceed_to_wire` and `load_token` as the token's
   > only producer. The words it replaced were: "*Type lock:* `dispatch()`
   > accepts only an `ApprovalToken` constructible solely from a persisted
   > approval row — unreachable states over discipline." Locks 2 and 3 are
   > unchanged.
2. *Schema lock:* `notices.approval_id NOT NULL REFERENCES approvals(id)`;
   the approval row carries the approver's identity ref (a named human in the
   tenant registry), the recorded reason, the timestamp, and the **hash of the
   evidence view as approved** — which is a **canonical rendering artifact**:
   the exact summary document the console displayed (content, audience count
   and sample, criteria trace), stored with the approval; the console renders
   byte-derivably from it and an oracle test asserts that derivation (cures
   S3-10 — a rendering bug can no longer seal a lie with extra ceremony).
   **The artifact is shred-compatible (cures B-11):** it stores the audience as
   a **count + criteria trace + a k-thresholded sample by person-reference**
   (refs into the shreddable content store, per D-022's envelope law), never
   inline names in one hash-bound blob; the hash binds the refs and structure,
   so shredding a person nulls their referenced content while the commitment
   still verifies the artifact's shape and the approval's integrity. The
   longitudinal `impact.assessed/reassessed` snapshots (D-023.3's durable
   record) hold references, not inline person-data, on the same law, and their
   read surface is **purpose-bound and access-logged** exactly as the §5.6
   audience views are — a sealed snapshot is not a back-door person-locator
   (the §5.5 anti-locating guard extends to snapshot reads); the snapshot
   *decision record* rides the proof-log schedule, its referenced
   person-content rides the membership class clock (D-023.1) and shreds on it.
   Any
   change to content or criteria after approval **invalidates it** — with a
   lifecycle-aware semantics (cures B-4 companion): on a `draft`/`approved`
   notice not yet dispatched, invalidation returns it to `pending_approval`;
   on an **already-active notice** (recipients reached), a criteria/content
   change is a **correction cycle** — it opens a `corrected` notice revision
   whose approval is a fresh gate and whose dispatch re-notifies the affected
   recipients through the delivery machinery, never a silent rewrite of a
   notice people have already seen. Membership-delta recomputation under
   unchanged criteria rides the standing approval within the §5.6 cap band
   (B-5); removals are operator-gated (§5.5, B-2).
   > **AS BUILT (2026-08-21, Book II §8.4 D-4):** the column is **nullable**
   > (`db/migrations/0003_cards_and_tuple.sql:121`), the foreign key is
   > **composite and tenant-coherent** — `FOREIGN KEY (tenant_id,
   > approval_id) REFERENCES spine.approvals (tenant_id, approval_id)`
   > (`db/migrations/0006_approvals_and_projections.sql:42-44`) — and
   > NOT-NULL-ness is **state-conditional**, carried by the row-local CHECK
   > `approval_before_flight`: `state NOT IN
   > ('approved','dispatching','notice_active') OR approval_id IS NOT NULL`
   > (`db/migrations/0004_intake_and_cures.sql:59-61`). **The deviation is
   > deliberate and is the stronger, state-aware shape on both axes:** a
   > `draft` legitimately has no approver yet, so a bare NOT NULL would have
   > to be satisfied by a placeholder — a false record of a named human —
   > while the CHECK refuses the NULL exactly where flight begins; and the
   > composite key additionally forbids a notice pointing at ANOTHER
   > tenant's approval, which the single-column reference this sentence names
   > would permit. Reconciling this sentence's words with the constraints the
   > tree carries is the founder's; the ratified words are untouched.
3. *Action-plane lock:* the send worker independently re-verifies approval,
   policy floors, **blast-radius caps** (recipient count vs cap → over-cap
   requires distinct re-approval, E9.2), and the **kill switch** (tenant +
   global send-freeze flags, drilled) before any provider call — and
   **re-checks `approval.rendering_hash == notice.current_render_hash`** so an
   approval can never be replayed onto a different or mutated notice (cures
   SEC-17; negative AC: replaying an approval onto a changed notice fails at
   the worker).

**The approval binds the recipient SET, not a summary (cures SEC-3 — the crown
jewel's core proof property).** The ApprovalToken's hash includes the
**`impact.assessed` snapshot digest** — criteria version + graph release + a
**memberships-as-of digest**, **and the full Registry-threshold version set the
computation consumed** (depth bound, doubt-expansion ceiling, magnitude seeds —
cures W3-5: a threshold retuned between approval and replay must break the
digest, or byte-reproducibility is a fiction) — from which the enumerated
recipient set is byte-reproducible — not merely "content + count + sample."
(Byte-reproduction *from source rows* is time-bounded by D-023's mirror-row
aging; **digest verification against the sealed snapshot persists beyond
it** — the durable proof property is the verification, and the sentence says
which is which — cures W4-P3c.) Two different
audiences of equal size and matching sample can no longer collide to the same
approval; "a named human approved *these specific people*" becomes a *proven*
property, not an asserted one (negative AC: a one-identity swap under constant
count and sample must fail approval verification). **Audience additions carry
provenance, not just magnitude (cures SEC-7):** the B-2 magnitude guard checks
size; additions to a live notice additionally carry the **same freshness +
provenance checks as the criteria engine's initial computation**, and net
identity-diff growth past a small threshold re-touches the approver even below
the magnitude band — a poisoned SIS feed cannot inject attacker-chosen
recipients into an approved, institution-trusted send. **AND THE AUTHORIZATION
IS A TAGGED UNION (cures X-3, the foreign lineage's P0 — one token cannot
bind both a frozen exact set and a changed set — converged with its H-2
seam):** the **CaseApprovalToken** binds the exact set (the SEC-3 snapshot
digest, the render-hash recheck, the one-identity-swap negative test — all
intact and unchanged for the set as approved); at approval the named human
ALSO signs an explicit **AdditionPolicyToken** — criteria version + tolerance
bands + template + expiry + revocation + the approver's identity — and every
living-audience ADDITION validates against the POLICY token's hash (never
the case token's frozen digest), sealing
`notice.addition_dispatched{policy_ref, member_ref}` per person. Two
authorization semantics, two objects, one fail-closed validator on the send
worker; a swap still fails the case token; an addition outside the policy's
bands parks for a fresh case approval. The policy rung's broader use
(H-2's `notice-within-policy`) remains a later, evidence-earned trust-ladder
rung — v1 scope is the addition envelope only.**

**The approval is per-assertion ratification (cures X-4, the foreign
lineage's P0 — the truth-before-action law had no mechanical transition on
the happy path):** the canonical rendering artifact ENUMERATES the notice's
load-bearing factual assertions with their epistemic types; the approval
seals `claim.ratified{assertion_refs[]}` — the named human owns those facts,
recorded per assertion — and the send worker REJECTS dispatch while any
load-bearing assertion sits below corroborated-or-ratified (E6.2 made
mechanical, not aspirational). The corroboration policy per claim class is a
Registry object: which classes demand independent corroboration vs may be
approver-ratified-single-source, with that choice recorded on every seal.
Approval budgets and sampling (E7.7, §18 values) apply from v1. The four E5.3
floors are compiled here: guidance cannot be disabled while proof collection
runs; reporter identity can never reach recipients; no config reaches an
unbounded verdict; **an approval sitting past the campus SLA forces a visible,
logged escalation** (`notice.stale_escalated`) — delay is never a quiet veto.
**Quiet-hours policy (cures B-P3b):** each notice carries an urgency class; a
routine notice honors the tenant's configured quiet-hours window (held for
morning, not pushed to 400 phones at 2:14 AM), while an urgent/safety notice
overrides it — the unreached timer runs from actual dispatch, so a held routine
notice is never falsely counted unreached. **And a `harm_correction`
re-notify is NEVER quiet-hours-held (cures W13-1 — B-P3b x the confession
machinery, never run as a pair): a correction of guidance that harmed a
person is urgency-classed at issuance with a safety floor, overriding the
window regardless of the original notice's class — the confession outranks
the comfort feature, always; "we tell that person first" cannot wait for
morning.**

#### Envelope / caps / coherence

**Cap × living-recompute × standing approval (cures B-5):** the approval seals
an **approved audience envelope** — the count and the criteria as approved,
not just a sample. The send worker checks *cumulative* audience against the
blast-radius cap AND against the approved count + a tolerance band (Registry
seed: +10% or +20 members). Growth within the band rides the standing approval;
growth **beyond** it (recompute, doubt-expansion cascade, or a graph-release
addition) **parks the delta and re-shows the approver the current audience** —
no send to a materially larger population than a human actually blessed, and
the approver's sealed artifact can never diverge arbitrarily from reality.
**This band is calendar-blind by design (W7A-7):** §5.5's churn windows widen
only the impact lane's anomaly bands; the approval envelope re-parks at its
fixed tolerance even during move-in — approval integrity over operator
convenience, and the extra churn-window re-shows are a named cost, absorbed
where possible by the scheduled batch-review lane upstream.
**Doubt-expansion has a ceiling:** any expansion whose resolved set exceeds a
fraction of the tenant's population (Registry seed) requires ratification
before send — campus-wide reach is never reachable by rule composition alone.

**Cross-card guidance coherence (cures B-17 — the core scale-out hazard):**
before dispatch, the composer checks each recipient's set of
simultaneously-active guidance across ALL cards for **route/action
contradiction** (card 1 says "use Ramp X"; card 2 closed Ramp X): a detected
contradiction holds the send and raises an operator reconciliation task — two
honest, separately-approved notices must never hand one person contradictory
safety guidance. The check is a deterministic pass over the recipient's live
notice set keyed on the graph's route/asset identifiers. **The hold is
clocked, ordered, and paged (cures W14-1 — the W13-1 floor × B-17, never
run as a pair, and the general interval behind it): the entire
`approved → dispatching` waiting interval is a named member of the W3-2
floor-4 waiting-task clock class** (a crashed dispatch worker
pre-provider-call is the same unclocked wait — one clock cures the
interval, not the instance); a coherence contradiction involving a
`harm_correction` does not sit in a queue — it **escalates immediately to
a named human on a bounded timer** (mirroring B-7's third-bound structure;
the timer's release question rides the same founder lane, F-006 face 1) —
and a held harm-correction is on the §8.1 page list. The confession that
cannot wait for the comfort window cannot wait for a console either.

**Audience-view restraint (cures S3-11 — the criteria engine builds the most
sensitive artifact on campus):** audience previews are **purpose-bound**:
aggregate counts + k-thresholded samples outside an active approval context;
full recipient lists render only inside a live approval and are never
exportable — **and every full-list render seals `access.audience_viewed{by,
card, approval_context}` at render time (SEC-14, landed in spec — the wave-4
audit named it the next recorded-but-absent candidate; it is absent no
longer)**; declared-dependency flags are visible only to the roles the graph
release names; preview volume is anomaly-monitored (§7.4).

#### Freeze & corrections (incl. the witness-fallback)

**Corrections under send-freeze (cures B-12):** the kill switch blocks new
campaigns; a **correction of an active notice's content stays available** (floor
1) — BUT under an active send-freeze a correction requires **two-person
approval** (E9.3-class), because the freeze exists precisely for the
compromised-approver / channel-hijack case the single-approver carve-out would
otherwise re-open. The crown jewel does not un-freeze on one key. **And the
two-person requirement is sized into the activation constraint (cures W3-1,
P0 — B-12 × S3-8 composed into a deadlock):** a tenant whose after-hours path
is one human deep cannot execute a two-person correction at 02:14, and its
lone on-call approver may BE the compromised credential the freeze exists
for. So: a tenant that can ever enter send-freeze must EITHER name **≥2
independent after-hours approvers**, OR carry a ratified
**corrections-under-freeze fallback** — one available approver + a **sealed
out-of-band second witness** (a recorded, authenticated acknowledgment from a
second named human over an independent channel, not a second console key) +
mandatory next-business-day two-person retro review. **The acknowledgment
binds the artifact, not merely the witness (cures W4-1 — the SEC-3/SEC-17
discipline applied to its own newest mechanism):** the witness receives the
correction's **render-hash-bound summary** (a **human-readable content
summary** — the witness exercises real second judgment on what the correction
*says*, never a bare hash — plus audience count and the hash itself),
**platform-derived from the hash-bound rendering artifact and delivered over
the witness's registered channel** — never composed or relayed by the
requesting approver, and its derivation is oracle-tested exactly as the
approval artifact's is (cures W6-4: the S3-10 lesson applied to its own
newest ceremony — a compromised console must not pair a benign summary with
a malicious hash) — and the sealed ack **quotes that hash** — an attacker holding the console credential cannot
collect a valid ack by describing a different correction, because the ack
that seals is an acknowledgment of *these bytes to these people*, not of a
phone call. Floor 1 stays open (a life-safety correction never deadlocks)
without re-opening the single-compromised-key hole: the compromised console
credential alone still cannot move a correction, because the witness rides a
channel the console compromise does not touch and attests the artifact
itself. **And the constraint is universal, not conditional (cures W4A-1):**
the global kill switch makes EVERY tenant send-freeze-capable, so the
≥2-approvers-or-fallback requirement binds every tenant at activation — there
is no "never enters tenant-level freeze" exemption to argue.

**After-hours reality (cures S3-8):** approver coverage is a
**tenant-activation constraint** exactly like the handoff channel — a tenant
without a named after-hours approval path (rotation, delegated backup, or an
explicitly ratified defer-to-morning policy for sub-threshold urgencies)
cannot activate. The constitution's pre-approved-template rung
(`notice-within-policy`: caps + templates + conditions the campus ratified
once) is **named here as a later ladder rung** — designed for, not enabled;
until earned, a named human approves every send, including corrections (a
safety-critical correction is a send; the kill switch blocks new campaigns,
never a correction of an active notice's content — that path stays open, with
its own approval).

#### Dispatch lifecycle + provider boundary

**Dispatch & lifecycle.** Approved notice fans out to per-recipient-per-channel
delivery projections (§5.6a table below governs their states); **the notice is
a card sub-object with its own lifecycle** (mirrored by the protect track's
`guiding` state, §5.9): `draft → pending_approval → {approved | withdrawn |
rejected} `; `approved → dispatching →
notice_active(expiry clock) ⟲ update_due/updated/corrected → expired |
notice_resolved` — **`withdrawn`** (drafter abandons pre-approval) and
**`rejected`** (approver declines) are first-class draft-side terminals here
exactly as §5.9 states them (B-4; the W3 audit caught this lifecycle line and
§5.9 disagreeing). The stale
sweep is a standing job: `update_due` breached → operator task + escalation,
sealed — and it also ages `received` (a card waiting pre-understanding —
the earliest of B-18's three clocked waiting states, per W13-2; count
reconciled per W14A-1). Events: `notice.drafted/approved/**withdrawn/rejected**/dispatched/
updated/corrected/expired/
resolved/clarify_sent` (an abandoned draft and a declined approval are sealed
transitions, not vanishing rows), `delivery.state_changed` per projection with
the raw receipt reference.

**Provider-boundary honesty (cures S3-9):** the provider hop is at-least-once
— no major messaging API accepts idempotency keys. The law: **duplicates over
drops** for guidance (E5.4's duplicate-send harm is mitigated, not inverted
into silent non-delivery); a worker crash between provider-accept and record
leaves the projection in an explicit **`outcome_ambiguous`** state, reconciled
post-recovery via provider message-list APIs; a poison event (crashes its
worker repeatedly) **quarantines and pages** rather than retrying forever.
**Precedence & clock (cures B-14):** an `outcome_ambiguous` projection waits
one reconciliation window (Registry seed: 15 min) for the provider message-list
API before the duplicates-over-drops law forces a resend; if the evidence
source is itself degraded, the bound STILL HOLDS FOR EVERY RECIPIENT (cures
X-13 — the old override let an ordinary recipient wait forever behind a
dead message-list API): at the reconciliation window's expiry the
duplicates-over-drops law FIRES REGARDLESS — resend, on the failover channel
where one exists, sealed as `delivery.resent_on_ambiguity`; bounded retries
then an operator task; an indefinite visible hold is a drop with a
dashboard entry, and this machine does not take that trade for anyone —
a duplicate is a tolerated harm, a drop is not, high-need or not.

#### 5.6a The delivery-honesty law, per channel

Every notice fans out into
per-recipient-per-channel **delivery projections** (typed sub-objects of the
card). Each projection advances through the three honest states only on the
evidence that channel can actually give; states never coerce upward, and no
aggregate counts a lower state as a higher one. What each state may be grounded
in — the machine's evidence table:

| Channel | dispatched | gateway-accepted | confirmed-read | Honesty ceiling notes |
|---|---|---|---|---|
| In-app inbox | server write | client sync ACK | **first-party read event** | the only channel where confirmed-read is fully measurable; "opened detail" is the read bar, not "rendered in list" |
| SMS | provider API accept | carrier DLR `delivered` (carrier-asserted; handset-level only where available) | **never** — link-tap proxy only, bot-filtered, branded short domain | read does not exist on SMS; DLR fidelity varies by carrier — measured empirically at pilot |
| Push (APNs/FCM) | API submit | service accept (APNs 200 = Apple's server only) | **receipt AND open, conjunctively** — our NSE/SDK delivery receipt alone is *delivered*, never read; only the open event upgrades it | no per-device receipt exists without our own instrumentation; lock-screen display is never claimable |
| Email | ESP accept | recipient MX SMTP 250 (bounces demote) | **never claimed** — opens are structurally corrupted (MPP ≈49% of opens); link-click = engagement floor, bot-filtered | the honest ceiling is "accepted by their mail server" |
| Voice | call initiated | answered (AMD-qualified) | **DTMF acknowledgment** — the strongest affirmative confirm of any broadcast channel | reserved for high-need escalation |
| Web outage page / signage (CAP) | published | — | — | broadcast surfaces: no per-person state exists, and none is ever invented |

**Consequences wired into the machine:** a recipient with no projection at
gateway-accepted-or-better within the channel-timeout (a §18 Registry value,
founder-ratified with the SLOs) is **unreached** — a
failure to drive, logged as such; an unreached **high-need** recipient opens an
escalation task routed to a named human who works the last inch (Goal §4.7).
**Escalation clustering (cures B-13):** a provider-wide DLR brownout that trips
many timeouts at once does NOT fan out one task per recipient — the
channel-failure-cluster detector collapses them into a single operator
incident with the affected cohort attached — **holding per-recipient timers
only when the evidence says delivery likely succeeded and receipts are dark
(a DLR/status brownout); when submits themselves are failing, per-recipient
channel failover for high-need recipients stays LIVE (cures W4-P3a: a
visibility outage and a delivery outage are different nights)** — so a
status-API stall
cannot bury the lone business-hours human under 400 tasks; genuine
per-recipient last-inch work spawns as the cohort is worked down. **The
damper is general, not channel-scoped (cures W3-4):** the same
cluster-detector logic covers **pre-track stale-escalation storms** — a model
brownout or queue-wedge that floods `received`, `routing_exception`, or
`triage_review` (W13-2; example list completed per W14A-3) and later breaches those cards' B-18
clocks *together* collapses to one incident with the cohort attached (per-card
timers held while the shared cause is live), on the same principle: when the
failure is the dependency, the escalation names the dependency once, not the
operator four hundred times.
The per-channel evidence grounding for every state transition is recorded in
the proof log with the raw callback/receipt reference — "sent" can never
quietly mean "reached."

**Compliance posture carried by this stage** (evidence S5): 10DLC under the
standard Higher-Education/Account-Notifications use classes, institution-blessed
sending identity, branded short domain; enrollment-time informational consent
(never the emergency exception — routine notices are expressly not emergencies
per the FCC's school ruling); opt-out honored ≤10 business days by automation;
campus-subdomain email sending under the 2024+ bulk-sender rules.

### 5.7 Prove — the sealed spine

#### Store physics

Every event:
`{id, card_id, actor(human_id | ai_run_id | system_job), payload, prev_hash,
row_hash, recorded_at}` on the sealed store: INSERT-only by privilege +
trigger guard; **THE ATOMICITY LAW (cures X-9): a domain-state mutation and
its proof-event staging row commit in ONE PostgreSQL transaction — same
database by D-002's own gift — so no crash schedule can advance a card,
notice, or projection without its foldable event, or seal an event for a
transition the domain never committed; external side effects ride a
transactional OUTBOX (schema-real, recovery-specified: claimed → executed →
acknowledged, with crash-replay across every boundary), and AC-10's crash
matrix extends to the full cross-namespace set of domain↔proof↔side-effect
boundaries. THE AUTHORIZATION EPOCH (cures FX-4 — the founder lane's
TOCTOU: a worker paused after its final preflight check, its approval
revoked or the freeze engaged, resumes and still calls the provider —
checks without a fence are a race, not a lock):** every outbox claim pins
the **authorization epoch** at claim time — approval row + version,
kill-switch/send-freeze state version, policy-cap version, graph release —
and the provider call is lawful only while that epoch is CURRENT: any
revocation, freeze, cap change, or release change bumps the epoch, and a
stale-epoch claimant **fails closed back to re-validation before the
wire** (compare-and-proceed inside the claim, not check-then-hope before
it). Claims are single-claimant leases with expiry — an expired claim
returns to the queue, a repeatedly-failing item dead-letters VISIBLY on
the §8.1 page list, never silently. **AC-2 gains the worker-race leg:
invalidate authorization between claim and wire; zero provider calls and
zero dispatch records is the only green;** **per-tenant hash chains with a per-card Merkle index,
sequenced writes, minutes-scale anchoring, the payload envelope law
(person-data by ref only), the restore ceremony, and legal holds — all per
D-014**, and the **D-022 hardening is the operative law of this store (cures
BP-5a — earlier text pointed only at D-014):** every content reference in a
payload carries a **salted commitment `H(salt‖content)`** with the salt inside
the per-(person×class×card) DEK envelope (so crypto-shred provably destroys it
and a substituted blob is verifier-detectable); row hashes are computed over an
**RFC 8785 (JCS) canonical byte string** that is itself stored, never over
`payload::text`; checkpoints are **pushed to institution-held storage at
issuance** and timestamped by **two independent RFC 3161 TSAs** with an LTV
re-stamp policy; deletion emits `retention.shredded{...}` and a post-restore
discontinuity emits `anchor.superseded` — the verifier distinguishes lawful
shred and declared-gap supersession from tampering, **and asserts
shred-at-or-after-the-EFFECTIVE-clock (cures W7-P3c, deepened by W8-P2b:
`retention.shredded` carries `{clock, policy}`, and the effective clock =
the nominal clock plus every visible
`retention.clock_paused/clock_resumed/hold_placed/hold_lifted` event in the
chain — the named literals, per W9-3: an assertion over events that existed
only as a description was unfalsifiable — so an
attributed early shred AND a shred fired during a W7-1 discovery-pause or
an active hold both read as flagged anomalies, never as lawful; the W7-1
pause seals `clock_paused{cause: discovery}`, its declined-review release
seals `clock_resumed`, and retention-reconciliation's completion seals
`clock_resumed{cause: restore}` — every pause boundary is a chain event the
verifier can see)**. **The sequencer
isolates poison (cures B-19a):** an unfoldable staging row (malformed payload)
is quarantined to a dead-letter table and paged — never stalling the tenant's
whole chain across all namespaces; the fold continues, the quarantined event
is human-reconciled, never silently dropped. **Actor is never
nullable** — every event answers "who"; `card_id` is nullable only for the
enumerated system-scoped namespaces (§5.9).
*(Added 2026-09-29: the schema's card_scope CHECK admits card-free rows
beyond those namespaces — named members of `access.*`, `appeal.*` and
`page.*`, and since 0127 the two TENANT-scoped `emergency_handoff.*`
artifact literals; §5.9's dated paragraph enumerates every arm with its
migration.)*

#### The closed taxonomy (one table)

**Event taxonomy** (namespaced, closed set, versioned): `report.* · understand.*
· route.* · workorder.* · assign.* · impact.* · notice.* · **protect.\***
(`obligation_discharged` — the discharge law's seal, D-059) · delivery.* ·
emergency_handoff.* ·
redirect.* · correction.* · claim.* *(admitted to this prose list per
D-059 — it sat in the authoritative table with no prose sibling, the
same omission class)* · appeal.* · **card.\*** (`card.merged` ·
`card.reopened` · `card.reterminalized` · `card.proof_finalized` —
card-level lifecycle plus the terminal proof seal;
disposition seals as `report.dispositioned`, its single home — cures W4A-3's
double-home ambiguity) · **verification.\*** (ride-back sent · sample sent ·
confirmed · negative · unobtainable — cures BP-6) · **retention.\*** (`shredded` ·
`exit_accounting` (W8A-2) · **`clock_paused{cause: hold|discovery|restore|exit}`
· `clock_resumed{cause?}` · `hold_placed` · `hold_lifted`** — the pause/hold family
named as LITERALS per W9-3: the effective-clock verifier computes over these,
and "clock events" as a description was the same
closed-taxonomy contradiction cured
per W3-audit and again per W8A-2) · degrade.* · restore.* · restore_reach.* ·
quarantine.* · anchor.* ·
page.* ·
access.*`. *(This prose list is shorthand — the authoritative table below is
what binds. `restore_reach.*` (0094/0095) and `quarantine.*` (0102) are
admitted to it by the D-059 act's own precedent, which admitted `claim.*`
for exactly this omission class: a namespace that sat in the authoritative
table with no prose sibling.)*
*(Added 2026-09-29 under `exchange/THE_HANDOFF.md` §3.15, which moves a
sentence's second site with it: `page.*` and `emergency_handoff.*` sat
absent from this list in that same omission class — `page.*` since 0120
(2026-08-28), `emergency_handoff.*` since 0127 — and are seated in it
today, `emergency_handoff.*` beside `redirect.*` and `page.*` beside
`access.*`; the authoritative table below is unchanged.)*

**THE CLOSED LITERAL TABLE (cures X-16 — a wildcard namespace list is
extensible, not closed; this table is AUTHORITATIVE, prose wildcards are
shorthand, never license; payloads as specified at each literal's emission
site; versioned with the export format):**
`report.` received · media_stored · dispositioned · stale_escalated ·
`understand.` step_completed · abstained · pipeline_completed ·
pipeline_degraded · card_landed · `route.` resolved · exception · `workorder.` drafted ·
pushed · linked · status_changed · closed · sync_degraded ·
conflict_detected *(the prose's bare "workorder.conflict" is UNIFIED to
this literal)* · `assign.` assigned · acknowledged *(both Q-18-ratified 2026-08-09, 0084)* · stale_escalated · reassigned · acknowledged_on_behalf *(both founder-ratified 2026-08-29 at the 4AM council — the assign forks, 0122)* · `impact.` assessed ·
reassessed · expanded · danger_flagged · `notice.` drafted · approved ·
withdrawn · rejected · dispatched · updated · corrected · expired ·
resolved · clarify_sent · stale_escalated · addition_dispatched ·
`delivery.` state_changed · suppressed_shadow · reconciled_send ·
post_gap_attested · resent_on_ambiguity · page_fetched *(0076; same
mirror-sync act)* · release_refused *(0079; same act)* ·
**endpoint_suppressed**
*(admitted by the D-059 versioned act — the D-057 endpoint-invalidation
law mandated this seal without admitting it here; the convergence read
caught the omission)* · `redirect.` deflection_sealed ·
contact_attempted · handoff_confirmed · handoff_progress
*(minted in 0127 — the governed fictional emergency handoff's bounded
state and recovery, never a human acknowledgment; CARD-SCOPED, the
episode's own card, set at staging by 0127's eh_stage_capture from the
episode row, checked there by eh_staging_guard against that episode's
card, and bound at the seal by eh_event_shape_guard to that staging
row's card and staged actor; actor the
system_job emergency_handoff_worker, a named human only for the claim-
and confirmation-linked operations owner_claimed and human_confirmed;
the adopted governed-handoff contract 4650, its §3 literal table)* ·
**`emergency_handoff.` artifact_ratified · artifact_revoked**
*(new namespace, minted in 0127 — the fictional standing authority a
named human ratifies for the governed handoff, no live activation, and
its named reversal; CARD-FREE and TENANT-SCOPED, payload `scope` tenant,
by the one arm 0127 adds to card_scope, which names exactly these two
literals and no blanket namespace, and by its eh_artifact_event_shape
check; each a declared human's act, seated in the fold's human-act
census; the adopted governed-handoff contract 4650, its §3 literal
table)* · **`protect.`
obligation_discharged** *(new namespace, same D-059 act — the seal of the
protect-discharge law's DISCHARGED leg, FX-1's cure; card-scoped, actor =
the ratifying named human)* · `correction.` issued ·
reach_expired · `claim.` ratified · reratified
*(founder-ratified 2026-08-29 — his supersession ruling on the road-walk
door's F-T1, minted in 0123: the SECOND and later ratification of one
card, made lawful by the same morning's widen, which turned
triage_review|triaged → triaged into a SELF-LOOP that no compare-and-swap
can refuse. Driven before it was cured: a second ratification silently
overwrote the first's urgency=critical and safety_adjacent=true with
routine/false — the Q-38 flag that reaches a person in danger. The word
points back the way notice_withdraw_approved points at its superseded
approval: payload supersedes_seq, the CHAIN POSITION of the ratification
it replaces — a seq and never an event_id, because verifier/EXPORT_FORMAT
puts seq inside the canonical bytes and calls event_id a transport
identifier the proof does not bind. Card-scoped like its sibling; a named
human's act, seated in the fold's human-act census)* ·
`appeal.` opened · routed · answered ·
`card.` merged · reopened · reterminalized · proof_finalized *(0002;
admitted by the 2026-08-09 mirror-sync act, D-059's precedent — a sealed
literal the table had fallen behind)* · `verification.`
class_selected · ride_back_sent · sample_sent · confirmed · negative
*(founder-ruled 2026-09-30 — his ruling 135, the spelling of his fork
ruling F-009's option A and of the ride-back sentence he seated on
2026-09-24, minted in 0128: a reporter's No to the ride-back ask, sealed
against the card the ask's token names, which moves the resolve track
from work_done back to in_progress by his ruling 134. Card-scoped; the
reporter's answer by the ask's link, seated in the fold's human-act
census)* ·
unobtainable ·
`retention.` shredded · exit_accounting · clock_paused · clock_resumed ·
hold_placed · hold_lifted · `degrade.` entered · exited · `restore.`
performed · **`restore_reach.` opened · resolved**
*(new namespace, ratified by the founder's R6 2026-08-12 and minted in
0094 — the last-inch task waiting for a named human; CARD-SCOPED, sealed
beside the notice's own card, never `restore.*` which is retention's and
system-scoped)* · **`quarantine.` readmitted**
*(new namespace, ratified by the founder's C5-7 2026-08-14 and minted in
0102 — a NAMED HUMAN reversed the machine's destruction, putting a
dead-lettered report back through the real intake door; CARD-SCOPED,
sealed against the card the re-entry mints, beside the `report.received`
that arrival stages with the REPORTER as its actor)* ·
`anchor.` superseded · `access.` member_view ·
export_generated · export_superseded · audience_viewed · door_answered ·
holder_registered · **`page.` sent · acknowledged · stale_escalated**
*(new namespace, ratified by the founder 2026-08-28 — the page lane's own
council question under his "Prep + on-call page" and seam rulings — and
minted in 0120: after hours a breach reaches the one on-call human. The
sweep's two words are system acts; `acknowledged` is the on-call's own
NAMED act, seated in the fold's human-act census. Card-scoped beside an
escalation task's card; system-scoped — payload `scope` — for a
fold-quarantine page, which has none)*. **A literal not in this table does not exist; adding
one is a versioned schema act.**

#### Appeals + the door

**Appeal and contest — machinery, not a table cell (cures S2-2).** The
taxonomy gains the **`appeal.*` family**: `appeal.opened{by, concerns —
a disposition, a narrowing, an unreached delivery, a verdict-shaped
determination}` · `appeal.routed{to}` — always to a named human in the tenant
registry · `appeal.answered{by, outcome, reason}` — the answer is itself
sealed. The member surface carries the standing question the covenant grants
— *"was I covered, and why not?"* — two ways: as a first-class action on any
notice, disposition, or card a member can see of their own, **and as an
UN-ANCHORED standing action** ("I believe I should have been covered for X")
requiring no object at all — **rate-limited per authenticated member without
denying the right (cures B-20):** appeals are content-and-identity throttled —
an identity key exists *here* because appeals carry authenticated identity,
which §5.0's structural no-person-limit law deliberately lacks for reports
(the W4 audit caught the "like reports" cite claiming a parent that doesn't
exist); the identity-keyed collapse **expires with its burst window (Registry
seed)** — a bounded damper is discernment, a standing per-person score would
be judgment (§18's line) — so a scripted flood cannot deny-of-service the
tenant's named-humans registry; a genuine appellant is never blocked, a burst from one
identity collapses to one reviewable item, and abuse of the appeal channel is
a threat-model row (§7.4), not an unbuilt surface — because the covenant grants the question to the
person who received *nothing*, and the never-targeted member has, by
construction, no notice to open it on (cures CF-1). An un-anchored appeal
opens as `appeal.opened{by, concerns: uncovered_claim{description, where,
when}}`, routes to the named human like every other, and its sealed answer —
covered / should-have-been (a correction follows) / correctly-not-covered
(with the reason) / **record-expired (the honest fourth answer, cures W7-3:
"whether you were covered is no longer derivable — the record lawfully
expired at [the uniform policy clock — cited by POLICY, never by this
record's own dates, so the answer's shape cannot distinguish had-a-record
from never-had-one (W8-P3c)]; here is what the named human can still tell
you" — never a fabricated yes or no over a shredded record)** — closes it; unanswered
appeals age into the same visible-escalation machinery as stale notices; and
per E10.6's posture, an appeal the institution stonewalls is honorable by
Libration directly. **The door does not require a live campus login (cures
W7-3 — the person MOST likely to ask late is exactly the person the IdP has
deprovisioned):** a departed member reaches the same standing question
through an **identity-verified non-SSO path** — with the proofing bar honest
about handles (cures W8-P2a): **a possibly-recycled reach handle alone
never suffices for a sensitive-audience answer** (a "covered" answer on a
disability-criteria audience discloses protected status, so those answers
require documented-identity or multi-factor proofing — and the proofing
EVIDENCE is a registered data class, §6.7: verify-and-discard the artifact,
retain outcome + throttle key on a short seed clock, cures W9-1),
**proofing failures return a uniform shape** (the flow must not become a
was-this-handle-ever-in-an-audience oracle) **and failed attempts throttle
on their own named key — handle + source — since they never acquire a
proofed identity (cures W9-7)**, every door answer seals
**`access.door_answered{proofed_ref, answer_class}`** (the named literal in
the `access.*` family — cures W10-5, on the registration law's own
discipline), and the proofing/answering
function is named human work in the D-030 capacity model — shield-and-
privacy rules unchanged — the Vision grants the question to "anyone our systems leave
unwarned," and graduation must not close the only door; the door's own
record-retention slice rides the F-006 fork beside the reach-ref clock. No verdict in this system — including `not_campus`, a narrowing,
or `no_impact_beyond_repair` — is unappealable or secret.

**The member's own record (E10.6).** Any member may view their record: notices
addressed to them, delivery states, their reports' dispositions — redacted of
others' person-data; **the access itself is logged** (`access.member_view`,
E10.2: who looked, at what, when). Honored by Libration directly if the
institution will not — *the direct-honor clause's collision with FERPA's
school-official framework is open fork F-005; the covenant text stands unbent
here pending the founder's ruling with counsel.*

#### Corrections / confession

**Corrections are events, never edits.** `correction.issued{corrects_event_id,
reason, actor}` (the family also carries `correction.reach_expired` — W6-1's
honest accounting, inside the closed taxonomy's existing namespace); surfaces render the corrected state with the history visible
(the demo's correction doctrine, graduated). Retractions are corrections with
reach: a corrected active notice re-notifies its recipients through the same
delivery machinery (a `harm_correction` re-notify at the W13-1 safety
urgency floor — never quiet-hours-held). **The confession ordering is machinery, not culture**
(cures CF-9; Vision §V verbatim: when our guidance itself harms a person, "we
tell that person first, in plain words, before we explain ourselves to anyone
else"): a correction classed `harm_correction{harmed_recipients[]}` orders the
response — **but the guard is bounded three ways so it is neither theater nor
deadlock (cures B-7):** (1) it blocks only **Libration's own outward
explanation** of the incident (our operator-broadcast beyond the harmed people,
our status-page postmortem, our proactive comms) — never the **harmed
recipients' own correction** (that is the priority, it is never blocked), and
**never the institution's lawful access to its own record** (a subpoena
production, a public-records deadline, the log that binds *for* everyone —
Data-Gov §1 — always flow; the machine has no authority to hold a legal record
hostage to a DTMF ack); (2) "reach the harmed" has a **terminal condition**:
each harmed recipient's correction reaches gateway-accepted-or-better, OR the
unreached ladder exhausts to a **named human who accepts the last-inch task**
(the human accepting IS the terminal — a person unreachable *because of the
harm*, e.g. hospitalized with a destroyed phone, does not deadlock the world;
the named human owning the last inch is the covenant's "answer for making it
right") — **and acceptance cannot become abandonment (cures W3-7): the
accepted last-inch task inherits its own stale-escalation clock**, so
accept-and-forget re-escalates like any stalled obligation. **The confession's
reach and the retention clocks are reconciled honestly (cures W6-1 — the vow
must not silently expire on a clock nobody ratified for that purpose):**
late-discovered harm depends on audience-of-record reach-refs surviving to
discovery, and those refs ride retention clocks; the clock for
audience-of-record reach-refs is therefore a **founder-ratified Registry
value with the tension named to his face** (reach-for-the-vow vs
minimization — a values trade the machine may not decide; on the lock agenda,
D-034). Whatever he ratifies, the machine never no-ops silently: a harmed
recipient whose refs lawfully shredded before discovery seals
**`correction.reach_expired{count, clock_ref}`** — an explicit accounting
that the vow's reach ended at a ratified clock, never an empty loop — and
the named human owns the last inch with what is still lawfully known (the
k-thresholded criteria trace survives shred by construction). **Discovery
stops the janitor (cures W7-1 — the cure's own blind side: refs still
running at discovery):** a `harm_correction` reopen **pauses the shred
clocks on that card's referenced person-content immediately and
automatically**, pending two-person legal-hold review — the same
pause-then-reconcile primitive as W4-2's restore-side pause, with the same
bounded, paged escalation, **and the pause releases when the review
declines the hold** (W8-P3a: declined = clocks resume from where they
paused, sealed) — because a discovered guidance-harm is the
textbook "reasonable anticipation of litigation," and our own retention
automation must never destroy a harmed person's reach handle *after the
duty to reach them attached*. **The vow's reach also does not end silently
at tenant exit (cures W7-4 — W6-1's defect at a second, unratified
trigger):** the exit ceremony (E5.8/D-022.3) gains a **vow-accounting
step** — sealed as **`retention.exit_accounting{counts, stayed_cards[]}`**,
a named member of the closed `retention.*` family (cures W8A-2: a mandated
seal is a taxonomy literal, never a description) — before the chain closes,
enumerating the audience-of-record counts whose reach ends with the KEK.
**And the ceremony stays its own hand where a duty is attached (cures
W8-1 — W7-1's defect recurring at the exit trigger; D-014.6 and D-022.3
reconciled at last):** whole-KEK destruction **does not cover cards with an
active legal hold or an in-flight `harm_correction`** — their
per-(person×class×card) DEKs are carved out of the destruction event
(re-wrapped under a hold-scoped key, institution-notified) and survive
until the hold lifts or the correction terminalizes, then shred with their
own accounting — **and the stayed tail keeps its proof physics after chain
close (cures W9-2): the stayed set seals into a residual chain segment whose
anchor job keeps running (dual TSAs + WORM push) until the last stayed card
resolves, and the final post-resolution checkpoint is pushed to the exited
institution — D-022.4's "deletion is evented" and "verify without trusting
us" both survive the tenancy that no longer exists**; the exit drill (E5.8)
asserts the carve-out and the residual segment's anchoring, and AC-15
gains the exit-composition leg. "Legal holds pause any clock" now
includes the exit clock — the ceremony can never notarize its own
spoliation. *Who owes the confession after exit* (the institution holds
the record; a duty-transfer clause in the MSA is the honest candidate)
remains a values question on the founder's fork (F-006); (3) a bounded
timer (Registry seed) forces the block to a named-human decision rather than
blocking forever — **this third bound is founder-flagged (D-031): it creates a
lawful path where our outward explanation may release before the harmed person
is reached, a contested application of the Vision's absolute ordering, and it
rides the lock agenda rather than passing silently.** The ordering is a sealed state-machine
guard; what it orders is our voice, not the institution's record and not the
harmed person's own guidance.

#### Exports

**Export redaction (floor 2 at the last boundary):** proof exports redact
reporter identity by the same structural-view law as every foreign projection
(§5.3); the institution receives who decided, who approved, who was reached —
never who reported, unless lawful compulsion opens that door through the
D-014 lawful-order pathway.

**Proof reports.** Per-card sealed export (human PDF + machine JSON): the event
chain, approvals with evidence hashes, delivery outcomes including `unreached`,
corrections — with the chain-checkpoint reference so the **shipped open
verifier** (D-006) can validate it without us. **The binding claim, stated
at its true strength (cures X-5, the foreign lineage's P0 — a signer can
fork two valid histories from one head and show different holders different
worlds):** this store is TAMPER-EVIDENT for any history a holder received,
and SPLIT-VIEW-RESISTANT only across holders who compare checkpoints;
"binds against the company" at full strength requires the **WITNESSED
CHECKPOINT LOG** — every checkpoint head co-published to an append-only
transparency mechanism outside company control — a **named Phase-3
activation constraint, RATIFIED by the founder (item 18c, D-058,
2026-07-28)**: no real person-data under our keys before the witness
stands; mechanism selection (institution-held append-only log vs public
transparency service) + its cost land as an ordinary build decision
inside the ratified constraint. The verifier's own trust
root is named honestly: spec + test vectors + an
independent-implementation path ship with it, because open source makes
inspection possible, not independence automatic. **Exports and the verifier
carry a forever-compatibility law (cures BS-5):** every export declares its
format version; the event taxonomy is already versioned; the verifier
maintains backward compatibility with every format version ever shipped —
a proof report handed to an institution in year one must still verify in
year ten, or the "verify without trusting us" promise has a silent expiry. An export **declares its as-of
checkpoint** (cures B-19b): "verified as of checkpoint N" — a cut between
checkpoints can never present a partial tail as complete; freshness is part of
the verdict, bounded by the ≤5-min cadence. A **merged card's export includes
its predecessor's Merkle leaves** (cures B-19c) — the court-handed proof for a
surviving card carries the original report's arrival, never omits it. An export
is itself an event (`access.export_generated`). **A distributed record does
not silently omit later harm (cures W3-8; scoped honestly per X-18):** a
reopen classed `harm_correction` on a card whose proof export was already
generated marks those exports **superseded**
(`access.export_superseded{export_ref, by}`) and raises a re-issue task
toward the **REGISTERED holders of record** — the institution's custody
endpoint named at activation plus every generating account
(`access.holder_registered` seals each) — while the spec states plainly
what no design can promise: an export built to verify without us can be
copied without telling us, so global recall is impossible by construction
and the reissue duty runs exactly as far as the registry — as-of-checkpoint honesty
is preserved AND the institution holding last month's export learns the record
grew its most material fact.

#### The restore/retention/exit ceremonies

*The restore ceremony's checklist — an index of the steps in the prose
below (the prose is the law):* **1** declared-gap supersession
(`restore.performed` + `anchor.superseded`) · **2** in-gap sends re-enter
typed (`reconciled_send`; sentinel approvals dispatch-invalid by type) ·
**3** the no-launder rule (pre-anchored commitments only; everything else
enters `post_gap_attested`) · **4** in-gap internal transitions re-driven
(safety confirmations re-performed; merges/ratifications re-applied or
re-ratified) · **5** retention re-execution (in-gap shreds re-executed ·
in-gap holds re-performed before any clock resumes · the pause bounded and
paged) · **6** the E11.2 drill asserts shred-state parity, hold survival,
the superseded-anchor disposition, and post-gap separation. *(The
retention pause/hold and tenant-exit ceremonies' full law lives in the
corrections/confession block above (W7-1/W8-1) and D-022.3.)*

**Restore vs already-pushed anchors (cures B-9).** A PITR restore inside the
≤5-min anchor cadence can leave an institution-held checkpoint enumerating
card-tree heads over events the restored DB no longer holds. The verifier does
NOT read this as tampering: the restore ceremony (D-014.4) emits a
`restore.performed{window, declared_gap}` **and a `anchor.superseded{orphaned,
by}` record** re-anchored after reconciliation; the verifier treats
`declared_gap + superseding re-anchor` as a valid, explained discontinuity,
and reports "gap declared at [window], superseded" rather than a red. A send
dispatched inside the gap and recovered by provider-log reconciliation enters
as a **late-recorded event carrying a typed `reconciled_send{provider_ref,
approval_ref?}`** — where the amputated approval row cannot be reproduced, the
event is explicitly `approval_unrecoverable` and flagged (never a fabricated
approval; the schema's `NOT NULL approval_id` is satisfied by a sentinel
"reconciled" approval row whose own record says so — and a sentinel approval
is **dispatch-invalid by type**: it satisfies the NOT-NULL for late-recorded
history only and can never authorize a new send, cures W4-P3d) — honesty over
a false green. **Reconciliation cannot launder (cures SEC-8/W3-3a, in spec now, not
deferred):** the reconciler may **re-add only events whose salted commitments
appear in a pre-restore anchored checkpoint**; any provider-sourced event with
no pre-anchored commitment — including a send dispatched under compromised
credentials inside the gap — enters as a **new attested event in the
post-restore chain**, explicitly marked `post_gap_attested{provider_ref}`,
never woven into the gap as if it had always been there; the verifier lists
post-gap attestations separately from the declared gap, so an in-gap
adversarial send is visible as exactly what it is. **Internal transitions
reconcile by rule, not silence (cures W3-3b):** provider logs recover *sends*
only — in-gap internal transitions (a merge, a `handoff_confirmed`, a
ratification) that the restore amputated are re-driven by the restore
ceremony's reconciliation checklist: safety-bearing confirmations
(`handoff_confirmed`, harm-correction reach) are **re-performed** (asking a
human to re-confirm is the tolerated cost; assuming a lost confirmation is
not), while merges/ratifications are re-applied from the operator's session
records or re-ratified — a card never silently regresses past a safety
obligation it had already discharged without a human seeing the regression.
**Retention state reconciles too (cures W4-2 — the restore lane and the
retention lane, traced together at last):** a PITR restore resurrects wrapped
DEK rows the shred had destroyed, so the restore ceremony's checklist carries
a **retention-reconciliation step**: every `retention.shredded` recorded or
anchored in/after the gap is **re-executed** (the resurrected DEK destroyed
again, verified — a shred-state parity check asserts no wrapped DEK survives
whose destruction the record claims); and **legal holds are safety-bearing
acts**: a hold placed inside the gap is **re-performed before any retention
clock resumes** — all shred clocks stay PAUSED from restore until
retention-reconciliation completes, so the automation can never destroy
evidence whose hold the restore amputated; **and the pause is bounded (W5's
P3): reconciliation unfinished past a Registry-seed window escalates to the
retention clocks' named owner — over-retention is the safe direction, but an
indefinitely stalled pause is its own compliance breach, so the stall is a
paged, owned state, never a resting one.** The E11.2 restore drill asserts
**shred-state parity and hold survival**, not just chain disposition —
E10.3's "content gone, proof intact" must hold *through* a restore, in both
directions.
The restore drill (E11.2) exercises exactly this path and asserts the
verifier's superseded-anchor disposition **and the post-gap-attested
separation**.

### 5.8 Cross-cutting: the emergency-like path · degraded mode

**Emergency-like (Goal §11, verbatim as machinery).** U1 fires recall-biased →
(1) the reporter sees the 911/campus-safety redirect **immediately and
unmistakably**, before any other response; (2) the card enters
`redirected_emergency` — **a state, never a disposal** — and the deflection is
sealed: timestamp, classification, *exactly what the reporter was told*
(`redirect.deflection_sealed`); (3) a typed **handoff projection** — **its sends are a GOVERNED CLASS
(cures X-17: 'every send approved' and 'automatic before human
confirmation' were both asserted): at tenant activation the campus's named
human ratifies the handoff template + destination as a STANDING APPROVAL
ARTIFACT (a persisted approval row, class=emergency_handoff, three locks
intact), and every `redirect.contact_attempted` seals its reference — the
life-safety send fires without a per-case click because the click already
happened, at activation, on the record; AC-2's negative tests extend to
the class. The artifact's authority is PINNED, not implied (FX-2's
second-lineage demand): scope = emergency-handoff dispatches only;
recipients = the ratified safety-desk destination set and nothing else;
content boundary = the ratified template with typed variable slots only;
expiry + re-ratification = any change to destination or template creates
a NEW artifact and revokes the old (no silent drift of a life-safety
authorization), with a Registry-seeded re-ratification cadence; revocation
= instant, by the named human or the kill switch — and a tenant with no
valid artifact CANNOT rely on the automated leg: the manual safety-desk
path (always rendered, §5.1) is the floor, the operator is paged, and the
activation constraint re-engages. AC-4 gains the paired leg: the handoff
both fires within its seed clock AND seals a valid artifact reference —
latency and authorization proven together, never traded** — engages the
pre-configured campus-safety channel (direct channel first per the locked
posture — phone/SMS to the safety desk with acknowledgment; vendor-API leg only
if a pilot demands digital handoff) and the card **holds open until a named
human confirms the handoff landed** (`redirect.handoff_confirmed{by}`) —
**with the sub-machine ENUMERATED (cures TCR-2 — §5.9 claimed it; nothing
carried it, on the single most safety-critical wait in the machine):**
`engaged → contact_attempted(n)` ⟲ retry on a Registry-seeded cadence →
`acknowledged` (seals `redirect.handoff_confirmed{by}`) **| no-ack past the
seed → the NEXT contact in the tenant's safety-desk escalation ladder**
(named contacts in the tenant registry, ladder exhaustion → the campus
manual path + operator page); the handoff wait is a **named member of the
W3-2 floor-4 waiting-task clock class**, and `handoff_unconfirmed past
seed` is on the §8.1 page list by name — **shadow's human-relay hold
inherits this clock and page BY NAME (TRV-3), not merely by state
identity**;
(4) tenant validation law: **no configured handoff channel ⇒ the tenant cannot
be activated** — the go-live blocker is a schema constraint, not a checklist
item. **Life over shield, as a ruling not an accident (W7-P3d):** the
tripwire fires this path BEFORE shield evaluation completes, so an
elevated-to-be report's content reaches the safety desk pre-shield — that
precedence is deliberate and sealed (a life-safety handoff outranks the
shield in the one place they can collide — even in the rare case where the
implicated party staffs the desk, the ruling is life first, recorded as a
ruling rather than a claim the collision cannot occur; W8-P3d retired the
"not the accused party" overclaim); the shield re-asserts over every
subsequent surface. A declared dependency that turns a routine failure into personal danger
(Goal §4.6) escalates through this same path — **and that promise now has
its EDGE (cures X-6, the foreign lineage's P0: the sentence had no
state-machine entry): when the criteria engine resolves a danger-class
declared dependency (`blocks_member` on a dependency whose failure class =
personal danger), it seals `impact.danger_flagged{member_ref_class,
dependency_ref}` and the card OPENS the `redirected_emergency` overlay
with the full safety-desk handoff machinery, exactly as a tripwire hit
would — a late-arriving danger is a first-class emergency entry, not a
paragraph. AC-4 and AC-14 gain the declared-dependency-danger leg.** The
false-deflection is the accepted error; the missed emergency is not.

**Degraded mode is a designed state** (engineered per dependency; every entry
and exit self-records as `degrade.entered/exited{scope, window}` — an
interruption is never an unexplained gap):

| Dependency down | Behavior | Operator/member truth |
|---|---|---|
| Model API slow/down | U-steps time out → cards to `triage_review` raw within seconds; intake unaffected; SLA clocks keep running; recovered backlog replays. **The guidance composer degrades the same way (TCR-8): breaker open → operator composes from the ratified templates by hand — guidance never waits silently on a model** | Console banner "AI assist degraded — raw triage"; nothing waits silently |
| A reach channel down | Per-recipient failover to next channel in plan; high-need without any live channel → human task | Delivery projections show channel failure honestly |
| CMMS adapter failing | `sync_degraded` on affected projections; queued pushes retry | Visible per-card; never fake "pushed" |
| SIS feed stale | Criteria engine stamps membership freshness; past threshold → operator warning on audience quality | Approval evidence view shows data-as-of |
| Database degraded | Static status page; email intake queues provider-side; **the campus manual path (phone tree, coordinator round) is never decommissioned** — it is named in the tenant runbook from day one | Members see plain degradation, not silence |

The kill switch (§5.6) and serious-event mode (E9.2 — automation suspended,
humans take the loop, transitions logged) are drilled before first live send.

**Shadow mode is machinery, not a promise (cures BP-1, P0).** A shadow tenant
carries a **structural shadow-hold flag distinct from the kill switch** (named
`shadow_hold`, never "send-freeze" — the W3 audit caught the shared name
inviting B-12's two-person-correction rule to be misread against shadow, where
no active notices exist to correct) — the
send worker is type-unreachable while the flag is set (the same
unreachable-by-construction primitive as the approval invariant, not a
procedural "we won't send"), and every would-be dispatch seals a
`delivery.suppressed_shadow` event instead of calling a provider. But zero-send
collides with constraint 6 (a tripwire-matching emergency requires a
delivery-confirmed safety-desk handoff — itself a send): the resolution is that
**shadow's activation constraint includes a human-relay emergency protocol** —
an emergency-like report in shadow does NOT auto-send and does NOT go silent;
it raises an immediate, unmissable operator alert with the 911/safety-desk
script and holds the card open until a human confirms they relayed it, sealed
exactly as a live handoff would be. The one send class that must survive
zero-send is the life-safety handoff, carried by a human in shadow rather than
the machine — never dropped, never automated. **The same human-relay
principle covers a shadow-discovered harm (cures W14-3): a correction owed
during shadow raises the unmissable operator alert and is relayed by a
human, sealed like the emergency relay — `shadow_hold` suppresses machine
sends, never the vow.** A shadow tenant that lacks the
human-relay protocol configured **cannot enter shadow** (activation constraint,
like the handoff channel itself).

### 5.9 The card state machine, assembled — the orchestrator's single truth

*(Cures sweep S1-3: D-004 crowns this machine as the orchestrator; here it
is enumerated once, canonically. Projections — CMMS §5.3, delivery §5.6a,
handoff §5.8 — carry their own enumerated sub-machines and never drive card
state except through the named transitions below.)*

**Card top-level states and transitions:**

| From | To | On |
|---|---|---|
| — | `received` | intake accepts a report (§5.0) |
| `received` | `understanding` | U-pipeline starts (or breaker open → skip) |
| `understanding` | `triaged` | pipeline completes above gates |
| `understanding` | `triage_review` | abstention · low confidence · timeout · breaker |
| ~~`triage_review`~~ `triage_review`/`triaged` | `triaged` | operator completes/ratifies the claims — **WIDENED 2026-08-29 (his ⌁ on BOOK DELTAS 3 row 5; old From-cell struck, never rewritten):** `triaged` joined the lawful bases because his own R-1 ruling gave the unratified-`triaged` limbo a CLOCK and no LEVER — from that base the only human acts were `early_not_campus` and `merge`, both gated behind the very escalation that clock opens (0115's `stale_blocks_terminals`, driven: both still refuse). The move is a SELF-LOOP in the tuple, so a compare-and-swap cannot refuse a second act; **his supersession ruling of the same day (the road-walk door's F-T1, minted in 0123) makes the second and later ratifications of one card seal `claim.reratified`** carrying `supersedes_seq` — the chain position of the ratification they replace — beside the superseding human and their typed reason. ONE action, one guard, one effect; only the sealed WORD moves. The authoritative enumeration is `packages/spine/statespec/TRANSITIONS.generated.md`, which this prose defers to (H-5) |
| `received`/`understanding`/`triage_review` | `closed_not_campus` | operator-ratified disposition (§5.1 U1; reporter told; sealed) — reachable from triage too (cures B-10) |
| `active` | `closed_not_campus` | **late not-campus discovery (cures W4-P2b — the machine had no honest exit for a routed card that turns out to be the city's):** operator-ratified late disposition, allowed only with obligations discharged **(Guard note G-1)** |
| any pre-`resolved`, **obligations discharged** | `merged` | operator-ratified duplicate merge (points at survivor) **(Guard note G-2)** |
| `triaged` | `active` | routing succeeds → resolve + protect tracks open |
| `triaged` | `routing_exception` → `active` | no owner resolvable → operator routes manually |
| `received`/`routing_exception`/`triage_review` | *(no state change — seals `report.stale_escalated`; cures X-10: the old row named a target state with no exits, a specified dead-end)* | **pre-track clocks (cures B-18; extended by W13-2 — §5.6's sweep sentence and this table now agree)** **(Guard note G-3)** |
| any | `redirected_emergency` *(overlay)* | the emergency tripwire (§5.1, model-free) OR U1 fires — overlays the current state; tracks continue; the overlay is a **hold that survives `merged` (via transfer) and blocks every terminal** until `redirect.handoff_confirmed` |
| `resolved`/`resolved_pending_proof`/`closed_unverified`/`closed_not_campus` | `reopened_for_correction` | **harm/error discovered post-terminal (cures B-8):** a `harm_correction` or material error on a terminal card reopens it into a correction-only state — a fresh notice lifecycle opens on the (frozen) sealed audience-of-record, the delivery machinery re-engages, and the confession ordering (§5.7) governs **(Guard note G-4)** |
| `reopened_for_correction` | prior terminal (or `triaged`, if the not-campus verdict itself was the error) | **the correction completes (cures W4A's missing exit row):** every correction-notice terminal + confession-ordering guard satisfied → the card re-terminalizes to the state it reopened from, sealed `card.reterminalized{from_correction}` |
| `active` | `resolved_pending_proof` | resolve track at `verified_resolved` AND protect track terminal (`closed_unverified` never satisfies the resolved path) |
| `resolved_pending_proof` | `resolved` | proof report sealed + export verifiable |
| `active` | `closed_unverified` | resolve track ends `work_done` but verification (§5.4) is unobtainable within its window — an honest terminal state, never dressed as `resolved` — **AND the protect track is terminal under the discharge law (every audience SERVED or DISCHARGED; stated here in the row, not only in the compressed both-tracks sentence, so a table-only implementer cannot re-mint FX-1 at this terminal — D-059)**. **A deferred trigger** (the stale sweep) fires this transition when a blocking notice finally terminates after the verification window has already lapsed (cures B-P3c) |

*Guard notes (§8c item 7 — each note is its row's full guard, moved
byte-identically from the cell; the cell cites its note; the notes are
the law exactly as the cells were):*

**Guard note G-1 — `active` → `closed_not_campus` (late not-campus discovery):** — the CMMS projection canceled/closed at the vendor, **every audience in the ratified impact estimate honestly ENDED under the discharge law, whose jurisdiction extends to THIS terminal (D-059 — the confirming read caught FX-1's move re-licensed here: this row's earlier words blessed `withdrawn` as discharge): a DISPATCHED audience receives a `corrected` final update telling recipients where the matter went; an UN-SERVED audience is discharged only by the ratifying human's per-audience `protect.obligation_discharged{audience_ref, reason, ratified_by}` seal — the same named human already making this disposition; a draft's `withdrawn` disposes only the draft, never the audience**, **any open unreached-high-need escalation or accepted last-inch task resolved or explicitly transferred (cures W5A-2 — the same obligation class the `merged` guard names)**, the reporter told; sealed like every disposition. Never a quiet abandonment; never `closed_unverified` (which would falsely imply work occurred). AC-1's negative leg extends here: a late disposition that ends a ratified audience with neither the final update nor the discharge seal is red

**Guard note G-2 — → `merged`:** **Guard (cures B-3; trigger list completed per D-059 — the FX-1 obligation class was blind to it):** a card with an unconfirmed emergency overlay OR a live notice/open unreached-escalation **OR a ratified audience whose obligation is neither SERVED nor DISCHARGED (drafts disposed, nothing dispatched — the FX-1 shape)** cannot go `merged` until every live obligation **transfers to the survivor** (the survivor inherits the emergency hold, and the notice's audience is deduped into the survivor's protect track under the survivor's approval — a re-approval if the survivor's criteria differ) or independently resolves; **the survivor's waiting-state clocks inherit the oldest predecessor age (W14-4: a sealed merge trail is honest, but a serial merge must not re-zero the quiet-veto clocks)**. Merge never disposes of a person-facing obligation

**Guard note G-3 — the pre-track clocks row:** a card waiting on a human OR on a wedged pipeline before its tracks open carries the same floor-4 escalation clock as any waiting track state — delay is never a quiet veto anywhere, including the three states where a card waits earliest (`received` is the earliest of all: a queue-wedge with the breaker closed must age visibly, not sit dark)

**Guard note G-4 — terminals → `reopened_for_correction`:** **From `closed_not_campus` the correction's reach follows the audience that actually exists (cures W4A-5 as corrected by W5-2; predicate sharpened by W6-5): the decidable predicate is "a dispatched audience-of-record exists" — not the card's state-origin (an `active`-originated card that never dispatched has no reached audience). No dispatched audience → reporter-facing (a wrong disposition corrected to them, re-entering triage if the matter was in fact ours); a dispatched audience-of-record → a `harm_correction` reaches those `harmed_recipients[]` through the full confession machinery exactly as on any other terminal. "The matter is the city's" never voids "our guidance harmed these people." And a harmed person OUTSIDE the frozen audience (secondhand guidance, cures W6-6) may be added to `harmed_recipients[]` by operator-ratified `impact.expanded` operating in the reopened state — the frozen audience bounds the notice machinery, never the confession's reach.** Guidance harm surfaces late more often than mid-flight; the machine must be able to run the confession then

**THE STATE-DIMENSION LAW (cures FX-3 — a scalar status cannot hold a base
phase, an emergency overlay, and repeated escalation events at once; the
prior text's own words betrayed it, calling a cross-status transition a
"self-loop" and an any-state transition an "overlay"):** the card's canonical
state is a **TUPLE** — base phase × resolve track × protect track × emergency
overlay × open waiting/escalation tasks — each axis with its own lifecycle.
`redirected_emergency` is a value of the OVERLAY axis (never of base phase;
the ordinary tracks continue beneath it, which is only coherent because it
is a separate dimension), and `stale_escalated` is an **event + waiting-task
on the escalation axis** (state unchanged on every other axis). The H-5
executable state spec (§5.10) models the tuple; its generated transition
table is the authoritative enumeration, **with commutation obligations
proven as tests: an overlay engaging must not halt or corrupt base-flow
transitions, and vice versa** (AC-15's co-gate carries this). Prose track
listings below are projections of the tuple, one axis at a time.

**Resolve track (canonical):** `owner_assigned → acknowledged → in_progress →
work_done → verified_resolved | closed_unverified` (+ `stale_escalated`
event at any waiting state — escalation axis, not a track state). The track opens at `owner_assigned` — routing
is complete when the track begins (§5.2 resolves the accountable *owner*).
**Assignment is a sub-machine, not track states:** §5.4's dispatcher-level
coordination (`unassigned → assigned → assignee-acknowledged`) runs *inside*
`acknowledged → in_progress` where assignment lives with us, and is mirrored
from the CMMS projection where it lives there. §5.4's verification classes
gate `work_done → verified_resolved`; an unobtainable verification exits
`closed_unverified`. A reporter's No to the ride-back ask moves the track
`work_done → in_progress`, sealed `verification.negative` (his ruling
134): the work reopens, and after the next fix the reporter is asked again.

**Protect track (canonical):** `impact_assessing → impact_estimated →
guiding → protect_complete`, with the explicit `no_impact_beyond_repair`
terminal recorded as a determination. **The notice is a sub-object with its
own full lifecycle** (§5.6: `draft → pending_approval → {approved | withdrawn |
rejected} `; `approved → dispatching → notice_active ⟲
update_due/updated/corrected → {expired | notice_resolved}`) — with
**`withdrawn`** (drafter abandons before approval) and **`rejected`**
(approver declines) as first-class DRAFT-side terminals (cures B-4: a
no-longer-needed or rejected draft no longer deadlocks card resolution).
Exactly like the CMMS, delivery, and handoff projections this section exempts;
`guiding` holds while any notice is live. **THE PROTECT-DISCHARGE LAW (cures
FX-1 — the founder lane's P0: disposing of a draft is not discharging a duty;
under the prior predicate a card with a ratified impacted audience could reach
`resolved` with zero dispatches by rejecting or withdrawing every draft — a
legal silent-suffering path that B-4's deadlock cure quietly opened):**
`protect_complete` is a predicate over the OBLIGATIONS, not the drafts — every
audience in the ratified impact estimate must be either **SERVED** (at least
one notice for that audience was dispatched and reached its honest lifecycle
end, `notice_resolved` or `expired`) or **DISCHARGED** by a named-human
determination sealed as `protect.obligation_discharged{audience_ref, reason,
ratified_by}` (the `no_impact_beyond_repair` determination generalized
per-audience: notification is no longer owed, and the record says why).
`withdrawn` and `rejected` remain first-class DRAFT terminals — B-4's cure
stands, a dead draft never deadlocks the card — but they terminate only the
draft: a rejected or withdrawn draft for an un-discharged audience keeps
`guiding` holding on the obligation and opens a replacement-draft waiting
task on the W3-2 clock class. **AC-1 gains the negative leg: reject/withdraw
every draft on a card with a ratified audience and run completion — a card
that completes its protect track on draft disposal alone is red.** Card
`resolved_pending_proof` requires BOTH tracks terminal — which also means an
in-flight notice blocks `closed_unverified`: the card may close unverified on
the repair while still owing its people the notice lifecycle's honest end.

**Terminal proof-finalization (cures X-11 — the loop's own promise, made a
guard):** EVERY terminal — `resolved`, `merged`, `closed_not_campus`,
`closed_unverified`, and each `card.reterminalized` — requires the sealed
per-card proof export generated and verifier-valid before the terminal
commits (the same gate `resolved_pending_proof` always carried, now
universal); a terminal that cannot yet finalize holds visibly on its clock,
never closes silently unproven. AC legs per terminal.

**System-scoped events:** `degrade.*`, `restore.*`, and anchor/checkpoint
events carry `card_id = NULL` with a **required `scope`** field — the §5.7
schema reads: actor never nullable; `card_id` nullable **only** for the
system-scoped namespaces, enumerated in schema.

**The card-free arms the schema admits today (added 2026-09-29 under
`exchange/THE_HANDOFF.md` §3.15 — the sentence above names only the
system-scoped namespaces, while `card_scope`, last restated whole by 0127
with its incumbent arms byte-identical to 0120's, admits more).** Every
card-free row must carry a payload `scope`; the CHECK requires the key and
fixes no value. Its arms, each with the migration that seated it:
(1) the whole `degrade.*`, `restore.*` and `anchor.*` namespaces, card-free
always — 0002 admitted them without a card, and 0003 required `scope` and
barred them from carrying one; (2) six named literals, `access.member_view`,
`access.door_answered`, `access.holder_registered`, `appeal.opened`,
`appeal.routed` and `appeal.answered` — 0003, whose F-3 narrowed 0002's
whole card-free `access` namespace to three literals and whose F-4 seated
the un-anchored appeal; (3) `page.sent`, `page.acknowledged` and
`page.stale_escalated` — 0120, for a page with no card, as a
fold-quarantine page has none, whose seal the page lane gives `scope`
`system`; (4) an arm of its own for exactly
`emergency_handoff.artifact_ratified` and
`emergency_handoff.artifact_revoked` — 0127, card-free always, since
0127's eh_artifact_event_shape CHECK refuses them a card. Those two are
not system-scoped: they are TENANT-scoped, a tenant's own standing
authority for the governed fictional handoff, and the same CHECK pins
their payload `scope` to `tenant`. The literals of arms (2) and (3) may
also carry a card under the card-scoped arm; every literal outside the
four arms must carry its card.

### 5.10 The horizon seams — v1 contracts that keep the future open (D-054/EXAM2)

*(Option-preserving TYPES and SEAMS, not built systems — "keep today's
implementation choices as defaults, but stop encoding them as the only
lawful representation." Nothing here expands v1 scope; each is a schema
shape v1 carries so the futures below need no rewrite.)*

- **H-1 · StageResult over model-call:** each U-stage's canonical unit is a
  **StageResult** carrying `InferenceAttempt[]` (+ optional read-only
  `EvidenceReceipt[]`, sandboxed/allowlisted if ever used), a stage digest,
  cost/latency totals, and an execution-policy id; the v1 default plan =
  exactly one tool-less call. The card machine consumes stage results,
  never call receipts. **The policy id resolves to a versioned value in
  `{single · independent_ensemble · generate_then_verify ·
  abstain_to_human}` (FH-2, second lineage): v1 pins `single`; any later
  plan records every constituent run + the deterministic aggregation rule
  in the StageResult — and no ensemble vote, however unanimous, crosses a
  human-approval boundary.**
- **H-3 · Backend qualification:** an `InferenceBackendManifest` + signed
  `BackendQualification` per logical stage (model/runtime identity, prompt
  + schema versions, egress region, eval-corpus digest, achieved floors,
  expiry, rollback target **— plus, per FH-3 (second lineage): an
  execution-boundary class (`on_device · campus_controlled · cloud`), a
  provider-retention class, a capability profile, and an
  input-left-controlled-boundary flag, all first-class POLICY INPUTS so
  shield flow, DPA applicability, deletion proof, breaker behavior, and
  eval eligibility compute from the manifest, never from provider-specific
  branches**); v1 configures ONE provider; any later failover
  is lawful only among currently-qualified backends and visible in proof.
- **H-4 · Evidence ceilings:** every inference/criteria/export event
  renders its provenance class honestly — **application-recorded** vs
  **attested** — with an optional `ExecutionAttestationRef` slot (attester,
  measurement, appraisal policy, nonce binding, validity); absence NEVER
  renders as attested.
- **H-5 · The executable state spec:** before schema code, the canonical
  state/obligation machine exists as ONE machine-checkable transition
  model (TLA+-class) with a refinement map from transactions/events to
  spec actions; AC-15 gains it as a co-gate; prose defers to the model.
- **H-7 · Location-neutral computation:** criteria evaluation, policy
  checks, and condition-to-claim projection take **versioned signed
  bundles in, typed commitments out**; tenant/subject/card identifiers are
  custody-neutral (no central-sequence dependence) — a campus-resident
  worker is a deployment choice, never a rewrite.
- **H-8 · Federation reserved:** globally stable IDs for physical
  events/assets/assertions + a reserved **ForeignIncidentProjection**
  (signed minimal claims, issuer trust-realm, vocabulary version,
  epistemic type, proof link, revocation) — tenant cards stay private
  projections; federation is NOT built, and never weakens RLS.
- **H-9 · The observation boundary:** `ObservationBatch` →
  `DerivedFeatureSet` → `ConditionClaim` are distinct trust objects; ONLY
  typed claims + calibration + derivation ids + content-addressed batch
  commitments may enter the permanent spine; raw streams are short-lived,
  local, and outside the proof sequencer absent a specific obligation.
- **H-10 · Actuation reserved (RULED, D-058):** the founder's 18b ruling —
  this machine may one day actuate physical systems ONLY through a
  reserved **`ActuationProjection`** class, defined and never activated in
  v1 (the Perception pattern: a missing capability behind a gate, not a
  setting). Activation requires ALL of: the founder's personal gate · an
  independently ratified safety case · counsel review · the external
  witness seated and attesting · the campus's own named authority owning
  the physical act. Until every gate opens, the machine moves information
  and people move matter — and the record can say exactly why not yet.
- **H-11 · Recipient principals:** `human · human_delegate ·
  assistive_agent · institutional_agent · device_endpoint`, with scoped,
  expiring, revocable delegation evidence and distinct states
  (`agent-accepted`, `agent-acted`) that NEVER render as
  `confirmed-read` — human understanding is a ceiling no delegation
  reaches.
- **H-12 · Cryptographic agility:** every signed/hashed object names its
  canonicalization profile, hash, signature suite, key, and
  timestamp/verifier-policy versions; a **renewal object** re-anchors
  prior heads without rewriting history; hybrid classical/post-quantum
  signatures are representable the day the evidence gate says to move.
  **Per FH-9 (second lineage): the verifier carries a versioned TRUST
  POLICY with per-suite state (`accepted · deprecated · refused`) — old
  evidence under a deprecated suite verifies with its state shown, never
  silently forever; multi-suite verification fixtures (old-suite chain +
  renewal + new-suite continuation) are permanent verifier tests.**
- **H-13 · Bounded delegation (FH-1):** a sealed **`agent_work_order`**
  type — purpose; tenant + card; permitted tools and resource selectors;
  read/write boundary; budgets (max reads, writes, spend, elapsed time);
  forbidden effects; approval/commit checkpoints; model/executor
  identity; revocation epoch; append-only tool trace; typed terminal
  result. **Defined, never activated in v1** — the type exists so a
  future long-horizon investigation can receive BOUNDED authority instead
  of the only two things an undefined seam can offer (none, or too much);
  external effects remain unreachable except through the action plane,
  and the three-plane firewall is not softened by delegation.
- **H-14 · Evidence provenance (FH-4):** media evidence preserves and
  validates available content credentials (C2PA-class) BEFORE any
  transformation strips them; typed per-asset signals — source class,
  signer/trust state, edit lineage, validation result, and an explicit
  `provenance_absent` state. **Absence or invalidity is NEVER treated as
  proof of fabrication and never excludes a reporter** — provenance
  informs corroboration weight and is sealed with the evidence path. v1
  preserves + records; a validation library is a qualified dependency
  before any decision leans on it.
- **H-15 · Non-report origin (FH-5):** a reserved
  `signal → issue_candidate → human-ratified card` path for lawful,
  non-person-directed institutional signals (recurring work-order
  patterns, environmental telemetry, condition detections). Every
  connector is purpose-approved and conditions-only; a candidate can
  never notify, discipline, locate, or alter graph truth — a named human
  ratifies it into a card or it dies. The H-6 capability-tested
  Perception gate binds ANY source or inference pointed at people; this
  seam exists precisely so proactive detection never needs to invent a
  fake reporter or bypass the report proof path.
- **H-16 · The run DAG and the review budget (FH-8):** model work is
  representable as a content-addressed DAG of typed runs (inputs, claims,
  tool events, verifier results, deterministic parent commitments) so a
  500-branch future investigation neither drowns the approver nor hides
  behind a model-authored summary: approval views disclose decisive
  paths, disagreements, uncertainty, and omissions, with drill-down to
  sealed leaves; **human attention and maximum reviewable evidence volume
  join the §7e capacity model** — machine volume is never a substitute
  for discernment.
- **H-17 · The offline envelope (FH-10):** a dormant, signed
  offline-intake contract — immutable reporter bytes separated from
  locally-generated derivations; policy/template version; device + model
  attestation slots; encryption + expiry; monotonic local sequence;
  idempotent server receipt with duplicate-linking on reconnection. The
  UI remains fully usable with no model present; local assistance, when
  it ever arrives, degrades to the same honest "assistance unavailable"
  the cloud path already promises — never a competing source of truth.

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
**THE EPISTEMIC-CLASS LAW (cures FH-6 — as models grow able to infer
dependencies and predict failure paths, their conjectures must have
somewhere lawful to live that is not the deterministic graph):** every
graph-shaped assertion carries `epistemic_class ∈ {asserted_fact,
derived_fact, hypothesis}` with provenance, method/model, confidence, and
expiry. v1 releases admit `asserted_fact` (and `derived_fact` only under a
ratified derivation rule); **`hypothesis` is a quarantined namespace that
criteria evaluation, routing, and reach computation are structurally unable
to read** — a model's inferred "this route is probably blocked" can be
stored, compared, challenged, and disproven as a first-class claim, but it
reaches no person until a validated release promotes it, and promotion is a
ratified release act, never an in-place upgrade. The release validator
enforces the class gate.

**6.2 The institutional world-model.** The same graph's entity layer: people
(minimized per §10 — role, affiliation, reach handles, declared dependencies,
**and memberships/schedules held solely for impact computation**; never
dossiers), organizational structure, systems of record and their adapters.
Schedules are presence-capable data: they are queryable only through the
criteria engine's typed joins (§5.5's anti-locating guard) — no
person-location surface exists in this system, structurally.

**6.3 Episodic incident memory.** The cards and the proof log ARE the episodic
store: append-only typed events, replayable by construction — each closed case is
eval-harness input (S2), each miss a permanent regression case (E7.2). No second
"memory product" copy of reality exists (E5.6: one source of truth).
**THE NON-SATURATION LAW (cures FH-7 — a fixed golden set is regression
evidence, not a ceiling: an increasingly benchmark-aware model can pass
every committed case while failing its semantic twin):** the permanent
corpus is necessary and never sufficient. The harness additionally
generates **invariant-preserving variants** of golden cases each run —
paraphrase and translation equivalence, irrelevant-detail stability,
ordering/locale permutation, graph-release-timing shifts — asserting the
INVARIANT, not the surface string; a rotating **hidden holdout** subset is
excluded from anything prompt-visible; a **contamination canary** (cases
whose text exists nowhere the model could have seen) guards the corpus's
independence. A generated variant that exposes a miss graduates to a
permanent fixture under D-018's class — the corpus grows from its own
escapes.

**6.4 Learned normals.** Typed, versioned baseline tables from pilot #1's first
week: (space × condition-class × time-window) → distribution parameters, each
row carrying its computation provenance and version. Baselines never silently
self-update — a shift is a recorded release, queryable and reversible. Perception
later *reads* these; nothing here waits for Perception to exist.

**6.5 Semantic recall.** pgvector embeddings over episodic memory (and guidance
templates) for similar-incident retrieval at understand-time. **THE
DERIVED-MEANING LAW (cures FX-5 — an embedding of a person's report is
person-derived meaning; ungoverned, it survives the source's clock and
slips the shield):** embedding rows are a **REGISTERED derived-data class**
(§6.7): every vector carries lineage to its source row + version, inherits
its source's tenant boundary AND shield level (an elevated report's vectors
are visible only where the report is), and **dies on its source's effective
clock — shred and hold propagate to derived rows in the same transaction**
(the X-15 residual law extends to derived meaning: source shredded ⇒ vector
destroyed; re-embedding the redacted residual is the lawful replacement).
Rows carry embedding model id + version; a model change is a **versioned
rebuild operation**, never an in-place mutation. The embedding execution
itself — provider, locality, data flow — is a **qualified-backend decision
(H-3 manifest) that must be recorded before U5 activates**; no silent
default provider rides in with a library. AC leg: shred a fictional source
memory and query its former neighborhood — a retrievable vector after the
clock is red. **Explainable recall law:** any recalled fact that enters an AI stage's reasoning is cited in
the reasoned record by id + version + timestamp — influence we cannot show is
influence we do not use. Citations are reference-form by this law's own
grammar, so they remain lawful when the cited content is shield-withheld from
a given viewer (W5-1/W6A-6): the influence is shown — to the eyes cleared to
see it; the reasoned record never becomes the shield's back door.

**6.6 The bitemporal law.** Proof-bearing and graph tables answer both questions
— *what was true at T* (valid time: PG18 `WITHOUT OVERLAPS` keys / `PERIOD` FKs
where applicable) and *what did the system know at T* (system time: append-only
rows, `recorded_at` / `superseded_by`; supersession, never destruction).
Reference design for the four-timestamp shape: Graphiti's edge model (RESEARCH
§S3). "What did the system know at 2:14 AM?" is always answerable, mechanically.
*Verified live on PG 18.4 (RESEARCH §S11 spike): temporal-constraint
violations surface as **exclusion-constraint errors (SQLSTATE 23P01)**, not
classic key violations — error handling and retry logic target that class;
the adjacent-parent-windows FK edge is a named Phase-1 schema-test case.*

**6.7 Isolation and clocks.** Per-institution isolation is §7.2's pooled-RLS
regime; every memory store above inherits it. **Retention classes, seeded**
(engineering form of Data-Gov §3; values finalized with counsel, clocks
enforced in schema from the first migration): report content — institution's
schedule, content crypto-shredded, hashes kept · reporter identity — life of
card + schedule · intake metadata (device loc/IP/EXIF) — **short clock, days**
· declared dependencies — until revoked or membership ends · memberships/
schedules — refreshed per adapter, superseded rows age out · delivery/notice
records — proof-log schedule · learned baselines — rolling, shifts logged,
condition-aggregates retained · eval cases — D-018's class · **`ai_runs`
(model id/version, prompt hash, input refs, outputs, confidence) — a
REGISTERED class with its own clock (cures BS-11; E10.2: no data class without
a clock — the run history is the system's most litigable archive and must not
become a forever-store; outputs carry person-referring claims and shred on
their referenced content's clock, the run *decision record* rides a bounded
audit schedule set with counsel)** · **door proofing evidence (W9-1 — the
third new-intake surface caught without a class; the last, per the D-037
registration law): the identity artifact itself is VERIFY-AND-DISCARD (never
stored past the proofing session; an ID image transits the crypto-shreddable
store only for the verification's duration); what is retained is the
proofing OUTCOME + the throttle key (handle + source), on a short seed clock
(days-scale, counsel-tunable); the answer's own retention rides F-006 face
4** — a graduate asking about a disability-criteria audience must never
leave their passport in our archive · **semantic embeddings — the §6.5
derived class, registered here per the D-037 law: lineage-bound, shield-
inheriting, dead on the source's effective clock (no derived row without
a clock)**. **THE MULTI-PERSON CONTENT LAW (cures X-15 — one byte-string naming three
people defeats per-person keys):** person-attributed content is stored as
per-person envelope SEGMENTS wherever separable; where a narrative is
inseparable (one report naming several people), a person's clock expiry
executes as **re-materialize the redacted residual** (that person's tokens
removed by the deterministic redaction pipeline, the residual re-sealed
with fresh commitments) **+ destroy the old blob's DEK** — selective
erasure by reconstruction, never by pretending a shared blob has parts;
**hold precedence:** a hold on ANY named person holds the blob whole, with
the other persons' expiries queued and sealed as waiting; the deletion
drill (E10.3) extends to exactly Sol's falsifiable trace — hold one
subject, expire the reporter, revoke the second subject, prove each
person's bytes present or gone correctly. Retention deletes
content and keeps proof (hash-preserving crypto-shredding through D-014's
payload-envelope law); **legal holds pause any clock** (D-014, two-person
power).

## 7 · The trust fabric

**7.1 Identity & roles.** SSO: SAML2 SP with MDQ + InCommon Sponsored-Partner
membership (sponsor letter at first pilot; ~$3,200 first year) + **REFEDS
entity/attribute categories** for attribute release + bilateral Entra/Okta
SAML/OIDC (evidence S4). **The assertion is bound to the tenant, and the SAML
library is a pinned evaluated dependency (cures SEC-2):** a multi-IdP SP must
verify that an assertion's issuing IdP entityID is the one **bound to the
tenant** (an assertion from IdP-A can never authenticate into tenant B), plus
full `Audience`/`Recipient`/`InResponseTo`/`NotOnOrAfter` + replay-cache
validation; the XSW/canonicalization-hardened library is named in the
dependency register from day one with negative oracle tests (XSW-forged and
cross-tenant assertions must fail) — SAML XML-signature-wrapping is a live
2025–26 class. `coordinator_relay` reports carry an **authenticated coordinator
identity** and an `attributed-by-coordinator` reporter_ref that is never
conflated with an authenticated-member tier (cures SEC-18). **The requested attribute bundle is minimal by name**
(cures RD4-6; E10.1 at the handshake): **`subject-id` (or `pairwise-id`
where the IdP releases only that) · `eduPersonPrincipalName` ·
eduPersonScopedAffiliation · mail · displayName` — release negotiations start
at the minimization floor, never negotiate down from a vendor default.
THE DURABLE-KEY LAW (cures FX-10 — the founder lane's catch: ePPN is
institutionally REASSIGNABLE per Shibboleth's own identifier guidance, and
a durable proof record keyed on a reassignable name will one day join a new
student to a former student's acknowledgements, appeals, and own-record
view):** every durable person-bound record — proof links, notice
acknowledgements, memberships, declared dependencies, own-record continuity
— keys on the **non-reassignable subject identifier**, tenant-scoped; ePPN
is display/compatibility only, never a durability key. An assertion
presenting a known ePPN with a NEW subject identifier is a **new person**
— never auto-joined to the prior record; recovery of a genuinely-same
person routes through the proofing path (F-006's machinery), recorded.
Bilateral Entra/Okta tenants must map an equivalent immutable claim (OID /
immutable `sub`) into the same slot at integration time — no tenant
activates without a declared non-reassignable key. Negative oracle tests:
reassignment (old name, new subject), rename (same subject, new name —
continuity preserved), duplicate-subject collision, and
missing-subject-id assertion (refused, visibly).
**Own-chain shield scoping** (CF-4): `shield_level: elevated` reports are
role-invisible to operators in the implicated chain; only the tenant's
designated shield officer resolves them. Every acting human maps to a **tenant
named-humans registry** entry (the per-campus analog of E16.1): approver,
safety contact, escalation owners — approvals and appeals resolve to these, by
construction. Roles: `member · reporter · coordinator · operator · approver ·
impact_owner · manager · campus_admin · libration_admin`, scoped by
zone/building where the graph says so. Nobody approves their own gated work.

**7.2 Tenancy.** Pooled Postgres with **RLS under the documented guardrails**
(evidence S6): `FORCE ROW LEVEL SECURITY` on every tenant table; app connects
as a non-owner role; no `SECURITY DEFINER` without an audit entry **that
re-asserts the caller's tenant (a definer function still runs as owner — the
guardrail is "re-assert + test," not merely "log")**. **The connection-pooler
leak is closed by construction (cures SEC-1):** because RDS Proxy pins on any
`SET`/`SET LOCAL`, the tenant context is set with `SET LOCAL` inside every
tenant transaction AND a **reset-on-checkin** discipline is proven, so a
backend session can never carry one tenant's GUC to the next client; the
oracle's cross-tenant probe runs **through the real pooler under multiplexing**
(a clean-connection probe would pass while the pooler leaks). **THE
AUTOCOMMIT PATH IS ABOLISHED (cures X-1 — the foreign lineage's first P0:
PostgreSQL makes `SET LOCAL` outside a transaction a warning no-op, so the
formerly-permitted autocommit read path was either context-less or
session-SET-plus-infallible-reset — neither is 'closed by construction'):
every tenant-scoped query, reads included, executes inside an explicit
transaction (`BEGIN; SET LOCAL app.tenant_id = …; …; COMMIT`), enforced by
the data-access layer by construction; the oracle asserts no autocommit
tenant-query path exists AND runs the cross-tenant probe on the
transaction-wrapped path through the real pooler; reset-on-checkin remains
defense-in-depth, never the load-bearing wall. A new AC-1 leg exercises an
RLS-through-pooler read inside the golden scenario.** Cross-tenant
privileged components are individually confined (cures SEC-9): the **sequencer
runs per-tenant with a tenant-scoped role** (no global-bypass identity), and
the **eval enclave enforces the same RLS/KEK as prod, per tenant**. The
per-institution KEK's honest coverage (SEC-10): it bounds **stolen-ciphertext
and tenant-exit crypto-shred**, NOT runtime app-role compromise (the pooled app
holds decrypt on every tenant's KEK by necessity) — runtime isolation is the
dedicated-DB tier, not the KEK, and the record says so rather than overclaiming. A **dedicated-DB tier** is held in
reserve as the HECVAT "single-tenant?" answer for regulated/flagship buyers —
with its **promotion triggers named (D-022.6/RD4-2, descended per the W3
audit): buyer demand · a compelled legal order scoped to one tenant ·
contractual RPO/RTO a pooled instance cannot meet · N-tenant scale where one
tenant's load endangers the rest.** And because pooled PITR is
instance-scoped, the restore story carries a **per-tenant logical recovery
path** (continuous per-tenant logical export or equivalent) rehearsed in the
§8.2 restore drill — a single-tenant data emergency must never force a
fleet-wide rollback or unrehearsed surgery.
On-prem is not offered (trend evidence + tiny team); revisit only on a real
RFP's hard requirement — that arrival is a fork, not a drift.

**7.3 Secrets & supply chain (E9.4 concrete).** KMS + Secrets Manager;
short-lived credentials; zero standing prod access (JIT elevation, logged,
expiring); per-campus CMMS credentials vaulted and access-logged; dependencies
pinned + hashed (uv/pnpm lockfiles), secret-scan and dependency audit in the
oracle; builds signed at the CI boundary. **The checkpoint-signing key — the
single most consequential credential in the trust story — is named in this
inventory (D-022.5, descended per the W3 audit): an E9.3-class two-person
credential with a rotation ceremony and NO break-glass path** — where
two-person control governs **custody, rotation, and export**; the runtime
signer is an automated service principal operating under those controls,
because a ≤5-minute anchor cadence cannot convene two humans per checkpoint
(cures W4-P3b: the words no longer claim a ceremony the cadence cannot keep;
its solo-phase custody mapping is SEC-6, the founder's — D-030).

**7.4 The threat model — §18's stub, seeded** (each entry lands with its
control now and its test/drill at build):

| Threat | Structural control | Test/drill |
|---|---|---|
| Hostile reporter (fabricated/poisoned reports) | Epistemic types — reports are signals; corroboration before reach (E6.2); recall-biased 911 screen tolerates false deflection; content-keyed throttles | Adversarial report suite in evals (E9.1: abuse cases are test cases) |
| Prompt injection via report content | U-steps are tool-less, typed-output, decision-plane-gated (E5.2); injected instructions can only ever become *claims* | Injection corpus in the eval suite; red-team cadence |
| Notification-channel hijack | Approval invariant's three locks; caps; kill switch; sender-identity custody (10DLC brand, DKIM keys) in vault | Kill-switch + cap drills; sender-auth audit |
| Compromised insider | Least privilege; person-data access logged (E10.2); approvals attributable; proof log binds against us too | Access-log review cadence; anomaly alerts |
| State-level coordinated deception | Corroboration policy across independent signals; discernment before action; serious-event mode hands the loop to humans | Tabletop drill with synthetic campaign |
| Model supply chain | Pinned model versions (E7.3); eval gate + shadow on upgrades; no silent vendor-default drift | Eval regression on every model change |
| Data exfiltration | Minimization (we hold little); RLS; egress controls; content crypto-shredding | Exit/deletion drill (E5.8/E10.3) |
| Founder-account compromise (solo phase) | Hardware-key MFA everywhere; break-glass logged with 48h review (E12.4); witness trail | Credential-rotation drill |
| **Authorized campus insider misusing lawful access** (a dean fishing the disability roster; a supervisor enumerating declared dependencies) | Purpose-bound audience views: aggregates + k-thresholded samples outside live approvals; no recipient-list export; dependency flags role-scoped by the graph release; §5.5 anti-locating guard | Preview-volume anomaly alerting; access-log review cadence |
| **Employer-as-surveillance-actor** (the paying institution mining worker timing) | §5.4's structural restraint: aggregate-only performance surfaces; cross-card worker roll-ups are a missing capability; individual records only via ratified policy flags | Export-content audit in the oracle (no worker roll-ups representable) |
| **Malicious media uploads** (malware, embedded GPS, disturbing or unlawful content, incl. from `unverified`-tier reporters) | §5.0's media law: scan-on-ingest quarantine, type/size allowlists, EXIF strip-and-sequester, typed-vision-input-only model rule; counsel item 12 (CSAM duties) | AV corpus test at build; operator-exposure protocol in the pilot runbook |
| **Appeal-channel abuse** (scripted appeal floods aimed at the named-humans registry; harassment-by-appeal against a specific operator) | §5.7's B-20 throttle: content-and-identity rate limit that collapses a burst to one reviewable item without denying the standing right; appeals route through the registry, never to a person directly addressable by the abuser | Appeal-flood drill in the eval abuse suite (row added per the W3 audit — §5.7 asserted this row existed before it did) |
| **Departed-member-door impersonation** (identity-proofing as a departed member to extract coverage answers — a protected-status oracle; probing recycled handles for audience membership) | §5.7's door law (row added per W8A-3): recycled-handle-alone never suffices for sensitive-audience answers (documented-identity/MFA required); uniform proofing-failure shape (no enumeration); named-human answerer; B-20 throttle keyed on the proofed identity; access-logged | Impersonation + enumeration cases in the eval abuse suite; door drill in the pilot runbook |

**7.5 The cliff/tier crossings — named, with their gates.**

| Crossing | Tier | The gate it demands |
|---|---|---|
| Now → all work on synthetic campus | T0/T1 | Oracle green; fictional-data lint law |
| First real institutional config (a real campus's graph) | T2 | The graph is a vulnerability map: encryption, access controls, confidentiality terms live first; graph release ceremony on |
| First real person-data (rosters/memberships) | T2→T3 | §10 machinery ON before ingest: retention clocks, access logging, PII-in-prompt lint, DPA signed; counsel items 1–2 and 7 closed |
| First real campus, shadow (E12.2) | T3 ceremony | Shadow mode: real reports read-only beside the campus's process, zero sends; HECVAT + VPAT delivered; handoff channel configured (activation constraint); counsel items 3–5 **and 12 (real user media first arrives here)** closed; **E16.7 external-witness seat vested if F-003 rules shadow = first production deployment** |
| First paying institution (likely pilot signature) | E16.7 tripwire | **Executor for `1_Truth/` named** (will or letter of instruction) — a trigger passed unvested is a witness P0 |
| First real send | T3 (cliff 1) | Per-case named-human approval (by design at R0); caps armed + kill switch drilled; Clery-distinctness review done; delivery-state measurement live; **E16.7 external-witness seat vested no later than here, whichever way F-003 rules** |
| Perception build | Founder gate | Wedge-proof judged by the founder (Goal §9); conditions-only telemetry law **amended per H-6 (the horizon's P0): the gate's test is CAPABILITY, not schema — a model can watch people without a person field. Before any condition-derived modality, feature, embedding, or learned normal enters durable memory: adversarial prohibited-inference probes (identity, membership, attribute, linkage) must fail above the ratified baseline; representations carry purpose/modality/derivation/prohibited-inference labels through every copy and export; extraction happens at the edge where possible with raw streams deleted before central transfer; a representation that makes prohibited inference materially possible cannot enter merely because its declared purpose is a condition**; Judge-Agent charter written before any person-judging feature (§18) |

## 8 · Reliability — 2:14 AM behavior

**8.1 SLO proposals** (derived from the promises, E13.1 — **proposed values for
the founder to ratify into §18**, measured from day one, tuned on evidence):
time-to-understand (report → structured card or raw-triage handoff) p95 ≤ 60s,
degraded path ≤ 5s to raw · time-to-owner (card → acknowledged owner) p95 ≤ 15
min in business hours, after-hours per campus policy · time-to-guidance:
campus-SLA-clocked with the floor — approval past SLA escalates visibly, always
· stale-notice rate target 0 with page on breach · unreached-high-need
escalation ≤ 10 min from final channel failure (per-channel timeouts are §18
values, ratified with these; during a provider-level failure cluster the
§5.6a damper lawfully holds per-recipient clocks — the SLO then measures from
cluster resolution, so damper and SLO never contradict, cures W4A-4) · proof-log anchor freshness **≤ 5 min** (D-014:
anchor cadence is the RPO). **Page on harm-risk, never on CPU** (E13.2): active stale guidance,
unacknowledged critical card, channel-failure cluster, kill-switch state,
anchor-job failure, **a held `harm_correction` (W14-1), intake queue-age
past seed (W14-2), `handoff_unconfirmed` past seed (TCR-2)**.

**8.2 Failure design.** The §5.8 degradation table is the canonical ladder;
every recovery replays queued work idempotently **up to the provider hop** —
idempotency keys govern everything inside our boundary, and the provider
boundary itself (at-least-once, no idempotency tokens) is governed by §5.6's
duplicates-over-drops law with `outcome_ambiguous` reconciliation (E5.4's
duplicate-send harm mitigated at the outbox, honestly bounded at the wire). Backup/restore:
RDS PITR + cross-region copies; restore drill on the §18 cadence (an untested
backup is not a backup, E11.2). Worst-night drills: surge (synthetic-campus
load), model-down, channel-down, serious-event transition.

**8.3 Observability.** OTel end-to-end with `card_id`/`ai_run_id` correlation;
the AI dashboard reads `ai_runs` (confidence trends, abstention rates, eval
drift vs baseline — E7.6); Langfuse self-host optional as the trace viewer.
Dashboards speak the covenant's numbers (§8.1), not vanity metrics.

**8.4 On-call honesty.** Pilot phase: business-hours human response, automated
degradation + status page always, and the campus's own manual path named in
the runbook — **the 2:14 AM promise is safe degradation and honest visibility,
never a pretended NOC.** The support commitment in the pilot MSA says exactly
this (E13.5's truth-first, applied to ourselves).

## 9 · Deployment, integration topology, and the graph pipeline

**9.1 Topology.** One AWS region (D-007), multi-AZ; spine API + workers
(Python) as containerized services; console/member surfaces as static assets
behind the API; RDS PG18 multi-AZ + RDS Proxy; S3 (content store ·
Object-Lock checkpoint bucket); OpenTofu for everything. Environments: dev →
synthetic (the permanent fixture campus) → staging → prod; **fictional data
only below prod** (oracle-enforced lint, demo law graduated). **The isolation
boundary is the AWS account** (cures RD3-1): one account per rung under one
Organization, SCPs pinning the guardrails — CI roles cannot reach the prod
account except through the deploy role; Object-Lock bucket administration
deny-by-default — so E9.4's zero-standing-access and E8.5's
no-prod-credentials-in-agent-cages are structural, not hygiene. **CI
authenticates via OIDC federation only** (RD3-2): GitHub Actions → AWS with
zero long-lived cloud keys anywhere.

**9.2 Adapters.** Every foreign system is a typed projection owner:
CMMS adapters (AiM · Asset Essentials · WebTMA · ServiceNow — reference pair
first per the locked strategy posture, built in pilot-#1's order), SIS/identity
adapters (Ethos pub/sub-polling · Canvas via institution-issued developer
keys **scoped to minimal read scopes**, NRPS the named fallback where REST
keys are refused (RD4-9) · batch SFTP normalizer), reach
providers (SMS/email/push/voice), the safety-handoff channel. Adapters are
non-spine (E20.6: regenerable), their *contracts* are spine. Each adapter
declares: auth custody, sync mode (push/poll + cadence), field map, failure
states — all per-campus configuration in the graph release.

**9.3 The decision-graph compilation pipeline (S12).** `ingest → draft →
ratify → release → watch`: (1) **Ingest** campus documents (org charts, SLAs,
space/asset inventories, shop assignments, ADA transition plans) through
extraction runs — every extracted node/edge carries provenance (document, page,
run id); (2) **Draft** graph assembled against the reference campus ontology
(graduated from the demo's fixture shapes); (3) **Ratify**: campus + Libration
humans review and sign per section — every accepted element records its
ratifier; unratified extraction never routes anything; (3b) **Floor
validation, release-blocking** (cures S2-8): the compiled configuration is
checked against the E5.3 floors and the protection floor at ratification time
— a floor-violating policy **fails the release closed**, at compile time,
never discovered at send time; (4) **Release**:
immutable version; cards record the release they used; (5) **Watch**: source-
document drift → diff proposal → re-ratify. **Onboarding cost is a first-class
metric from pilot #1** (hours-per-campus, trending down — Business §6's
stop-rule made measurable). Baselines (learned normals) ride the same
release/versioning machinery from week one (Goal-aligned; D-002 schema).

## The model router (card-6 lock; builds 1–3, 2026-08-09)

`understand/router.py` carries the PROVIDERS registry — **code on
purpose: it is the egress allowlist** (as a DB row, one UPDATE could
redirect member-derived prompts anywhere with every pii guard green).
Three destinations: anthropic · moonshot (T0-fictional probes +
fallback only — the trains-on-inputs covenant note rides the row; the
fallback tension is the founder's open flag) · fireworks (the
campus-signable route). `build_call` reads each provider's own key env
at build time (stripped, never logged; loopback-only host overrides for
witnesses). Per-step routing + prices are founder-ratified ROWS (the
next slice); budgets stay canon-quoted in pipeline.py; fallback is
ADMIT-time only and rides the health slice.


## QG-1 dated correction — 2026-10-02, candidate implementation not landed

Ruling213 closes console data reads; the exact bootstrap/control interpretation is PRESUMED PR-218, accepted by the complete QG plan recheck. Source checkpoint9af00f68464b22a6a066f31b8e5426199b9acdbc guards queue, card evidence, send posture and card notices with incumbent require_operator before protected handler data connections. An active local witnessed operator is required; existing tenant/reader, shielding, validation, flat-miss and authenticated response behavior remain obligations. This is authentication, not a new role/zone clearance.

Exactly four authentication-bootstrap/control pairs remain sessionless: POST /api/console/session/login; POST /api/console/session/logout; GET /api/console/session/oidc/start; GET /api/console/session/oidc/callback. They grant no console data access; whoami remains guarded. No prefix or fifth data exemption follows. The accepted static inventory is51 decorators (20GET/31POST), including18 data/identity GET declarations; this is not a measured runtime resolved-route count.

ConsoleShell mounts Storm and ThisSeat under SessionRead and CaseRoom under witnessed identity plus card context. Loading/out/error leaves protected children unmounted; sign-in remains outside. Observed identity/card loss or change retires contexts; equal-identity DOM/draft semantics and explicit human ceremonies remain. Server authentication is authoritative per request. This dated correction supersedes old open-read claims while preserving their history.

Continuous expiry observation, copied-token revocation, in-flight cancellation, general overlapping-refresh repair and wider operator role/zone authority are not established; AUTH-R1/INS-1 and SEC-7 retain their follow-ons. The outer SessionRead rail witness alone does not prove retirement through the private ThisSeat wrapper on internally observed shell change; independent production-composition review remains.

The existing DRAFT, not locked mark seats no words. Ordinary/bypass/design review, complete named E* sabotage reach, two stale journey bindings/physical act1, actual full oracle/CI/clone and two final independent landing checks remain owed. Map regeneration/drift is outstanding under the held-source read boundary, without a manual substitute. Exact evidence: evidence/doors/qg-1/ORDINARY-RECORDS.md.
