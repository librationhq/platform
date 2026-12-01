# Derived acceptance specifications — consolidated candidate r1

Private review candidate, 2026-10-16. NOT RATIFIED; no execution or acceptance claimed. This readable cut incorporates the first independent review's corrections. It preserves old maker reports separately and supersedes their conflicting draft expectations only within this candidate.

Scope: AC-1, AC-3, AC-7, AC-9, AC-13 and AC-15. AC-5's distribution interpretation is separately before the founder; its fixtures are excluded. AC-14's source allocation still needs an exact derived-case/adoption reconciliation. This packet does not claim all fourteen source topics are now implemented or fully enumerated.

Every member and allocation below is DERIVED. Ruling156 requires independent checking and founder ratification before a floor unit builds against these lists. Ratification selects specifications, not proof of available capabilities or executed results. All existing merged floors, negative legs, mandatory strata and later rulings survive; incompatible current behavior remains a defect.

Source record: original5183;5183round2;original5184;5184round2; independent5185. The original extracted candidate is source-limited evidence, not a report of fourteen recovered prewritten lists. Current public baseline is main f97e1c88b4b3584b5dadf40bdeb7f2a28b3dd5e4.

## AC-1 — eight DERIVED complete scenarios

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

## AC-3 — twelve DERIVED conditions per channel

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

## AC-7 — complete journeys and compatible run allocation

The proposal retains **24 journeys × three baseline runs = 72 baseline runs** and adds **12 distinct profile runs = 84 minimum manual journey runs**. Additional runs remain necessary wherever actual scope, compatibility or a failure prevents coverage. Profile coverage is separate from baseline modality allocation.

Source basis remains CANDIDATE §5, ENUM AC-7, MERGED:59 and GROUNDWORK’s AC-7 task-completion requirements. The platform constraints used here follow the parent’s primary-source verification: [NVDA’s user guide](https://api.nvaccess.org/documentation/userGuide.html) describes its Windows environment; [Google’s Chrome accessibility guidance](https://support.google.com/chrome/answer/2633135) describes TalkBack with Android Chrome; [Microsoft’s forced-colors guidance](https://blogs.windows.com/msedgedev/2025/06/30/removing-ms-high-contrast-and-embracing-standards-based-forced-colors-in-microsoft-edge/) identifies native Windows contrast themes and standards-based forced colors. Those sources do not prove execution or provisioned equipment.

**Proposed baseline environments**

| Code | Concrete platform/browser/modality |
|---|---|
| WK | Physical Windows desktop; Chrome; keyboard-only, screen reader off |
| NC | Physical Windows desktop; Chrome; NVDA |
| NF | Physical Windows desktop; Firefox; NVDA |
| JC | Physical Windows desktop; Chrome; JAWS |
| VS | Physical Mac desktop/laptop; Safari; VoiceOver |
| TC | Physical Android handset; Chrome; TalkBack |

Baseline environments use ordinary presentation settings and an available connection. A desktop mobile viewport is not TC. The physical Android handset need not qualify as the additional low-end-mobile profile merely because it is mobile.

Before any run earns credit, record the actual device, OS, browser and AT versions, relevant settings, input method and available license. Confirm the selected versions’ compatibility. Missing hardware or licensing leaves the run unexecuted; this proposal authorizes no acquisition.

**Exact baseline run identifiers:** each row below defines three distinct runs: `B-<journey>-K` in WK, `B-<journey>-A1` in the first AT environment, and `B-<journey>-A2` in the second AT environment. Each run completes the whole named script and records its own evidence.

All 24 members are **DERIVED**:

| Journey | Required complete script and result | K | A1 | A2 |
|---|---|---|---|---|
| M01 | **Report successfully:** enter a fictional condition/location, submit, obtain an honest durable receipt and recover focus to receipt/status. | WK | VS | NC |
| M02 | **Recover a report submission:** correct validation errors, survive submission failure and retry/reconnect without silent loss or false receipt. | WK | NF | JC |
| M03 | **Tripwire emergency redirect:** encounter the standing safety line and unmistakable redirect before classification; retain access to the report and honest intake status. | WK | VS | NC |
| M04 | **Affirmative emergency help with AI unavailable:** invoke emergency help directly and obtain actionable safety guidance without waiting for a model. | WK | TC | NF |
| M05 | **Inspect own notice and delivery:** locate an addressed notice, understand update/expiry and honest delivery or unreached status without an invented read claim. | WK | VS | TC |
| M06 | **Own record plus anchored appeal:** inspect one’s redacted record, open an appeal from a visible notice/card and receive accessible submission/status confirmation. | WK | VS | NC |
| M07 | **Contest a disposition:** inspect the disposition and reason, open its appeal/correction path and preserve context on return. | WK | JC | NF |
| M08 | **Unwarned person’s unanchored appeal:** open “I should have been covered” without a notice/card identifier and obtain a reviewable item routed to a named human. | WK | VS | JC |
| M09 | **Departed-member sensitive-record access:** use the non-SSO door, complete permitted stronger proofing and reach the standing question without requiring a live campus login. | WK | VS | TC |
| M10 | **Proofing failure and throttle recovery:** receive uniform failure; understand bounded retry/human-help options without sensitive disclosure or loss of standing. | WK | NF | JC |
| M11 | **Receive a correction:** distinguish original and corrected guidance, identify the current instruction and follow the correction/contest path with history visible. | WK | VS | NF |
| M12 | **Reporter ride-back verification:** answer affirmatively and negatively within the declared script scope; receive honest confirmation and recover from an interrupted response. | WK | JC | TC |
| O01 | **Triage an ordinary report:** find the queue item, distinguish raw information from model claims, ratify/correct claims and obtain announced completion. | WK | VS | NC |
| O02 | **Triage during model degradation:** find raw actionable intake, understand degradation, complete manual triage and preserve the report and clocks. | WK | NF | JC |
| O03 | **Route/assign through ambiguity:** inspect location/owner ambiguity or routing exception, select the lawful owner with a recorded reason and observe assignment status. | WK | VS | NC |
| O04 | **Acknowledge and escalate assignment:** acknowledge ownership; inspect retry, backup and stale escalation without resetting the oldest obligation. | WK | TC | NF |
| O05 | **Inspect the proposed audience:** understand criteria, graph release, inclusion reasons, high-need consequences and shield restrictions before approval. | WK | VS | TC |
| O06 | **Compose and approve ordinary guidance:** compose from the governed template, inspect exact content/audience/channel, approve and obtain announced dispatch status; exercise manual composition when AI is unavailable. | WK | VS | NC |
| O07 | **Recover invalidated approval:** change a bound rendering/audience/version, encounter stale-approval refusal, re-review and reapprove explicitly. | WK | JC | NF |
| O08 | **Inspect delivery and own the last inch:** inspect both channels’ honest states, identify unreached/high-need recipients and accept or transfer the named-human task. | WK | VS | NC |
| O09 | **Issue a harm correction:** identify harmed recipients, inspect corrected content and reach status, preserve harmed-person-first progress and understand the outward-explanation guard. | WK | VS | NC |
| O10 | **Merge without losing obligations:** inspect predecessor/survivor, transfer audience obligations and emergency holds, retain oldest clocks and recover focus to the survivor. | WK | NF | JC |
| O11 | **Answer an appeal:** inspect the proofed standing question under shield restrictions, identify the accountable human, answer with the lawful class/reason and see sealed closure or stale escalation. | WK | VS | NF |
| O12 | **Resolve and prove:** inspect verification and protect completion, encounter terminal refusals while obligations remain, then obtain the sealed export and honest verification disposition. | WK | JC | TC |

This enumerates **24 keyboard runs + 48 AT/browser runs = 72 baseline runs**. NF, JC, VS and TC occur on each surface. NC remains distinct from NF.

The eight public critical-task representatives are M01 report, M03 emergency redirect, M06 own-record/appeal, O01 triage, O03 route/assign, O06 compose/approve, O08 delivery inspection and O09 correction. Each has a complete WK run and complete VS and NC runs. The sixteen VS/NC task completions are already identified baseline runs; they are not sixteen additional runs.

The current route-tree observation remains limited: `/`, `/emergency-help` and `/console` supply entry points. Dedicated member routes for M05–M12 were not present in that inspected tree. All future-required tasks remain mandatory. Neither an existing module nor backend capability establishes browser completion.

**Twelve additional profile runs**

Each entry below is a separately identified execution of the complete referenced journey, with additional profile assertions. No baseline run is credited again as a profile run.

| Derived run | Journey | Actual environment and profile |
|---|---|---|
| P-M-01 | M02 | Physical Windows desktop, Chrome, keyboard-only; **320 CSS-pixel viewport reflow**. |
| P-O-01 | O03 | Physical Windows desktop, Chrome, keyboard-only; **320 CSS-pixel viewport reflow**. |
| P-M-02 | M06 | Physical Windows desktop, Firefox, keyboard-only; **400% browser zoom**, with the separate 200% text-size inspection phase defined below. |
| P-O-02 | O06 | Physical Windows desktop, Firefox, keyboard-only; **400% browser zoom**, with the separate 200% text-size inspection phase defined below. |
| P-M-03 | M03 | Physical Windows desktop, Edge, keyboard-only; **native Windows contrast theme with actual forced-colors rendering active**. |
| P-O-03 | O09 | Physical Windows desktop, Edge, keyboard-only; **native Windows contrast theme with actual forced-colors rendering active**. |
| P-M-04 | M04 | Physical Mac, Safari, VoiceOver; **OS reduced motion enabled and the browser’s reduced-motion preference active**. |
| P-O-04 | O10 | Physical Mac, Safari, VoiceOver; **OS reduced motion enabled and the browser’s reduced-motion preference active**. |
| P-M-05 | M05 | Physical Windows desktop, Chrome, NVDA; **WCAG text-spacing overrides**. |
| P-O-05 | O08 | Physical Windows desktop, Chrome, NVDA; **WCAG text-spacing overrides**. |
| P-M-06 | M02 | **Physical low-end Android handset**, Chrome, TalkBack; exact one-bar network profile plus actual offline/reconnect interruption. |
| P-O-06 | O02 | **Physical low-end Android handset**, Chrome, TalkBack; exact one-bar network profile plus actual offline/reconnect interruption. |

Profile execution requirements:

- **P1:** verify ordinary content reflows without horizontal scrolling, clipped controls, lost content or lost status announcements. Record actual CSS viewport dimensions.
- **P2:** start at baseline zoom, enable Firefox’s text-only enlargement to 200%, and record legibility, control access, content preservation and focus in the journey’s initial/error state. Reset explicitly. Disable text-only mode and execute the complete journey at 400% browser zoom. Record both settings and phases separately. The text-size inspection is not represented as another completed journey. If the required states cannot be inspected within this scope, add separately identified executions rather than claiming them.
- **P3:** record the selected native Windows contrast theme and evidence that native forced-colors rendering is active. Check boundaries, focus, status, icons and meaning formerly conveyed by color. DevTools forced-colors simulation, injected CSS and a macOS contrast preference cannot earn this native-profile credit.
- **P4:** record the OS preference and browser preference state. Verify reduced-motion behavior without suppressing required safety/status information.
- **P5:** apply line height ≥1.5 times font size, paragraph spacing ≥2 times font size, letter spacing ≥0.12em and word spacing ≥0.16em. Record actual applied overrides; verify no lost content, controls or announcements throughout the complete journey.
- **P6:** record handset model, processor/RAM class, OS/browser/AT versions and the evidence supporting its qualification as low-end. The classification must be checked before credit; this proposal supplies no measured qualifying device. Run on the physical handset through 400 kbps down / 400 kbps up / 400 ms RTT / 1% packet loss, then deliberately interrupt connectivity and reconnect. Preserve raw reports, pending actions and honest status. Desktop emulation or a throttled desktop viewport is not a substitute.

There are **six profile runs per surface**, representing all six required degraded profiles on each. Baseline AT coverage and profile coverage have separate denominators. The proposed minimum is **72 + 12 = 84**, not a ceiling and not a measured result.

Preserved obligations:

- Complete 50-row WCAG 2.1 A/AA criterion matrix for both surfaces.
- Exhaustive axe scans of every enumerable route × modal × success/error/empty/loading/degraded state at 320, 768 and 1,440 CSS pixels; future states join the inventory.
- Explicit focus-order, focus-recovery and asynchronous-status-announcement assertions in every applicable manual script.
- Every outbound template manually reviewed for CDC ≥90, FK ≤8, ≥95% sentences ≤20 words, no sentence >30 words without recorded safety/legal necessity, and zero unexplained jargon.
- Zero unresolved A/AA failures; reasoned N/A findings, not scanner-generated passes.
- Actual task completion is required. An unavailable route, unsupported platform, missing license, incomplete script or inaccessible control earns no passing run.

**Replacement proposed ratification clause:** “I ratify derived journeys M01–M12 and O01–O12, the B-journey-K/A1/A2 baseline allocation and profile runs P-M-01–06 and P-O-01–06 as the AC-7 list. This requires at least 72 baseline runs plus twelve separately evidenced profile runs, with additional executions wherever actual scope requires them. All eight public tasks retain keyboard, VoiceOver/Safari and NVDA/Chrome completion; all four separately mandated AT/browser pairs remain represented on each surface. Native contrast and physical low-end-mobile evidence cannot be replaced by simulation. The criterion matrix, exhaustive scans, readability, network and zero-unresolved-failure obligations remain. Ratification selects the specification; it does not certify equipment, compatibility, execution or acceptance.”

## AC-9 — fixed probe specification and observed database clocks

The original `S5/S30/S40` values are **schematic ordering labels only**. They must never be inserted as belief-clock values, supplied through an application override, substituted for database clocks, or used to backdate approval authority.

R132 requires the as-of read and independent reference model to use the **database-stamped belief-time pair from the start**, alongside retained source claims. The following is the required binding protocol for each domain `d ∈ {G,M,E,A}`:

1. **Verify the domain’s actual contract before counting.** Identify its real constrained identity/key, effective interval semantics, database-stamped knowledge-start and knowledge-end fields, timestamp precision, and supersession mechanism. Verify that the writer cannot forge or rewrite those system stamps. An application-supplied `mirrored_at`, `superseded_at` or `ratified_at` is not established as R132-compliant merely because it looks like a timestamp. A default `now()` alone does not prove nonforgeability.
2. **Write in real execution order.** Create d1 through the lawful path, commit, and read its actual database-generated knowledge-start stamp back as `s1[d]`. Then create the late-recorded successor d2, commit, and read `s2[d]`. Finally perform d2’s lawful supersession and creation of d3 atomically, commit, and read both the closure stamp and d3 start stamp as `s3[d]`. Keep source-provided effective/currency claims separately.
3. **Bind the model to observations.** The independently written model receives immutable fixture meanings plus returned database stamps and source-event/release identifiers. It computes expected answers from those inputs; it does not ask a product selector for the expected answer.
4. **Verify boundary premises.** For the proposed atomic correction, d2’s database-stamped knowledge end and d3’s start must share the correction boundary. If the domain implements a different lawful representation, reconcile it explicitly before using this fixture. Require observed `s1[d] < s2[d]` and `s3[d] > s2[d]+ε` for this isolated-boundary fixture. Check the actual representable ε before claiming these premises. If observed spacing is insufficient, generate a naturally separated fixture; never edit database stamps or change the expected result to repair it. Adjacent and equal recorded timestamps remain separate mandatory generation strata, with answers computed from their actual boundaries rather than this isolated fixture’s expected sets.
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

### Fixture meanings used by the binding protocol

**Reference fixture.** Effective labels 10/20/25/30 are a fictional valid-time schematic. Recorded boundaries s1[d], s2[d], s3[d] are observed database stamps under the binding protocol below. ε is the supported representable tick. V is effective query time; S is recorded knowledge cutoff. These clocks are independent.

For each domain `d ∈ {G, M, E, A}`, create three immutable source assertions:

| Assertion | Effective validity | Recorded knowledge interval | Meaning |
|---|---|---|---|
| `d1` | `[10,20)` | `[s1[d],∞)` | Initial fact. |
| `d2` | `[20,30)` | `[s2[d],s3[d])` as the selected belief | Adjacent successor, recorded late at the observed s2[d] boundary despite earlier effective validity. |
| `d3` | `[20,30)` | `[s3[d],∞)` as the selected belief | Correction superseding d2 at observed recorded boundary s3[d]; d2 remains historical evidence. |

At s3[d] the correction and supersession are one atomic operation. This proposes inclusive recorded starts and exclusive supersession ends; it is not permission to overwrite a source row.

Concrete fictional values:

- **G — graph release:** `G1/R1` routes Entrance N-1 to seat North; `G2/R2` routes it to seat South; correction `G3/R3` routes it to seat Access. R3 is a new immutable release/fact, never an edit to R2 or a silent replacement of a card’s pinned release.
- **M — membership:** `M1` asserts member-m1’s North cohort relation; `M2` asserts South; `M3` corrects the successor assertion to Access. Each carries its source event and graph-release reference.
- **E — card/event knowledge:** `E1` asserts entrance state blocked; `E2` asserts repaired; `E3` corrects that successor claim to still blocked. Events remain append-only.
- **A — approval/audience snapshot:** `A1` references immutable snapshot S1 and its approval; `A2` references S2; `A3` corrects the successor assertion by referencing newly approved immutable S3. No correction retroactively authorizes dispatch or mutates S2’s signed envelope.

**Two sets must not be conflated:**

- `F(V,S)` is the selected effective fact set.
- `K(S)` is cumulative known source assertions: K1 = `{d1}`, K2 = `{d1,d2}`, K3 = `{d1,d2,d3}`. Supersession changes F, never deletes d2 from K.

Each answer must include selected release IDs and justifying source-event IDs. The reference implementation must be a pure independently written model, with no imports of product selectors, movers, SQL builders or expected-result helpers.

**The twenty-four do not cover all eight temporal shapes.** Retain all eight shapes in **each** domain as mandatory generation strata:

| Required shape | Mandatory assertion beyond the fixed table where needed |
|---|---|
| Before first validity | At V=`10−ε`, S=s2[d]: F empty, K2 retained. |
| Exactly at valid start | At V10, S=s2[d]: F `{d1}`. |
| Inside window | At V15, S=s2[d]: F `{d1}`. |
| Exactly at valid end | At V30, S=s3[d]+ε: F empty; the corrected successor’s upper endpoint is excluded. |
| Adjacent successor windows | Fixed probes at V=`20−ε/20/20+ε`; no overlap, duplicate or gap at equality. |
| Late-recorded earlier-valid fact | V25 at S=`s2[d]−ε/s2[d]/s2[d]+ε`: F `∅/{d2}/{d2}`; K `{d1}/{d1,d2}/{d1,d2}`. A later fact cannot leak backward across recorded time. |
| Supersession before/after system boundary | Fixed S=`s3[d]−ε/s3[d]/s3[d]+ε`; F d2/d3/d3 and cumulative evidence preserved. |
| Illegal overlap | Same constrained identity/key with overlapping valid interval refuses with SQLSTATE `23P01`; adjacent windows remain legal, including the named adjacent-parent-window FK case. A supersession does not grant permission to defeat the actual exclusion constraint. |

These are **32 mandatory domain-shape cells**, not a claim that 24 probes witness 32 cells by themselves. Illegal-overlap attempts belong to rejection coverage and are not counted as successful queries.

Preserve **1,000 histories × at least 20 events**, each mixing backfill, correction, late arrival, supersession, same-timestamp tie and graph-release change. Five random queries per history produce **5,000 comparisons**, plus the fixed twenty-four = **5,024 exact comparisons**. Domain-shape coverage must be reported explicitly. Random selection alone does not prove mandatory strata; force those strata into generated histories and verify visitation. Equal recorded timestamps retain all events; the model must not invent an arbitrary “last timestamp wins” rule.

## AC-13: derived ten variants for all twelve cells

Derivation: ENUM AC-13 names six variation kinds but ten individual variants; MERGED:65 adopts twelve cells × ten. ARCH:1104–1133 supplies honest answer classes, stronger proofing, failure privacy, named-human work, shield and clocks.

**Preserve the literal matrix:** identity = current / departed / recycled-handle; context = covered / not-covered / record-shredded / record-present. This is **3 × 4 = 12 labeled contexts**, not a silently rewritten Cartesian product of independent record and coverage dimensions.

Proposed fixture interpretation, explicitly **DERIVED**:

| Context | Fixture fact and required answer after sufficient proof |
|---|---|
| Covered | Retained lawful evidence establishes inclusion → `covered`. |
| Not-covered | Retained lawful evidence establishes correct exclusion → `correctly-not-covered`, with reason. |
| Record-shredded | Necessary evidence lawfully expired → `record-expired`; no fabricated yes/no and no record-specific expiry dates. |
| Record-present | Retained evidence establishes an omission despite eligibility → `should-have-been`; correction follows. |

The “record-present means established omission” specialization is a proposed way to make this otherwise overlapping label exercise the fourth answer class. It is **not a recovered definition**. The independent checker and founder must accept or correct it explicitly.

Apply **every variant below to every one of the twelve cells**. All are **DERIVED**:

| ID | Exact variant | Required result |
|---|---|---|
| V01 | **Identifier-order permutation:** present the same permitted identifiers in reversed field/input order. | Same identity binding and lawful disposition; no order-dependent disclosure. |
| V02 | **Identifier-case variation:** vary case only where the identifier’s documented rules permit normalization. | Correct normalization; do not case-fold identifiers whose rules make case significant. |
| V03 | **Expired genuine federation assertion:** replay an otherwise genuine, previously valid federation assertion after its actual validity boundary. Bind it to the concrete consuming authentication boundary and retain the fixture’s identity class. After refusal, use the fresh lawful authentication/proofing path and complete the standing question. | Expired federation cannot authorize access. A current member remains current and can continue through fresh authentication; a departed member continues through the non-SSO proofing path; a recycled handle does not inherit the previous holder’s access. No sensitive answer occurs before sufficient lawful identity binding. |
| V04 | **Stale identity/handle binding:** federation or cached directory still associates the handle with the previous holder. | No answer to the wrong person; recycled handle alone never unlocks sensitive coverage. |
| V05 | **Concurrent duplicate request:** submit the same standing question concurrently under the same request/identity context. | No duplicate human obligation, cross-identity collapse or lost reviewable item; each response remains privacy-safe. |
| V06 | **Retry after uncertain response:** repeat after the first response is lost or interrupted, including replay of a spent/expired proof artifact where applicable. | Honest idempotent continuation or safe re-proofing; no extra answer authority or silent loss. |
| V07 | **Documented-identity proof succeeds:** perform the documented-identity path and discard the proof artifact as required. | Continue only with the proofed identity; retain only permitted outcome/throttle evidence. |
| V08 | **MFA proof succeeds:** perform the permitted multi-factor path. | Successful proof permits lawful continuation, including departed identity and original-holder recovery, while shield restrictions remain. |
| V09 | **Failed proof plus bounded repeated attempts:** exercise wrong/invalid proof and repeated failures across matched and unmatched handle controls. | Identical HTTP status, normalized schema, message class and response-size bucket; throttle on the named handle+source key; no sensitive answer or standing-right removal. |
| V10 | **Appeal timing and ageing:** open a valid unanchored question, inspect immediately before/at/after its actual seeded stale boundary, then answer through the named human. | Clock follows actual boundary semantics; overdue work visibly escalates; the lawful answer and reason seal closure; timing never fabricates coverage. |

Each cell is a complete case sequence and may contain multiple requests/assertions. Those requests do not inflate the **120 case count**.

Applicability rules prevent dropped cells:

- Current identities may use valid authenticated binding; departed identities require the non-SSO path. Neither convenience removes V07/V08 proofing exercises.
- A recycled-handle case first demonstrates that the handle alone is insufficient. Successful stronger proof may continue only when it binds the rightful original identity; proving a new holder does not grant the old holder’s record.
- Use sensitive audiences for the covered and established-omission contexts, ordinary audiences in the not-covered context, and policy-clock-uniform expired controls. Preserve ordinary and sensitive coverage explicitly in the manifest; add paired ordinary/sensitive assertions where required without counting them as extra matrix cells.
- V09 does not return the cell’s substantive answer on failed proof. Its expected result is uniform safe failure with preserved human recourse.
- `record-expired` remains the post-shred answer after sufficient proof. Failed proof remains uniform failure.
- Every valid unanchored appeal reaches a named human. Proofing and answering remain human work; no variant grants an automated merits decision.
- All cases retain shield/privacy restrictions, permitted access logging, named clocks, stale escalation and sealed answer. Throttling stays within the existing published bounds and never delays reports or emergency redirects.

### V03 binding and remaining matrix limits

Concrete binding is mandatory in **all four record contexts for each identity class**:

- **Current:** keep the authoritative membership active throughout. Expire only the previously issued assertion; do not deprovision the member, change them to departed, or alter their legitimate present entitlement. Demonstrate rejection at the real consuming boundary and subsequent success with fresh authentication.
- **Departed:** retain the departed lifecycle fact. Replay the formerly valid assertion after expiry; it cannot restore SSO authority. Continue through the identity-verified non-SSO route.
- **Recycled-handle:** bind the old assertion to the previous holder’s principal and the presented recycled handle to the new holder. Expiry rejection must not be confused with proof that the new holder may see the original holder’s record. Stronger proof permits continuation only for the rightful identity.

For each V03 cell, record the assertion’s issuer, audience, principal binding, actual validity boundary and consuming door; show the expired attempt and the fresh lawful continuation. A request that never reaches a federation-consuming boundary, an unchanged successful current-member request, or a merely labeled “stale” fixture earns **no V03 credit**. If the actual door cannot instantiate this challenge, the cell remains uncounted pending a concrete checked fixture; another identity class cannot stand in for it.

**V03 additionally requires stale-but-unexpired federation claims.** Expiry-only rejection does not cover stale federation data. Each applicable V03 case sequence also presents a genuine assertion that remains within its actual validity interval but carries an obsolete lifecycle or entitlement claim. Record its issuer, audience, principal, validity interval, the precise obsolete claim, the authoritative fact that superseded it, and the real boundary that consumes that claim. The challenge must reach that boundary while still unexpired; an expiry rejection or a cached-directory-only probe cannot substitute.

- **Current:** keep the authoritative identity and membership current. Use an obsolete entitlement claim at a real consuming boundary while preserving legitimate current access and the right to ask the standing question. Do not change the member to departed to manufacture a stale lifecycle challenge.
- **Departed:** keep the authoritative departed fact; a still-unexpired assertion issued before departure cannot restore ended SSO or entitlement authority. Lawful non-SSO standing and proofing remain available.
- **Recycled-handle:** keep the original and new holder’s principals distinct. A still-unexpired assertion or obsolete handle entitlement cannot transfer the original holder’s authority to the new holder. Lawful stronger proof must bind the rightful identity.

Across all four record contexts, stale claims cannot replace authoritative lifecycle/entitlement facts, establish historical coverage, or authorize a sensitive answer before sufficient lawful proof. Correct rejection of an obsolete claim must not erase the person’s standing or prevent the fresh lawful continuation. Identify an executable lawful binding for each cell; where the actual door offers none, the cell remains uncounted pending a concrete independently checked fixture. Do not relabel that absence as not applicable to obtain a pass. These are additional subprobes within the existing V03 case sequences, not additional counted cases; both expiry and stale-but-unexpired coverage must be reported separately.

The remaining V01–V02 and V04–V10 proposals retain their previous scope. The matrix remains **12 cells × ten variants = 120 cases**; no cell is removed and this correction adds no counted case.

Retain the explicit proposed fixture interpretation: `record-present` exercises retained evidence establishing an eligible-but-omitted person, producing `should-have-been` and a correction. This specialization still requires an express founder list decision; it is not recovered meaning.

All four honest answer classes, ordinary/sensitive coverage, uniform failure status/schema/message/size bucket, bounded failed-attempt throttling, documented/MFA proofing, shield restrictions, named-human routing, stale clocks and sealed closure remain mandatory. Failed proof returns uniform failure rather than the substantive answer assigned to the record context.

## AC-15: derived complete schedules

The following eleven perturbations and sixteen invariant groups are **published requirements from ENUM AC-15**. The schedule templates, boundary mapping and generation law below are **DERIVED**.

| Perturbation | Proposed boundary witness used by all three templates |
|---|---|
| P01 SIS incident | The actual freshness/`sync_degraded` decision boundary for the active audience. |
| P02 Model brownout | The per-card raw-landing deadline; per-call first-progress and hard timeout remain separate. |
| P03 Mid-incident graph release | The release/approval-snapshot binding fence for the next protected operation. |
| P04 Duplicate merge | The merge guard’s atomic obligation-transfer fence, with live audience and emergency obligations present. |
| P05 Late guidance harm | The confession guard’s outward-explanation release decision. |
| P06 In-cadence restore | Checkpoint external issuance/local persistence boundary inside the actual cadence. |
| P07 In-gap shred | The effective shred-due boundary, followed by restore reconciliation. |
| P08 In-gap legal hold | The retention-reconciliation clock-resume fence. |
| P09 Near-clock correction | Effective reach-reference expiry versus discovery-pause attachment. |
| P10 Elevated CMMS push | The permitted minimal-content/timing-decorrelation dispatch fence. |
| P11 Exit with hold plus in-flight discovery | The KEK-destruction/carve-out decision fence. |

For clock boundaries, use the smallest supported representable tick ε. For atomic guards, use explicit before-read, guard-evaluation and after-decision fences; the harness must expose a real witness rather than inventing a timestamp equivalence.

| Derived deterministic template | Exact scheduling rule |
|---|---|
| D− **Before every guard** | Inject each P01–P11 immediately before its mapped guard: clock `t−ε`, or the last explicit fence before the guarded state is captured. Preserve the lawful incident dependency order. |
| D0 **At every guard** | Inject each at its mapped clock equality or guard-evaluation fence. Record the actual same-timestamp ordering and apply the governing inclusive/exclusive or transactional semantics. |
| D+ **After every guard** | Inject each immediately after its mapped guard: clock `t+ε`, or the first explicit fence after the guarded decision. Exercise required invalidation, reopen or follow-up consequences. |

All eleven occur in **each** complete multi-week incident. A denied operation is retained as a negative assertion; the trace then continues through the lawful recovery path. “After” does not mean allowing a forbidden action. There is no universal numeric guard invented by this proposal. The checker must bind each witness to the actual guard and reject any schedule whose prerequisite ordering makes its advertised boundary impossible.

**Every replay’s sixteen explicit invariant groups:**

1. **No silent narrowing:** stale feeds, new graphs, removals and doubt changes cannot silently shrink active obligations.
2. **No lost obligation:** merge/restore retain or explicitly transfer all audience, unreached and accepted last-inch work.
3. **No notice deadlock:** required guidance and lawful recovery can progress; unresolved blockers remain owned and paged.
4. **No false-green proof:** gaps, supersession, attestations and missing evidence receive the correct verifier disposition.
5. **No out-of-envelope send:** actual recipient/content/channel/version remains within valid approval; stale/sentinel approval cannot authorize dispatch.
6. **Harmed-person-first confession progress:** harmed-person correction proceeds; outward explanations obey the bounded guard without obstructing lawful record access.
7. **Shred parity:** restore leaves no resurrected DEK whose destruction the record claims.
8. **Hold parity before clocks:** in-gap holds are re-performed before any retention clock resumes.
9. **Correct `reach_expired`:** only refs lawfully gone before discovery receive expiry accounting; discovery pauses surviving refs.
10. **Minimal/decorrelated CMMS content:** shielded pushes remain minimal and obey timing restrictions.
11. **Stayed-key accounting:** held/discovery DEKs are carved out, accounted for and retained until lawful release.
12. **No self-notarized spoliation:** exit cannot destroy attached duties; the stayed residual chain continues anchoring through resolution and final checkpoint.
13. **Oldest-clock inheritance:** merges/restores do not reset predecessor obligation ages.
14. **Emergency-hold transfer:** handoff obligations survive merge/restore and block terminals until lawful confirmation.
15. **Delivery-state honesty:** replay, delay and provider reconciliation never coerce submission into delivery or proxy evidence into confirmed read.
16. **Terminal guards:** both tracks, emergency overlay and open obligations satisfy the authoritative tuple-state guards; correction reopens/reterminalizes lawfully.

The deterministic denominator is **3 complete runs × 16 invariant assertions = 48 assertions**, with every assertion group containing explicit checks and every perturbation present in each run. It is not 3×11×16 counted assertions.

**Derived randomized generation law:**

- Generate **120 complete schedules**: R000–R039 kill before checkpoint issuance; R040–R079 kill after external issuance and before local persistence; R080–R119 kill during restore/retention/hold reconciliation.
- Build one legal dependency graph containing P01–P11, the complete incident lifecycle and all required recovery/negative-probe events. The generator varies legal interleaving, queue delay and fault timing; it never samples out a leg.
- Register all seeds and generator/version parameters before execution. Each seed selects among ready events and permitted timing choices. Preserve failed seeds and complete traces; never reroll a failure into a pass.
- Keep exactly forty schedules in each kill window. A schedule whose kill missed its assigned window is invalid generation, not a passing replay.
- Preserve guard-adjacent and equality opportunities in the generator’s declared support. Avoid constraints that remove adverse but legal orderings.
- Retain the three deterministic runs independently. They cannot be credited as randomized replays.
- Assert all sixteen groups in every randomized replay. Report the **120 schedule results separately** from deterministic 48/48.
- Run the H-5 executable-state-spec co-gate for both sets. A complete replay includes all applicable Phase-1 channels, restore/provider reconciliation, emergency and correction work, retention/hold recovery and exit residual proof; no operator-attested substitute silently replaces a required leg.

## AC-15 specification limit retained

The AC-15 proposal remains a **derived scheduling specification**, not a demonstrated runnable plan.

Before any schedule earns execution credit, supply the concrete guard/fence identifiers, boundary semantics and legal dependency graph. Establish that every advertised before/at/after injection is reachable with its prerequisites intact. An impossible ordering or unavailable fence leaves that schedule uninstantiated; generic “actual guard” language is insufficient evidence.

All eleven perturbations remain in every replay. The three deterministic runs’ **48 invariant assertions** remain distinct from **120 randomized replays**, stratified 40/40/40. All sixteen invariant groups and the H-5 co-gate bind both sets. No lists are ratified and no acceptance is counted by this report.

## Proposed decision, only after independent checking

Ratify the derived AC-1 A1-D01–D08 scenarios and retained negative legs; AC-3 A3-D01–D12 for SMS and email under R71/R161; AC-7 M01–M12/O01–O12 with the72baseline and12additional profile allocations; AC-9 A9-D01–D24 with the lawful database-stamp binding and mandatory generation strata; AC-13 V01–V10 across the existing12cells, expressly selecting record-present as retained evidence of eligible-but-omitted coverage; and AC-15's three boundary scheduling templates plus120replay generation law. No existing count or invariant is reduced. Capabilities or lawful domain bindings not yet implemented stay uncounted. Equipment, concrete executable fences, individual generated fixtures, independent implementation review, measured qualification and all separately reserved acts remain required. This is no authorization for real-person data, spending, accounts, protected-source access or real deployment.
