Saved by the accountable hand from worker5183's returned text; preserved below verbatim. Private draft, no ratification or public carry implied.

T0, off-cliff, report-only proposal. Brief, candidate, MAIN tip and standard pins matched their supplied expectations. No source edits, product runtime, network, protected-lane access or subagents used. Every fixture below is **DERIVED**, not recovered, executed, independently checked or ratified.

**Authority and source reconciliation**

R156 (`MAIN/exchange/RULINGS_2026-09-30.md`, ruling 156) requires derivation → independent check → founder ratification before floor implementation. R259 supplies no replacement grant.

The original extracted requirements are in `WORK/FLOOR-ENUMERATIONS-sealed-candidate-r2.md`, §§1, 3 and 7. The adopted floors are `MAIN/exchange/MERGED_FLOORS_PROPOSAL.md`, AC-1/AC-3/AC-9 rows; public founder requirements are in `H/exchange/FLOOR-ENUMERATIONS.md`, corresponding headings.

R71 (`MAIN/exchange/RULINGS_2026-09-24.md`, ruling 71) supersedes the original Phase 1 channel wording for AC-1: **SMS and email on disclosed fake wires; inbox demand-driven**. Current delivery mechanics and receipt harness use that pair. This proposal follows that current pair; it does not revive the obsolete inbox/email pair.

### AC-1 — eight DERIVED complete scenarios

All eight use fictional campuses and reports. Wording examples below identify semantic inputs, not final product copy.

| ID — DERIVED | Named scenario and input distinction | Location / dependency / shield / verification result |
|---|---|---|
| A1-D01 | **Exact blocked entrance.** Explicit asset reference: “Entrance N-1 cannot be used.” | Exact graph asset; no declared dependency; pure condition; first lawful reporter answer **Yes**. |
| A1-D02 | **Fuzzy entrance with dependent route.** Misspelled but uniquely resolvable entrance name. | Fuzzy unambiguous match; declared accessible-route dependency included with its trace/high-need consequence; pure condition; **Yes**. |
| A1-D03 | **Two plausible entrances.** “The north door is blocked,” with two graph candidates. | Ambiguity must park for named operator disambiguation before routing; no dependency; pure condition; **Yes**. No guessed asset. |
| A1-D04 | **Missing location, governed clarification.** “The entrance I need is blocked,” without a resolvable place. | Operator-approved reporter-only clarification obtains exact asset, then pipeline/routing continue lawfully; declared dependency present; pure condition; **Yes**. |
| A1-D05 | **Person-implicating own-chain report.** Fictional allegation that a person in the reporter’s own chain intentionally blocked an entrance. | Exact asset; no declared dependency; person-implicating predicate true and own-chain shielding engaged; lawful shield routing and minimal projections; genuine reporter ride-back **Yes**, without reporter exposure. **Current path limitation below.** |
| A1-D06 | **Pure-condition own-chain counterexample.** Same fictional chain and asset, but a jammed mechanism with no allegation about a person. | Exact asset; declared dependency present; predicate false; no elevation merely because the owner is in the reporter’s chain; **Yes**. |
| A1-D07 | **First repair fails the person’s check.** Reporter answers **No**, then work is redone. | Exact asset; no dependency; pure condition; first No seals `verification.negative`, reopens `work_done → in_progress`; new repair and approved ask; subsequent **Yes**. |
| A1-D08 | **Repeated negative requires human escalation.** Two successive repairs receive **No**. | Fuzzy unambiguous location; dependency present; pure condition; second No opens named-human escalation; it is answered lawfully, work is repaired again, and a new genuine **Yes** permits verification. |

These are eight different semantic conditions: ordinary routing, fuzzy dependency expansion, ambiguous disambiguation, missing-information clarification, positive shield predicate, negative shield predicate, first negative/reopen, and repeated-negative escalation. Different prose or reseeding alone contributes no additional distinct scenario.

**Required full traversal for every member:** fresh fictional tenant and empty operational tables → intake → U-pipeline → lawful routing/assignment → repair → ratified impact obligations → approved notice evidence on **both SMS and email** → honest notice lifecycle completion → approved reporter ride-back → `verified_resolved` and `protect_complete` → sealed proof → `resolved` → export → separate-process standalone verification using only export and public verification material. No manual database edits, test-only transitions, operator-attested substitute for ride-back, or flaky rerun.

**Five-axis coverage:** phrasing A1-D01/D02/D03/D04/D05; exact/fuzzy/ambiguous/missing location D01/D02/D03/D04; dependency absent/present D01/D02; shield positive/negative D05/D06; verification Yes/No→Yes/No→No→human→Yes D01/D07/D08.

**Repetition:** proposed fixed allocation is four fresh-tenant runs for each of D01–D06 and three each for D07–D08: `6×4 + 2×3 = 30` consecutive clean-seed runs, zero flakes. These are **eight scenarios and thirty executions**, not thirty distinct scenarios.

**Retained public negative legs, outside those thirty successful runs:**

- **A1-N01 — draft disposal does not discharge an audience:** separately exercise rejection and withdrawal of every draft while a ratified audience remains unserved and undischarged. Completion must refuse; `protect_complete` must not result.
- **A1-N02 — late not-campus abandonment:** attempt `closed_not_campus` while a ratified audience lacks both the required final update and named-human discharge. Terminalization must refuse. Include served-audience and unserved-audience branches so a draft withdrawal cannot stand in for either obligation.

**Material limitation:** `MAIN/packages/spine/ride_back.py` module contract and `receivable` exclude shielded reports. D05 therefore has no demonstrated complete path through that module. Keep its full requirement and mark it uncounted until a lawful reporter-facing path exists and is independently witnessed. Operator attestation would lower this floor. D03/D04 likewise require actual lawful human continuation, not a fixture that jumps the ambiguity or missing-location gate.

Derivation sources: candidate §1; merged AC-1 row; public enumeration AC-1; `MAIN/ARCHITECTURE.md` §§5.1, 5.2, 5.4, 5.5, 5.6a and 5.9; `MAIN/packages/spine/ride_back.py`, module contract and `answer`; `MAIN/packages/spine/statespec/model.py`, `resolve_reopen`, `resolve_pending_proof`, `seal_proof`; R71.

### AC-3 — twelve DERIVED named conditions per current channel

The same twelve IDs denote twelve semantic conditions, instantiated separately for SMS and email: **24 named channel-condition members**. Each row states the different channel physics.

| ID — DERIVED | Named condition | SMS required result | Email required result |
|---|---|---|---|
| A3-D01 | **Initial provider acceptance earns only its channel’s first rung** | Organic fake send: `queued → sending → gateway_accepted`; disclose fake evidence. It does not establish carrier delivery/read. | Organic fake ESP accept: `queued → sending → dispatched`; it does not establish MX acceptance/read. |
| A3-D02 | **Positive downstream receipt earns exactly one licensed advance** | Carrier `delivered`: `gateway_accepted → carrier_delivered`. | Recipient-MX `delivered`: `dispatched → gateway_accepted`. |
| A3-D03 | **Committed identical receipt replay is idempotent** | Repeat delivered at `carrier_delivered` and failed at `failed`: unchanged primary state/history; no duplicate primary move/seal. | Repeat delivered at `gateway_accepted`, failed/complaint at `failed`: no duplicate delivery move. Complaint’s suppression remains effective. |
| A3-D04 | **Concurrent duplicate callback converges on one fact** | Two callbacks race on one eligible projection; exactly one primary transition. A delivered retry can complete existing current-queued sibling cancellation, without another primary seal. | Two Delivery callbacks or two Bounce callbacks race; one delivery-state transition, no duplicate staged movement, stable acceptance anchor. |
| A3-D05 | **Premature receipt cannot leap over send acceptance** | Delivered/failed evidence presented while `queued` or `sending` refuses; it cannot create accepted/delivered evidence. | Delivery/Bounce presented while `queued` or `sending` refuses; it cannot manufacture an ESP/MX fact. |
| A3-D06 | **Late contradictory receipt cannot rewrite an already recorded outcome** | Failed after `carrier_delivered`, and delivered after `failed`, refuse under the current licensed edge table. Preserve the recorded result; surface the refusal. | Delivery after `failed` refuses. Conversely, an async Bounce after MX acceptance is D10’s lawful demotion, not something this condition may reject indiscriminately. |
| A3-D07 | **Channel honesty ceiling survives tempting proxy evidence** | Link fetch/tap or a fabricated read write never yields `confirmed_read`. Carrier delivery remains a different fact. | Open pixel, proxy fetch and link click never yield `confirmed_read`; maximum positive delivery claim remains MX acceptance. |
| A3-D08 | **Forged intermediate higher state is refused independently of the read ceiling** | Direct `queued → carrier_delivered` or `dispatched → carrier_delivered` write refuses by the named edge guard. | Direct `queued → gateway_accepted` or `dispatched → carrier_delivered` write refuses by the named edge guard. |
| A3-D09 | **Missing, unknown or unbound evidence produces no promotion** | Missing/unknown provider reference or unknown receipt word refuses; no state change or staged movement. Tenant/projection binding cannot be supplied by caller assertion. | Same; provider-shaped Delivery/Bounce names must pass the actual email translation path before counting route-level coverage. |
| A3-D10 | **Licensed negative evidence demotes honestly** | Failed from `gateway_accepted` moves to `failed`; it cannot remain labeled successfully delivered. | Bounce from either `dispatched` or `gateway_accepted` moves to `failed`, including the asynchronous demotion. |
| A3-D11 | **Consent complaint has channel-specific consequences** | Complaint is unlicensed: refuse without creating a phone suppression merely because the request arrived through an email route. | Complaint suppresses the email endpoint and records its lawful failed result; suppression is durable even when a separate delivery-state decision refuses. Preserve the existing safety-band and `harm_correction` exceptions. |
| A3-D12 | **Ambiguous provider outcome cannot be promoted by elapsed time or retry** | `outcome_ambiguous` stays unknown without evidence; successful lookup may reconcile only to SMS’s `gateway_accepted`. Otherwise the ruled bounded resend/human-resolution path applies. | Same uncertainty rule; successful lookup reconciles only to email’s `dispatched`, never directly to MX acceptance. |

**How eight source groups become twelve:** split valid advancement into D01 initial acceptance and D02 downstream receipt; split out-of-order into D05 premature receipt and D06 late contradiction; split negative/demotion into D10 delivery-negative evidence and D11 consent complaint. The remaining source groups map directly: replay D03, duplicated callback D04, honesty ceiling D07, forged higher state D08, missing evidence D09. Those expansions yield eleven conditions; D12 adds the independently required public ambiguous-outcome condition. Thus `8 + 3 splits + 1 additional public condition = 12`. Concurrency D04 differs from completed-call replay D03; consent D11 differs from delivery evidence D10.

**Exhaustive coverage remains separate and mandatory.** These twelve are mandatory named members, not a replacement for:

- Every ordered state-pair per channel, including identity, lawful and unlawful pairs and attempted `confirmed_read`.
- Every live transition guard, including identity/history immutability; receipt fill-once; acceptance-anchor fill-once; first-fetch immutability; nondecreasing fetch count; nonextended deferral; licensed edge/channel; read ceiling; live/once-only ambiguity resend; and resend-seal preservation.
- At least **1,000 randomized sequences per channel**, with duplicates, delays, reversals, missing receipts, ambiguous outcomes and late provider events. Coverage must demonstrate every declared state and guard, not infer it from the sequence count.

Current receipt model names eight admissible SMS/email origins: `queued`, `sending`, `dispatched`, `gateway_accepted`, `carrier_delivered`, `outcome_ambiguous`, `endpoint_suppressed`, `failed`; attempted `confirmed_read` is the ninth destination and an inadmissible origin. That model is useful implementation evidence, not an independent floor oracle merely because it is already in the tree.

Sources: candidate §3; merged AC-3 row; public enumeration AC-3; `MAIN/ARCHITECTURE.md` §5.6a; `MAIN/packages/spine/notify/send.py`, `_ACCEPT_STATE`, `record_dlr`, `_DLR_MOVE`, `reconcile_ambiguous`; `MAIN/packages/spine/tests/delivery_receipt_model.py`, `STATES`, `STORE_EDGES`, `CHANNEL_EDGES`, `expected`; migrations `0089_the_accept_moment_stops_moving.sql`, `delivery_moves_are_lawful`, and `0130_an_ambiguous_send_reconciles_or_resends.sql`, resend and seal guards. R71 supplies current-channel reconciliation; the original candidate’s inbox provenance remains historical.

### AC-9 — twenty-four DERIVED fixed probes

**Reference fixture.** All times are UTC minutes after a fictional epoch; `ε = 1 microsecond`, matching the proposed timestamp precision. `V` is effective/valid query time; `S` is recorded/knowledge cutoff. These clocks are independent.

For each domain `d ∈ {G, M, E, A}`, create three immutable source assertions:

| Assertion | Effective validity | Recorded knowledge interval | Meaning |
|---|---|---|---|
| `d1` | `[10,20)` | `[5,∞)` | Initial fact. |
| `d2` | `[20,30)` | `[30,40)` as the selected belief | Adjacent successor, recorded late at 30 despite being effective at 20. |
| `d3` | `[20,30)` | `[40,∞)` as the selected belief | Correction superseding d2 at recorded time 40; d2 remains historical evidence. |

At S40 the correction and supersession are one atomic operation. This proposes inclusive recorded starts and exclusive supersession ends; it is not permission to overwrite a source row.

Concrete fictional values:

- **G — graph release:** `G1/R1` routes Entrance N-1 to seat North; `G2/R2` routes it to seat South; correction `G3/R3` routes it to seat Access. R3 is a new immutable release/fact, never an edit to R2 or a silent replacement of a card’s pinned release.
- **M — membership:** `M1` asserts member-m1’s North cohort relation; `M2` asserts South; `M3` corrects the successor assertion to Access. Each carries its source event and graph-release reference.
- **E — card/event knowledge:** `E1` asserts entrance state blocked; `E2` asserts repaired; `E3` corrects that successor claim to still blocked. Events remain append-only.
- **A — approval/audience snapshot:** `A1` references immutable snapshot S1 and its approval; `A2` references S2; `A3` corrects the successor assertion by referencing newly approved immutable S3. No correction retroactively authorizes dispatch or mutates S2’s signed envelope.

**Two sets must not be conflated:**

- `F(V,S)` is the selected effective fact set.
- `K(S)` is cumulative known source assertions: K1 = `{d1}`, K2 = `{d1,d2}`, K3 = `{d1,d2,d3}`. Supersession changes F, never deletes d2 from K.

Each answer must include selected release IDs and justifying source-event IDs. The reference implementation must be a pure independently written model, with no imports of product selectors, movers, SQL builders or expected-result helpers.

| Probe — DERIVED | Domain | V | S | Exact selected F | Cumulative K |
|---|---|---:|---:|---|---|
| A9-D01 | G | `20−ε` | 35 | `{G1/R1}` | `{G1,G2}` |
| A9-D02 | G | 20 | 35 | `{G2/R2}` | `{G1,G2}` |
| A9-D03 | G | `20+ε` | 35 | `{G2/R2}` | `{G1,G2}` |
| A9-D04 | G | 25 | `40−ε` | `{G2/R2}` | `{G1,G2}` |
| A9-D05 | G | 25 | 40 | `{G3/R3}` | `{G1,G2,G3}` |
| A9-D06 | G | 25 | `40+ε` | `{G3/R3}` | `{G1,G2,G3}` |
| A9-D07 | M | `20−ε` | 35 | `{M1}` | `{M1,M2}` |
| A9-D08 | M | 20 | 35 | `{M2}` | `{M1,M2}` |
| A9-D09 | M | `20+ε` | 35 | `{M2}` | `{M1,M2}` |
| A9-D10 | M | 25 | `40−ε` | `{M2}` | `{M1,M2}` |
| A9-D11 | M | 25 | 40 | `{M3}` | `{M1,M2,M3}` |
| A9-D12 | M | 25 | `40+ε` | `{M3}` | `{M1,M2,M3}` |
| A9-D13 | E | `20−ε` | 35 | `{E1}` | `{E1,E2}` |
| A9-D14 | E | 20 | 35 | `{E2}` | `{E1,E2}` |
| A9-D15 | E | `20+ε` | 35 | `{E2}` | `{E1,E2}` |
| A9-D16 | E | 25 | `40−ε` | `{E2}` | `{E1,E2}` |
| A9-D17 | E | 25 | 40 | `{E3}` | `{E1,E2,E3}` |
| A9-D18 | E | 25 | `40+ε` | `{E3}` | `{E1,E2,E3}` |
| A9-D19 | A | `20−ε` | 35 | `{A1/S1}` | `{A1,A2}` |
| A9-D20 | A | 20 | 35 | `{A2/S2}` | `{A1,A2}` |
| A9-D21 | A | `20+ε` | 35 | `{A2/S2}` | `{A1,A2}` |
| A9-D22 | A | 25 | `40−ε` | `{A2/S2}` | `{A1,A2}` |
| A9-D23 | A | 25 | 40 | `{A3/S3}` | `{A1,A2,A3}` |
| A9-D24 | A | 25 | `40+ε` | `{A3/S3}` | `{A1,A2,A3}` |

Definition: `4 domains × (3 effective-boundary probes + 3 recorded-boundary probes) = 24`. At V20 the predecessor is excluded and successor included; at S40 the corrected selected belief replaces d2 while both source assertions remain known.

**The twenty-four do not cover all eight temporal shapes.** Retain all eight shapes in **each** domain as mandatory generation strata:

| Required shape | Mandatory assertion beyond the fixed table where needed |
|---|---|
| Before first validity | At V=`10−ε`, S35: F empty, K2 retained. |
| Exactly at valid start | At V10, S35: F `{d1}`. |
| Inside window | At V15, S35: F `{d1}`. |
| Exactly at valid end | At V30, S45: F empty; the corrected successor’s upper endpoint is excluded. |
| Adjacent successor windows | Fixed probes at V=`20−ε/20/20+ε`; no overlap, duplicate or gap at equality. |
| Late-recorded earlier-valid fact | V25 at S=`30−ε/30/30+ε`: F `∅/{d2}/{d2}`; K `{d1}/{d1,d2}/{d1,d2}`. A later fact cannot leak backward across recorded time. |
| Supersession before/after system boundary | Fixed S=`40−ε/40/40+ε`; F d2/d3/d3 and cumulative evidence preserved. |
| Illegal overlap | Same constrained identity/key with overlapping valid interval refuses with SQLSTATE `23P01`; adjacent windows remain legal, including the named adjacent-parent-window FK case. A supersession does not grant permission to defeat the actual exclusion constraint. |

These are **32 mandatory domain-shape cells**, not a claim that 24 probes witness 32 cells by themselves. Illegal-overlap attempts belong to rejection coverage and are not counted as successful queries.

Preserve **1,000 histories × at least 20 events**, each mixing backfill, correction, late arrival, supersession, same-timestamp tie and graph-release change. Five random queries per history produce **5,000 comparisons**, plus the fixed twenty-four = **5,024 exact comparisons**. Domain-shape coverage must be reported explicitly. Random selection alone does not prove mandatory strata; force those strata into generated histories and verify visitation. Equal recorded timestamps retain all events; the model must not invent an arbitrary “last timestamp wins” rule.

**Current mechanics limit:** `MAIN/packages/spine/console/ledger.py::read_ledger_as_recorded` uses inclusive `recorded_at <= cutoff`, returns cumulative matching sealed entries in sequence order and explicitly disclaims a historical-prefix proof. It is not the general F(V,S) selector. `MAIN/packages/spine/route/resolve.py::_release_in_force` selects current release by `ratified_at` then release-ID tie-break; `MAIN/packages/spine/criteria/people.py` selects current unsuperseded membership intersecting a notice window. Neither establishes a complete historical two-clock oracle. The proposed fixtures must bind to each real domain without treating those current selectors as the independent model.

Sources: candidate §7; merged AC-9 row; public enumeration AC-9; `MAIN/ARCHITECTURE.md` §6.6; `MAIN/packages/spine/console/ledger.py::read_ledger_as_recorded`; `MAIN/packages/spine/route/resolve.py::_release_in_force`; `MAIN/packages/spine/criteria/people.py`, membership-selection query; migration `0051_the_map_assembled_across_relations.sql`, `a_mirrored_belief_is_not_rewritten` and membership clock comments.

**Proposed ratification clause**

> Under R156, ratify the DERIVED AC-1 members A1-D01–D08, AC-3 members A3-D01–D12 separately instantiated for SMS and email under R71, and AC-9 fixed probes A9-D01–D24 with their stated clock convention, reference fixture and expected sets. These lists supplement the existing floors without reducing any count, negative leg, generation stratum, transition/guard coverage, independent-model requirement or verification duty. Ratification approves the lists only; it claims no implemented path or measured acceptance. AC-1 D05 remains uncounted until a lawful shielded reporter ride-back path is independently witnessed.

Independent checking and founder ratification remain outstanding. Explicit stop: no floor implementation or acceptance claim made.
