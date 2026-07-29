# EXAM 1 — INDEPENDENT RE-EXAMINATION

**Examiner:** Codex GPT-5.6 Sol  
**Date:** 2026-07-28  
**Scope:** The complete package named by `ORIENTATION.md`; report-only, fictional-data-only  
**Verdict basis:** Independent mechanics derivation before reading the committed challenge verdicts, followed by a full diff against the record

## Executive finding

I do **not** concur with the package's terminal conclusion that zero material non-founder defects remain, and I would **not open Build Phase 1 on the strength of the one remaining ceremony**. The core product judgment is unusually strong and much of the architecture withstands. But seven P0 foundation defects and ten P1 build blockers remain in the text as delivered. Three are direct contradictions between mechanisms that are each claimed as cures; several reopen named cures the record marked closed. The most immediate failure is mechanical, not philosophical: the allowed autocommit RLS path cannot establish its tenant with `SET LOCAL`. The deepest failures are temporal or compositional: retroactive shielding does not retroactively shield copies already made; an approval cannot simultaneously bind an exact recipient set and ride additions; and a per-person shred key cannot selectively erase one person from a multi-person blob.

The package has earned “promising, disciplined, and worth repairing.” It has not earned “foundation closed” or “buildable as-is.”

## Examination method and blind diff

I obeyed the prescribed read order: `GROUNDWORK.md` §0–§7b, then all of `ARCHITECTURE.md`, then the remaining groundwork record, decisions, forks, research, Vision, Engineering constitution, and package metadata. Before opening the crucible verdict ledger, I fixed a blind mechanics verdict around six questions:

1. Can an untrusted report cause a person-touching action without an explicit truth transition?
2. Can a named human be proven to have approved the bytes and people actually reached?
3. Do privacy and shield labels survive time, derivation, copying, restore, and deletion?
4. Is every state transition executable and every external side effect bound atomically to proof?
5. Does the proof design prevent the company from presenting inconsistent histories?
6. Are “done,” “verified live,” and “only one act remains” reproducible from this package?

The subsequent record diff produced three classes:

- **Independent convergence:** I independently chose the Postgres-centered spine, SDK-thin model layer, typed projections, deterministic criteria engine, named-human notice approval, honest delivery states, and a staged rollout. These withstand below.
- **Incomplete cures:** X-1 reopens SEC-1; X-2 reopens W5-1; X-3 reopens SEC-3/B-5; X-12 reopens S1-1; X-14 reopens B-15; X-15 reopens S3-3. In each case the committed cure addresses one horn but its own composition creates or leaves another.
- **Blind additions:** X-4 through X-11, X-13, and X-16 through X-18 were not dispositioned by the terminal record in their present form.

The fact that fifteen wave records exist withstands. Their conclusion that the mechanics were materially green does not.

## Coverage ledgers

These ledgers make the examination's total scope explicit. `WITHSTOOD` means the committed verdict is supportable at pre-code resolution. `QUALIFIED` means the core decision survives but a stated property, cure, or readiness claim does not. `REOPENED` means a material finding changes the committed verdict. `UNPROVEN` is an evidence disposition, not an assertion that the claim is false.

### Mechanics §5.0–§5.9

| Mechanics section | Disposition | Independent reason |
|---|---|---|
| §5.0 Intake | **QUALIFIED** | Typed normalization, media boundary, pre-route operator hiding, and queue honesty withstand. Retro-elevation does not propagate to pre-route copies (X-2). |
| §5.1 Understand | **QUALIFIED** | The no-tool structured U-DAG and emergency floor withstand. First-failure degradation misses its SLO (X-12), and high-confidence claims lack a complete epistemic promotion (X-4). |
| §5.2 Route | **WITHSTOOD** | Deterministic graph-release routing, rule-path evidence, explicit exceptions, human override, and owner clocks are buildable. |
| §5.3 Work order | **QUALIFIED** | Typed CMMS projection, conflict authority, reporter-redacted view, sync degradation, and manual fallback withstand. Search/create is not idempotency enforcement (X-14). |
| §5.4 Assign/verify | **QUALIFIED** | Person-served verification classes and `closed_unverified` are correct. The universal approved-send assertion collides with the emergency handoff (X-17). |
| §5.5 Impact | **QUALIFIED** | The criteria engine and living-audience narrowing controls withstand. Declared dependency danger has no emergency edge (X-6), and additions collide with exact-set approval (X-3). |
| §5.6 Notify | **REOPENED** | Static-set approval and delivery honesty withstand; standing-addition approval is contradictory (X-3), truth type is unchecked (X-4), and ordinary ambiguous deliveries can wait forever (X-13). |
| §5.7 Prove | **REOPENED** | Content commitments, canonicalization, Merkle inclusion, and declared restore gaps withstand. Anti-equivocation (X-5), atomic proof staging (X-9), terminal finalization (X-11), selective shred (X-15), taxonomy closure (X-16), and holder reissue (X-18) do not. |
| §5.8 Emergency/degraded/shadow | **QUALIFIED** | The base emergency and shadow human-relay designs withstand. Declared-dependency activation and first-failure degradation do not (X-6, X-12); the live handoff send class lacks approval semantics (X-17). |
| §5.9 State machine | **REOPENED** | Most happy/merge/reopen guards compose. `stale_escalated` is a dead-end-as-written (X-10), and non-happy terminals lack proof-finalization guards (X-11). |

### Acceptance criteria AC-1–AC-16

Because this is pre-code, no AC has executed. The verdict below concerns whether each criterion is sufficient and non-gameable as written.

| AC | Disposition | Examination |
|---|---|---|
| AC-1 end-to-end resolved path | **QUALIFIED** | The pinned golden scenario closes earlier gameability, but it does not require an explicit corroboration/ratification transition per outbound claim, domain/event atomicity, or an RLS-through-pooler leg (X-1, X-4, X-9). |
| AC-2 no unapproved send | **REOPENED** | Strong for ordinary notices, but additions create an exact-set exception and the automatic safety handoff has no approval class (X-3, X-17). |
| AC-3 honest delivery states | **WITHSTOOD** | Per-channel bite tests directly exercise the stated property; the evidence ceilings are specific. |
| AC-4 emergency redirect/hold | **QUALIFIED** | Sufficient for U1/tripwire emergencies; it omits danger discovered later through a declared dependency (X-6). |
| AC-5 ≤5s model-down | **REOPENED** | Gameable by pre-opening the breaker; it does not time the first hung request from a healthy state (X-12). |
| AC-6 first golden set | **QUALIFIED** | Right gate and eval source, but case counts and per-step/gate floors remain absent and explicitly commissioned elsewhere. |
| AC-7 accessibility | **QUALIFIED** | Axe/readability/degraded-profile mix is sound; manual audit depth, assistive-technology matrix, and quantitative budgets still need the external floor. |
| AC-8 full oracle/floors/PII | **REOPENED** | Assert-as-executed fixes the empty-oracle hole, but the six listed GATE_CHECKS omit tenant isolation and the outbound epistemic-type invariant (X-1, X-4). |
| AC-9 bitemporal question | **WITHSTOOD** | Directly tests the core as-known-at-T promise, including the named PG18 edge case. |
| AC-10 crash replay | **QUALIFIED** | Good delivery fan-out test, but not a general crash matrix over domain mutation ↔ proof staging; ambiguity can also hold forever (X-9, X-13). |
| AC-11 property suites | **QUALIFIED** | Correct technique and target; generator breadth, seed count, shrinking/replay policy, and property-class floor remain unset. |
| AC-12 sealed-store physics | **REOPENED** | Withheld-card and substituted-blob tests are strong. It cannot prove anti-equivocation, selective multi-person shred, or the unspecified atomic write boundary; perf environment is also unset (X-5, X-9, X-15). |
| AC-13 unwarned/departed person | **WITHSTOOD** | Exercises unanchored standing, non-SSO proofing, recycled-handle refusal, uniform failure shape, and honest `record-expired`. |
| AC-14 model-free floor/recompute | **QUALIFIED** | Strong base floor and narrowing test; it omits late dependency danger and the first closed-breaker outage (X-6, X-12). |
| AC-15 worst-night composition | **REOPENED as readiness evidence** | It is the right style of convergent test but explicitly has not run, has no external chaos-iteration floor, and omits several counterexamples here. It cannot support “foundation closed” before execution (X-8). |
| AC-16 reporter shield | **REOPENED** | Surface coverage is broad, but it never forces a pre-route AI/human copy to be relabeled after route-time elevation (X-2). |

### Decisions D-001–D-049

| Decision | Disposition | Independent examination |
|---|---|---|
| D-001 streams | **WITHSTOOD** | The added surface, data, graph, and factory streams are necessary and present. |
| D-002 Postgres memory | **WITHSTOOD** | One typed relational spine is the right default; see W-2. |
| D-003 Python/TypeScript | **WITHSTOOD** | The seam matches the workload and remains reversible; see W-3. |
| D-004 SDK-thin runtime | **WITHSTOOD** | Fixed U-DAG + card machine does not justify a second orchestrator; see W-3/W-4. |
| D-005 evals from proof | **QUALIFIED** | Replay and adjudicated outcomes are sound; quantitative floors and proof completeness remain unresolved. |
| D-006 proof-log base | **REOPENED** | Tamper evidence survives; “binds against company” does not without anti-equivocation (X-5). |
| D-007 AWS/RDS/OpenTofu | **QUALIFIED** | Platform/IaC verdict survives; its RDS Proxy tenancy composition does not (X-1). |
| D-008 surfaces | **WITHSTOOD** | Vite console, in-app web anchor, later Capacitor push, and accessibility law fit the phase plan. |
| D-009 monorepo/oracle | **QUALIFIED** | Repo and first-commit strategy withstand; material oracle floors/checks remain pending (X-8; AC ledger). |
| D-010 integration doctrine | **QUALIFIED** | Projection ownership withstands; CMMS create idempotency does not (X-14). |
| D-011 reach doctrine | **QUALIFIED** | Honest states and deterministic audience withstand; set approval and ambiguity do not (X-3, X-13). |
| D-012 trust fabric | **REOPENED** | Named humans and crossings withstand; the permitted RLS autocommit path is invalid (X-1). |
| D-013 reliability | **REOPENED** | Degradation posture is good; ≤5s first-failure and bounded ordinary delivery do not hold (X-12, X-13). |
| D-014 sealed-store physics | **QUALIFIED** | Chain/Merkle/restore/envelope shape survives; atomicity and selective deletion are underspecified (X-9, X-15). |
| D-015 person-data/model flow | **WITHSTOOD** | The ruled raw-text minimum is explicit, bounded, and paired with a live Phase-2 redaction evaluation. |
| D-016 build path | **REOPENED** | Phase ordering survives; readiness/opening claims do not (X-8). |
| D-017 graph compilation | **WITHSTOOD** | Ingest/draft/two-side ratify/floor-check/release/watch is sound and measurable. |
| D-018 eval-data cure | **QUALIFIED** | Fictional, adjudicated, source-traceable cases are correct; numeric floors are still missing. |
| D-019 sweep corrections | **QUALIFIED** | Many small corrections landed; the RLS and send-class surfaces remain incomplete (X-1, X-17). |
| D-020 cure round 2 | **QUALIFIED** | Historical cures are visible, but later canonical mechanics still contain X-10/X-11/X-16. |
| D-021 terminal verifier | **QUALIFIED** | Its local residuals were addressed; it did not establish the package-wide terminal claim. |
| D-022 sealed-store hardening | **REOPENED in part** | Content binding/canonicalization withstand; split-view and shared-blob shred remain (X-5, X-15). |
| D-023 membership class | **WITHSTOOD** | Graph-scoped ingestion, short mirror life, durable ref snapshots, and demand-pulled adapters are coherent. |
| D-024 wave-1 cures | **QUALIFIED** | Most evidence/posture corrections withstand; no wave record can substitute for the final mechanics counterexamples. |
| D-025 evidence cures | **WITHSTOOD** | Wrong figures and a false quote are corrected without deleting history. |
| D-026 emergency/narrower cures | **QUALIFIED** | Base emergency floor and removal guard withstand; late dependency trigger and set-binding composition do not (X-3, X-6). |
| D-027 state-machine cure | **REOPENED** | Canonical assembly exists, but contains the stale dead-end and terminal-proof gap (X-10, X-11). |
| D-028 ledger/build cures | **QUALIFIED** | It honestly identified BP-9 and oracle work; those still contradict “only one act” (X-8). |
| D-029 security cures | **REOPENED** | SEC-1 and SEC-3 are not closed under autocommit and audience additions (X-1, X-3). |
| D-030 human/governance work | **REOPENED as completion** | The workstream is well chosen; its load equation and named capacity inputs remain blank (X-8). |
| D-031 composition/propagation | **QUALIFIED** | It materially improved clocks/restore/approval, but the approval and proof compositions remain incomplete. |
| D-032 wave-4 seams | **QUALIFIED** | Artifact-bound witness and restore retention reconciliation withstand narrowly; global proof atomicity remains (X-9). |
| D-033 wave-5 shield cure | **REOPENED** | Copy stamping is necessary but misses copies made before retro-elevation (X-2). |
| D-034 wave-6 vow/clocks | **QUALIFIED** | Named clocks and holder duties are substantially stronger; export-holder reach is not representable (X-18). |
| D-035 wave-7/one-artifact | **WITHSTOOD** | One-artifact and explicit-expiry disciplines are valuable and applied in the package. |
| D-036 wave-8 ceremony | **QUALIFIED** | Exit carve-outs and residual anchoring are thoughtful; they inherit X-5/X-9/X-15. |
| D-037 wave-9/registration | **WITHSTOOD** | Door proofing data is registered with minimization and a clock; the new-intake law is sound. |
| D-038 record repair | **WITHSTOOD** | The record owns false counts and missing literals instead of rewriting history. |
| D-039 generated verification | **WITHSTOOD as discipline** | Asserted anchors and generated checks are the correct law; D-049 simply lacks exportable evidence for a foreign examiner. |
| D-040 metric-based streaks | **WITHSTOOD** | Replacing flattering hard-coded streaks with named metrics is correct record practice. |
| D-041 confession/quiet hours | **WITHSTOOD** | Harm correction properly outranks quiet-hours comfort. |
| D-042 clocked waiting intervals | **QUALIFIED** | Many quiet-veto seams close; ordinary provider ambiguity remains unbounded (X-13). |
| D-043 convergence | **REOPENED/FALSIFIED** | Fifteen-wave existence withstands; zero material residuals does not. |
| D-044 terminal cold read | **QUALIFIED/FALSIFIED in conclusion** | Its two concrete catches were valuable; “buildable as-is” is contradicted by X-1–X-17. |
| D-045 terminal gate | **FALSIFIED** | The gate did not sample the counterexamples in this report. |
| D-046 founder rulings | **QUALIFIED** | Most rulings are explicit; F-005 lacks valid classification/descent, and directed floors were not completed (X-7, X-8). |
| D-047 seating prep | **QUALIFIED** | Field-list descent is present and faithful; the capacity artifact remains a skeleton. |
| D-048 final four/outside check | **QUALIFIED** | Rulings are recorded; capacity remained incomplete and the outside check is narrative evidence in this export (X-8, X-20). |
| D-049 remote/build opening | **REOPENED/UNPROVEN** | “Only act” is false and remote verification cannot be reproduced here (X-8, X-19). |

### Cure-status diff

| Committed cure | Independent result |
|---|---|
| SEC-1: `SET LOCAL` + reset + real-pooler probe | **REOPENED by X-1:** no-transaction autocommit makes `SET LOCAL` ineffective; session context reintroduces reset dependence. |
| W5-1: highest-shield stamp on copies | **REOPENED by X-2:** stamp time precedes route-time retro-elevation. |
| SEC-3/B-5: exact-set digest + standing audience envelope | **REOPENED by X-3:** one token cannot authorize both the old exact set and a changed set. |
| S1-1: fast-fail breaker for ≤5s degraded path | **REOPENED by X-12:** first hung request can hit the 30s hard timeout. |
| B-15: CMMS boundary idempotency | **REOPENED by X-14:** concurrent search/create remains non-atomic. |
| S3-3/RD1-3: person-keyed refs and DEKs | **REOPENED by X-15:** the reference/key boundary does not decompose multi-person bytes. |
| BP-1: shadow zero-send vs emergency | **WITHSTOOD:** structural machine-send hold plus mandatory human relay is coherent. |
| S3-6/BP-6: verification and ride-back governance | **WITHSTOOD:** verification classes, governed sends, and honest unverified closure are well specified. |
| B-2: removals never auto-apply | **WITHSTOOD:** narrowing is human-gated and freezes under degraded freshness. |
| B-3/B-8: obligation-preserving merge/reopen | **WITHSTOOD:** live obligations transfer and correction can reopen terminal cards, subject to X-11's proof-finalization gap. |
| B-9/W3-3/W4-2: restore, gap, retention reconciliation | **WITHSTOOD narrowly:** gaps and reconstructed facts are distinguished and shred/hold parity is required. |
| W14-1/W14-2: quiet-veto clocks | **WITHSTOOD broadly:** named clocks and pages cover most waiting surfaces; X-10 and X-13 are the residual exceptions. |

## Findings

### X-1 — P0 — The documented autocommit RLS path cannot establish tenant context

**Claim.** `ARCHITECTURE.md:1297-1310` says the pooled-RLS leak is “closed by construction”: tenant context is set with `SET LOCAL` in every tenant transaction, while an “autocommit / no-explicit-transaction read path” is expressly allowed and “only reset-on-checkin stands between tenants.”

**Evidence.** PostgreSQL 18 states that `SET LOCAL` outside a transaction block emits a warning and otherwise has no effect. The same section says its effect lasts only to the end of the current transaction. See the official [PostgreSQL 18 `SET` documentation](https://www.postgresql.org/docs/18/sql-set.html). AWS also documents that PostgreSQL `SET` operations affect RDS Proxy pinning and multiplexing; this is not a generic clean-session abstraction. See [AWS RDS Proxy pinning behavior](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/rds-proxy-pinning.html).

The specification therefore has an exhaustive bad pair:

- If the autocommit path really uses `SET LOCAL`, it establishes no tenant context. A default-deny RLS policy returns no rows or errors, so the path is unavailable exactly where the spec says it exists.
- If it instead uses session `SET` so the query works, the safety property depends on an infallible reset discipline rather than being “closed by construction”; a missed reset can carry tenant A into tenant B, and the proxy's pinning behavior changes the capacity model.

The real-pooler probe is valuable, but a test cannot make an internally impossible permitted path safe. AC-1..16 also contains no named acceptance criterion requiring every application query to execute inside a tenant transaction; AC-8's generic floor list is not a substitute.

**Falsifiable consequence.** Start one application connection through the real RDS Proxy, do not issue `BEGIN`, run `SET LOCAL app.tenant_id = 'tenant_a'`, and then query a FORCE-RLS tenant table. The query will not run with `tenant_a` context. Replace it with session `SET`, omit one reset during injected worker cancellation, and the next checkout can be tested for tenant-context carryover. Either horn falsifies “closed by construction.” A campus report can become invisible to its owner, or a cross-tenant disclosure becomes possible.

### X-2 — P0 — Retro-elevation does not propagate to AI and human copies made before routing

**Claim.** `ARCHITECTURE.md:101-154` claims that the shield covers copies, including `ai_runs`: every copy-producing step stamps its output with the highest shield level of its inputs. Retro-elevation happens only when routing resolves an own-chain owner and the report is person-implicating.

**Evidence.** The stage order defeats the cure. Intake gives the report `default` or `elevated`; when ownership is unknown it is default-shielded from operators, not necessarily labeled `elevated`. U1–U8 then run before Route (`ARCHITECTURE.md:223-272`). Their `ai_runs` outputs and any human copy created in that interval therefore stamp the input's then-current **default** shield. Only afterward does routing resolve the own-chain predicate and retro-elevate the report. There is no rule, event, database cascade, dependency walk, or acceptance leg that raises the shield on already-materialized descendants when the source changes from default to elevated. AC-16 tests post-route visibility but does not require a pre-route derivative to be relabeled.

This is a temporal aliasing defect: “highest shield of inputs at copy time” is not equivalent to “current shield of every ancestor at read time.”

**Falsifiable consequence.** Submit a fictional person-implicating report from `reporter@example.edu` whose eventual owner is in the reporter's own chain. Let U1/U4/U5/U7 complete while the report is default, then route and retro-elevate it. Query `ai_runs` and any pre-route operator-authored derived field as an implicated-chain operator. Under the specified stamp-on-copy rule those rows remain default and may render, disclosing accusation-bearing paraphrases despite the claimed shield.

### X-3 — P0 — Exact-set approval and standing approval for additions are mutually unsatisfiable

**Claim.** `ARCHITECTURE.md:497-562` says the approval hash proves a named human approved “these specific people,” binds the exact `impact.assessed` snapshot digest, rejects a one-identity swap, and is rechecked as `approval.rendering_hash == notice.current_render_hash`. Yet `ARCHITECTURE.md:419-447` and `615-628` say membership additions within bands automatically ride the standing approval and receive the current notice.

**Evidence.** An addition changes the enumerated recipient set, the membership-as-of digest, the audience count, and therefore the canonical rendering artifact/current rendering hash. The original ApprovalToken cannot verify against that changed set and changed artifact. The text attempts to bind both a specific historical set and a criteria-shaped future envelope under one token, but these are different authorization semantics.

There are only two implementations:

- Recheck the exact snapshot and rendering hash as specified: every addition invalidates the token, so additions cannot ride standing approval.
- Let an addition ride without a new token: the send goes to a person the approving human did not specifically approve, and the “one-identity swap must fail” property is false.

Magnitude, provenance, and cap checks limit the second horn's blast radius; they do not transform it into exact-set human approval.

**Falsifiable consequence.** Approve a fictional notice for 20 `example.edu` members. Add one fresh, provenance-valid member under every tolerance band without changing content or criteria. Attempt dispatch. A conforming exact-set/hash worker must reject it; a conforming standing-approval worker must send it. No execution can pass both specified assertions. This is a direct breach of the “named human always in the loop” foundation for the newly added recipient.

### X-4 — P0 — The truth-before-action law has no complete mechanical transition

**Claim.** `3_Engineering.md:228-232` requires explicit, logged epistemic transitions and says outbound guidance requires corroborated-or-better. `ARCHITECTURE.md:225-230` correctly labels all U-step outputs as claims until corroborated or ratified, and the hostile-reporter threat row (`ARCHITECTURE.md:1349`) claims “corroboration before reach.”

**Evidence.** The end-to-end mechanics do not define:

- a corroboration policy by issue/claim class;
- an event or schema transition from each guidance-bearing claim to `corroborated` or `ratified`;
- a rule that a notice approval atomically ratifies each factual assertion it carries; or
- a worker check rejecting guidance whose supporting assertions remain `claim`.

Only the degraded `triage_review → triaged` path explicitly says an operator completes/ratifies claims (`ARCHITECTURE.md:1138-1139`). A high-confidence U-path can go directly to `triaged`, route, form a work order and impact hypothesis, compose a notice, and obtain a notice-level approval. The approval schema binds a rendering and audience; it does not record the epistemic type of every outbound assertion. Human approval is not automatically claim corroboration unless the machine says what fact was owned and records that transition.

**Falsifiable consequence.** Submit a single hostile fictional report from `attacker@example.edu` saying that an accessible entrance is unsafe, with no independent sensor, campus record, second report, or human fact finding. Make U1–U8 high-confidence. The written machine permits the card to reach an approved and dispatched notice while all source assertions remain typed `claim`. If the worker sends, E6.2 is breached; if it blocks, the missing transition and operator task deadlock the documented happy path.

### X-5 — P0 — The proof log is tamper-evident but does not bind against company equivocation

**Claim.** The package repeatedly says the proof log binds against everyone, including the company (`ORIENTATION.md:23-24`, `ARCHITECTURE.md:50`, `3_Engineering.md:1389`). The mechanism is per-tenant hash chains, company-controlled checkpoint signing, two independent TSAs, WORM storage, and a push to institution-held storage.

**Evidence.** Those controls prove the existence and immutability of the checkpoint history an observer received. They do not prove that all observers received the same history. The signing service can create two valid successor checkpoints from the same prior head, obtain two valid TSA attestations, and push history A to the institution while presenting history B to another relying party. Each history is internally valid and independently timestamped. No public/witnessed append-only log, gossip protocol, cross-observer consistency proof, or external cosigner prevents or automatically exposes that split view.

The record itself concedes this. D-022.5 (`DECISIONS.md:810-814`) calls institution push a “poor-man's witness against split-view **until a witnessed log lands**,” while D-006.4 (`DECISIONS.md:308-310`) leaves witnessed transparency as an optional buyer upgrade. That honest caveat and the unconditional foundation claim cannot both stand.

The shipped verifier also shares the company's trust root unless its specification, test vectors, signing-key provenance, and an independent implementation/distribution path are defined. Open source makes inspection possible; it does not by itself make a verifier independent of the producer.

**Falsifiable consequence.** From one valid checkpoint N, sign and timestamp N+1a and N+1b with different card-tree heads. Place each in a separate compliant WORM bucket and run the shipped verifier against each isolated export. Both can return green. Unless the two holders compare histories through a mechanism the base architecture does not contain, the company can equivocate while every local proof validates. This falsifies “binds against the company” as a base property.

### X-6 — P0 — The declared-dependency emergency trigger has no state-machine entry

**Claim.** `ARCHITECTURE.md:1080-1082` says a declared dependency that turns a routine failure into personal danger escalates through the same emergency path.

**Evidence.** Declared dependencies enter at impact assessment, after Understand and Route (`ARCHITECTURE.md:373-417`). The canonical state-machine row at `ARCHITECTURE.md:1146` opens the emergency overlay only when the deterministic tripwire or U1 fires. There is no `impact.assessed`/`high_need`/declared-dependency trigger, transition, event, or operator task that opens `redirected_emergency`. The delivery ladder's high-need handling begins after notification-channel failure; it is not the initial safety-desk handoff promised here.

This is exactly the kind of late-arriving fact that a stage-ordered system must model explicitly. A promise after the handoff paragraph is not an edge in the declared sole orchestrator.

**Falsifiable consequence.** Use a fictional `example.edu` card that says only “Elevator E-2 stopped,” with no emergency keyword and U1 `emergency_like=false`. Give a member a standing dependency on E-2 such that the criteria engine flags personal danger. The canonical machine has no transition from impact assessment into the emergency overlay, so no safety-desk handoff is required. The spec's accepted error is false deflection; this path permits the missed emergency it says is unacceptable.

### X-7 — P1 — F-005's “effective” provisional amendment did not follow its declared change law or descend

**Claim.** F-005 (`FORKS.md:210`) and D-046 (`DECISIONS.md:2166-2174`) declare an immediate provisional covenant amendment: direct honor is conditioned on a lawful channel. The package says all forks are ruled.

**Evidence.**

- The Vision's amendment law requires a sharpening, written keeper justification, more than one hand, and a witness meant to outlast the participants (`1_Vision.md:106-108`).
- The Engineering constitution requires covenant-derived changes to move only with the Vision, carry independent adversarial review, and wait through the seven-day lock (`3_Engineering.md:1186-1190`, `1248-1254`).
- The delivered Vision has no F-005 amendment. That may be because the Vision guarantees a person's own-record/contest right without expressly deciding which party must answer a refused third-party appeal (`1_Vision.md:100`). If so, D-046 misclassifies an operating/legal interpretation as a covenant amendment.
- If D-046's classification is correct, the required Vision movement, seven-day lock, and qualifying witness are absent from the delivered evidence.
- Under either classification, the operative mechanics did not descend: `ARCHITECTURE.md:847-868` still says an appeal the institution stonewalls is honored by Libration directly, and `ARCHITECTURE.md:961-967` still calls the collision an open fork “pending the founder's ruling.”

Calling the posture “effective immediately” does not update the mechanics, and the record supplies no seven-day lock or qualifying witness if the change really is covenant-derived. “Provisional” is not an amendment mode the covenant defines. If this is instead a temporary legal operating restriction, it still needs one canonical, descended rule.

**Falsifiable consequence.** Give three implementers only the binding files. One implements unconditional direct honor from Architecture's appeal path; one blocks it because Architecture says the fork remains pending; one conditions it using the lower-precedence fork ruling. All can cite governing text. The system cannot prove which behavior is operative, and an appellant can receive inconsistent treatment. This is a present canon/descent blocker, not merely a future counsel question.

### X-8 — P0 — “Only one act remains before Build Phase 1” is false in the package itself

**Claim.** D-049 (`DECISIONS.md:2377-2381`) and `ORIENTATION.md:30-31` say the only remaining prerequisite is the §7c vault sitting.

**Evidence.** The package's own done bar and later records enumerate unresolved build gates:

- `GROUNDWORK.md:730-751` says implementable-as-is is not true, AC quantitative floors are unchecked, and the worst-night composition has not run.
- `GROUNDWORK.md:616-644` calls the human-capacity model real only when its bracketed values are filled; overnight operator coverage, Phase-1 duration, witness identity, pilot cards/week, minutes/touch, and operator hours remain blank.
- D-048 itself says the capacity model still wants a witness name and load-equation fill (`DECISIONS.md:2338-2343`).
- D-045 says BP-9's taxonomy, ontology, and rule-content drafts must land before the fourth bar is earned (`DECISIONS.md:2127-2135`).
- Registry seed 26 is not a quantitative floor at all; it says the floors will be anchored later (`GROUNDWORK.md:613-614`).
- This exchange's own charter commissions the missing AC floors and BP-9 drafts as required directed work (`ORIENTATION.md:108-120`).

The physical ceremony may be the only act reserved to the founder, but it is not the only act or gate remaining before a truthful build opening. D-049 drops that qualifier and thereby overstates foundation readiness.

**Falsifiable consequence.** Complete only the vault sitting, then evaluate §8b literally. Its founder box, AC-floor box, implementability bar, AC-15 composition bar, capacity arithmetic, and BP-9 artifacts are still incomplete. A team told “Build Phase 1 opens” must invent safety-critical types and test floors while building, exactly what the pre-code groundwork was supposed to prevent. This misleads the founder on a foundation matter under the shared P0 definition.

### X-9 — P1 — Domain transitions and proof events have no atomic commit invariant

**Claim.** `ARCHITECTURE.md:50` says every stage emits proof-log events, and the card machine/proof log are the sole truth. D-014 separates delivery callbacks into staging and has a sequencer later fold them into the chain (`DECISIONS.md:570-574`); `ARCHITECTURE.md:807-811` allows malformed staging rows to be quarantined while the fold continues.

**Evidence.** Nowhere does the package require a domain-state mutation and its proof-event staging row to commit in the same PostgreSQL transaction, or specify a transactional outbox/inbox invariant for external side effects. “Outbox” appears once in a reliability summary (`ARCHITECTURE.md:1398`) without schema, transaction boundary, or recovery semantics. The system has three distinct failure seams:

1. card/notice/work-order state commits, process dies before event staging;
2. event stages, state mutation rolls back or fails;
3. provider accepts a side effect, the corresponding staging row is malformed and quarantined.

Hash chaining protects rows that reached the chain. It cannot prove an action for which no valid row was atomically created.

**Falsifiable consequence.** Add a crash point between every domain write and event-stage write for `notice.approved`, `delivery.dispatched`, `redirect.handoff_confirmed`, `impact.reassessed`, and `card.reterminalized`. At least one schedule allowed by the prose can leave the projection advanced with no foldable proof event, or an event asserting a transition the domain never committed. AC-10 covers mid-fan-out delivery replay, not this general cross-namespace invariant.

### X-10 — P1 — `stale_escalated` is called a self-loop but is specified as a new dead-end state

**Claim.** The canonical state table (`ARCHITECTURE.md:1145`) maps `received` / `routing_exception` / `triage_review` **to** `stale_escalated` and labels the transition “(self-loop).”

**Evidence.** A self-loop retains the source state. A transition to a differently named state does not. The table contains no outgoing transition from top-level `stale_escalated`. The resolve track separately describes `stale_escalated` as a self-loop/event at any waiting state (`ARCHITECTURE.md:1153-1155`), confirming that the intent is probably an escalation event/overlay while the original state remains. The “canonical sole truth” nevertheless specifies the opposite at top level.

**Falsifiable consequence.** Generate an enum and transition guard literally from the table. Let a `received` card exceed its stale clock. It enters `stale_escalated`; no row permits it to start understanding, go to triage, close, or become active. The quiet-veto cure creates a terminal deadlock. If the implementation keeps `received`, it has departed from the canonical table.

### X-11 — P1 — Three terminal paths bypass the only proof-finalization gate

**Claim.** The product loop ends in a sealed proof report. `ARCHITECTURE.md:1149-1150` enforces that for the happy terminal only: `active → resolved_pending_proof → resolved`, guarded by sealed proof and verifiable export.

**Evidence.** `merged`, `closed_not_campus`, and `closed_unverified` are top-level terminals reached without `resolved_pending_proof`, and the state table supplies no equivalent “proof report sealed + export verifiable” guard for them. The general proof-report paragraph (`ARCHITECTURE.md:969-989`) describes exports but does not make their production a terminal invariant. AC-1 exercises only `resolved`; no AC closes each non-happy terminal with a verifiable per-card export. `closed_unverified` is correctly honest about service verification, but it still needs proof finalization of that honest failure.

**Falsifiable consequence.** Drive three synthetic cards to `merged`, `closed_not_campus`, and `closed_unverified` without generating an export. Each terminal transition is permitted by the canonical table. The report-to-prove loop has ended without its sealed proof, contradicting the founding product atom while every specified state guard passes.

### X-12 — P1 — The ≤5-second model-down guarantee excludes the first failure

**Claim.** `GROUNDWORK.md:225` and Registry seed 2 require model-down degradation to land raw reports with an operator within five seconds. The S1-1 cure is a rolling-health circuit breaker ahead of 30-second per-call hard timeouts (`ARCHITECTURE.md:231-241`).

**Evidence.** A breaker can skip calls only after it opens. The package specifies no failure count, latency threshold, probe cadence, or maximum detection-to-open time. The first hung request while the breaker is closed can consume the stated 30-second hard timeout before raw triage. AC-5 can be made green by forcing the breaker open before the clock starts, without testing the first user who discovers the outage. The record calls the timeout “never the detection mechanism,” but names no other bounded first-failure detector.

**Falsifiable consequence.** Begin with a healthy/closed breaker and make the next model call hang. Measure report arrival to raw triage. The documented path permits approximately 30 seconds, not ≤5. A test that starts with `breaker=open` passes while the production SLO is false.

### X-13 — P1 — Ordinary `outcome_ambiguous` deliveries may be held forever

**Claim.** The delivery law is duplicates over drops. After a 15-minute reconciliation window, ambiguity should force resend (`ARCHITECTURE.md:600-613`).

**Evidence.** The next sentence overrides the bound when the provider message-list API is degraded: the projection holds `outcome_ambiguous` until reconciliation recovers **or the high-need escalation ladder takes over**. An ordinary recipient is not covered by the latter condition. No maximum hold, alternate evidence source, failover channel trigger, or named-human escalation exists for that recipient. “Visible” is not delivery, and an indefinite visible hold is a drop with a dashboard entry.

**Falsifiable consequence.** Let a provider accept a routine fictional notice, kill the worker before linkage, and keep the provider's message-list endpoint unavailable while its send endpoint remains usable. For a non-high-need recipient, the machine neither proves acceptance nor resends nor escalates on a finite clock. The recipient can remain unwarned indefinitely despite the duplicates-over-drops claim.

### X-14 — P1 — CMMS “idempotency enforcement” is a concurrent search/create race

**Claim.** `ARCHITECTURE.md:318-324` says idempotency is enforced at Libration's boundary by a pre-write search on card ID followed by create within one poll cycle; reverse scanning covers the residual crash window.

**Evidence.** Search-then-create is not atomic at a foreign API. Two workers, retries, or regional recovery processes can search concurrently, both observe no vendor work order, and both create. “Within one poll cycle” narrows time but supplies no mutual exclusion, unique constraint at the vendor, per-card lease, or compare-and-set. The reverse scan detects duplicates after the externally visible side effect; it does not enforce idempotency. The specification separately acknowledges that a vendor may ignore client tokens, so a local key alone does not cure this race.

**Falsifiable consequence.** Release two workers for the same fictional card against a sandbox whose search has normal read-after-write lag. Both searches return empty and both creates succeed. Two campus work orders exist before either linkage write. This can happen with no crash, falsifying the named enforcement mechanism.

### X-15 — P1 — Per-person crypto-shredding is undefined for multi-person content

**Claim.** D-022 gives content-store DEKs `(person × data-class × card)` granularity, and the architecture says AI outputs containing person-referring claims shred on referenced content clocks (`ARCHITECTURE.md:1241-1266`). This is presented as the cure for multi-person hash-chained payloads.

**Evidence.** A raw report's `content.text`, an operator note, a model paraphrase, or an `ai_runs.output` can mention the reporter and multiple subjects in one indivisible byte string. The package says proof events hold references rather than inline content, but does not define:

- field/token-level decomposition into one independently encrypted object per person;
- multi-principal envelope encryption for a shared blob;
- a canonical redacted residual when only one person's clock expires; or
- hold precedence when one named person is held and another must be shredded.

Putting a reference to a whole blob under one person's DEK erases everyone together. Encrypting or copying it under every named person's DEK leaves the target person's bytes in the other copies. A reference boundary solves proof-log immutability; it does not solve selective erasure inside the referenced object.

**Falsifiable consequence.** Store one fictional report from `reporter@example.edu` that describes two other fictional members. Place a legal hold for one subject, expire the reporter-identity clock, and revoke the second subject's membership dependency. Ask the deletion drill to prove the correct bytes are gone for each person while the held material and non-person operational facts remain. No transformation specified in the package can produce that result deterministically.

### X-16 — P1 — The “closed” event taxonomy is a namespace list, not a closed schema

**Claim.** `ARCHITECTURE.md:764-813` calls the event taxonomy a namespaced, closed, versioned set.

**Evidence.** The purported set is mostly wildcard families (`report.*`, `understand.*`, `workorder.*`, `access.*`, and others) plus selected literals scattered through prose. There is no authoritative complete literal table, payload schema per literal, version-dispatch rule, or compatibility fixture. The text itself uses mismatched candidates: the CMMS section names `workorder.conflict_detected`, then calls the reverse-scan task `workorder.conflict`; restore introduces `reconciled_send` and `post_gap_attested` without placing them clearly in a namespace; multiple events are descriptions rather than registered schemas.

The build-start queue admits that §5.7 still needs “the closed taxonomy (one table)” (`GROUNDWORK.md:794-796`). A wildcard namespace is extensible, which can be good; it is not a closed set.

**Falsifiable consequence.** Have two teams independently generate event enums and verifier payload decoders from the delivered text. They can lawfully choose different literals and required fields for the same transition. One team's export will fail or be partially ignored by the other's “forever-compatible” verifier. That blocks the claimed schema-first walking skeleton.

### X-17 — P1 — “Every send without exception is approved” conflicts with the automatic emergency handoff

**Claim.** `ARCHITECTURE.md:344-354` states that every send in the system, without exception, is approved and within AC-2's negative tests. The emergency path (`ARCHITECTURE.md:1049-1071`) automatically engages phone/SMS contact to the safety desk before a named human confirms receipt.

**Evidence.** The handoff is a system-originated send, but the approval-token/type/schema/worker machinery is specified for notices and notice projections. No persisted ApprovalToken, pre-approved emergency template artifact, named approving human, or scoped exception is defined for `contact_attempted(n)`. The tenant's preconfigured handoff channel is an activation constraint, but configuration of a destination is not stated to be approval of each message's content and source report.

The shadow path resolves the same collision with human relay, proving that the authors recognized the handoff as a send. Live mode still asserts both “automatic before human confirmation” and “every send approved.”

**Falsifiable consequence.** Trigger the deterministic emergency control on a fictional report before any operator touches the card. If the system contacts the safety desk, the universal approved-send invariant/AC-2 is false. If the three-lock worker blocks it, the life-safety handoff and card-open hold cannot execute. A distinct, narrowly defined pre-approved handoff class could resolve the conflict; it is not present.

### X-18 — P2 — The export reissue promise assumes a holder registry that does not exist

**Claim.** `ARCHITECTURE.md:983-989` says a late harm correction supersedes prior exports and raises reissue toward “holders of record,” so the institution holding an old export learns the record grew.

**Evidence.** The only named export event is `access.export_generated`. No holder-of-record object, delivery acknowledgment, institution custody endpoint, transfer log, export subscription, or rule for downloaded/forwarded copies is specified. Generation identifies who requested an export at one moment; it does not establish who currently holds every authoritative copy. An export designed to work without Libration can be copied without calling Libration, which is part of its value and makes global recall impossible.

**Falsifiable consequence.** An authorized `auditor@example.edu` downloads a proof export and transfers it to a second authorized archive. A later `harm_correction` fires. The system can notify the generating account but cannot enumerate or prove reissue to the second holder. The old export remains cryptographically valid “as of” its checkpoint, but the stronger promise that its holder learns the material update is not mechanically supported.

### X-19 — P2 — D-049's remote tip/protection claims are not independently reproducible from this package

**Claim.** D-049 says local and remote tips matched, an annotated tag's object chain survived, branch protection was configured, and every claim was pasted verification rather than assertion.

**Evidence.** This exchange directory is not a Git working tree: `git rev-parse` reports that it is not a repository. The package includes neither commit objects, tag objects, a signed GitHub API response, branch-protection export, nor a reproducible verification script/output artifact. The connected repository lookup available during this examination could not retrieve `librationhq/platform`; that may be an authorization boundary and is **not** evidence that the repository is absent. The sealed manifest proves the bytes of the exported package, not D-049's remote state or historical append-only behavior.

**Falsifiable consequence.** A foreign examiner possessing exactly the authorized package cannot run any command that derives `5b71984`, `48218efb → e2b11c5`, `TIP-MATCH: TRUE`, or the branch-protection settings. The claims may be true, but they do not withstand as package-verifiable facts. They must remain “asserted by the accountable run,” not “independently proven.”

### X-20 — P2 — “Verified live” is partly corroborated fact, partly unavailable execution evidence

**Claim.** The record says roughly 90 technical claims were reverified live and the PG18.4 spike ran all six tests.

**Evidence.** The package preserves a precise narrative of the attempted and retried spike (`RESEARCH.md:830-879`), including observed SQLSTATEs and an honest cleanup correction. The underlying SQL files, container logs, command transcript, output hashes, and captured run artifact are not in the package. I independently corroborated the load-bearing product facts: PostgreSQL 18 documents temporal `WITHOUT OVERLAPS`/`PERIOD` constraints in the official [constraint documentation](https://www.postgresql.org/docs/18/ddl-constraints.html), and current Anthropic model families/IDs align materially with the research's current-model landscape in the official [Claude models overview](https://platform.claude.com/docs/en/about-claude/models/overview). That is evidence the factual conclusions are sound; it is not evidence that the described local execution occurred exactly as narrated.

**Falsifiable consequence.** A package-only examiner cannot replay the exact six-test spike or audit the claimed output. The correct conclusion is “the documented facts withstand current primary-source checking; the historical live run is not reproducible from the delivered evidence,” not “verified live” without qualification.

### X-21 — P2 — Fork status is semantically ruled but structurally still `OPEN`

**Claim.** The package says all six forks are ruled, with only F-005 provisional-pending-counsel.

**Evidence.** The top of `FORKS.md` says “Open forks: 0,” and every fork has a ruling appended. But all six authoritative headings still contain `— OPEN —` (`FORKS.md:15,48,81,119,169,214`). Append-only history explains why original option text remains, but headings are current navigation/state, not historical body prose; no machine-readable `status: ruled` field supersedes them.

**Falsifiable consequence.** A simple readiness parser or a reader scanning headings reports six open forks while the summary reports zero. A build gate derived from headings blocks; one derived from the summary proceeds. F-005 needs a distinct `PROVISIONAL` state, and the other five need a structurally unambiguous ruled state.

## WITHSTOOD

The following conclusions survived hostile examination. Each is intentionally narrower than nearby findings.

### W-1 — Package byte integrity and constitutional pins withstand

`shasum -a 256 -c MANIFEST.sha256` returned `OK` for all nine sealed package files before this report was written. The Vision's whole-file SHA-256 recomputed to `8dff0fc1777c0cea279c15be8f616eb7e726b9d4334b329b5e297899be4ae7d4`, exactly the §18 pin. The Card block, using the §22 guard's exact marker-exclusive byte rule including boundary newlines, recomputed to `724c765863a90c8bfb1371f75464179e1ef4a21e462b99f4bff207bb9666e8e5`. `3_Engineering.md` is 1,392 lines, within its 1,500-line budget. The copies under examination are internally intact.

### W-2 — D-002's Postgres-centered memory verdict withstands

For this bounded, relational, tenant-scoped card/graph/proof product, one PostgreSQL spine is the right pre-code default. Typed entities, referential integrity, recursive bounded traversals, bitemporal system records, pgvector recall, and ordinary operations outweigh a second memory product. Native PG18 temporal constraints are real in current official documentation. The design also records the real residual: application-managed system time is not magically a bitemporal database product. The XTDB/Azure-ledger steelmen are substantially fair and the revisit paths are additive.

### W-3 — D-003/D-004's Python + TypeScript, SDK-thin runtime withstands

The eight-step model DAG is fixed-stage, no-tool, and subordinate to a deterministic card state machine. A general agent framework or workflow product would add a second source of orchestration truth before the need exists. Python for the spine and TypeScript for the surfaces is a conventional, reversible seam. The Temporal revisit trigger for genuinely long-running/cross-system complexity is stated rather than denied. This verdict remains sound even though X-9 requires explicit transaction/outbox physics inside the chosen spine.

### W-4 — The model/action firewall withstands

U1–U8 use structured outputs with abstention members, record model/prompt/input/output metadata, have no tools, and cannot call the action plane directly. U3 never guesses an entity, U8 proposes a radius rather than a recipient list, and refusal/timeout routes to human triage. This is a strong implementation of “models discern; typed policy and humans decide; workers act.” X-4 concerns the missing epistemic transition after this firewall, not the firewall itself.

### W-5 — Delivery-state honesty withstands

The channel table distinguishes dispatch, gateway acceptance, and confirmed read based on evidence each channel can actually provide. It correctly refuses to invent SMS/email read receipts, treats push service acceptance as less than read, uses first-party in-app open events, and keeps DTMF confirmation distinct. Lower states never coerce upward. This is specific enough to build and materially more honest than ordinary notification systems.

### W-6 — The deterministic criteria engine withstands

The impact engine operates on versioned graph releases and temporally scoped memberships, records per-recipient inclusion traces, expands doubt toward plausibly exposed people, makes stale membership an inclusion bias, and turns depth truncation/coverage gaps into clocked tasks. Removals from a live audience are human-gated and freeze under sync degradation. The anti-locating rule also removes ad hoc person-location query surfaces. X-3 rejects only the attempt to let later additions reuse an exact-set approval token.

### W-7 — The static notice approval core withstands

For unchanged bytes and an unchanged recipient set, the three locks are well designed: an unforgeable persisted-token type, a schema foreign key with named approver/evidence artifact, and an independent send-worker verification of approval, floors, caps, kill switches, and rendering hash. The canonical evidence rendering is stronger than hashing hidden data, and the negative replay test is the right test. X-3 is a collision introduced by changing the set after that sound static approval.

### W-8 — The base emergency floor withstands

The standing 911/campus-safety line, multilingual deterministic tripwire, always-present affirmative emergency control, refusal-biased triage, model-independent handoff, acknowledged retry ladder, page, and activation blocker form credible defense in depth. Continuing the ordinary card after redirect is also correct: emergency deflection is an overlay, not disposal. X-6 identifies one later trigger that is promised but not connected; it does not negate the base floor.

### W-9 — Integrate-first and projection ownership withstand

Keeping the campus CMMS authoritative for work-order status while Libration owns impact, guidance, and verification is the right boundary. Typed projection states expose push/sync failure, the manual-entry packet prevents an adapter from becoming a single point of silence, and CMMS closure cannot impersonate person-served verification. The conflict matrix is clear. X-14 is confined to the claimed idempotent create mechanism.

### W-10 — Proof content binding and honest restore semantics withstand, narrowly

RFC 8785 canonical bytes, salted content commitments whose salts shred with content, per-card Merkle inclusion proofs, checkpoint freshness, explicit restore gaps, post-gap attestations, and verifier-visible retention clock pauses are strong. The design refuses to fabricate a missing approval and separates a reconstructed fact from an as-recorded fact. This is meaningful tamper evidence. X-5 rejects anti-equivocation, X-9 rejects an unspecified write boundary, and X-15 rejects selective deletion inside shared content; none makes the surviving cryptographic pieces worthless.

### W-11 — Privacy and restraint are structural in important places

Reporter identity is absent from foreign projection view types; worker performance has no cross-card individual-rollup capability; full audience views are purpose-bound and access-logged; schedules are available only through typed criteria joins; the proof export is structurally reporter-redacted; provider/model input excludes bulk structured person data under the ruled posture. These are architecture choices, not privacy-policy prose.

### W-12 — The phase ladder withstands

Synthetic walking skeleton, pilot-able integrations, read-only shadow, limited live, and evidence-bound expansion are correctly ordered. No real person data appears below production; live sends wait for a named-human gate, channel measurement, kill-switch drill, and activation constraints. Business-hours support is stated honestly rather than dressed as a 24/7 NOC. The design has not confused a clickable demo with production evidence.

### W-13 — The principal research substrate is unusually sound

Spot checks against current primary sources corroborated the load-bearing PostgreSQL temporal features, PostgreSQL `SET` behavior, RDS Proxy caveats, and current Anthropic model landscape. The research routinely dates claims, carries unknowns, records source conflicts, and preserves corrections rather than laundering them. X-20 limits the evidentiary label on historical executions; it does not find the current technical facts fabricated.

### W-14 — The decision record is substantially honest about its own failures

D-001 through D-049 are singular and contiguous. The ledger preserves reversals, false counts, retractions, an aborted live spike, a false cleanup claim, and corrections to earlier “green” statements. The cure-descent, one-artifact, registration, and generated-verification disciplines were learned from real record failures and are good laws. The existence and sequencing of fifteen crucible waves is supported by the ledger. Their zero-material-defect conclusion is independently falsified above, but the record did not erase how it reached that conclusion.

### W-15 — The founder forks generally expose real value trades

F-001 through F-006 present actual alternatives, costs, recommendations, and rulings rather than manufacturing consensus. F-004 openly accepts early provider exposure in exchange for raw-text fidelity and keeps the Phase-2 redaction evaluation live. F-006 names the real conflict between durable reach for harmed people and minimization/subpoena surface, then records the asymmetric choice. X-7 is a governance/descent failure specific to F-005, not a rejection of the fork process as a whole.

## Self-claim docket

| Self-claim | Independent disposition |
|---|---|
| “Fifteen waves” | **WITHSTOOD as record existence:** fifteen wave verdict records plus terminal read/reverification are present. |
| “Zero material defects remain / terminal gate passes” | **FALSIFIED:** X-1 through X-17 include material non-founder defects. |
| “Verified live” | **QUALIFIED:** technical conclusions substantially corroborate; exact historical executions are not reproducible from the package (X-20). |
| “Tip-match proven / protected remote” | **UNPROVEN FROM PACKAGE, not falsified:** no Git objects or independently retrievable remote evidence here (X-19). |
| “All forks ruled” | **SUBSTANTIVELY true, structurally inconsistent:** appended rulings exist; headings remain `OPEN`, and F-005's rule did not validly descend (X-7, X-21). |
| “Only one act remains before Build Phase 1” | **FALSIFIED:** §8b, capacity, AC floors, AC-15, and BP-9 remain (X-8). |
| “Proof binds against the company” | **FALSIFIED at the stated strength:** local histories are tamper-evident; base design lacks anti-equivocation (X-5). |
| “Pooled-RLS leak closed by construction” | **FALSIFIED:** the permitted autocommit path cannot use `SET LOCAL` (X-1). |

## Staked verdict

My verdict is **REJECT FOUNDATION-CLOSED; ACCEPT THE CORE FOR REPAIR**. I would preserve the product atom, core stack, typed card/projection architecture, deterministic impact engine, static approval locks, honest delivery states, privacy restraints, and most of the sealed-store content-binding design. I would not authorize even the first schema migration as the execution of a “closed” foundation until X-1 through X-9 are adjudicated and their resolutions are made canonical; I would not permit a live-person gate until every P0 and the remaining P1s have executable negative tests. This is not a verdict that the groundwork failed. It is a verdict that the groundwork is good enough to deserve a truthful last repair instead of a ceremonial declaration of completion. I stake the report on the concrete traces above: if the specified counterexamples cannot be made to pass in a literal implementation, the finding falls; if they can, the package's green verdict does.
