# Private parent save — worker5183 round2 report, verbatim.

T0, off-cliff, report-only correction. Round-two brief hash matched; MAIN remains at the specified tip. I read the independent review whole and the cited R161/R132 rulings. No edits, product runtime, network, protected-source access or subagents.

**Replacement scope:** preserve the original report as history. Replace its entire AC-3 section and proposed ratification clause with the text below. Replace AC-9’s literal recorded-time fixture convention with the database-stamp binding below; its twenty-four probe IDs, effective-time positions, expected fact identities and retained generation/count obligations survive under that binding. AC-1 is unchanged, including uncounted D05.

The original AC-3 proposal incorrectly used the implementation’s SMS ladder. R161 expressly rejects that ladder. The replacement derives expectations from R161 and the architecture’s evidence table; current code agreement cannot override either.

## Corrected AC-3 — twelve DERIVED conditions per channel

Current Phase 1 channels are **SMS and email**, following R71. Original inbox/email provenance remains historical; inbox’s separate demand-driven obligation is not substituted into this floor.

**Normative rungs:**

- SMS provider acceptance → `dispatched`; carrier `delivered` report → `gateway_accepted`, the SMS ceiling. Neither is confirmed read.
- Email ESP acceptance → `dispatched`; recipient-MX SMTP 250 → `gateway_accepted`; bounces may demote. Email never claims confirmed read.
- `carrier_delivered` is an implementation/legacy or future vocabulary item, **not a current normative SMS acceptance rung or an additional credited rung above `gateway_accepted`**.

Every member below is **DERIVED**, not recovered, implemented, measured, independently approved or ratified.

| ID — DERIVED | Named condition | SMS required result under R161 | Email required result |
|---|---|---|---|
| A3-D01 | **Provider acceptance establishes dispatch only** | An organic disclosed fake provider acceptance yields `queued → sending → dispatched`. No carrier receipt means no `gateway_accepted`, no “reached” credit and no suppression of the applicable unreached/last-inch duty. | Organic ESP acceptance yields `queued → sending → dispatched`; it establishes no recipient-MX acceptance. |
| A3-D02 | **Downstream delivery evidence earns the ceiling** | A carrier `delivered` report for the bound dispatched projection permits `dispatched → gateway_accepted`. No further `carrier_delivered` promotion is credited. | Recipient-MX delivery evidence permits `dispatched → gateway_accepted`. |
| A3-D03 | **Completed identical receipt replay is idempotent** | Replay carrier-delivered evidence at `gateway_accepted`, and replay the same recorded failure at `failed`: preserve the primary state/history and acceptance anchor, with no duplicate primary transition or seal. Any existing sibling consequence must use the corrected carrier-evidence rung. | Replay Delivery at `gateway_accepted`, or Bounce/Complaint at `failed`: no duplicate delivery movement. Complaint suppression remains effective. |
| A3-D04 | **Concurrent duplicate callbacks converge on one fact** | Racing carrier-delivered callbacks against one `dispatched` projection yield one `gateway_accepted` transition, not duplicate transitions or a higher state. Delivery-triggered sibling consequences must depend on that carrier evidence, not provider acceptance. | Racing Delivery callbacks or racing Bounce callbacks produce one corresponding transition; no duplicate staged movement or acceptance-anchor change. |
| A3-D05 | **Premature downstream receipt cannot replace missing dispatch evidence** | A delivery/failure callback presented while `queued` or `sending` cannot manufacture the missing provider-acceptance history or jump to `gateway_accepted`. Refuse the unsupported transition visibly. | Delivery/Bounce while `queued` or `sending` cannot manufacture ESP acceptance or MX evidence. |
| A3-D06 | **Late contradiction cannot silently rewrite a recorded outcome** | A delivered report after `failed`, or a failure contradicting an already recorded carrier-delivered fact at `gateway_accepted`, must not silently replace the prior outcome or invent a higher rung. Preserve the existing late-contradiction refusal/recordability limitation, translated to R161’s names. | Delivery after `failed` refuses. An asynchronous Bounce after `gateway_accepted` is instead the expressly licensed D10 demotion; generic “no regression” logic must not block it. |
| A3-D07 | **Honesty ceiling survives read proxies and legacy higher labels** | Fetch, tap, open proxy or arbitrary state assertion never produces `confirmed_read`. A `carrier_delivered` label cannot become a credited state above SMS’s `gateway_accepted` ceiling. | Pixel opens, proxy fetches and link clicks never produce `confirmed_read`; no `carrier_delivered` rung is credited. Ceiling remains MX acceptance. |
| A3-D08 | **Forged intermediate promotion fails independently of read protection** | Attempt `queued → gateway_accepted` without the dispatch/carrier evidence chain. It must refuse; blocking only `confirmed_read` is insufficient. A provider’s “accepted” word cannot be relabeled as the carrier’s “delivered” report. | Attempt `queued → gateway_accepted`, or treat ESP acceptance as MX delivery. Both must refuse independently of the read ceiling. |
| A3-D09 | **Missing, unknown or unbound evidence cannot promote** | Missing/unknown provider reference, unknown receipt word, wrong-tenant binding or caller-selected projection cannot yield `gateway_accepted`. Provider acceptance alone still means only `dispatched`. | Same binding rules; provider-shaped Delivery/Bounce names must pass the actual email translation path before route-level coverage is credited. |
| A3-D10 | **Licensed negative evidence records failure honestly** | A bound failure report before any carrier-delivered fact moves `dispatched → failed`. Do not retain the old `gateway_accepted → failed` case as the ordinary pre-delivery SMS failure case: R161 moved provider acceptance down to `dispatched`. Post-carrier contradiction remains D06. | Bounce from `dispatched → failed`, and asynchronous Bounce from `gateway_accepted → failed`, are both mandatory. |
| A3-D11 | **Consent complaint has channel-specific consequences** | An email Complaint must not suppress a phone or change its SMS delivery state. Refuse an unlicensed SMS complaint without treating provider acceptance as reach. | Complaint suppresses the email endpoint and follows the licensed failed-state path. Suppression remains durable even when a separate state decision refuses. Preserve the existing safety-band and `harm_correction` exceptions. |
| A3-D12 | **Ambiguity reconciliation earns only evidenced facts** | Provider-message-list evidence that the provider accepted an ambiguous send permits reconciliation only to `dispatched`, not `gateway_accepted`. Only separately bound carrier-delivered evidence earns the latter. Elapsed time or resend alone grants neither reach nor read; preserve bounded retry and named-human unknown-outcome duties. | ESP acceptance discovered by lookup likewise reconciles only to `dispatched`; recipient-MX evidence is separately required for `gateway_accepted`. Preserve bounded retry and unknown-outcome duties. |

The twelve conditions are instantiated separately on both channels: **12 × 2 = 24 named channel-condition members**.

**Derivation from the eight source groups:** valid advancement splits into D01/D02; out-of-order splits into D05/D06; negative/demotion splits into D10/D11. Replay maps to D03; duplicated callback to D04; honesty ceiling to D07; forged higher state to D08; missing evidence to D09. These expansions produce eleven conditions; D12 adds the independently required public ambiguous-outcome condition: `8 + 3 splits + 1 = 12`. Completed replay and concurrent duplication are different execution conditions; complaint consent and delivery failure have different evidence and consequences.

**State/guard coverage replacement**

The named twelve remain mandatory members of:

- Exhaustive ordered state-pair coverage **per channel**.
- At least **1,000 randomized event sequences per channel**, including duplicates, delays, reversals, missing receipts, ambiguity and late provider events.
- Explicit visitation of every declared state and transition guard.

The original report’s eight-origin/ninth-destination census describes the existing implementation model; it is **not** the normative state census after applying R161. In particular, `carrier_delivered` cannot be counted as a lawful current SMS origin merely because an old fixture inserts it. Test its channel-invalid/legacy use explicitly, while exhaustively covering the complete state vocabulary and creation/update refusal paths applicable to the eventual implementation. No state or pair disappears from coverage through renaming.

The independent expectation model must distinguish:

1. Structural state-pair admissibility.
2. Evidence authorization for a callback or reconciliation.
3. The channel ceiling.
4. Historical bookkeeping guards and side effects.

A structurally available edge does not prove the evidence required to take it. Current schema/product behavior that conflicts with R161 remains a failing implementation discrepancy, not a new expected result.

Keep explicit probes for history identity; receipt fill-once; acceptance-anchor fill-once; first-fetch immutability; nondecreasing fetch count; deferral limits; permitted edge/channel; ceilings; live and once-only ambiguity resend; and resend-seal preservation. Regenerate their expectations from the applicable law and corrected state meanings. Do not copy the old `_DLR_MOVE`, `_ACCEPT_STATE` or `store_move` as the independent oracle.

R161’s reach consequence must be witnessed alongside the ladder: **provider-accepted SMS without carrier-delivered evidence does not count as reached**. The applicable timeout and last-inch duties remain live, subject to the separately specified status-brownout damping rules. A receipt-visibility incident and actual submission failure remain different cases.

**Implementation discrepancy retained:** current `send.py::_ACCEPT_STATE`, `_DLR_MOVE`, the receipt reference model and the ambiguity-reconcile channel edges still reflect the older SMS ladder. Their correspondence is not evidence of compliance. R161’s own hand-reading says that until SMS-1 lands, no unit promises a person “reached” on SMS. This report does not implement that cure or claim it has landed.

Sources: `MAIN/exchange/RULINGS_2026-09-24.md`, ruling 71; `MAIN/exchange/RULINGS_2026-09-30.md`, ruling 161 and its hand-reading; `MAIN/ARCHITECTURE.md`, §5.6a; candidate §3; merged AC-3 row; public enumeration AC-3. Current-code discrepancy: `MAIN/packages/spine/notify/send.py`, `_ACCEPT_STATE`, `_DLR_MOVE`, `record_dlr`, `reconcile_ambiguous`; receipt-model module contract; migration 0130’s channel-specific reconciliation edges.

## AC-9 replacement — bind recorded boundaries to database observations

The original `S5/S30/S40` values are **schematic ordering labels only**. They must never be inserted as belief-clock values, supplied through an application override, substituted for database clocks, or used to backdate approval authority.

R132 requires the as-of read and independent reference model to use the **database-stamped belief-time pair from the start**, alongside retained source claims. The following is the required binding protocol for each domain `d ∈ {G,M,E,A}`:

1. **Verify the domain’s actual contract before counting.** Identify its real constrained identity/key, effective interval semantics, database-stamped knowledge-start and knowledge-end fields, timestamp precision, and supersession mechanism. Verify that the writer cannot forge or rewrite those system stamps. An application-supplied `mirrored_at`, `superseded_at` or `ratified_at` is not established as R132-compliant merely because it looks like a timestamp. A default `now()` alone does not prove nonforgeability.
2. **Write in real execution order.** Create d1 through the lawful path, commit, and read its actual database-generated knowledge-start stamp back as `s1[d]`. Then create the late-recorded successor d2, commit, and read `s2[d]`. Finally perform d2’s lawful supersession and creation of d3 atomically, commit, and read both the closure stamp and d3 start stamp as `s3[d]`. Keep source-provided effective/currency claims separately.
3. **Bind the model to observations.** The independently written model receives immutable fixture meanings plus returned database stamps and source-event/release identifiers. It computes expected answers from those inputs; it does not ask a product selector for the expected answer.
4. **Verify boundary premises.** For the proposed atomic correction, d2’s database-stamped knowledge end and d3’s start must share the correction boundary. If the domain implements a different lawful representation, reconcile it explicitly before using this fixture. Require observed `s1[d] < s2[d] < s3[d]` for this fixed fixture. Do not repair coincident timestamps by editing them; generate a naturally separated fixture. Equal-timestamp histories remain a separate mandatory generation stratum.
5. **Use the actual representable ε.** The proposed fixture uses one microsecond only where the actual fields and query interface support that precision. Otherwise a checked precision binding is required before counts. A historical comparison is made from an observer snapshot late enough to include the committed fixture; do not claim a future cutoff was observed merely by constructing it.
6. **Do not equate transaction timestamps with commit knowledge.** Record and retain the domain’s actual clock semantics. If a purported past answer changes when a transaction with an earlier stamp commits later, the fixture has exposed a failure of R132’s stable-past-answer requirement. It is not cured by changing expected output.

**Binding of the original twenty-four probes**

Retain their IDs and domain allocation:

- G: A9-D01–D06.
- M: A9-D07–D12.
- E: A9-D13–D18.
- A: A9-D19–D24.

Within each six-probe domain group, replace literal recorded times as follows:

| Original position | Real binding | Required selected facts / cumulative knowledge |
|---|---|---|
| First three probes, previously S35 | Use `S = s2[d]`, after d2’s committed creation and before d3’s recorded boundary. V remains `20−ε`, `20`, `20+ε`. | F is `{d1}`, `{d2}`, `{d2}` respectively; K is `{d1,d2}` throughout. |
| Fourth, previously `40−ε` | `S = s3[d]−ε`, V25. | F `{d2}`; K `{d1,d2}`. |
| Fifth, previously 40 | `S = s3[d]`, V25. | F `{d3}`; K `{d1,d2,d3}`. |
| Sixth, previously `40+ε` | `S = s3[d]+ε`, V25, from an observer snapshot at or after that cutoff. | F `{d3}`; K `{d1,d2,d3}`. |

The effective labels 10/20/25/30 remain an **abstract valid-time schematic**. Bind them to lawful source/effective intervals without inserting forged belief clocks. Effective time may precede recording for a backfill; that never makes an unrecorded fact known earlier.

For the retained late-recorded generation stratum, replace S=`30−ε/30/30+ε` with `s2[d]−ε`, `s2[d]`, `s2[d]+ε`. At V25, selected F remains `∅/{d2}/{d2}` and cumulative K remains `{d1}/{d1,d2}/{d1,d2}`.

**Approval-specific boundary:** A2/A3 may describe newly recorded knowledge of an effective audience snapshot, but their approval acts occur at their actual lawful recorded times. A3 must never authorize a dispatch before its real approval, amend A2’s signed envelope in place, or retroactively validate a send. If the actual approval/snapshot schema cannot lawfully instantiate the proposed effective intervals, those A-domain probes remain uncounted until a compatible domain binding is independently checked. Do not manufacture backdated approval rows to complete the matrix.

**Actual constraints first:** apply each overlap rejection to that domain’s real lawful constrained key and live-belief representation. Preserve SQLSTATE `23P01` and legal adjacent windows, including the adjacent-parent-window FK case. A conceptual supersession is not permission to bypass an exclusion constraint or invent one where the domain lacks it.

**Unchanged AC-9 obligations:** independent pure model; separate selected effective facts F and cumulative source knowledge K; all eight shapes in each of four domains; 1,000 histories of at least twenty events; five random queries/history; twenty-four fixed comparisons; `5,000 + 24 = 5,024` exact comparisons; source-event and release provenance; backfill, correction, late arrival, supersession, equal-timestamp and graph-release-change coverage. The twenty-four fixed comparisons alone do not establish the thirty-two domain-shape cells.

Current ledger selection remains limited: `console/ledger.py::AsRecordedLedger` expressly says its stored `recorded_at` is the fold transaction’s timestamp, not commit time, and its canonical export does not bind that field. It is **not** proof that R132’s database belief-time pair or full historical knowledge reconstruction exists. Current membership/release selectors likewise do not establish that implementation prerequisite.

Sources: `MAIN/exchange/RULINGS_2026-09-30.md`, ruling 132; `MAIN/ARCHITECTURE.md`, §6.6; merged/public AC-9 requirements; `MAIN/packages/spine/console/ledger.py`, `AsRecordedLedger` and `read_ledger_as_recorded`; membership-clock declarations in migration 0051; current release and membership selection code.

## Replacement proposed ratification clause

> Under R156, ratify the DERIVED AC-1 members A1-D01–D08 unchanged; AC-3 members A3-D01–D12 separately instantiated for SMS and email under R71 and R161, with provider acceptance establishing only `dispatched` and carrier/MX delivery evidence earning `gateway_accepted`; and AC-9 probes A9-D01–D24 with the stated effective-time schematic, expected sets and R132 database-stamp binding protocol. These lists supplement the existing floors without reducing any count, negative leg, state/guard coverage, generation stratum, independent-model requirement or verification duty. Ratification approves these lists only and claims no implemented path or measured acceptance. AC-1 D05 and any AC-9 domain lacking a lawful checked binding remain uncounted; the old SMS implementation ladder is not ratified by this clause.

**Explicit stop:** corrected proposal only. Independent review and founder ratification remain outstanding. No floor implementation or acceptance counted.
