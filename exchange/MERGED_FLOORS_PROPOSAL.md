# MERGED FLOORS — the two-basis ratification artifact for §7b item 19

**Status: RATIFIED BY THE FOUNDER 2026-07-28 (D-058) — the floor of
record. All five ★ ruled at first recommendation: AC-6 = 824 + the
grading law · AC-7 = full manual depth + CDC ≥90 · AC-11 = two-tier
2k/20k · AC-12 = crisis bar + contention · AC-14 = 12 lanes + the
operational legs.** · **Bases:** two
independent external proposals from the same foreign model family under
OPPOSITE information sets — `sealed-lane/DIRECTED_FLOORS.md` (vault-free,
package-only) and `founder-lane/DIRECTED_FLOORS.md` (maximal knowledge) ·
**Merger:** the accountable hand, per the founder's 2026-07-28 ruling 3
(D-056) · **Date:** 2026-07-28

**How to read this.** Where the two lanes CONVERGE, the number stands on the
strongest ground an external basis can give — two independent examiners,
different context, same conclusion; ratification there is near-mechanical.
Where they DIVERGE (marked **★**), the divergence itself is information:
those are the floors where judgment is genuinely load-bearing, and each ★
carries my recommendation with the reasoning. Nothing here amends canon by
appearing here; on ratification the merged floor becomes the build-oracle
floor of record, and the lane files remain the unedited evidence.

**The shared measurement law (both lanes converge; union of the two):**

1. Zero tolerance in the gate for structural harms — an unapproved send,
   wrong recipient, shield leak, false proof, dropped obligation, or
   fabricated record answer is never a percentage (founder-lane law 1,
   sealed "no mean hides a zero in a safety stratum").
2. Every run records code SHA, schema/release IDs, model + serving
   metadata, dependency versions, seeds, UTC bounds, environment, raw
   counts, failures, retries, latency histogram, artifact hashes. A summary
   without raw denominators is not evidence (founder-lane law 2; sealed
   seed/fault/verdict retention).
3. A "case" is a semantically independent fixture — paraphrases and reseeds
   of the same semantic condition do not count (sealed); generated tests
   report SATISFYING cases only, and every discovered failure becomes a
   permanent fixture (both).
4. Timed/load tests: separate load generator, production-shaped staging,
   warm-up, preloaded data at scale, three runs with the worst complete run
   graded (founder-lane law 4; sealed §4 environment pinning).
5. The `3/n` binomial approximation sizes samples; it never converts a
   finite test into a safety guarantee (founder-lane law 5; sealed uses the
   same arithmetic honestly).
6. Fictional institutions and people only (both; D-018).
7. Floors are minima, not targets: exceeding needs no ceremony; lowering
   one requires a founder-recorded amendment with the evidence that made
   the lower number safer (sealed ruling; founder-lane concurs in FW-1).

## The merged floor table

| Gate | Sealed lane | Founder lane | MERGED FLOOR (recommendation) |
|---|---|---|---|
| **AC-1** | 8 distinct end-to-end golden scenarios varying phrasing, location, dependency, shield direction, verification response | 30/30 consecutive clean-seed runs from a fresh fictional tenant, separate-process verifier, no manual edits, zero flakes | **Both dimensions: 8 distinct scenarios (variation) × clean-seed repetition to ≥30 total runs, zero flakes; fresh-tenant seeding; verifier invoked as a separate process over only the export + public material. PLUS the D-057 negative leg: reject/withdraw every draft on a card with a ratified audience — completion is red (FX-1) — and the D-059 extension leg: a late `closed_not_campus` disposition ending a ratified audience with neither final update nor discharge seal is red.** The lanes attack different gaming paths (special-casing one fixture vs flaky nondeterminism); the merged floor closes both. Ruling 308 adopts eight derived end-to-end scenarios and retains the negative legs. Qualification requires 30 consecutive successful executions on fresh tenants with the full journey verified each time. An unavailable path earns no credit. The packet retains its draft wording from before ratification. Rulings 308 and 309 adopt definitions only. [Ruling 308](https://github.com/librationhq/platform/blob/26aeddcf171f41c6f088bbb0d23c2dc4167eae81/exchange/RULINGS_2026-10-16.md#L61-L63) · [AC-1 specification](DERIVED-FLOORS-PACKET-r2.md) |
| **AC-2** | 18 negatives = 6 governed send classes × 3 locks, attacked lock genuinely bypassed | 54 negatives = 9 authorization mutations × 3 locks × 2 channels + 200 worker-race trials per channel (invalidate between claim and wire) | **The union: the 9-mutation × 3-lock × 2-channel matrix (54) AND the 6-send-class × 3-lock matrix (18, deduped where cells coincide) + 200×2 race trials binding to the AUTHORIZATION EPOCH (D-057). Zero provider calls, zero dispatch records, on every one.** The mutation axis and the send-class axis are orthogonal; each lane saw one. |
| **AC-3** | 24 traces = 12 per channel, enumerated conditions (replay, out-of-order, forged higher state, demotion, honesty ceiling) | 100% of the ordered state-pair matrix per channel + 1,000 randomized valid event sequences per channel; zero upward coercions; every state and guard visited | **Founder-lane shape (exhaustive pair matrix + 1,000 sequences/channel — the state sets are small, so exhaustive is cheap) with the sealed lane's 12 named per-channel conditions asserted as mandatory members of the generated coverage.** Ruling 308 adopts twelve derived conditions per channel, A3-D01–D12, with ruling 161’s honest delivery states. These conditions define the measurement. Publication of the original twelve names in the founder’s words remains open on #476. [Ruling 308](https://github.com/librationhq/platform/blob/26aeddcf171f41c6f088bbb0d23c2dc4167eae81/exchange/RULINGS_2026-10-16.md#L61-L63) · [AC-3 specification](DERIVED-FLOORS-PACKET-r2.md) |
| **AC-4** | 12 named state-machine obligations (tripwire, affirmative control, subtle U1-only, dependency-danger, no-ack retry, ladder, manual exhaustion, merge hold transfer, premature terminalization, duplicate receipt, desk failure, confirmation) | 32 traces = 8 nonterminal base phases × 4 handoff outcomes; all seal deflection, preserve base work, block terminals until `handoff_confirmed`, page on overdue | **The product matrix (32) PLUS the sealed obligations that fall outside it (merge hold transfer · duplicate handoff receipt · manual-path exhaustion · premature terminalization · safety-desk failure) PLUS the D-057 paired leg: fires within seed clock AND seals a valid standing-artifact reference (FX-2).** ≈40 traces, all mandatory. |
| **AC-5** | 100 timed reports = 20 × five failure shapes (refusal, 5xx, extreme latency, open breaker, half-open re-trip); ≤5.0s max, not p95-only | 200 = 100 healthy-to-blackhole ONSET + 100 open-breaker steady; ≤5.0s all, p95 reported, zero loss, zero priority inversion | **200 runs in the founder lane's two modes (onset begins breaker-CLOSED per D-055 canon) with the sealed lane's five failure shapes distributed across both modes; ≤5.0s maximum per report (the promise is to the individual), p95 reported, zero silent loss, zero ordering inversion of tripwire/LEP priority.** Ruling 307 sets 260 reports per qualification run. Time 100 first-failure reports, 100 while the breaker blocks calls, and 20 each for genuine model refusals, HTTP failures and failed recovery probes. Every report must meet five seconds, with separate statistics in each of three runs. Count a blocked call and an admitted recovery probe separately. [Ruling 307](https://github.com/librationhq/platform/blob/26aeddcf171f41c6f088bbb0d23c2dc4167eae81/exchange/RULINGS_2026-10-16.md#L57-L59) |
| **AC-6 ★** | **824 cases** = 728 U-step + 96 composer, per-step strata (U1=128 … composer=96), two-per-enum-member expansion rule | **240 cases** = 4 risk strata × 60 (emergency; shield/person-implicating; audience/routing; abstention/degradation); every schema branch ×10; ≥25% adversarial; top-3 languages ≥30 each; 100% invariants; ≥95% macro; no stratum <90%; Wilson intervals + confusion matrices | **★ RATIFY 824 (sealed allocation) AS THE CORPUS + the founder lane's GRADING LAW (100% on hard-invariant/emergency/wrong-recipient/shield classes; ≥95% macro on adjudicated outputs; no stratum below 90%; Wilson intervals + raw confusion matrices; ≥25% adversarial; language floors).** Reasoning: the corpus sizes differ because the lanes partitioned differently — per-step (sealed) vs per-risk (founder); the sealed allocation strictly contains the founder strata when mapped, and authoring 824 fictional cases is one-time cost against a permanent regression asset. The founder lane's scoring discipline is the stronger half of its proposal and is lane-unique. Divergence flagged for your eye: if 824 is too heavy for Phase-1 authoring, the founder-lane 240 is a floor BOTH lanes would accept — but I recommend the full 824. |
| **AC-7 ★** | 50-row WCAG 2.1 A/AA matrix + exhaustive automated route×state×breakpoint scans + **24 critical journeys × 3 modalities = 72 manual runs** + 4 AT pairs (NVDA/JAWS/VoiceOver/TalkBack) + 6 degraded profiles + FK ≤8, ≥95% sentences ≤20 words | WCAG 2.1 A/AA 100% documented manual+automated + **8 tasks × 2 AT pairs = 16 completions** + **CDC Clear Communication Index ≥90** + FK ≤8 + 320px/200% + one-bar network profile (400kbps/400ms/1%) | **★ Sealed depth + founder-lane instruments: the 50-row matrix, exhaustive automated scans, 24 journeys × 3 modalities (72 runs), all 4 AT pairs, 6 degraded profiles — PLUS the CDC Clear Communication Index ≥90 on every outbound template and the one-bar network profile (both founder-lane-unique and cheap).** Reasoning: the founder lane's 8 tasks are a subset of the sealed 24 journeys; ratifying the larger set costs audit hours, not architecture. The CDC index is a real added instrument for the frightened-reader bar (E15.3's spirit), and D-057's AC-7 task-completion legs are already canon — these numbers quantify them. Ruling 308 adopts 24 derived accessibility journeys, with at least 72 baseline runs plus 12 separately evidenced profile runs. Qualifying runs require the specified equipment and task completion. [Ruling 308](https://github.com/librationhq/platform/blob/26aeddcf171f41c6f088bbb0d23c2dc4167eae81/exchange/RULINGS_2026-10-16.md#L61-L63) · [AC-7 specification](DERIVED-FLOORS-PACKET-r2.md) |
| **AC-8** | 24 oracle meta-tests (6 GATE_CHECKS × 4: passes / absent / nonzero / falsely-reported) + the 1,440-case injection corpus (9 surfaces × 8 families × 16 + 288 benign controls) | 10 commands executed + 12/12 mutation-kills (one per command + command-not-found + empty-list harness mutations) | **Sealed's 24 per-gate meta-tests (superset of the per-command mutations) + the founder lane's empty-command-list harness mutation + the full 1,440-case injection corpus (sealed-unique; the founder lane's floors did not carry injection).** 12/12-equivalent mutation adequacy is implied: every meta-test's red case must make the aggregate red. |
| **AC-9** | 32 histories = 8 temporal shapes × 4 proof-bearing domains (incl. SQLSTATE 23P01 leg) | 1,000 generated histories × ≥20 events + 5 random queries each + 24 fixed boundary probes = 5,024 exact matches vs an independent pure reference model | **Founder-lane generative harness (1,000 histories, 5,024 matches, independent reference model — the strongest oracle shape) with the sealed lane's 8 shapes × 4 domains as MANDATORY generation strata + the fixed 24 boundary probes + the 23P01 exclusion-constraint leg.** Ruling 308 adopts 24 fixed temporal probes alongside the independently modeled histories. Preserve all eight shapes across four domains and bind each probe to the lawful, observed database times. [Ruling 308](https://github.com/librationhq/platform/blob/26aeddcf171f41c6f088bbb0d23c2dc4167eae81/exchange/RULINGS_2026-10-16.md#L61-L63) · [AC-9 specification](DERIVED-FLOORS-PACKET-r2.md) |
| **AC-10** | 3,000 iterations = 12 durable boundaries × 250, ≥1,000 per channel, deterministic failpoints + random kills, seeds retained | 1,000 = 5 kill points × 2 channels × 100 + **100 concurrent CMMS search/create races on one correlation key** + 15-minute ambiguity reconciliation window | **Sealed's 12-boundary × 250 = 3,000 matrix (the 5 founder kill points are a subset of the 12) + the founder lane's 100 CMMS-race leg (lane-unique; proves the per-card create LEASE) + the 15-minute `outcome_ambiguous` reconcile-or-escalate assertion.** |
| **AC-11 ★** | 20 property classes; **2,000 examples/property in CI, 20,000/property at signoff** (=400k); 24 generator axes; pairwise + strength-3 covering arrays on the harm-critical 8 | 12 properties × **10,000/property in CI** (=120k) + ≥20 explicit edge examples per property | **★ Sealed's 20 property classes (a superset — all 12 founder properties map into them) + sealed's split depth (2,000/property CI · 20,000/property signoff) + sealed's 24-axis breadth and covering arrays + the founder lane's ≥20 explicit edge examples per property.** Reasoning on the ★: 10,000/property in per-commit CI (founder) buys sensitivity CI doesn't need at CI latency cost; the sealed two-tier split puts the deep run at the phase gate where it belongs. Flagged because it trades CI strictness for speed — reverse it if you want CI to carry the full depth. |
| **AC-12 ★** | Hot tenant **2,000 ev/s × 60 min** + 5,000/s × 5 min burst on pinned 2vCPU/8GiB Multi-AZ + 10M-event preload + 7 background tenants; p99 append ≤250ms, visibility ≤2s; backlog-zero ≤10 min; 600 store/restore crash runs; verifier: 30 tamper families × (4+1) = 150 fixtures | **1,000 ev/s × 4 simultaneous tenants × 30 min** + 2,000/s hot-burst × 5 min while others hold; p99 ≤500ms; anchor ≤5 min; 100 withheld-card + 100 blob-substitution + 30 valid controls | **★ Sealed's hot-tenant bar (2,000/s × 60 min on the pinned small box — derived from the platform's own crisis math: 100k recipients × 2 channels × 3 transitions inside the 5-minute anchor horizon) + the founder lane's multi-tenant contention leg (the burst runs while 3 other tenants hold their target rate) + anchor freshness ≤5 min throughout. Verifier: the 30-family × (4+1) corpus WITH families 11 (whole-card withholding) and 17 (blob substitution) deepened to 100 negatives each per the founder lane — the two expressly-named attacks get the deepest coverage (342 fixtures total).** |
| **AC-13** | 24 scenarios (8 member + 8 departed + 8 privacy/failure controls) incl. throttling, MFA-proofing, post-shred `record-expired` | 120 = 12-cell identity×record×coverage matrix × 10 input/order variants; uniform failure shape incl. response-size bucket; no fabricated yes/no | **Founder-lane 120-case matrix (the stronger structure — it separates identity status from record status from coverage status) with the sealed lane's honest-answer-class, throttle, and proofing legs asserted as mandatory strata, + the uniform-shape assertion extended to response-size buckets (founder-lane-unique, anti-enumeration).** Ruling 309 adopts ten variants across three identity classes and four contexts. In the record-present context, retained evidence proves an eligible person was omitted. The required answer is “should-have-been” with correction. Retain expiry, stale-but-unexpired claims, proofing, privacy, human recourse and lawful continuation. [Ruling 309](https://github.com/librationhq/platform/blob/26aeddcf171f41c6f088bbb0d23c2dc4167eae81/exchange/RULINGS_2026-10-16.md#L65-L67) · [AC-13 specification](DERIVED-FLOORS-PACKET-r2.md) |
| **AC-14 ★** | **2,400 utterances = 12 language/script lanes × 200** (100 pos + 100 hard-neg; ≥30 obfuscated pos, ≥30 literal-trigger-benign neg per lane; Simplified/Traditional as separate script lanes; campus activation adds lanes, never removes) + 48 state cases | **360 = top-3 languages × (60 emergency + 60 near-neighbor)**; 180/180 redirect; ≤10% benign false-redirect per language; 30/30 affirmative control with model down; 30/30 refusal-routing; 24 magnitude boundary + 10,000 property cases | **★ Sealed's 12-lane × 200 corpus (the tripwire is bytes/tokens — script diversity IS the test; 3 languages under-tests exactly the 2:14 AM reporter the floor exists for) + the founder lane's operational legs, all lane-unique: 30/30 affirmative-control with the model UNAVAILABLE, 30/30 forced-refusal routing toward emergency review, and the ≤10% benign-false-redirect ceiling PER LANE (protects the safety desk from a lazy over-broad list). Magnitude-guard boundary cases fold into AC-11 property 18 (dedup noted).** Ruling 310 adopts 100 fixed conditions across 16 breaker-open, 30 affirmative-control, 30 native-refusal and 24 audience-change cases. Supplementary witnesses, the 2,400 utterances, property tests, preserved queued intent and full emergency handoffs remain required. The specification maps the earlier allocation of 48 into the adopted cases. Measured qualification requires separate evidence. [Ruling 310](https://github.com/librationhq/platform/blob/26aeddcf171f41c6f088bbb0d23c2dc4167eae81/exchange/RULINGS_2026-10-16.md#L69-L71) · [AC-14 round-three specification](AC-14-DERIVED-SPECIFICATION-r3.md) |
| **AC-15** | **120 complete worst-night replays**, randomized legal interleavings, stratified 40/40/40 by kill window (pre-checkpoint · external-issued-local-gap · retention/hold reconciliation) | **3 deterministic boundary interleavings** (every disruption just-before / at / just-after its guard) × all 11 named perturbations × 16 explicit invariant assertions = 48/48, zero waived | **Both, they answer different questions: the founder lane's 3 deterministic boundary runs (48/48 assertions — proves the exact guard boundaries) as the named core, + the sealed lane's 120 randomized-schedule replays in the three kill-window strata (proves composition under schedules nobody chose). The H-5 executable-spec co-gate (D-055) binds both.** Ruling 308 adopts three deterministic boundary schedules with 48 assertions and the separate generation law for the 120 randomized replays, split 40/40/40. Execution credit requires bindings to reachable guards and legal schedules. [Ruling 308](https://github.com/librationhq/platform/blob/26aeddcf171f41c6f088bbb0d23c2dc4167eae81/exchange/RULINGS_2026-10-16.md#L61-L63) · [AC-15 specification](DERIVED-FLOORS-PACKET-r2.md) |
| **AC-16** | 32 traces = 8 named surfaces × 2 predicate directions × 2 role outcomes (proves non-disclosure AND non-over-elevation) | Access matrix GENERATED from the live role + surface registries (100% × 100% coverage, cannot stale) + 100 person-implicating + 100 pure-condition own-chain reports + 100/100 retro-elevation + named-backup 30 cases + static zero-reporter-fields schema proof + query/log leak scan | **The founder lane's registry-generated full matrix (anti-stale by construction) with the sealed 8×2×2 as mandatory members + the 100+100 elevation/non-elevation legs + retro-elevation 100/100 + the static schema proof that no foreign projection type carries reporter-identifying fields + the zero-leak log scan.** |

## The five ★ divergences, in one place for the founder's eye

1. **AC-6 corpus size: 824 vs 240.** Recommend **824 + founder-lane grading
   law**. The per-step allocation is the deeper defense; the risk-strata
   grading is the deeper honesty. Fallback both lanes would accept: 240.
2. **AC-7 manual depth: 72 journey runs vs 16 task completions.** Recommend
   **72 + CDC index ≥90**. Audit hours, not architecture.
3. **AC-11 CI depth: 2k/property CI (20k at signoff) vs 10k/property CI.**
   Recommend **the two-tier split** — deep where the gate is, fast where
   the loop is.
4. **AC-12 shape: single hot tenant 2,000/s×60min vs 4×1,000/s×30min.**
   Recommend **sealed's bar + founder's contention leg** — the crisis math
   demands the single-tenant number; the contention leg proves it isn't
   bought by isolation.
5. **AC-14 corpus: 12 lanes×200 vs 3 languages×120.** Recommend **12
   lanes + founder's three operational legs**. The tripwire's failure mode
   is linguistic; breadth is the floor.

## What ratification means (item 19)

Ratifying this artifact ratifies the MERGED FLOOR column as the minimum
Phase-1 exit floors under the shared measurement law above — with the five
★ resolutions as recommended, or as you amend them in the sitting. The two
lane files remain the unedited external evidence (D-046 item 13's basis,
twice over); this artifact is the single floor-of-record on ratification.
Both lanes' staked recommendations were RATIFY (sealed: "as written";
founder-lane: "as the initial build-oracle floor" with the mechanics
carve-out that D-057's FX-1..FX-4 cures have since discharged).

## Amendment — 2026-09-24 (floors law 7; ruling 96)

*Recorded by the founder under law 7 above and enacted by his own hand in
his commit of 2026-09-24 (ruling 96, `exchange/RULINGS_2026-09-24.md`),
executed by the accountable hand under his supervised exception, ruling 98,
the words adopted by him. Law 4's words above stand unedited; from this
date law 4 reads with this amendment and with the words AC-12's merged
floor already carries: "the pinned small box".*

**Law 4, for Phase 1.** For Phase 1, the timed and load floors — AC-5,
AC-12's throughput and freshness legs, and AC-15's restore leg — run on
the pinned small box: one container on the build machine with pinned CPU
and memory, the pins recorded in every run's record. The separate load
generator, warm-up, preloaded data at scale and three runs with the worst
complete run graded are kept as law 4 says.

**Again on staging, before any real use.** The same floors are run again
on production-shaped staging at Phase 2's exit, before any real use.

**No floor number changes.** Every number in the merged floor table
stands as ratified (D-058); this amendment changes where Phase 1 measures
the timed and load floors, not the numbers they must meet.

**Why.** Law 4 put these runs on production-shaped staging, which is
Gate A's cloud; ruling 85 keeps AWS/ECS in Phase 2 and ruling 81 puts
Phase 1's sixteen floors first, so as ruled, Phase 1's gate could not be
met inside Phase 1.
