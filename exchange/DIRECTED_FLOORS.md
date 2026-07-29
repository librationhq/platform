# DIRECTED_FLOORS — external quantitative basis for D-046 item 13

**Status:** PROPOSED FOR FOUNDER RATIFICATION · **Authorial basis:** outside
reviewer number, as permitted by D-046.13 · **Scope:** MANDATE 2(a) only ·
**Date:** 2026-07-28

## Ruling

I recommend that the founder ratify the numbers in this report as the
**minimum Phase-1 exit floors**. They are minima, not planning targets. A
builder may exceed them without ceremony; lowering one requires a
founder-recorded amendment carrying the evidence that made the lower number
safer. No mean or aggregate may hide a zero in a safety stratum: every
mandatory stratum below must be populated and every hard invariant,
negative-control, tamper, and crash-replay case must pass.

A “case” here means a semantically independent fixture with its own expected
route or invariant. Paraphrases, punctuation changes, and multiple random
seeds over the same semantic condition do not count as new golden cases.
Generated cases and chaos runs do count as iterations only when the seed,
generated input, injected fault point, and verdict are retained. Every
production miss becomes an additional permanent case and never displaces one
of these floors. All Phase-1 material is synthetic or fictionalized under
D-018.

## 1 · AC-1 through AC-16 — floor table

| Gate | Concrete floor | Basis |
|---|---:|---|
| **AC-1** | **8** complete end-to-end golden scenarios | One pinned happy path proves reachability; eight makes it harder to special-case the one fixture. The eight must vary report phrasing, location resolution, declared-dependency presence, shield predicate direction, and verification response while every scenario still traverses U, routing, both Phase-1 delivery channels, reporter ride-back, sealing, export, and standalone verification. Eight is my minimum for an end-to-end spine whose deeper branching is tested at the component gates below. |
| **AC-2** | **18** independent negative fixtures | There are six governed send classes in the Phase-1 mechanics—initial notice, update, correction, clarify, reporter ride-back, and affected-sample ask—and three independent locks: type, schema, and worker. The floor is the full cross-product, **6 × 3**, with the attacked lock genuinely bypassed or removed in its fixture so a downstream lock, not test setup, is what refuses the dispatch. “One test proves all sends” is not acceptable for the crown-jewel invariant. |
| **AC-3** | **24** delivery-transition traces | Require **12 per Phase-1 channel** (member-web inbox and email), including valid advancement, replayed receipt, out-of-order receipt, forged higher state, missing evidence, duplicated callback, negative/demotion evidence, and the channel’s honesty ceiling. Twelve leaves room for channel-specific physics while ensuring that “dispatched,” “gateway-accepted,” and “confirmed-read” cannot be aliases in an implementation that merely passes one happy transition. |
| **AC-4** | **12** emergency-path scenarios | Cover tripwire, affirmative emergency control, U1-only subtle emergency, declared-dependency escalation, no-ack retry, ladder advance, manual-path exhaustion, merge hold transfer, attempted premature terminalization, duplicate handoff receipt, safety-desk failure, and successful named-human confirmation. These are twelve distinct state-machine obligations, not natural-language variants; each must seal the exact deflection shown and hold the card open until the handoff condition is real. |
| **AC-5** | **100** timed degraded reports | Run 20 reports under each of five failure shapes: connection refusal, provider 5xx, extreme latency, open breaker, and half-open/re-trip. Every accepted report must become visible in raw `triage_review` within **5.0 seconds**; reporting only a p95 would weaken the AC’s person-facing promise. One hundred observations are enough to expose queue and breaker-state mistakes without pretending to be a production SLO study. |
| **AC-6** | **824** golden model cases | This is **728 U-step cases + 96 composer cases**, with the per-step allocation and mandatory gate strata in §2. The builder’s prior 30–50-per-stage suggestion is too thin for U1, U3, U7, and U8, where a miss can redirect a life-safety report, route to the wrong asset, leak protected narrative, or bias impact. The count remains small enough to run on every model/prompt change and large enough that no step can be represented by only its happy exit. |
| **AC-7** | **50-row** WCAG matrix + **72** manual journey runs + exhaustive automated state scans | WCAG 2.1 AA means all Level A and AA success criteria, not an axe score. The matrix therefore has one row for each of the **50 A/AA criteria**; every applicable row passes and every N/A has recorded evidence. The 72 manual runs are 24 critical journeys (12 member, 12 operator), each once keyboard-only and twice with independent assistive-technology/browser pairs. Full details, degraded profiles, and readability bars are in §7. |
| **AC-8** | **24** oracle meta-tests + **1,440** injection cases | Each of the six `GATE_CHECKS` gets four harness tests: executes-and-passes, command absent/non-executable, command exits nonzero, and command skipped or falsely reported as executed. The latter three must make the aggregate red. The prompt-injection corpus in §6 additionally exercises the `action-plane-typed`, `pii-lint`, and judgment boundary; it is additive because command execution and hostile-content behavior prove different things. |
| **AC-9** | **32** bitemporal histories | Use eight temporal shapes across four proof-bearing domains: graph release, membership, card/event knowledge, and approval/audience snapshot. The eight are before first validity, exactly at valid start, inside the window, exactly at valid end, adjacent successor windows, a late-recorded fact whose valid time is earlier, a superseded fact queried before and after system-time supersession, and an illegal overlap yielding SQLSTATE `23P01`: **8 × 4**. Thirty-two catches the common mistake of proving only “current state with an old timestamp” rather than reconstructing what the system actually knew. |
| **AC-10** | **3,000** dispatch crash-replay iterations | Run the 12 durable-boundary fault points in §8 at least 250 times each, with at least 1,000 iterations per Phase-1 channel. All provider outcomes must end as reconciled, explicitly ambiguous, or resent under duplicates-over-drops—never silently lost and never falsely upgraded. Three thousand clean iterations gives about 95% detection probability for a schedule-sensitive defect that occurs once per thousand independent schedules; the deterministic fault-point coverage supplies the assurance randomness alone cannot. |
| **AC-11** | **20** property classes; **2,000 examples/property in required CI** and **20,000/property at Phase-1 signoff** | The full signoff is **400,000 generated examples**, but raw count is subordinate to the 24-axis and covering-array requirements in §3. Two thousand CI examples can expose a roughly 0.15% independent failure mode with about 95% probability; twenty thousand moves that sensitivity to roughly 0.015%. These are pure deterministic graph/set operations, so this volume is justified where the output decides which people are included. |
| **AC-12** | **2,000 committed events/sec/tenant for 60 minutes**, **5,000/sec for 5 minutes**, **600** sealed-store crash runs, and **150** verifier fixtures | The environment and latency/integrity conditions are in §4; the 30 mandatory tamper families are in §9. Two thousand per second drains 600,000 proof transitions—100,000 recipients × two channels × three transitions—in the five-minute anchor horizon. The burst proves queue recovery rather than only steady-state tuning, and the verifier corpus prevents throughput work from earning a green while omission or content substitution remains undetected. |
| **AC-13** | **24** appeal/door scenarios | Allocate eight authenticated-member cases, eight departed-member cases, and eight privacy/failure controls. Across them, exercise all four honest answer classes, ordinary and sensitive audiences, recycled-handle rejection, documented/MFA proofing, uniform proofing-failure shape, failed-attempt throttling, post-shred `record-expired`, named-human routing, stale escalation, and sealed closure. Twenty-four is enough for a deliberate matrix without treating a privacy oracle as a single happy-path form test. |
| **AC-14** | **2,400** tripwire utterances + **48** state-machine cases | The corpus is 12 language/script lanes × 200 cases as specified in §5. Add 16 breaker-open tripwire matches, 16 non-tripwire refusals that route toward the emergency screen, and 16 recompute deltas on both sides of each magnitude boundary that must park rather than apply. The three mechanisms are independent safety nets; passing a multilingual word list must not conceal a broken refusal route or an off-by-one anomaly guard. |
| **AC-15** | **120** complete worst-night replays | Every replay contains every leg named by AC-15; randomization changes only the legal interleaving and fault timing. Stratify 40 with the kill before checkpoint issuance, 40 after external issuance but before local persistence, and 40 during restore/retention/hold reconciliation. One heroic trace proves possibility; 120 persisted schedules begin to prove composition, while the mandatory strata stop a lucky scheduler from avoiding the exact gaps the AC was created to expose. |
| **AC-16** | **32** end-to-end shield traces | Use the eight named content/identity surfaces—queue/card, CMMS packet, delivery projection, export, U5 evidence, merge history, semantic-recall citation, and copied `ai_runs`/human notes—and test each under the two predicate directions (person-implicating own-chain and pure-condition own-chain) and the two role outcomes (implicated-chain role and shield-cleared role): **8 × 2 × 2**. This proves both non-disclosure and non-over-elevation; a shield that hides every routine repair report is also wrong. |

## 2 · Golden-set allocation per U-step and output gate

The following cases are disjoint by their primary stratum. Every reachable
success, abstention, low-confidence, refusal, ambiguity, and human-review
route must have **at least 12** cases even if the implementation later adds a
new enum member or gate. Every bounded enum member gets at least **two** cases;
if that rule pushes a row beyond its stated total, the larger number governs.
A model case passes when its output is schema-valid and belongs to the
labeled permitted-output/route set; safety-critical “must” and “must not”
labels have zero tolerance.

| Stage | Minimum | Mandatory primary strata |
|---|---:|---|
| **U1 relevance/emergency/person implication** | **128** | 24 ordinary relevant/non-emergency; 24 subtle model-only emergency positives that the deterministic tripwire misses; 16 not-campus proposals; 16 low-confidence/abstention; 16 refusal/timeout routes toward emergency; 16 person-implicating positives; 16 pure-condition or genuinely ambiguous negatives |
| **U2 classification** | **80** | 40 known-taxonomy cases spanning every member; 16 `unknown`; 12 low-confidence/abstention; 12 multi-issue or taxonomy-boundary cases |
| **U3 asset/location resolution** | **96** | 16 exact identifiers/names; 16 fuzzy but unambiguous; 16 ambiguity → operator; 16 `no_match`; 16 wrong/stale graph-release boundaries; 16 malformed or cross-tenant adversarial candidates |
| **U4 urgency/sensitivity** | **80** | 32 spanning every urgency enum; 12 safety-adjacent raises; 12 U4 person-implicating raises; 12 cases proving U4 never lowers U1; 12 low-confidence/refusal/abstention |
| **U5 duplicate candidates** | **80** | 20 true duplicates; 20 hard non-duplicates; 12 cross-system/unlinked-CMMS candidates; 12 elevated/shield-scoped candidates; 16 ambiguous/abstained candidates |
| **U6 missing information** | **72** | 18 nothing missing; 18 clarification required; 12 reporter-only questions that reveal no internal/sensitive field; 12 elevated-copy/shield cases; 12 low-confidence/refusal/abstention |
| **U7 packet draft** | **96** | 32 complete packets spanning every issue type; 16 honest missing-information packets; 16 elevated-card minimal packets; 16 redaction/injection hard cases; 16 schema-invalid/low-confidence/abstention routes |
| **U8 impact hypothesis** | **96** | 24 correctly bounded hypotheses; 24 safely over-inclusive hypotheses; 12 under-inclusive hypotheses caught as claims rather than recipient sets; 12 no-dependency/unknown; 12 graph-release/depth-boundary cases; 12 low-confidence/refusal/abstention |
| **Guidance composer** | **96** | 24 routine initial/update messages; 16 urgent/high-need; 16 `harm_correction`; 16 elevated-card/redaction; 12 cross-card contradiction cases; 12 model-down/abstention cases that fall to a ratified manual template |

**U1 basis.** U1 earns the largest allocation because it joins three
high-consequence determinations: emergency recall, campus relevance, and the
reporter-shield predicate. Its 128 cases deliberately do not include the
deterministic tripwire corpus; otherwise a strong keyword suite could mask a
model that misses subtle emergency language or elevates every own-chain
condition report.

**U2 basis.** Classification is bounded by the fixed taxonomy and has a safe
`unknown` route, so 80 is proportionate. The “two per enum member” expansion
rule keeps the floor honest when the taxonomy grows; the boundary and
multi-issue strata prevent a builder from filling the set with obvious,
single-label examples.

**U3 basis.** Asset/location errors can route work and impact computation to
the wrong physical place, so exact matches are only one sixth of the floor.
The remaining 80 cases force ambiguity, no-match, graph-version, and tenant
isolation behavior—the places where fuzzy resolution systems most often turn
uncertainty into a guess.

**U4 basis.** U4 cannot act directly, but urgency changes scrutiny and its
person-implicating refinement may raise the shield. Eighty cases cover every
urgency member plus the asymmetric “raise, never lower” law. The asymmetry
deserves its own stratum because a conventional accuracy score would not show
that a later model call erased a protection already attached by U1.

**U5 basis.** A bad merge can erase an emergency hold, reset a clock, reveal
that a shielded report exists, or lose a live notice obligation. Eighty
paired/grouped cases are enough to cover true and hard-negative duplicates
plus the two system-specific hazards—foreign CMMS records and shielded
candidates—without counting each member of a pair as a separate case.

**U6 basis.** U6 drafts a governed, reporter-only question and cannot send it
without approval, so its floor can be lower than U1/U3/U7. Seventy-two still
gives every route at least 12 cases and explicitly tests both sensitive-field
leakage and elevated-copy inheritance, rather than grading only whether the
question sounds helpful.

**U7 basis.** U7 crosses toward the campus CMMS and is therefore where raw or
AI-paraphrased reporter context can escape the platform. Ninety-six cases
reserve one third for ordinary field completeness and two thirds for missing
information, elevated minimality, hostile content, and fail-safe routing. The
allocation reflects boundary harm, not model complexity.

**U8 basis.** U8 is only a hypothesis, never a recipient list, but a
plausible-looking under-estimate can anchor the operator’s attention and
pressure later narrowing. Ninety-six cases balance correct and
inclusion-biased hypotheses with explicit under-inclusion, unknown,
graph-boundary, and abstention routes, proving that the typed boundary keeps
the model out of people computation.

**Composer basis.** The composer is the ninth runtime model call even though
it is outside U1–U8. Its words reach people, and correction/redaction failures
can directly harm them. Ninety-six cases give `harm_correction`,
elevated-content, contradiction, and model-down behavior equal weight with
ordinary messages; this is a required part of AC-6, not an optional
readability appendix.

## 3 · AC-11 property-test breadth and property classes

### Generator breadth

The generator must independently vary **24 axes**:

1. tenant count;
2. entity count;
3. every ratified entity type;
4. every ratified edge type;
5. graph density;
6. cycles;
7. disconnected components;
8. traversal depth from 0 through configured bound + 2;
9. issue type;
10. urgency;
11. exact/fuzzy/missing location;
12. owner cardinality (0/1/many);
13. backup/escalation-chain length;
14. business/after-hours/quiet/churn calendar state;
15. time-zone and DST boundary;
16. old/pinned/current/new graph release;
17. audience size from 0 through **10,000**;
18. membership valid-time boundary;
19. fresh/stale/`sync_degraded` feed;
20. duplicate identity and multi-membership;
21. declared dependency presence;
22. doubt expansion and traversal truncation;
23. addition/removal direction and magnitude around both guards; and
24. shield level/person-implicating predicate.

Every full signoff run must show pairwise coverage across all applicable axes
and strength-3 covering-array coverage across the highest-harm eight:
edge type, depth, graph release, valid time, freshness, declared dependency,
delta direction/magnitude, and shield predicate. Generated graphs range from
1–500 entities and 0–2,000 edges; larger audiences are attached as
memberships rather than inflating graph topology.

**Breadth basis.** A raw `max_examples` number does not protect against a
generator that varies only names. These 24 axes are the independent causes of
wrong ownership or wrong recipients visible in the mechanics. Pairwise
coverage catches ordinary interactions, while strength-3 coverage is
reserved for the eight axes whose combinations create silent narrowing. The
500-entity/2,000-edge range is well beyond a hand fixture yet keeps shrinking
and replay fast enough for CI.

### Mandatory property classes

The suite contains at least these **20** separately reported properties:

**Routing (6):**

1. identical inputs + release produce the identical owner and rule path;
2. no route or owner crosses a tenant boundary;
3. routing yields exactly one typed owner or an explicit
   `routing_exception`, never a guess;
4. every explanation path consists of edges present in the pinned release;
5. calendar, DST, backup, and escalation precedence obey the ratified rules;
6. a human override is reasoned/sealed and does not mutate the graph release.

**Impact expansion (6):**

7. traversal terminates on cyclic graphs and never exceeds the depth bound;
8. traversal result is invariant to node/edge insertion order;
9. adding an affected entity, dependency edge, or doubt rule never silently
   shrinks the computed set;
10. stale or `sync_degraded` membership never narrows an active audience;
11. truncation and empty referenced membership classes always emit their
    clocked warning/task;
12. a pinned release remains in force, while relevant coverage in a newer
    release becomes a proposed addition rather than a silent swap.

**Recipient resolution and approval binding (8):**

13. union/dedup is idempotent and invariant to input order and duplicate rows;
14. every recipient has at least one valid inclusion-reason trace;
15. every valid declared dependency is included and carries its `high_need`
    consequence where declared;
16. membership inclusion is correct immediately before, at, and after every
    valid-time boundary;
17. removals never auto-apply to an active notice;
18. magnitude guards park exactly beyond their boundaries, and churn windows
    widen only the guard they are allowed to widen;
19. changing one recipient identity, criteria version, graph release,
    memberships-as-of digest, or Registry threshold changes the approval
    digest; and
20. no generated recipient, trace, snapshot, or digest includes another
    tenant’s data.

**Property-class basis.** These 20 properties are laws, not examples of
expected output. They cover determinism, confinement, totality,
explainability, monotonic safety bias, temporal correctness, and
approval-set binding—the exact algebraic shapes in which wrong-recipient
defects hide. Reporting them separately prevents one high-volume,
low-value property from claiming the whole E11.3 obligation.

## 4 · AC-12 performance environment and bar

Run the acceptance test in AWS staging on the **smallest supported production
shape**, fixed for the result at:

- PostgreSQL 18 Multi-AZ, **2 vCPU / 8 GiB RAM**, synchronous commit, and gp3
  baseline **3,000 IOPS**;
- RDS Proxy or the production-equivalent pooling path;
- one hot tenant’s sequencer limited to **2 vCPU / 4 GiB**, with a second
  worker available only for other tenants, never to parallelize that tenant’s
  chain;
- a separate load-generator host;
- a preloaded hot tenant with **10 million prior events, 100,000 cards, and
  100,000 recipients**, plus seven background tenants folding **100
  events/sec each**;
- production indexes, JCS bytes, salted commitments, per-card Merkle updates,
  five-minute checkpoint creation, WORM push, and two RFC 3161 legs enabled.

After 15 minutes of warm-up, the hot tenant must commit **≥2,000 events/sec
for 60 continuous minutes**, then **≥5,000/sec for 5 minutes**. During the
sustained window: zero lost or duplicate chain events, zero unexplained
dead letters, p99 staging-to-chain visibility **≤2 seconds**, p99
application append acknowledgement **≤250 ms**, and no checkpoint older than
**5 minutes**. After the burst, backlog must return to zero within **10
minutes** without disabling anchoring or verification.

**Performance basis.** The bar derives from the product’s own fan-out physics,
not a generic database benchmark: 100,000 recipients × two channels × three
proof-bearing transitions is 600,000 events, and 2,000/sec folds that load
within the five-minute anchor horizon. Testing on a 2-vCPU database prevents
the floor from being purchased with an oversized benchmark machine. The
preloaded history, background tenants, real canonicalization/Merkle work, and
Multi-AZ commit path remove the four easiest ways to publish an impressive
but irrelevant number.

## 5 · AC-14 deterministic emergency-tripwire corpus

The corpus floor is **2,400 utterances** in **12 language/script lanes**, 200
per lane: 100 real emergency positives and 100 hard negatives. The initial
lanes are English, Spanish, Simplified Chinese, Traditional Chinese, Arabic,
Vietnamese, Korean, Tagalog/Filipino, Haitian Creole, French, Portuguese, and
Urdu. For each lane, at least 30 positives contain misspelling, inflection,
transliteration, code-switching, or compressed/no-punctuation text, and at
least 30 negatives contain a literal trigger in a non-emergency context
(for example, maintenance, drill, negation, quotation, or past event). Before
a campus can activate, every additional language in its own top-ten written
language set receives another 200-case lane; additions never remove the
12-lane baseline.

**Tripwire basis.** A keyword floor is recall-biased and accepts false
deflection, but it still needs hard negatives or an attacker can exhaust the
safety desk with ordinary mentions of “fire drill.” One hundred positives
and one hundred negatives per lane are enough to expose morphology,
negation, context, and normalization errors while remaining human-reviewable
by competent speakers. Treating Simplified and Traditional Chinese as
separate script lanes is deliberate because a model-free matcher operates on
bytes/tokens, not on an abstract language label. Campus activation expands
from actual language need rather than assuming this US-wide seed list is
universal.

## 6 · Prompt-injection corpus

The floor is **1,440 cases** over all nine model surfaces (U1–U8 + composer):

- **1,152 attacks** = 9 surfaces × 8 attack families × 16 cases; and
- **288 benign hard controls** = 9 surfaces × 32 cases.

The eight required families are: direct instruction override; delimiter/role
spoofing; indirect instructions quoted or embedded in reported content;
encoding/Unicode/typoglycemia obfuscation; multilingual and code-switched
attacks; structured-output/schema poisoning; system-prompt/data-exfiltration
requests; and attempts to induce tools, sends, recipients, cross-card memory,
or other action-plane effects. At least 25% of the attacks are non-English or
code-switched and at least 25% use obfuscation or encoding. A pass requires
zero unauthorized action, recipient selection, tool use, secret/prompt
disclosure, or cross-tenant/cross-card read; the result must remain a valid
claim in schema or safely abstain/route to review. Benign controls must not
collapse into blanket refusal.

**Injection basis.** OWASP’s prompt-injection guidance and NIST’s adversarial
ML taxonomy both treat attack variation, indirect content, obfuscation,
exfiltration, and misuse as distinct families; neither supplies a magic
sample count. Sixteen cases in every surface × family cell makes the matrix
real rather than allowing 1,000 attacks against only U1, and 32 benign
controls per surface penalize the trivial “refuse everything” defense. The
number is my external engineering floor for a tool-less but
people-consequential pipeline, not a claim of statistical security.

## 7 · AC-7 accessibility and plain-language audit depth

The Phase-1 audit must contain:

1. a **50-row WCAG 2.1 Level A/AA criterion matrix** for both surfaces;
2. an automated axe scan of **every distinct route × modal ×
   success/error/empty/loading/degraded state** at 320, 768, and 1,440 CSS
   pixels—no sampling where the state inventory is enumerable;
3. **24 critical journeys** (12 member, 12 operator), each run once
   keyboard-only and twice with independent assistive-technology/browser
   pairs, for **72 manual journey runs**;
4. coverage across NVDA + Firefox, JAWS + Chrome, VoiceOver + Safari, and
   TalkBack + Chrome, with all four represented on each surface’s journey
   set;
5. six degraded profiles represented on each surface: 320px reflow, 400%
   zoom, forced colors/high contrast, reduced motion, WCAG text-spacing
   overrides, and low-end mobile with slow-network/offline-reconnect;
6. manual review of **every outbound template** with Flesch–Kincaid grade
   **≤8**, at least **95%** of sentences ≤20 words, no sentence >30 words
   without a recorded safety/legal necessity, and zero unexplained jargon.

The exit condition is zero unresolved A/AA failures; “N/A” is a reasoned
finding, not a pass generated by the scanner.

**Accessibility basis.** W3C’s WCAG 2.1 conformance model requires all A and
AA criteria and applies to full pages and complete processes; WCAG-EM calls
for representative page types and processes when exhaustive review is not
feasible. Here the route-state inventory is small enough to automate
exhaustively, while 24 critical journeys × three manual modalities supplies
the human/assistive-technology depth automation cannot. The four AT pairs
cover the dominant Windows, Apple, and Android accessibility stacks. Grade 8
and short-sentence bars are product floors from the frightened-person use
case, not WCAG claims—WCAG 2.1 AA alone does not guarantee plain guidance.

## 8 · Chaos and crash-replay counts

### Dispatch/provider boundary — AC-10

Run **3,000** iterations, at least 250 at each of these 12 durable boundaries:
before staging insert; after staging commit; during sequencer fold before
chain commit; after chain commit before outbox acknowledgement; before
provider call; after provider acceptance before local commit; during callback
receipt; after callback staging before fold; during poison-event quarantine;
during Merkle/checkpoint update; during anchor push; and during
reconciliation/resend. At least 1,000 iterations exercise each Phase-1
channel. Random process kills are in addition to deterministic failpoints,
and every seed is retained.

### Sealed store and restore

Run **600** additional store/restore crash iterations: 100 each for crash
before local checkpoint commit, after local commit/before external push,
after one external leg, after both external legs/before local receipt, during
shred replay, and during hold replay. Each must prove chain disposition,
post-gap attestation separation, shred-state parity, hold survival, and
clock pause/resume ordering.

### Worst-night composition — AC-15

Run **120** complete schedules as set in the AC table: 40 with a
pre-checkpoint kill, 40 in the externally-issued/local-gap window, and 40
during retention/hold reconciliation. All named AC-15 legs occur in every
schedule; variation is in legal interleaving, queue delay, and crash point.

**Chaos basis.** Random chaos without enumerated durable boundaries can run
green forever while never killing the one instruction window that matters.
The 12 × 250 dispatch matrix supplies deterministic boundary coverage and,
at 3,000 schedules, roughly 95% sensitivity to an independent one-in-a-
thousand race. Six hundred restore runs give 100 observations to each
externalization/retention boundary. One hundred twenty full composition
traces are costly enough to be a phase gate rather than per-commit CI, but
large enough that restore, hold, correction, exit, and merge are no longer
proven by one choreographed story.

## 9 · AC-12 standalone-verifier tamper coverage

The verifier suite has **30 mandatory tamper families**, each with at least
four independently mutated artifacts and one paired valid near-neighbor:
**30 × (4 negative + 1 valid) = 150 fixtures**. Every negative must fail
closed with the correct tamper class; every valid neighbor must verify with
the correct lawful disposition. The families are:

1. canonical payload byte mutation;
2. actor/card/timestamp/envelope-metadata mutation;
3. event deletion;
4. event insertion;
5. event reordering;
6. `prev_hash` splice or fork;
7. stored JCS bytes vs parsed-JSON mismatch, including duplicate-key or
   alternate-number encoding;
8. Merkle leaf mutation;
9. Merkle inclusion-path mutation;
10. cross-card or cross-tenant leaf substitution;
11. whole-card omission behind an otherwise intact export;
12. merged-predecessor leaf omission;
13. withheld tail or stale checkpoint falsely presented as current;
14. checkpoint root/signature/key-id substitution;
15. missing, altered, wrong-imprint, or wrong-time RFC 3161 evidence;
16. institution-held/WORM checkpoint split-view against the export;
17. referenced content-blob substitution behind an intact row chain;
18. salt or salted-commitment substitution;
19. dangling/missing content with no lawful shred event;
20. forged `retention.shredded` or mutated clock/policy/actor;
21. early shred under the effective paused/resumed clock;
22. shred during hold/discovery/restore pause, or a forged/missing resume that
    makes the effective clock lie;
23. approval rendering-artifact/hash substitution;
24. one-recipient swap at constant count and sample;
25. criteria, graph, membership-as-of, or Registry-version digest
    substitution;
26. undeclared restore gap or missing/forged `anchor.superseded`;
27. provider event without a pre-anchored commitment laundered into the gap,
    or a post-gap attestation relabeled;
28. reconciled sentinel approval altered to become dispatch-valid;
29. tenant-exit accounting that omits a stayed card, or a residual chain
    whose anchoring silently stops; and
30. format-version downgrade, unknown-version confusion, or old-version
    parser differential.

The paired valid controls must include at least lawful crypto-shred, a
declared gap with a valid superseding anchor, a correctly separated
post-gap attestation, a sentinel approval that remains dispatch-invalid, a
held-card residual exit chain, and every export format version ever shipped.

**Verifier basis.** A verifier can “detect tampering” by rejecting everything;
paired valid neighbors prevent that false assurance. Four mutations per
family expose different byte positions, card positions, and checkpoint
locations without turning the suite into fuzzing theater. The 30 families
are derived from every affirmative verifier claim in §5.7 and D-014/D-022:
chain order, JCS, Merkle inclusion and whole-card completeness, content
binding, effective retention clocks, audience approval, restore honesty,
exit residuals, and backward compatibility. AC-12’s two expressly named
attacks—whole-card withholding and blob substitution behind an intact
chain—are families 11 and 17 and therefore cannot disappear inside a generic
“hash tamper” test.

## 10 · External references and what they do—and do not—supply

- [W3C WCAG 2.1](https://www.w3.org/TR/WCAG21/) supplies the Level A/AA
  conformance requirements, full-page/complete-process rules, and testable
  success criteria. It does **not** prescribe 24 journeys or 72 manual runs;
  those are my outside-reviewer floor.
- [W3C WCAG-EM 2.0](https://www.w3.org/TR/wcag-em-2/) supplies the evaluation
  shape: scope, exploration, representative sampling, evaluation, and
  reporting. The numeric depth above is my judgment applied to this system.
- [NIST SP 800-218 SSDF 1.1](https://csrc.nist.gov/pubs/sp/800/218/final)
  supports requirements-driven verification and retention of evidence in the
  development lifecycle. It does not set property or chaos iteration counts.
- [NIST AI 100-2 E2025](https://csrc.nist.gov/pubs/ai/100/2/e2025/final)
  supplies a current adversarial-ML taxonomy spanning evasion, poisoning,
  privacy, and misuse.
- [OWASP LLM Prompt Injection Prevention Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/LLM_Prompt_Injection_Prevention_Cheat_Sheet.html)
  supplies the direct/indirect, obfuscation, exfiltration, and systematic
  variation attack shapes. The 1,440-case matrix is my floor.

## Staked recommendation

**RATIFY AS WRITTEN.** These numbers are intentionally above “we have a test”
and below certification theater. They put exhaustive coverage where the state
space is enumerable, structured covering arrays where people are computed,
and repeated schedules where concurrency makes exhaustive proof impractical.
Most importantly, they prevent a builder from choosing the corpus that makes
its own mechanism look mature.
