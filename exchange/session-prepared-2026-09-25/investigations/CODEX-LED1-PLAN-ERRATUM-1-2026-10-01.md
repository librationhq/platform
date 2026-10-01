# LED-1 append-only erratum 1

## Basis

**Status: T0, off-cliff, report-only proposal.** This erratum cures the plan’s B1–B4 findings. It preserves the original plan and the independent refusal. It supplies no acceptance, witness dispatch, implementation, activation or landing authority.

Requested setting: **GPT-6.1 Sol High**, under founder ruling 219. The request is recorded; served model and effort remain independently unverified.

Clock reads for this cure:

- Start: **2026-10-01 15:31:22 UTC**.
- Final source verification: **2026-10-01 15:50:37 UTC**.

Product and canon basis: `origin/main` at **`f05c1bc6be77437b03643cf3e9b7aac83a8eb36b`**, verified again during this cure. Product and canon were read through `git show origin/main:<path>`. Current exchange records were read directly.

Abbreviations:

- **C** = `/Users/deepankerseth/Work/.libration-platform-worktrees/claude-continuation-20260923`.
- **P** = `C/exchange/session-prepared-2026-09-25`.
- Main source selectors below mean the pinned `origin/main` above.
- Current record selectors mean the named file directly under C.

Verified record provenance:

| Record under P | Bytes | SHA-256 |
|---|---:|---|
| `investigations/CODEX-LED1-PLAN-2026-10-01.md` | 63,265 | `1efd5f146e474c0ec016d6e6512756f2e9be13652f2d6306d1395eda6fb6d1bf` |
| `doors/CODEX-LED1-PLAN-DOOR-2026-10-01.md` | 22,206 | `cefef1dc167b9df76091c9a71c1abf49dd51a728c4510b57055054a19f33bfae` |
| `briefs/CODEX-LED1-PLAN-CURE-1-2026-10-01.md` | 4,262 | `c326b575d9bed3114edf413a4feb72b83c2237eb215bc60063feff1ff9035880` |
| `investigations/settle-2026-10-01/SETTLE-4834-ledger-and-activation.md` | 74,342 | `d3e3b1ed34b8baef538b252acf054ef91f5098a4ac2034e66c6cc5e6f98d9631` |

PR-220 is the current operative correction: `C/exchange/PRESUMED_RULINGS.md`, heading **PR-220**, lines **1992–1998**, recorded **2026-10-01 15:21:41 UTC**. It preserves the narrow token and shield claims, requires qualifications for emergency reach and universal person-data scanning, and requires the complete B1–B4 cure before an independent SAFE plan door and witness dispatch.

### Replaced portions of the original plan

| Original portion | Replacement |
|---|---|
| §0.3 and its four-move premise | §0 below |
| §1.4 language, emergency-control, danger, export-holder and notice selectors | §§1–2 below |
| §1.5 E-14/E-15 and E-29 authority cells | §2.2 below |
| §1.7 general WS-1, instrument-regeneration and current NP-1 coverage | §1 below |
| §1.8 state projections and integration handling | §3 below |
| §§1.1, 4.1 and 5 enforcement specification | §§4–6 below |
| §8.3 verification and §8.4 done conditions | §§7–8 below |
| §9.6 deferred F-011/PR-16 wording | Recovered operative clauses in §2.1; historical behavior remains unverified |
| Any statement making the entire normal ledger check text/AST-only | §7.2 below |

Original §1.2’s **153 incumbent non-GREEN dispositions** and §§1.4–1.7’s enumerated membership remain preserved, subject to these explicit corrections. No unchanged disposition is silently replaced.

## 0. Correct the two narrow claims and qualify the other two

### 0.1 Exact dispositions

| ID; main ledger line | Current claim and evidence | Cure disposition | Separate remaining debt |
|---|---|---|---|
| `R-S7.token`; 281 | Ordinary callers cannot construct an approval token; revoked tokens do not load. Mechanism `packages.spine.notify.token::load_token`. Witnesses `TypeLock::test_A_TOKEN_CANNOT_BE_BUILT_BY_AN_ORDINARY_CALLER` and `TypeLock::test_A_REVOKED_TOKEN_DOES_NOT_LOAD` in `tests/test_notify_token.py`. | **Retain GREEN**, current capability words, mechanism, witnesses and disclosed evidence. These words concern the type lock. Missing wire loading does not contradict them. | `G-A2-b`, LK-2: checking the token on the actual wire path, legacy-approval refusal and end-to-end qualification remain RED/debt. |
| `R-ALL.shield`; 312 | The evidence endpoint withholds an already shielded reporter at read; the row expressly assigns the elevation producer to `G-A16-a`. Mechanism `GET /api/console/cards/{card_id}/evidence`; witness `ApiEvidenceTest::test_the_EVIDENCE_endpoint_carries_the_shield_it_did_not_write`. | **Retain GREEN**, current narrow read-time words and evidence. | `G-A16-a`/SH-2 elevation; `G-A16-c`/SH-3 export and other projections; AC-16’s complete surface/floor obligations remain separate. |
| `R-S7.emergency`; 285 | Says an urgent notice “reaches” an opted-out member and STOPped endpoint. Named consent/hold witnesses establish the carve-out and the tested send acceptance boundary. | **GREEN→AMBER.** Preserve mechanism, witness names and doors; append the limitation that provider acceptance does not establish carrier delivery or person reach. | SMS-1/U5, `R-S7.sms-accept`, AC-3 and relevant last-inch duties retain their complete reach obligations. |
| `R-ALL.person-data`; 311 | Says every address and telephone number in the tracked tree is fictional. Named register tests invoke `packages.spine.pii::non_fictional_pii`. | **GREEN→AMBER.** Preserve the universal promise and append the scanner’s documented grammar/coverage limit. A passing scan establishes only its recognized forms. | PII-2/INS-1 and the complete fictional-data duty remain owed. No new person-data occurrence or fresh scan result is claimed. |

The AMBER qualifications disclose an unmet portion of the existing promise. They do not replace that promise with a smaller one.

No fresh runtime result, current-byte ancestry certificate or E* admission is supplied for the retained GREEN rows.

### 0.2 Preserve the other incumbent moves

The original eight partial RED→AMBER proposals remain:

`G-A4-b`, `G-A4-c`, `G-J4-b`, `G-J4-c`, `R-S7b.store`, `R-S1.sms-help`, `G-A14-e`, `G-A14-f`.

Their original §1.3 limitations remain mandatory:

- Handoff cadence, SEC-5 and floors remain owed.
- Artifact create/revoke evidence remains within the fictional enclosure.
- Process/CLI test names do not prove exact admission or current-byte coverage.
- The observer’s local fictional receipt does not awaken a person.
- Store evidence retains both insert and update directions.
- HELP retains direct-drain, fixture, restricted-writer and overflow qualifications.
- Exact-leading tripwire evidence does not establish the full grave-class rule or floor.
- Page-on-mount/interstitial evidence does not establish browser or assistive-technology completion.

The nine hand-buildable waits move to RED:

`G-A13-a`, `G-A14-b`, `G-A15-e`, `G-A16-b`, `G-I-1g`, `G-I-3g`, `G-I-6g`, `G-FM-1`, `G-FM-2`.

The actual founder acts remain separately visible. The retained founder waits are `G-A6-c`, `G-A7-d` and `G-I-7g`.

`G-LS-3` moves AMBER→RED because ruling 166 answered its obsolete scope uncertainty. `G-LS-1` remains AMBER with its existing ride-back disclosure. `G-J3-e` remains RED. Document-only rows remain RED under the current vocabulary.

## 1. Complete the omitted Phase 1 obligations

Six explicit source bindings supplement the original mapping. They add obligations, **not six ledger IDs**.

### 1.1 EL-1 and affirmative emergency control

| Binding | Complete obligation | Ledger home; tier; owner |
|---|---|---|
| `X:EL-1` | The mind’s `emergency_like` result engages the emergency overlay **and the governed handoff**. The roof case cannot remain an ordinary card. ARCHITECTURE line 258 additionally specifies the recall-biased, low-threshold §5.8 entry and that understanding continues: redirect is a state, not an exit. | Proposed `G-A4-e`, with a separately identified EL-1 clause; **P1**, EL-1. |
| Existing `AB:A5` | The affirmative emergency control routes to the safety-desk handoff regardless of keywords or model state. | Same proposed `G-A4-e`, distinct EH-1 clause; **P1**, EH-1. |

Sources:

- Main `ARCHITECTURE.md`, complete U1 row at **258**, and affirmative-control clause at **278**.
- Current `exchange/SETTLEMENT-2026-10-01.md`: PR-194 row **62**, PR-212 row **80**, EL-1 row **136**, EH-1 row **137**.
- Current PR-194 and PR-212 complete operative paragraphs.

One row may carry both obligations only if its capability text carries both complete clauses and the map records two distinct conditions and producer owners. An affirmative-control witness cannot discharge the model-flag consumer.

### 1.2 LA-2’s Phase 1 surfaces

`X:LA-2` maps to proposed `G-J3-lang`, **P1**, LA-2 after LA-1.

Required conditions:

1. Standing emergency line.
2. Intake receipts.
3. Status-door sentences.
4. STOP, STOPALL and START family.
5. Each uses LA-1’s reviewed-variant lookup.
6. No reviewed variant yields the explicit **English because none exists** class.
7. No declared language yields English until the person declares one.
8. The product does not infer language from their words for this Phase 1 behavior.
9. Reviewed/native-template authority remains intact.
10. The remaining broad multilingual-report promise stays with `SC-P5.multilingual`; it cannot absorb these Phase 1 surfaces.

Exact current authority: `exchange/RULINGS_2026-09-30.md`, ruling **214**, complete paragraph at **502**, read with ruling **187** at **420**; settlement LA stack row **147** and order **169**.

### 1.3 LA-3’s instruction variants

`X:LA-3` maps to proposed `G-J3-lang`, **P1**, LA-3 after LA-1 and LA-2, with separate condition IDs.

Required conditions:

1. The machine drafts the languages needed.
2. The approver sees **every variant beside English**.
3. The approver signs those variants together.
4. The approval token binds **every variant’s bytes**.
5. Changing a variant requires fresh approval.
6. The reader sees the machine-translation mark in their language.
7. English appears underneath.
8. The fake is exercised on each relevant hand/test/run under ruling 138.
9. If no reviewed template variant exists, LA-1’s English fallback rule applies.
10. Each person-facing mark/sentence remains subject to ruling 201 seating.
11. A real route remains subject to founder activation authority.

Exact current authority: `exchange/RULINGS_2026-09-30.md`, ruling **205**, complete paragraph at **478**, together with rulings 187 and 201; settlement rows **102** and **147**.

`SC-P5.multilingual` remains a separate later commitment. Signing a language variant is not the broad claim that every report in every language is understood.

### 1.4 General WS-1 and separate ACT wire words

| Binding | Complete obligation | Home and owner |
|---|---|---|
| `X:WS-1` | One words document accounts for every person-facing sentence by surface. False-first/truthful drafts proceed without making an ordinary unit wait. An unseated sentence renders only on a fictional campus under DRAFT; it refuses on a real campus, whose capability remains off the activation list. Words regenerate as units land. Seating cites are required. An owner corrects a false current sentence without silently changing its promise. | Proposed `SC-P1.degraded-banner`, expanded to carry the general WS-1 clause **as well as** the existing BN-1 banner clause; **P1**, WS-1 and BN-1, distinct conditions. |
| Existing `AB:B8` | Real wire words require seating before a real person reads them, with U5/ACT-0/ACT-1 integration. | Proposed `SC-ACT.wire-words`; **ACT**, WS-1/U5/ACT-0. |

Exact authority: current `exchange/RULINGS_2026-09-30.md`, ruling **201**, complete paragraph **468**; settlement rows **98** and **132**.

The row ID `SC-P1.degraded-banner` remains unchanged. Its title/capability must visibly identify its general WS-1 obligation; a banner-only title or clause cannot pass completeness.

### 1.5 NP-1’s current notice and seat duties

`X:NP-1` maps to incumbent `J-3`, **P1**, NP-1 after MB-1, and to proposed `SC-ACT.campus-activation` for the separate real activation refusal.

Required conditions:

1. The notice page publishes the notice’s own content.
2. The approving seat has its published name, chosen for that campus/person.
3. The published value may be a full person name or a role with a name.
4. Notice, status and other member-facing surfaces show the published name; an internal handle does not satisfy this duty.
5. The sealed person identity remains unchanged.
6. Fictional names may be prepared now.
7. ACT-1 refuses a real activation with an unset published name.
8. A corrected notice’s old link shows the correction first and says that the notice was corrected.
9. Original words appear underneath as withdrawn only after HR-2 records that **every harmed person has been told or a human is going**.
10. Until that condition holds, the correction appears alone.
11. Person-facing marks remain subject to ruling 201.

Exact current authority: `exchange/RULINGS_2026-09-30.md`, rulings **215/216**, complete paragraphs **504/506**; settlement rows **112/113/151**.

`J-3` remains AMBER. This fuller mapping does not declare the notice producer complete.

### 1.6 Regeneration block 18

`X:BLOCK18` maps to:

- `SC-P1.degraded-banner`: general words regeneration, **P1**, WS-1 with SC-1/SC-2 refresh ownership.
- `SC-EXAM.instruments`: changed predicate registration, **EXAM**, INS-1/instrument-64 owner.

Exact current source: `exchange/SETTLE-4836-DISPOSITION-2026-10-01.md`, **block 18**, row **28**.

The map must retain:

- WS-1/SC-1/SC-2 refresh docket.
- Regeneration under PR-207/instrument 64.
- Changed enforcement predicates registered as instrument changes.
- Ordinary data refresh distinguished from a changed enforcement rule.

Block 18 is separate from E-29. It does not replace PR-141’s guard obligation.

## 2. Repair selectors and operative authority

### 2.1 Complete selectors for the 55 expanded A/B bindings

These selectors supplement the original row mappings. Each selects the complete relevant row, paragraph or operative span. Numeric fragments alone are insufficient if they omit a condition.

| Keys | Source selector and required preservation |
|---|---|
| A1 | Main `FORKS.md:48–77`; current ruling 187. Preserve language on record, reviewed variant and honest fallback conditions; add LA-2/LA-3 above. |
| A2 | Main `FORKS.md:169–210`. Preserve counsel items 14/15 remaining open and the verification boundary. |
| A3 | Main `exchange/RULINGS_2026-09-24.md:390–424`, ruling 71. Preserve channel pivot **and the recorded pilot-demand trigger**. |
| A4 | Current September30 rulings 186/196, complete paragraphs at 418/450, and ruling 212’s complete claim-share paragraph. Retain all four separately mapped arcs. |
| A5 | Main `ARCHITECTURE.md:278`, affirmative-control clause; add EL-1’s separate `258` condition. |
| A6 | Current ruling 181 at 408 and complete PR-203 disposition. Preserve all grave-class/release conditions. |
| A7 | Current ruling 189 at 426. Preserve **two minutes per contact, three attempts before the next rung**, distinct from provisional clocks. |
| A8 | Current rulings 126/182, paragraphs 37–41 and 410; complete PR-213. Preserve the ladder and discovery-anchored deadline. |
| A9 | Current rulings 134–137, paragraphs 89–111; current ruling 207. Preserve standing authority, email, one-tap response and the ask waiting at her door. |
| A10 | Main `ARCHITECTURE.md:364–366`, complete sample/verification clause. |
| A11 | Main `ARCHITECTURE.md:258`, complete disposition/ratification/telling clause. |
| A12 | Main `1_Vision.md:78,80`, complete appeal/answer sentences. |
| A13 | Main `1_Vision.md:100`, complete own-record/contest/named-human sentence. |
| A14 | Main `ARCHITECTURE.md:103–191`, relevant complete shield/elevation clauses; current ruling 140. |
| A15 | Main `ARCHITECTURE.md:1224–1228` and `1234–1236`, complete export/privacy conditions. |
| A16 | Current ruling 166, `333–336`. All step 2 is Phase 1; freshness’s later portion remains distinct. |
| A17 | Current rulings 175/185, `386–388` and `416`, plus complete PR-205. Preserve addition, ride, task and refused-ride seal conditions. |
| A18 | Main `ARCHITECTURE.md:398–405`. Preserve own dependency visibility/revocation and minimality; no diagnosis expansion. |
| A19 | Main `ARCHITECTURE.md:1398–1416`, including complete operative span `1406–1416`; see below. |
| A20 | Main `ARCHITECTURE.md:709–727`, complete coherence/hold/reconciliation and clock/page conditions. |
| A21 | Main `ARCHITECTURE.md:662–672`, complete per-assertion named-human ownership clause. |
| A22 | Main `ARCHITECTURE.md:741–777`; current ruling 184 at 414. Preserve two-person correction, fallback, artifact binding and universal activation conditions. |
| A23 | Main `ARCHITECTURE.md:846–853`; complete current PR-195 fake/real disposition. Preserve voice and keypress, fake ACT and real phase conditions. |
| A24 | Main `ARCHITECTURE.md:854–872`, read with the superseding complete ruling 202. Ordinary recipients at most 30 minutes; high-need and harmed people never held. |
| A25 | Current ruling 161, `300–303`, complete carrier-receipt reach clause. |
| A26 | Current ruling 131, `69–73`, complete unknown-outcome task/reason obligation. |
| A27 | Complete current PR-206 operative paragraph. Use this permitted authority; do not open Book V to recover the historical narrative. |
| A28 | Main `1_Vision.md:98`, complete harmed-person-first sentence. |
| A29 | Main `ARCHITECTURE.md:1259–1279`, including `1267–1279`; see below. |
| A30 | Main `ARCHITECTURE.md:263`, complete approved clarification/`notice.clarify_sent` clause; drafted remains distinct from sent. |
| A31 | Main `GROUNDWORK.md:791`, complete alarm clause, with current ruling 196/OV-4 authority for its tighter emergency bound. |
| A32 | Main ledger I-10/J-2.unavailable clauses; complete current PR-195 pager obligation. Preserve seam evidence and actual waking separately. |
| A33 | Current rulings 215/216 and settlement NP-1 row 151; complete conditions in §1.5. |
| A34 | Current rulings 168/191, `343–346` and `430`. Preserve cap, freshness and the unmeasured load/floor distinction. |
| A35 | Main `exchange/RULINGS_2026-09-24.md:1319–1350`, ruling 96. Local claim and repeat before real use remain distinct. |
| A36 | Main `1_Vision.md:58`, complete own-record export sentence, with F-005’s lawful disclosure boundary. |
| A37 | Main `1_Vision.md:110`, complete outside-reader requirement before the first fictional gate. |
| B1 | Main `ARCHITECTURE.md:1436–1456`. Preserve shadow-entry gates, zero machine sends and human relays together. |
| B2 | Current ruling 183 at 412 and complete PR-206. Preserve harmed-person tasks and reopening conditions. |
| B3 | Main `exchange/RULINGS_2026-09-25.md`, ruling 116 at 57; current PR-204 and ruling 211/ST-1 operative conditions. |
| B4 | Main `1_Vision.md:100`, complete contest/named-answer clause. |
| B5 | Same Vision clause plus complete current ruling 206/AP-1. Preserve every-person named-human duty without inventing non-member self-service. |
| B6a | Main `FORKS.md`, F-007 final ruling beginning `330`; complete final operative paragraph. Proxy opens resolve; attribution remains dispatcher’s; no absent-person words are minted. |
| B6b | Main `FORKS.md:590–595`, complete F-011 final ruling: re-resolve live channel contact at drive; none means `endpoint_suppressed`/`no_endpoint` with mint’s seal; frozen address remains the minted record; named-human last-inch task opens. |
| B7a | Complete current PR-203 grave-class/duty-seat disposition; ruling 201. Q21/ruling218 remains pending; no real resource is filled by default. |
| B7b | Complete current PR-212 and settlement SV-1 producer row. Confidential route remains distinct from the fire route. |
| B8 | Current ruling 201, complete paragraph 468; ACT wire mapping remains separate from general P1 WS-1. |
| B9 | Main `exchange/PRESUMED_RULINGS.md:414–422`, complete PR-16: two workers on one campus, sweep/terminal interleaving, `FOR NO KEY UPDATE` versus foreign-key KEY SHARE; lawful end-state qualification; witness owed before Phase 2 under the one-worker pilot reading. |
| B10 | Saved 4834(b), exact B10 row, and complete current PR-207 measurement placement. Historical cross-campus result remains unverified; no repeat sweep or fabricated source result. |
| B11a | Complete current PR-210/RET-1 receipt-retention obligation. No retention value invented. |
| B11b | Saved 4834(b)’s B11 pointer and complete current PR-195/KY-1 current-plus-previous keyring obligation. No process secret is opened or reproduced. |
| B12a | Main `GROUNDWORK.md:375–377`: counsel items **1–5 and 7 closed**, with the phase exit gate. |
| B12b | Main `GROUNDWORK.md:374`: SOC 2 roadmap opened. |
| B12c | Main `GROUNDWORK.md:400–406`: full checklist—DPA, HECVAT, VPAT, named-human registry, handoff configuration and exit-path documentation. |
| B12d | Main `GROUNDWORK.md:394–398`: second campus, onboarding-cost trend and stop condition; adjacent wedges and Perception’s founder judgment remain intact where applicable. |

Existing/proposed homes, tiers and owners for these 55 keys remain the original §1.4 table, with the explicit §1 corrections. The map must not replace that table with merely this selector list.

**A19 full obligation:** the declared personal-danger dependency resolves against criteria, produces `impact.danger_flagged{member_ref_class, dependency_ref}`, enters `redirected_emergency`, and receives the full handoff/tripwire-equivalent treatment. A late-arriving danger is a first-class entry. AC-4 and AC-14 gain this leg. The false-deflection/missed-emergency policy remains attached.

**A29 full obligation:** generated exports are identified by `access.export_generated`; correction marks them superseded through `access.export_superseded{export_ref, by}` and raises reissue work. Holder registration includes custody endpoint at activation and **every generating account** through `access.holder_registered`. Global recall of unreported copies is impossible; the duty is bounded by the registry. That limit cannot excuse failing to tell registered holders.

### 2.2 Correct residual authority

| Key → proposed row | Correct complete authority and owner |
|---|---|
| `E:14` → `G-A4.un-nominated` | **PR-121**, current `PRESUMED_RULINGS.md:1376`, not PR-122. F2’s claimed-then-disabled owner binding refuses an episode with `eh_invalid_reason` NULL; it neither binds nor manualizes it. The un-nominated class remains separately owed. P1; WIT-1/governed-handoff follow-on. |
| `E:15` → `G-A4.paged-visible` | Same **PR-121** paragraph, separate paged/visible leg. F3’s manualized, unbound episode retains `artifact_id` NULL. P1; same follow-on ownership. |
| `E:29` → `SC-EXAM.reviewed-bytes` | **PR-141**, current heading 1533, operative paragraph **1536**: a gate must refuse a source contract whose **DIGEST the checker-change REGISTER does not name**. EXAM; INS-1/RS-3; instrument 64. Preserve complete contract-hash provenance; do not reinterpret `reviewed_base` as ancestry enforcement. |

The other residual IDs and homes remain:

`E:16`, `E:18`, `E:21`, `E:22`, `E:23`, `E:24`, `E:26`, `E:30`, `E:31`, `E:32`, with their original PR-123, export-gloss, PR-127, PR-207/block21, PR-145, PR-150(4) and PR-155(3) selectors and owners.

Every residual remains RED. Reported historical timing/race behavior is a measurement debt, not a fresh result.

PR-121’s reviewed alternative remains a later amendment with witnesses. BATCH27’s contract choices do not become selected through this map.

## 3. Exact membership, counts and serial integration

### 3.1 Mechanically established base

Pinned main has **212 distinct IDs**:

| State | Count |
|---|---:|
| GREEN | 59 |
| AMBER | 60 |
| RED | 63 |
| WAITS-FOUNDER | 12 |
| SCOPE-PHASE-2 | 12 |
| SCOPE-PHASE-4 | 2 |
| SCOPE-PHASE-5 | 3 |
| SUPERSEDED→G-J1-b2 | 1 |

The original 153 non-GREEN membership is preserved.

Main blob SHA-256:

- Ledger: `e8deb960ce026f768eba6a7a57675486cac864728947890a5c9f77dfe07bac9a`.
- IDs file: `0fa18bf4680dd1e554859f8f86e37f6af590b829b9b6ef64d4b9feeda48a2c5b`.
- Bound checker: `ae3e9fed63a07074aecd993f67c5ad3b84592e87a700b8fe684d1a3f5f44fe31`.

The incumbent `_pin` hashes the first **N lines joined with LF, without an added trailing LF**. The exact 212-ID digest is:

`d32f7bb4d2efb0062f62e213ef049fc209bc3b00779599c5311bb213d2801ed4`.

### 3.2 Preserve the exact 106 proposed additions

Append order is the following four groups.

**Group P — nine prior additions:**

```text
G-A4-sms-reserved
G-A4-page-count
G-A4-page-transfer
G-A10-refused-ended
G-J3-unknown-reach
G-LS-no-reopens
G-LS-ask-standing
G-LS-ask-web-door
R-S1.phone-matched
```

**Group AB — 48 additional IDs, after removing the three overlaps with P:**

```text
G-J3-lang
SC-ACT.counsel-own-record
SC-P2.in-app
R-S1.no-script
R-S1.claim-share
R-S1.inbound-idempotency
R-S1.queued-reference
G-A4-e
G-A4-texter-ladder
G-LS-sample
G-J3-addition
G-A13-dep
G-A4-dep-danger
G-A2-coherence
G-A2-assertions
G-A2-freeze-ceremony
SC-ACT.voice
SC-P2.voice
R-S7.delivery-damper
R-S7.sms-accept
G-J3-harmed-nonmember
G-A15-confession-order
G-J5-superseded
G-LS-clarify
R-S1.queue-age-alarm
SC-ACT.pager
R-S8.stamp-cap
SC-P2.staging-floors
G-A13-export
SC-EXAM.outside-reader
SC-P3.shadow
G-J3-harmed-reach
SC-standing.optouts
G-A13-contest
G-A13-any-person
G-J2.proxy-ack
R-S7.roster-withdrawal
G-A4.crisis-line
G-A4.confidential-route
SC-ACT.wire-words
R-S7.two-workers
R-S8.cross-campus-staging
R-S1.receipt-expiry
R-OP.session-secret
SC-P2.counsel
SC-P2.soc2
SC-P2.partner-checklist
SC-P5.second-campus
```

The three overlaps are exactly:

`G-J3-unknown-reach`, `G-LS-ask-standing`, `G-LS-ask-web-door`.

**Group E — 13 residual IDs:**

```text
G-A4.un-nominated
G-A4.paged-visible
G-A4.clock-regression
SC-EXAM.export-gloss
R-S1.enclosure
R-ALL.rollback-idle
R-ALL.commit-bound
R-S1.escaped-nomination
R-ALL.worker-wait
SC-EXAM.reviewed-bytes
R-S8.seq-time
G-A4.confirm-race
R-ALL.human-clock
```

**Group S — 36 settlement IDs:**

```text
G-A2.routine-correction
G-J2.named-escalation
SC-P1.degraded-banner
G-J5.human-report
G-A2.ratification-queue
G-A2.envelope-fence
G-A4.web-unconfirmed
SC-ACT.offline-reach
SC-ACT.link-keyring
SC-ACT.capability-log
SC-ACT.access-logging
SC-ACT.people-view
SC-ACT.export-holders
SC-ACT.identity-diff
SC-ACT.hard-bounce
SC-ACT.dlr-coverage
SC-ACT.flip-inventory
SC-ACT.campus-activation
SC-ACT.presence
SC-ACT.canonical-format
SC-EXAM.honesty
SC-EXAM.admitted-cases
SC-EXAM.hidden-grader
SC-EXAM.stranger
SC-EXAM.witness-office
SC-EXAM.instruments
SC-EXAM.counts
SC-EXAM.archive
SC-EXAM.boot
SC-EXAM.hygiene
SC-EXAM.reconciliation
SC-LATER.learning
G-A1.adoption-atomic
G-A5.onset
R-S4.queue-recovery
SC-EXAM.inspect
```

The machine-derived append-list digest, using the stated LF convention, is:

`2fb45ca8719f6481676c5c77ed09b0e29ea3eb09b1face801883894d030f68eb`.

The ordered **212 + 106** ID digest is:

`6586bd632e173f881407c8c6aeb0853c3e1cbfa6068d835c95d17851aa079afa`.

These are proposed ID-order hashes, not hashes of an implemented ledger/map.

### 3.3 Revised state projection

After eight partial moves, nine wait corrections, `G-LS-3`, and the **two** GREEN→AMBER qualifications:

```text
57 GREEN + 69 AMBER + 65 RED + 3 WAITS-FOUNDER
+ 17 scope + 1 superseded = 212
```

The 106 additions retain **98 RED and eight scope states**:

```text
57 GREEN + 69 AMBER + 163 RED + 3 WAITS-FOUNDER
+ 25 scope + 1 superseded = 318
```

These replace the original 55/71 projections.

They are conditional arithmetic. The implemented Counts block must be generated from the final parsed ledger.

### 3.4 Actual integration base

At the verified base, each is absent:

- `J-QG-1`.
- `J-ACT0-INFRA`.
- `J-ACT0-TERMINAL`.

Therefore this cure does **not** claim 321 current candidate rows.

Before the serial ledger writer prepares actual bytes:

1. Capture the actual reviewed integration commit and parse its ledger/IDs.
2. Preserve every accepted prior ID and its order.
3. Inspect QG-1 and ACT-0’s accepted scopes and conditions.
4. Map their overlaps with LED obligations explicitly.
5. Reuse a previously introduced row only where it truthfully carries the full obligation.
6. Never remove an accepted ID to preserve a headline total.
7. Derive the exact union and new append sequence; regenerate the baseline, Counts and pin from that sequence.

The formula is the actual base’s ID set plus **still-needed, not-yet-introduced IDs**. Semantic reuse must be independently reviewed; it is not inferred from a shared unit name.

The ledger, IDs, operational map, incumbent checker pin, source binding and register have one serial writer at each stage. No concurrent append is authorized by this plan.

## 4. Finite independent obligation baseline

### 4.1 Exact baseline membership

The proposed v1 baseline has **331 unique accounting keys**:

| Family | Membership | Count |
|---|---|---:|
| I | `I:<id>` for each pinned main ID, in its exact 212-ID order | 212 |
| P | `P:<id>` for the nine Group P IDs, in §3 order | 9 |
| AB | A1–A37, B1–B5, B6a/B6b, B7a/B7b, B8–B10, B11a/B11b, B12a–B12d | 55 |
| E | `E:14,15,16,18,21,22,23,24,26,29,30,31,32` | 13 |
| S | `S:<id>` for the 36 Group S IDs, in §3 order | 36 |
| X | `X:EL-1`, `X:LA-2`, `X:LA-3`, `X:WS-1`, `X:NP-1`, `X:BLOCK18` | 6 |

AB keys use the literal prefix `AB:`, for example `AB:A19` and `AB:B12c`.

Ordered baseline-key digest:

`3685f300c0cec2641eb2bb02b9ef35b070c41b0c1c45603f5cb4f1b11d0102e0`.

**331 counts accounting bindings, not disjoint promises or capabilities.** I/P/AB/S may intentionally share a capability or condition. The overlap graph records that relationship; counting keys does not inflate capability completion.

### 4.2 Source and mapping baseline

The independently prepared baseline must carry:

- Every incumbent row’s exact pinned main capability sentence, ID and state.
- Original §1.2’s owner/tier/disposition mapping for all 153 non-GREEN rows.
- The retained narrow GREEN claims and their separated debts.
- Original §§1.4–1.7 mappings, with §§1–2’s full corrections.
- The original nine prior-source anchors and full selected ruling paragraphs.
- The 55 AB source selectors above.
- All 13 residual selectors and the corrected PR-121/PR-141 attribution.
- All 36 settlement-source bindings from the original §1.7, using the named complete PR/ruling/settlement clauses.
- All six X bindings above.
- Complete reviewed operative condition text, its source selector and digest.
- Explicit shared-condition/overlap records.

The baseline cannot be generated from the candidate map’s keys, the candidate ledger or its IDs file. Its membership starts with the frozen source-derived enumeration above.

### 4.3 Independent preparation and pins

Proposed baseline path:

`exchange/LEDGER_OBLIGATION_BASELINE_2026-10-01.json`.

A **source/baseline preparer who writes neither the instrument nor candidate ledger/map** prepares it from these named sources. An independent source checker verifies:

1. All 331 keys.
2. Complete operative selectors.
3. Every condition’s exact authority words.
4. Full many-to-many homes, tiers and owners.
5. Holds and authority/evidence distinction.
6. Intentional overlaps and separate debts.

The witness author independently embeds the approved key enumeration, source-selector manifest and baseline-file digest in the witness. They must derive and check those expected values from the sources, rather than copy the candidate operational map.

The checker implementation receives the checked baseline as input. Its operational loader is pinned to the approved baseline digest. Paired deletion from ledger, IDs and operational map therefore cannot delete the witness’s independent expected obligation.

**Measured here:** IDs, key membership and the listed hashes.

**Not materialized here:** the full JSON baseline, its condition/span digests, or its acceptance digest. These are finite data-preparation outputs required before implementation/witness dispatch; no nonexistent digest is asserted.

### 4.4 Version and change rules

- Version 1 names the verified base and source-record snapshots.
- Source spans are byte-exact UTF-8 slices, numbered one-based, inclusive, with a recorded SHA-256.
- Headings/anchors must match the pinned source; line numbers alone do not establish identity.
- Current record snapshots receive their own full-file digest and selected-span digest.
- A source-record change invalidates the affected baseline snapshot until a checked new version exists.
- A changed condition, home, tier, hold or progression policy requires an append-only change entry, source check, witness update and independent ordinary/bypass review.
- Existing obligation keys remain in history. Retirement requires recorded authority and a retained retirement/supersession record.
- A later earned promotion updates the baseline’s progression record. Version 1 cannot impose a permanent AMBER ceiling.
- No changed source selector may silently truncate the original obligation.
- An actual-base QG/ACT addition receives a checked baseline extension; its membership and count are rederived.

## 5. Closed map grammar and refusal API

### 5.1 Operational files

Keep the human map:

`exchange/LEDGER_SOURCE_MAP_2026-10-01.md`.

Add its authoritative machine form:

`exchange/LEDGER_SOURCE_MAP_2026-10-01.json`.

The Markdown view is rendered from the checked JSON. Divergence is refused.

JSON uses strict UTF-8 JSON:

- Duplicate object keys refused during decoding.
- Unknown fields refused.
- Non-finite numbers refused.
- No coercion of booleans to integers.
- No path expansion, globbing, directory discovery or fallback source lookup.

Top-level keys:

```text
schema_version
base_commit
baseline_version
baseline_sha256
source_snapshots
obligations
rows
overlaps
change_log
```

Closed record types:

| Record | Required fields and types |
|---|---|
| Source snapshot | `id:str`, `kind:enum(main_blob,current_record)`, `path:str`, `ref:str|null`, `sha256:64hex` |
| Selector | `source_id:str`, `heading:str`, `start_line:int>=1`, `end_line:int>=start`, `span_sha256:64hex` |
| Obligation | `id:str`, `selectors:nonempty list[Selector]`, `conditions:nonempty list[Condition]`, `tier:enum(P1,ACT,EXAM,LATER)`, `owners:nonempty list[str]`, `row_ids:nonempty unique list[str]`, `holds:list[Hold]`, `overlap_ids:unique list[str]` |
| Condition | `id:str`, `authority_words:str`, `selector_index:int`, `authority_words_sha256:64hex`, `row_ids:nonempty unique list[str]` |
| Row disposition | `id:str`, `capability_sha256:64hex`, `condition_ids:unique list[str]`, `initial_state:State`, `proposed_state:State`, `reason_code:Reason`, `reason:str`, `evidence:list[Evidence]`, `floor:Floor`, `progression_id:str|null` |
| Evidence | `id:str`, `kind:EvidenceKind`, `path:str`, `ref:str|null`, `sha256:64hex|null`, `symbols:unique list[str]`, `classification:Classification`, `scope:str`, `limitations:nonempty list[str]` |
| Floor | `status:enum(n/a,UNMEASURED,MEASURED)`, `record_id:str|null`, `value:str|null`, `basis_condition_ids:list[str]` |
| Hold | `id:str`, `authority_selector:Selector`, `reserved_act:str`, `status:enum(PENDING,RESOLVED_BY_NAMED_AUTHORITY)`, `resolution_id:str|null` |
| Overlap | `id:str`, `obligation_ids:unique list[str]`, `condition_ids:unique list[str]`, `row_ids:unique list[str]`, `relationship:enum(shared_condition,distinct_conditions_same_row,partial_overlap)`, `reason:str` |
| Change entry | `id:str`, `previous_version:int|null`, `changed_ids:list[str]`, `authority_ids:list[str]`, `door_record_ids:list[str]`, `reason:str` |

Enums:

- **State:** `GREEN`, `AMBER`, `RED`, `WAITS-FOUNDER`, `SCOPE-PHASE-2`, `SCOPE-PHASE-3`, `SCOPE-PHASE-4`, `SCOPE-PHASE-5`, and an explicit superseded state with target ID.
- **Reason:** `KEEP`, `LANDED_PARTIAL`, `QUALIFICATION_OPEN`, `UNBUILT`, `WAIT_SUPERSEDED`, `GENUINE_RESERVED_ACT`, `LATER_SCOPE`, `SUPERSEDED`, `EARNED_PROMOTION`.
- **EvidenceKind:** `AUTHORITY`, `STATIC_SYMBOL`, `TRACKED_REPORT`, `WITNESS_RECORD`, `ADMISSION_RECORD`, `FLOOR_RECORD`, `DOOR_RECORD`, `RESERVED_ACT_RECORD`.
- **Classification:** `AUTHORITY_ONLY`, `STATIC_ONLY`, `DECLARED_E_STAR`, `DECLARED_SECURITY_CARVEOUT`, `UNCLASSIFIED`, `MEASURED_FLOOR`, `RESERVED_ACT`.

Authority-only records cannot populate a runtime witness or measured-floor field. A declaration’s valid metadata remains a declaration; the guard does not silently certify behavior or ancestry.

IDs use ASCII letters/digits with `_`, `.`, `:`, `-`; empty IDs and duplicate IDs are refused. Ledger IDs retain their existing spelling. Condition IDs are obligation-qualified, for example `X:LA-3/c04`, rather than a new claimed canonical promise list.

### 5.2 Named implementation

Proposed instrument implementation:

`tools/ledger_disposition.py`.

Named API:

```text
validate_disposition(
    ledger_text,
    ids_text,
    map_data,
    baseline,
    source_reader,
    parse_ledger
) -> list[Refusal]
```

`parse_ledger` is the incumbent `test_capability_ledger.parse` interface. The instrument must not copy a second Markdown parser.

A refusal contains:

```text
code
obligation_id or null
condition_id or null
row_id or null
source_id or null
detail
```

Sorting is deterministic by code, obligation, condition, row and source.

Refusal codes are closed:

```text
SCHEMA
DUPLICATE
UNKNOWN
SOURCE_FORBIDDEN
SOURCE_MISSING
SOURCE_STALE
SELECTOR_MISMATCH
SELECTOR_TRUNCATED
BASELINE_MISMATCH
OBLIGATION_MISSING
CONDITION_MISSING
MAP_EDGE_MISSING
MAP_EDGE_UNKNOWN
OVERLAP_INVALID
ROW_MISSING
ROW_CLAIM_MISMATCH
IDS_MISMATCH
STATE_MISMATCH
TIER_MISMATCH
OWNER_MISSING
HOLD_MISMATCH
EVIDENCE_KIND_MISMATCH
CLASSIFICATION_UNRESOLVED
FLOOR_UNSUPPORTED
PROMOTION_UNSUPPORTED
RENDER_MISMATCH
```

The API:

1. Validates grammar.
2. Compares exact baseline membership and version.
3. Refuses forbidden source paths **before reading them**.
4. Checks source snapshots, anchors, spans and authority-word digests.
5. Uses incumbent parse and preserves its refusals.
6. Checks ledger/ID correspondence.
7. Checks every obligation and condition edge against the independently approved baseline.
8. Checks complete row capability digests and mapped condition text.
9. Checks tier, owner, hold and state/progression policy.
10. Checks evidence-kind/floor declarations and rendered-map agreement.

Malformed candidate inputs produce structured refusal results. Missing environment prerequisites are recorded as setup failures and never counted as intended behavioral reds.

### 5.3 Gate integration

The **instrument maker** adds the operational call to the incumbent ledger truth check in:

`packages/spine/tests/test_capability_ledger.py`.

That call loads the approved baseline and actual map, invokes the new API, and adds its refusals to the existing truth check. The incumbent `parse`, `check`, `_pin` and `_id_refusals` interfaces remain available, with their existing controls.

The new witness file:

`packages/spine/tests/test_led1_disposition.py`

tests the API and the operational integration. Its author writes neither the API implementation nor the incumbent integration predicates.

### 5.4 What the guard establishes

The guard can establish exact membership, selectors, source/map consistency, declared classifications, declared holds, row text, ID order and allowed state transitions.

It cannot by those fields alone establish:

- A test’s behavior.
- Main ancestry of an older report.
- A complete E* set.
- Actual semantic coverage.
- A measured AC floor.
- Real carrier/person reach.
- Real activation authority.

Those require the named evidence and independent ceremony. W5 must report unresolved qualification instead of certifying it from metadata.

## 6. Witnesses and meaningful reds

### 6.1 Prerequisites and valid fixtures

The witness author prepares:

- A grammar-valid minimal fictional fixture.
- A full 331-key honest fixture with the exact mapped rows and overlaps.
- The actual 212-base fixture, with all setup prerequisites satisfied.
- The complete proposed 318 fixture.
- A checked progression-version fixture for later promotion.
- One-field/one-edge corruption fixtures.

Fixtures carry no contact or provider values. Synthetic records are explicitly fixture records and cannot qualify a real row.

Before recording an intended red, require:

1. Successful test collection.
2. Successful imports.
3. Valid fixture decoding and parsing.
4. The expected baseline and API present.
5. A positive control through the same interface.
6. Failure at the named assertion/refusal boundary.

A missing new module, missing baseline file, malformed JSON or an incidental import failure earns no red-first credit.

### 6.2 W1 — independent completeness

**First intended behavioral red after the API exists:** submit the grammar-valid actual-base fixture against the 331-key baseline. Assert that the proposed missing obligation/row has an explicit `OBLIGATION_MISSING`, `MAP_EDGE_MISSING` or `ROW_MISSING` refusal identifying its key and home.

The honest full fixture must return no refusal.

Controls:

- Delete an obligation, its map entry, ledger row and ID line together.
- Delete only one condition.
- Omit EL-1 while retaining EH-1.
- Omit one LA-2 surface.
- Omit one LA-3 binding/renewal/mark condition.
- Map general WS-1 only to ACT wire words.
- Omit one NP-1 correction-order prerequisite.
- Delete a baseline key from the operational copy while retaining the independent expected baseline.

Each corruption must yield a named refusal. A joint deletion cannot pass through recalculated candidate totals.

The API’s initial implementation and these controls remain unrun in this T0 cure. The actual first-red artifact is a future requirement, not a claimed result.

### 6.3 W2 — truthful narrow claims and earned progression

Positive controls:

- Current `R-S7.token` narrow claim remains GREEN.
- Current `R-ALL.shield` read-time claim remains GREEN.
- LK-2 and SH-2/SH-3 debts remain separately visible.
- Qualified emergency/person-data rows remain AMBER with their mechanisms and witness names.
- Unrelated legitimate GREEN rows remain valid.

Negative controls:

- Expand token words into a wire-path completion without the corresponding qualification.
- Expand shield words into producer/export completion.
- Restore universal emergency reach while evidence remains acceptance-only.
- Restore universal scanner coverage while its documented limitations remain open.
- Remove the independent debt edge.

**First intended assertion:** the planted universal emergency-reach claim yields `ROW_CLAIM_MISMATCH` or `PROMOTION_UNSUPPORTED` for `R-S7.emergency`; the narrow token positive yields none.

**Later-earned-GREEN positive:** supply a checked new baseline/progression version with its named accepted qualification records and new complete claim. The same formerly AMBER row may pass GREEN. A stale version or unsupported record must refuse.

This control proves that the policy permits a lawful later promotion. A synthetic fixture does not itself earn the real promotion.

### 6.4 W3 — tiers, ownership and holds

Plant each independently:

- One of the nine superseded waits.
- `G-LS-3`’s obsolete unsettled reason.
- LA-2 or EL-1 carried solely by a later/ACT row.
- AU-2’s doubt duty carried solely by Phase 2 criteria.
- General WS-1 carried solely by ACT wire words.
- A fake completion represented as a real act.
- A retained founder act silently marked resolved.
- A missing owner or a duplicate edge used to inflate coverage.

**First intended assertion:** the superseded wait yields `STATE_MISMATCH`; its corrected RED fixture passes. Separate tier and hold plants produce their named codes.

Preserve Q21/ruling218, Q22 and Q23–25/BATCH27 status. No fixture defaults them to selected.

### 6.5 W4 — incumbent prefix blind spot and enlarged pin

Use actual `_id_refusals(text, ids_text, pinned=IDS_PINNED)`.

With the old 212 pin and a valid appended fixture:

1. Confirm the honest appended fixture returns no ID refusal.
2. Delete one newly appended row and its ID together.
3. Assert a nonempty refusal for that loss.

Before advancing the pin, the paired deletion exposes the known blind spot: the expected assertion fails behaviorally. It is not an absent-module red.

After lawful act1 re-binding and the full integrated pin advance, the same pair must produce the pinned-ID refusal.

Controls:

- Original-prefix deletion/reorder.
- Duplicate ID.
- Row without ID and ID without row.
- Old prefix restored.
- Appended segment omitted from pin input.
- LF convention changed.
- Accepted QG/ACT prior append lost during LED integration.

The original 212 prefix and all incumbent ID controls remain preserved.

### 6.6 W5 — evidence distinctions without invented certification

Plant:

- Authority presented as a runtime witness.
- An unlanded report labeled main evidence.
- An unclassified test labeled admitted.
- A retained limitation labeled approval.
- A measured-floor field without its record.
- A draft/selected option labeled completed runtime.
- A fabricated floor membership list.
- A stale source or shortened authoritative selector.

Expected results identify the offending field/key through the appropriate evidence, floor, selector or classification code.

Positive controls distinguish `AUTHORITY_ONLY`, `STATIC_ONLY`, `UNCLASSIFIED`, declared admission and genuine independently checked floor metadata. This unit does not invent a real measured-floor positive.

The complete E* list remains unresolved. The doctrine’s claimed 202 total cannot supply the missing names. The old inventory’s lost/n.r. names cannot be reconstructed from arithmetic. WIT-1/INS-1 and the separately queued recovery/specification task own that dependency.

### 6.7 W6 — incumbent and integration refusals

Preserve and run:

- Honest incumbent fixture.
- Every `LIES`/`PLANTED` control.
- Table shape and wall controls.
- Static witness/class/state/supersession/floor/evidence/hedge controls.
- Operational new-map invocation.
- Full candidate ledger truth and ID checks.

For each guard predicate, ordinary and bypass checkers require a one-hunk weakening sabotage and the named failed witness. The full required E* reach remains a ceremony dependency; this plan does not claim that its unavailable enumeration has been satisfied.

## 7. Paths, ownership and bounded execution

### 7.1 Complete path ownership

Paths below are relative to C and are proposed future paths.

| Owner | Paths |
|---|---|
| Independent source/baseline preparer | `exchange/LEDGER_OBLIGATION_BASELINE_2026-10-01.json`; its preparation record |
| Ledger/map maker | `exchange/CAPABILITY_LEDGER.md`; `exchange/CAPABILITY_LEDGER_IDS.txt`; machine and human `LEDGER_SOURCE_MAP_2026-10-01` files |
| Instrument maker | `tools/ledger_disposition.py`; operational call/pin/allowance changes in `packages/spine/tests/test_capability_ledger.py` |
| Separate witness maker | `packages/spine/tests/test_led1_disposition.py`; independent expected baseline/selector constants and witness record |
| Records maker | `exchange/CHECKER_CHANGES.md`; `exchange/WORDS-TO-SEAT-2026-10-01.md`; earned doctrine append only after qualification |
| Accountable hand after effective act1 | `tools/stranger_sources.json` exact changed checker digest and reviewed source binding |
| Generated-map writer | `ARCHITECTURE_MAP.md`, only through the normal generator |
| Independent doors | Proposed `evidence/doors/led1-2026-10-01/{PLAN-DOOR,DOOR,BYPASS,LANDING}.md` |
| Witness/maker records | Proposed `evidence/witnesses/led1-2026-10-01/WITNESS.md`; `evidence/makers/led1-2026-10-01/MAKER.md` |
| Accountable hand | Work manifest/digest/next firing in `fix_plan.md` and `session/HANDOFF_LOG.md` under its authority |

A role may not check its own implementation, witness, baseline preparation or map. This author cannot check this erratum.

No product behavior, migration, activation setting, sealed runner/workflow, constitutional promise or floor text is changed by LED-1. Required future product/words/settings effects remain with their named producer units.

### 7.2 Text/AST and normal import boundary

The new API’s in-memory validation and source hashing can use standard-library text/JSON/hash operations.

The normal incumbent guard is **not wholly text/AST-only**:

- `_symbol` at `test_capability_ledger.py:486–493` uses `importlib.import_module`.
- `Tree.__init__` at `445–453` calls `_resolved()` and obtains the live route census.
- Existing normal checks may resolve live product symbols.

Future command records must disclose that boundary. No such import or execution occurred here.

### 7.3 Finite future commands and bounds

Run only after the independent plan door and effective required authority.

| Stage | Command/check | Required artifact |
|---|---|---|
| Setup control | `python3 -m unittest packages.spine.tests.test_led1_disposition` with positive fixture and explicit target tests | Successful collection/import/setup; failures separated from intended reds |
| Incumbent first red | Named W4 `_id_refusals` test, old pin | Assertion failure demonstrating paired appended-ID loss |
| API behavioral red | Named W1–W5 corruption tests after API exists | Exact refusal/assertion boundary; no setup-error credit |
| Candidate positive | Same new module against full checked candidate | Empty refusal for honest candidate; every planted corruption refused |
| Incumbent preservation | `python3 -m unittest packages.spine.tests.test_capability_ledger` | Honest/self-check/truth results |
| Counts | `python3 -m packages.spine.tests.test_capability_ledger` | Generated Counts equal parsed exact candidate |
| Architecture map | Existing authorized generator and its guard | Tracked generated map consistent with the tree |
| Sabotage | Each finite one-hunk guard mutation against the named unit witnesses and required E* set | Named FAIL, diff, command, environment and cleanup |
| Binding | Existing source-contract checks after reviewed re-binding | Exact final checker bytes/digest and named REGISTER entry |
| Final integration | Authorized oracle and CI at the final tree | Actual green result and environment limitations |

Finite witness domain:

- Six witness groups.
- Enumerated corruption cases above.
- One honest minimal fixture, one full candidate fixture and one progression fixture.
- Exactly 331 initial accounting keys and the reviewed actual-base extension if needed.
- Exact allowed source selectors; no directory discovery.
- Each sabotage isolated and restored before the next.
- Record one-hunk diff, target assertion, result and restoration.
- Measure runtime and shard headroom; do not predict them.
- Set a bounded per-command timeout in the implementation dispatch; a timeout is incomplete evidence, never success.
- Test fixture temporary files use the standard temporary-directory facility and are cleaned by its context manager. No product data is deleted.

The earlier static shard calculation remains **154→155 modules**, new module index **72**, shard **1**, incumbent checker shard **4**, **82** following re-deals. It must be recomputed against the actual integrated tree. It proves no runtime/headroom limit.

Root’s denied Docker inspection remains stopped. This cure does not retry it or claim an alternative container run.

### 7.4 Binding and coordinated reversal

The incumbent checker is a bound file. Its integration and pin change require effective **act1**, ruling123 ceremony, the exact final digest, checker-change REGISTER entry and source-contract doors. Present permission-rule status remains uninspected.

Data/map/baseline, guard, ID pin, source binding, generated map and register are reviewed as one integrated change. A rollback must restore the coordinated set and record the reversal basis. The exact revert command names an actual reviewed commit once one exists; no placeholder commit is presented as executable evidence.

## 8. Ceremony, challenges and done

### 8.1 Order

1. Independent door reviews this complete erratum plus preserved original/refusal.
2. Independent baseline preparation and source checking.
3. Separate witness author records meaningful incumbent red and valid fixtures.
4. Instrument implementation and its behavioral control reds.
5. Serial ledger/map preparation and exact actual-base reconciliation.
6. Effective act1 and reviewed binding/register changes.
7. Honest candidate, incumbent preservation and finite sabotage runs.
8. Ordinary door, separate bypass/source-contract door, final oracle/CI.
9. Two independent final-tree signatures, basis, manifest, digest and next firing.

No witness dispatch follows merely from this report.

### 8.2 Presumed-ruling challenges retained

- **PR-193/194:** every promise keeps a tier, owner and full condition; P1 cannot disappear into ACT/LATER.
- **PR-195:** fake preparation and real activation remain separate.
- **PR-209:** its fixed four-move premise is corrected through PR-220; two narrow claims remain GREEN.
- **PR-216:** unit placement is not proof; block18 regeneration is separate from E-29; held contract choices remain held.
- **PR-217:** apply existing authority before manufacturing a question; diagnostic clocks do not narrow person waits.
- **PR-218:** QG accounting requires actual-base reconciliation and bound-file ceremony; it is distinct from pending founder ruling218.
- **PR-219/220:** complete cures, independent checking and serial accounting govern preparation.

All other original door challenges remain preserved: provisional versus ratified clocks, harmed/non-member reach, privacy limits, retention/format/honesty/corpus assignments, scheduled witness office, Inspect promise, canonical-byte provenance and reserved enactments.

Keep the broader **any feature that judges a person** charter boundary. “Real feature” cannot replace it. Existing authority and actual feature classification are investigated before a new founder question.

### 8.3 Done conditions

LED-1 accounting is complete only when:

- Every accepted incumbent ID is preserved.
- Every source binding and condition has a truthful home, owner, tier and hold disposition.
- The six omitted bindings and all corrected operative selectors are present.
- The exact full map/baseline and their independent pins exist.
- Two narrow GREEN claims and two qualifications are truthful.
- Eight partial moves retain their specific limits.
- Actual-base union, order, Counts and pin are generated from final bytes.
- The guard rejects paired loss, truncation, staleness, duplicate/unknown inputs and false classifications.
- A valid later-earned promotion is supported.
- Existing refusals remain intact.
- Effective binding/register ceremony and independent doors pass.
- Final integrated oracle/CI and required independent signatures are recorded.
- No admission, floor, activation or completion is invented.

Completing LED-1 accounting does not complete its 318 proposed capabilities or authorize an examination.

## 9. Remaining limits

1. No implementation, test, import, runtime, sabotage, CI, browser, provider, paid, floor or cost measurement was performed.
2. The full baseline/map JSON and condition/span hashes remain future preparation outputs. Only exact key/ID membership and the stated hashes were mechanically established here.
3. Source-map semantics and the final progression/admission policy still require the new independent door.
4. Test definitions and tracked paths do not establish current-byte behavioral ancestry.
5. Exact E*/security-carve-out qualification of the eight partial moves remains unestablished.
6. The complete E* enumeration remains unavailable; no E*202 list was invented.
7. Historical two-worker, cross-campus, proxy/withdrawal and residual-race outcomes were not re-driven. Recovering their operative authority does not reproduce their behavior.
8. Named but unavailable floor enumerations remain under ruling200; arithmetic cannot manufacture them. Existing 72 UNMEASURED AC-marked rows and absent measured-floor records remain unearned.
9. Actual integration-base changes can alter rows, order, baseline membership, shard distribution and counts.
10. Present act1 permission-rule status remains uninspected.
11. Q21/founder ruling218 remains pending; Q22 remains unasked; Q23–25/BATCH27 remain unanswered.
12. Requested model/effort remains distinct from independently evidenced served model/effort.

## Closure

No files were written or edited. No product/test imports, tests, runtime, containers, network/gh, providers, paid calls, worktrees, commits, pushes or agents were used. No vault, held lane, secret source or prohibited parent directory was traversed. No guard refusal occurred during this cure.

All displayed source spans passed through explicit redaction before output. No contact or provider literal is repeated here. Earlier source-output deviations remain preserved in the original reports and refusal; they are not treated as real activation data. Redaction did not affect the IDs, counts, symbols or operative authority used for this cure.

### Ordered final manifest

1. **Basis** — append-only status, exact provenance, clocks and replacement scope.
2. **§0** — two retained narrow GREEN claims, two AMBER qualifications and preserved incumbent moves.
3. **§1** — complete EL-1, LA-2, LA-3, WS-1, NP-1 and block18 bindings.
4. **§2** — complete A/B selectors, A19/A29 clauses and corrected residual authority.
5. **§3** — exact 106 additions, revised counts, hashes and actual-base serial handling.
6. **§4** — finite 331-key independent baseline, provenance and version rules.
7. **§5** — closed grammar, implementation API, refusal contract and gate integration.
8. **§6** — valid fixtures, behavioral reds, controls and later-promotion positive.
9. **§7** — complete ownership, import boundary, bounded commands, binding and reversal.
10. **§8** — independent ceremony, challenges and done conditions.
11. **§9** — unverified and reserved facts.
12. **Closure** — source/output discipline, no mutations and hand-back.

**Next firing:** root preserves this complete erratum and sends it, the unchanged original and the refusal to a different independent door. This author supplies no acceptance and cannot check the cure.