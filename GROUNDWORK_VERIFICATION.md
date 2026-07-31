# GROUNDWORK VERIFICATION — the complete verification record (moved whole at build start)

*Relocated byte-verbatim from GROUNDWORK.md §8–§10 on 2026-07-31 (G-1 =
§8c items 1–2; the six-file law relaxed at build start per D-009; the
zero-loss diff proof was pasted in session with the moving commit —
D-077's campaign ledger). These are the groundwork's verification ledgers,
append-only in spirit: corrections are new entries pointing back, never
rewrites. A self-claim in this record is a docket item a later examiner
may falsify, never an anchor (AGENTS.md law 3). The deliverable lives in
GROUNDWORK.md (§0–§7e); the live build plan lives in fix_plan.md.*

---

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
