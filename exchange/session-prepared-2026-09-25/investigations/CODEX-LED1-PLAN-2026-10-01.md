## Basis

This is the LED-1 plan, T0 and off-cliff. No implementation or landing is authorized.

Requested worker setting: **GPT-6.1 Sol High**, under ruling 219. The dispatch request is observable; I have no independent served-model or served-effort receipt.

Clock reads:

- Start: **2026-10-01 13:27:09 UTC**.
- Last verification: **2026-10-01 13:39:35 UTC**.
- `origin/main` at both verification points: **`f05c1bc6be77437b03643cf3e9b7aac83a8eb36b`**.

Product and canon were read through `git show origin/main:<path>`. Current records were read directly from C. The prior ledger candidate was read only as `origin/claude/ledger-after-r16-4726-r2`, not as main evidence.

Authority:

> Ruling 199: “I write each row in canon's or your ruling's own words; a door that did not write it checks it against that text; it is marked as the hand's until you keep or strike it; it enters RED (or its phase's scope state) and moves only on landed evidence.”

> Ruling 125: “The hand moves a ledger row only when its capability has landed on main with its witnesses; the ledger's own test refuses a false row; every move is a digest line.”

> PR-193: “Every found promise gets a row and an owner” in P1, ACT, EXAM or LATER.

> PR-209: the ledger is re-cut on current main; landed work is reconciled; four overstated GREEN rows are corrected; every found promise receives a row.

The plan follows current settlement Parts III/V/VII/VIII and PR-216. It does not revive the settlement draft’s superseded requirements to ask about ordinary prose, new ledger rows, draft words or fictional-campus numbers.

Corrections to the planning basis:

1. The old re-cut is stale. It would regress `G-LS-1` from main’s AMBER to RED and remove main’s ride-back disclosure.
2. Its `G-LS-ask-web-door` wording predates ruling 207’s emailed ask.
3. Settlement draft S-04 classified QG-1 as ACT and proposed Phase-2 scope states. Current settlement explicitly makes QG-1 P1. The draft is not authority for moving a Phase-1 promise out of the claim.
4. S-21 calls `G-J3-e` landed, but the saved 4834 report and prior re-cut leave its missing-witness/behavior question open. LED-1 must not promote it on that sentence alone.
5. “49 missing promises” is a count of inventory labels A1–A37/B1–B12. Some labels overlap existing rows; B6 and B12 contain multiple obligations. It is not a count of 49 disjoint new capabilities.
6. PR-216 adds ownership and remaining acts. It supplies no runtime or floor evidence.

## 0. What exists

### 0.1 Ledger and instrument

Current main has one eight-column table in `exchange/CAPABILITY_LEDGER.md`:

`id · class · capability · mechanism · witness · floor · evidence · state`.

The relevant implementation is `packages/spine/tests/test_capability_ledger.py`:

| Anchor | What its read establishes |
|---|---|
| `parse:344` | Fixed header, eight cells, contiguous table, explicit refusal of unreadable shape. |
| `counts_block:420` | Counts derive from the parsed rows. |
| `Tree:442` | Reads routes, beat organs, AC identifiers and tracked evidence. |
| `_check_row:514` | Checks mechanism existence, static witness definitions, floor syntax, evidence and earned state. |
| `_ran_green:321` | A lexical module/run-marker check. It does not prove main ancestry or capability coverage. |
| `_id_refusals:751` | Refuses missing or duplicated id lines and changes to the pinned prefix. |
| `IDS_PINNED` | Pins the original 212 identifiers. Appended identifiers are checked for membership but are not protected against joint row/id deletion until the prefix advances. |
| `WAITS_FOUNDER` | Historical thirteen-gap allowance. Nine current WAITS rows have since become hand-buildable. |
| `UNSETTLED` | Contains `G-LS-3`, `G-A2-d`, `SC-P1.judge-charter`. Ruling 166 has answered `G-LS-3`. |
| `PHASE_ONE` | Pins `SC-standing`; new tiers need an explicit source mapping rather than an inferred phase change. |

The instrument states its limit:

> “Whether a named witness really proves the capability, and whether it is in the end-to-end set E* or the carve-out list, stays a door's judgment.”

`tools/stranger_sources.json` binds `test_capability_ledger.py`. Its current entry is:

`ae3e9fed63a07074aecd993f67c5ad3b84592e87a700b8fe684d1a3f5f44fe31`.

Changing that file exposes **act 1** and ruling 123’s re-binding ceremony. No attempt may precede the permission rule or the founder’s own edit.

### 0.2 Re-derived populations

Parsing the current main table as text gives:

| Population | Membership/count |
|---|---:|
| All existing ledger identifiers | 212 |
| GREEN | 59 |
| Non-GREEN | 153 |
| AMBER | 60 |
| RED | 63 |
| WAITS-FOUNDER | 12 |
| SCOPE-PHASE-2 | 12 |
| SCOPE-PHASE-4 | 2 |
| SCOPE-PHASE-5 | 3 |
| SUPERSEDED | 1 |
| `ac` rows | 72, all `UNMEASURED` |
| Tracked paths under `evidence/floors/` | 0 |

Inventory 4834(a) has **163 displayed entries**:

- All **153** non-GREEN main identifiers, with no missing main identifier.
- Ten grouped residual entries expanding to **13** identifiers: E-14, E-15, E-16, E-18, E-21, E-22, E-23, E-24, E-26, E-29, E-30, E-31, E-32.

Inventory 4834(b) has **49 labels**: A1–A37 and B1–B12.

### 0.3 The four GREEN corrections

These are re-derived from S-21’s explicit membership and current main’s row/test bytes, not guessed from the count.

| Current row | Current main evidence and its actual scope | Proposed disposition |
|---|---|---|
| `R-S7.token`, ledger:281 | `notify/token.py::load_token:333` is a lawful token producer. `test_notify_token.py::TypeLock::test_A_REVOKED_TOKEN_DOES_NOT_LOAD:130` calls it directly. The bounded read of `notify/send.py` found no `load_token` call. This proves construction/loading; it does not prove the type lock at the wire. | GREEN→AMBER, **HAND/PRESUMED PR-209**. Keep the narrow token evidence; name the missing send-path obligation. LK-2 owns the cure. No rejected token maintenance is authorized. |
| `R-S7.emergency`, ledger:285 | `_ACCEPT_STATE`, `send.py:153`, maps SMS accept to `gateway_accepted`. `test_consent_carveout.py:146` and `test_stop_during_hold.py:280` assert fake-adapter transmission and `gateway_accepted`. Neither comparison establishes carrier delivery or receipt by a person. | GREEN→AMBER. Preserve the consent-override witness; replace the overclaim of “reaches” with a dated reason identifying the actual accept artifact. SMS-1/U5 own delivery evidence. |
| `R-ALL.person-data`, ledger:311 | `pii.py::non_fictional_pii:170` uses the shared regexes; the tracked-tree scanner at `test_fictional_register.py:925` checks matches against the fictional register. Settlement reports blind input spellings. This investigation did not reproduce them. | GREEN→AMBER under PR-209; retain the scanner’s narrow, true tracked-tree claim and mark the reported blind-spelling relation **not re-driven**. PII-2 owns the input/belt cure. The plan door must challenge whether that gap justifies changing this narrowly worded scanner row. |
| `R-ALL.shield`, ledger:312 | `test_api.py::ApiEvidenceTest::test_the_EVIDENCE_endpoint_carries_the_shield_it_did_not_write:573` directly sets `shield_level='elevated'` at :635–636, then checks withholding. It witnesses read-time behavior; it does not produce elevation. The ledger itself names `G-A16-a` as the producer debt. | GREEN→AMBER under PR-209, preserving that narrow witness and explicitly naming missing elevation and other surfaces. SH-2/SH-3 own the complete promise. The plan door must challenge the distinction between the true read-time sub-capability and the incomplete whole. |

No test failure was measured here. The last two corrections rest on PR-209’s broader disposition, with the exact narrower current claim preserved for challenge.

### 0.4 Evidence categories

Every row’s source mapping must distinguish these:

- **Mechanism:** served route, importable symbol, beat organ or migration actually present at the landing.
- **Named witness:** a static test definition. Existence alone establishes no outcome.
- **E* witness:** exact identifier admitted by the inventory or a dated doctrine append.
- **Carve-out:** exact identifier and applicable security/privacy/law/floor basis.
- **Door evidence:** tracked report at its stated tree, with its result and limitations.
- **Main evidence:** landing relation plus the main oracle’s result; an unlanded report is never relabeled main evidence.
- **Measured floor:** exact dated record under `evidence/floors/`, with the ratified enumeration and box. No such record exists here.

The PII-1 admission in doctrine §8.10 remains intact: two named tests, their could-not-verify, and the statement that admission alone moves no ledger row.

## 1. The design

LED-1 changes the ledger’s accounting and the controls needed to preserve it. It implements no report, send, member, provider or retention feature.

### 1.1 Record shape

Keep the existing eight columns. Do not add a tier or owner column to that table.

Add `exchange/LEDGER_SOURCE_MAP_2026-10-01.md`, with one machine-readable disposition record per ledger identifier and source obligation:

`source-id · ledger-id · exact-source-selector · authority · tier · owner · mechanism-basis · witness-basis · floor-basis · evidence-basis · target-state · reason · hold/dependency`.

An exact-source selector identifies the pinned artifact, heading/row/line span and exact quoted capability text. The maker copies the actual bytes; it does not paraphrase the saved audit’s “complete version” column into authority.

Existing capability cells are inherited **byte-for-byte from their current main row**, except for disclosed dated corrections. New cells use canon’s or the applicable ruling’s own words, followed by the hand/ruling-199 mark. Engineering owner names, evidence limitations and tier decisions belong in the source map and dated annotations.

A source obligation may map to several rows; several source labels may map to one row. The map records those overlaps explicitly. It cannot use one overlap to discard a distinct obligation.

### 1.2 Existing inventory rows: exhaustive disposition

In this table:

- **K:** keep the current eight columns and state. Qualification/cure belongs to the named owner. Exact capability authority is the current main ledger row plus the cited source in 4834(a).
- **B:** RED→AMBER for a landed, partial mechanism; use §1.3’s specific candidate columns and limitations, after the independent door checks main.
- **W:** WAITS-FOUNDER→RED for hand-buildable work. The real activation/review/paid act remains separately recorded.
- **U:** AMBER→RED because ruling 166 answers the old scope uncertainty and the producer remains unbuilt.
- **D:** document exists, but the current vocabulary cannot represent it as a GREEN mechanism; keep RED.
- **S:** retain its existing scope state and later-phase commitment. The owner below is a proposed planning card, not a claim that its plan exists.
- **H:** a genuine founder act survives.
- **X:** retain the existing supersession.

“P1” includes the existing AC/floor obligations; it does not imply that the floor has been measured.

| Ledger id | Tier | Owner | State/profile and reason |
|---|---|---|---|
| L-S2 | P1 | MD-1; founder fire | AMBER K/H; real understanding unmeasured |
| L-S4.close | P1 | LS-2 | AMBER K; route journey owed |
| L-S5.verify | P1 | VR-1/VR-4 | AMBER K; sample/web legs owed |
| L-S6 | P1 | AU-2 | AMBER K; all step 2 owed |
| L-S7 | P1 | AD-3/U3/U5; founder wire | AMBER K |
| L-S8 | P1 | PF-1/U4; founder authority act | AMBER K |
| AC-1 | P1 | A1-1 | AMBER K; full scenario floor unmeasured |
| AC-2 | P1 | LK-3 | AMBER K |
| AC-3 | P1 | DL-1/SMS-1 | AMBER K; authoritative conditions missing |
| AC-4 | P1 | EM-5 | AMBER K |
| AC-5 | P1 | FM-1 | AMBER K |
| AC-6 | P1 | CP-1/CP-2; founder fires | AMBER K |
| AC-7 | P1 | SC-4; founder auditor contract | AMBER K |
| AC-8 | P1 | OR-1/OR-2; act 5 | AMBER K |
| AC-9 | P1 | IF-6/IF-6b/AO-1/AO-2 | RED K; bounded read does not discharge AC-9 |
| AC-10 | P1 | DL-4 | AMBER K |
| AC-11 | P1 | RT-1/RT-2 | AMBER K |
| AC-12 | P1 | PF-4 | AMBER K |
| AC-13 | P1 | MB-7/AP-1 | RED K |
| AC-14 | P1 | TW-1/TW-2/TW-3 | AMBER K |
| AC-15 | P1 | RX-6 | AMBER K |
| AC-16 | P1 | SH-4 | AMBER K |
| G-LS-1 | P1 | IF-3/LED-1/WIT-1 | AMBER K; preserve landed ride-back |
| G-LS-2 | P1 | LS-2 | RED K |
| G-LS-3 | P1 | AU-2 | RED U; remove obsolete uncertainty |
| L-S4.machine-done | P1 | MD-2 | AMBER K; ruling 217, not a human-only rewrite |
| L-S7.zero-audience | P1 | EV-1/WIT-1 | AMBER K |
| G-A1-a | P1 | A1-1 | RED K |
| G-A1-b | P1 | A1-2/A1-2a | RED K; PR-216’s atomic/adoption follow-on |
| G-A2-a | P1 | LK-1 | RED K |
| G-A2-b | P1 | LK-2 | RED K |
| G-A2-c | P1 | LK-3 | RED K |
| G-A2-d | P1 | LK-4 | AMBER K; investigate the still-unsettled lock-3 relation |
| G-A3 | P1 | DL-1 | RED K; no invented twelve-condition list |
| G-A4-a | P1 | EM-1 | RED K; unlanded builder report is not main |
| G-A4-b | P1 | 0127 amendment 3/EM-4 | AMBER B; finite fake ladder, retry/SEC-5 owed |
| G-A4-c | P1 | governed-handoff follow-on | AMBER B; fictional artifact mechanism |
| G-A4-d | P1 | EM-5 | RED K |
| G-A6-a | P1 | CP-1 | AMBER K |
| G-A6-b | P1 | CP-2/CP-2b | RED K |
| G-A6-c | P1 | founder; CP-2 prepares | WAITS-FOUNDER H |
| G-A7-a | P1 | SC-3 | RED K |
| G-A7-b | P1 | SC-4; act 5 | RED K |
| G-A7-c | P1 | SC-4/INS-1 | RED D |
| G-A7-d | P1 | founder; SC-4 prepares | WAITS-FOUNDER H |
| G-A8-a | P1 | OR-1 | RED K |
| G-A8-b | P1 | OR-2 | RED K |
| G-A9-a | P1 | IF-6 | RED K |
| G-A9-b | P1 | AO-1 | RED K |
| G-A9-c | P1 | IF-6b; founder deploy line | RED K |
| G-A10-a | P1 | IF-2/IF-2b | RED K |
| G-A10-b | P1 | DL-2 | RED K |
| G-A10-c | P1 | DL-3 | RED K |
| G-A10-d | P1 | DL-4 | RED K |
| G-A11-a | P1 | RT-1 | RED K |
| G-A11-b | P1 | RT-2 | RED K |
| G-A12-a | P1 | PF-2 | RED K; held verifier dependency survives |
| G-A12-b | P1 | PF-3 | RED K |
| G-A13-a | P1 | MB-2 | RED W; 144/206, words under 201 |
| G-A13-b | P1 | MB-4 | RED K |
| G-A13-c | P1 | MB-5 | RED K |
| G-A13-d | P1 | MB-6 | RED K |
| G-A13-e | P1 | MB-7 | RED K |
| G-A14-a | P1 | RA-1 | RED K; unlanded mechanism |
| G-A14-b | P1 | TW-1; founder native contract | RED W; authoring is hand work, review remains his |
| G-A14-c | P1 | TW-2 | RED K |
| G-A15-a | P1 | RX-1 | RED K |
| G-A15-b | P1 | EV-1/WIT-1 | AMBER K |
| G-A15-c | P1 | RET-1/RX-2 | RED K; fictional schedule under 209 |
| G-A15-d | P1 | RX-5 | RED K |
| G-A15-e | P1 | RX-3/RX-4; founder real KEK | RED W; simulator authorized by 148 |
| G-A15-f | P1 | RX-6 | RED K |
| G-A16-a | P1 | SH-2 | RED K |
| G-A16-b | P1 | SH-1; founder real seats | RED W; fictional seats authorized by 140 |
| G-A16-c | P1 | SH-3a/SH-3 | RED K |
| G-A16-d | P1 | SH-4 | RED K |
| G-J1-b | P1 | LED-1 | X; retain SUPERSEDED→G-J1-b2 |
| G-J4-a | P1 | BOOT-13/INS-1 | RED D |
| G-J4-b | P1 | LED-1/STR-1 | AMBER B; process/export artifact, qualification remains |
| G-J4-c | P1 | OP-3/PG-1 | AMBER B; local fictional observer, nobody actually paged |
| G-J5-c | P1 | PF-5; founder external act | RED K/H; public mirror authority unestablished |
| G-I-1g | P1 | AD-1/U1 | RED W; fake seam under 138 |
| G-I-2g | P1 | AD-2/U5 | RED K |
| G-I-3g | P1 | AD-3/U3; founder SES row | RED W; build is hand’s, real acceptance his |
| G-I-4g | P1 | AD-4/U5 | RED K |
| G-I-6g | P1 | PF-1/U4/AN-1 | RED W; seam/cap build, real authority activation separate |
| G-I-7g | P1 | founder; MD-1 prepares | WAITS-FOUNDER H |
| G-FM-1 | P1 | FM-1 | RED W; local box under 102 |
| G-FM-2 | P1 | PF-4 | RED W; local floor build, real authority leg survives |
| G-FM-3 | P1 | PF-4/TH-1 | RED K |
| G-FM-4 | P1 | RX-5 | RED K |
| J-1 | P1 | MB-1/MB-2 | AMBER K |
| J-2 | P1 | SC-3 | AMBER K |
| J-3 | P1 | NP-1/adapters | AMBER K |
| J-4 | P1 | IF-2/RX-5/OP-3 | AMBER K |
| J-5 | P1 | IF-6/AO-2/PF-5 | AMBER K |
| J-1.distress | P1 | EM-1/EM-2/GS-1/TL-1 | AMBER K; PR-213 answers F-8; contract candidates remain separate |
| J-1.ambiguity | P1 | SC-1 | AMBER K |
| J-all.inaccessible | P1 | SC-4; founder auditor | AMBER K |
| J-1.interrupted | P1 | MB-1/MB-2 | RED K |
| J-2.interrupted | P1 | OP-1 | AMBER K |
| J-2.unavailable | P1 | OP-2/SH-1/PG-1 | AMBER K |
| J-3.stale-approval | P1 | LK-2 | AMBER K |
| J-3.delivery | P1 | DL-5/IF-2/HR-1 | AMBER K |
| J-all.privacy | P1 | SH-2/SH-3; ACT-1 role-swap gate | AMBER K |
| J-1.appeals | P1 | MB-4/AP-1 | RED K |
| G-J1-b2 | P1 | ST-1/MB-2 | AMBER K; STOP remains per channel |
| J-1.outsider | P1 | MB-1 | AMBER K; preserve fictional-only ceiling |
| I-1 | P1 | AD-1/U1; founder activation | AMBER K |
| I-2 | P1 | AD-2/U5 | AMBER K |
| I-3 | P1 | AD-3/U3; founder activation | AMBER K |
| I-4 | P1 | AD-4/U5 | AMBER K |
| I-6 | P1 | PF-1/U4; founder activation | AMBER K |
| I-7 | P1 | MD-1; founder fire | AMBER K |
| I-8 | P1 | EV-1/WIT-1 | AMBER K; CMMS stub remains named |
| I-10 | P1 | PG-1/OP-2 | AMBER K; seam is not a woken human |
| I-11 | P1 | PF-5; act 5/native run | AMBER K |
| R-S1.handoff-state | P1 | EV-1/WIT-1 | AMBER K |
| R-S1.sms-body | P1 | EV-1/WIT-1 | AMBER K |
| R-S2.pin | P1 | EV-1/WIT-1 | AMBER K |
| R-S7.ceiling | P1 | DL-1 | AMBER K |
| R-S7b.store | P1 | LED-1/WIT-1 | AMBER B |
| R-S8.tamper | P1 | EV-1/PF-5 | AMBER K; native-run residue |
| R-S8.truncation | P1 | EV-1/PF-5 | AMBER K |
| R-S8.immutable | P1 | EV-1/WIT-1 | AMBER K; module-run record owed |
| SC-standing | P1 | MB-2 | RED K |
| SC-P1.dependency-register | P1 | DR-1; act 5 if sealed home changes | RED K |
| SC-P1.judge-charter | P1 | founder act 12; REC-1 drafts/discloses | AMBER K; retain exact uncertainty, §7 |
| G-J4-d | P1 | EV-1/WIT-1 | AMBER K; later tests absent from old run |
| G-J3-e | P1 | HR-1/HR-2/WIT-1 | RED K; no promotion from S-21 alone |
| G-A14-d | P1 | GS-1/TW-3 | RED K |
| R-S1.sms-help | P1 | LED-1; OV-1 cures drain | AMBER B |
| G-A14-e | P1 | LED-1/TW-2 | AMBER B |
| R-S1.overflow-delete | P1 | OV-1/OV-1b | RED K; hold/cure remains |
| G-A14-f | P1 | LED-1/SC-4 | AMBER B |
| G-J3-f | P1 | WIT-1 | RED K; two sabotages must be witnessed |
| I-9 | LATER | SSO card, proposed | SCOPE-PHASE-2 S; simulator work under 146 |
| I-12 | ACT | staging/ACT-1 card, proposed | SCOPE-PHASE-2 S; real environment remains his |
| I-13 | LATER | SIS card, proposed | SCOPE-PHASE-2 S |
| SC-P2.sso | LATER | SSO card, proposed | SCOPE-PHASE-2 S |
| SC-P2.cmms-live | LATER | CMMS card, proposed | SCOPE-PHASE-2 S; real vendor sandbox reserved |
| SC-P2.sis | LATER | SIS card, proposed | SCOPE-PHASE-2 S |
| SC-P2.reach | LATER | reach-selection/member-app card, proposed | SCOPE-PHASE-2 S |
| SC-P2.redaction-eval | LATER | redaction-eval card, proposed | SCOPE-PHASE-2 S |
| SC-P2.criteria-v2 | LATER, with P1 overlap | freshness card/AU-2 | SCOPE-PHASE-2 S; doubt remains P1 in G-LS-3 |
| SC-P2.graph-pipeline | LATER | graph-pipeline card, proposed | SCOPE-PHASE-2 S; real documents reserved |
| SC-P2.hecvat-vpat | LATER | assurance-document card, proposed | SCOPE-PHASE-2 S |
| SC-P2.threat-model | LATER | threat-model card, proposed | SCOPE-PHASE-2 S |
| SC-P4.kill-drill | LATER | live-safety-drill card, proposed | SCOPE-PHASE-4 S |
| SC-P4.live-delivery | LATER | field-DLR card, proposed | SCOPE-PHASE-4 S |
| SC-P5.wedges | LATER | adjacent-wedge card, proposed | SCOPE-PHASE-5 S |
| SC-P5.perception | LATER | founder; perception card prepares | SCOPE-PHASE-5 S/H |
| SC-P5.multilingual | LATER, with P1 overlap | broad-intake card/LA-2 | SCOPE-PHASE-5 S; safety/status remains P1 |

This enumerates all 153 non-GREEN identifiers exactly once. The remaining 59 existing identifiers are §0.3’s four corrections and **55 retained GREEN rows**. Those 55 retain their exact current columns, admissions and limitations; LED-1 does not perform a repeat witness sweep or certify them anew.

### 1.3 The eight landed partial rows

The prior re-cut is a candidate source for these columns only. Its tests were independently located by AST on current main:

| Row | Main mechanism/witness anchors | Required qualification retained |
|---|---|---|
| G-A4-b | `organ:emergency_handoff`; `triage.handoff::sweep`; migration 0127. `test_governed_handoff` W2:3410/W24:3559; `test_governed_handoff_races` W21a:1290 | Retry cadence/SEC-5 and floor unmeasured. |
| G-A4-c | Migration 0127; artifact create/revoke routes. `test_governed_handoff` authenticated artifact:42/replay:329 | Fictional enclosure; AC floor unmeasured. |
| G-J4-b | report/health/export routes; `worker::main`. `test_process_export` process/CLI witness:143 | Main landing and precise E* admission must be checked; no invented admission. |
| G-J4-c | `operations.beat_watch::run/evaluate`. `test_beat_watch` process witnesses:134/:181 | Local fictional socket; no real human is paged. |
| R-S7b.store | Migration 0126. `test_store_terminal_holds` update:228/insert:242 | Keep two-direction evidence and exact carve-out/admission basis. |
| R-S1.sms-help | SMS inbound/queue routes; `intake.worker::drain_tick`. `test_sms_help`:89/:123 | Queued witness patches admission window and drives drain directly; restricted-writer/overflow limits remain. |
| G-A14-e | `intake.tripwire::tripwire_hit`. `test_intake`:167; `test_api`:146/:197 | `_EXACT` only; floor unmeasured; prefix measurements not re-run. |
| G-A14-f | safety-posture route; `api.app::intake_safety_posture`. `test_intake_interstitial`:80 | Page read on mount; vitest/jsdom is outside the ledger’s witness syntax; no browser/AT run. |

The maker must preserve the specific door paths from the old candidate only after checking that those paths are tracked on main. AMBER is the ceiling for this reconciliation. Static definition checks are not measured outcomes.

### 1.4 Inventory 4834(b): every label and overlap

The quoted fragments below are row wording anchors. The source map must carry the full relevant source sentence/paragraph where the fragment alone would lose a condition.

All proposed identifiers are **HAND under ruling 199**, pending keep/strike. New rows enter RED, except the explicitly named later-phase scope rows. No mechanism, witness or measured floor is invented: initially `—`, empty witness, `UNMEASURED` for `G-A*`, otherwise `n/a`, and tracked authority records as evidence.

| Source | Existing/proposed id | Exact authority wording/selector | Tier; owner; disposition |
|---|---|---|---|
| A1 | **G-J3-lang** | FORKS:77: “honest English fallback marked”; ruling 187/LA-1 correction also supplies language-on-record conditions | P1; LA-1/LA-3; RED |
| A2 | **SC-ACT.counsel-own-record** | FORKS:210: “counsel items 14/15 remain OPEN as verification” | ACT; founder, REC-1 records; RED. Do not resolve legal theory. |
| A3 | **SC-P2.in-app** | Ruling 71’s channel pivot; preserve the canon inbox promise and its recorded pilot-demand trigger | LATER; in-app card; SCOPE-PHASE-2. Door challenges the pivot basis. |
| A4 | **R-S1.no-script**, **R-S1.claim-share**, **R-S1.inbound-idempotency**, **R-S1.queued-reference** | Ruling 196: “the no-script safety line”, “the age bound on the claim”, “inbound-SMS idempotency”, “the queued reporter's reference”; claim-share’s operative rule is ruling 212 | P1; FD-1, FD-1b, FD-2, FD-3; all RED |
| A5 | **G-A4-e** | ARCH:278: “routes to the safety-desk handoff regardless of keywords or model state” | P1; EH-1; RED |
| A6 | G-A14-d | Rulings 181; PR-203’s two-release disposition | P1; GS-1/TW-3; existing RED |
| A7 | G-A4-b/G-A4-c | Ruling 189: “2 min per contact, 3 attempts before next rung” | P1; 0127 amendment 3; partial AMBER, no cadence completion claim |
| A8 | **G-A4-texter-ladder**; G-A4-a | Ruling 182/PR-213: “the deadline is anchored at discovery”; whole ladder remains the source obligation | P1; TL-1; RED; EM-1 overlap retained |
| A9 | G-LS-1; **G-LS-ask-standing**, **G-LS-ask-web-door** | Ruling 136’s earned standing authority; ruling 207: “the ask goes by email with the same one-tap answer, and waits at her door too” | P1; VR-3/VR-4; new rows RED; existing AMBER |
| A10 | **G-LS-sample** | ARCH:364–366: “a sample of recipients is asked” | P1; VR-1; RED |
| A11 | J-1.interrupted/SC-standing | ARCH:258: “reporter told where it went or why not” | P1; MB-1/MB-2; existing RED |
| A12 | G-A13-b…e/J-1.appeals | Vision:78: “may appeal to a named, accountable human being” | P1; MB-4…7; retain existing rows |
| A13 | G-A13-a/SC-standing | Vision:100: “may see what is held about them, contest it, and be answered by a named human being” | P1; MB-2/MB-4; RED |
| A14 | G-A16-a/b | Ruling 140’s fictional seats; ARCH shield/elevation law | P1; SH-1/SH-2; RED |
| A15 | G-A16-c | ARCH:1234–1236: “never who reported” | P1; SH-3a/SH-3; RED |
| A16 | L-S6/G-LS-3 | Ruling 166: “All of step 2 now” | P1; AU-2; AMBER/RED |
| A17 | **G-J3-addition** | Ruling 185 and PR-205: “additions ride or are tasked; a refused ride is sealed” | P1; AR-1; RED |
| A18 | **G-A13-dep** | ARCH:398–405: “the member's own to see and revoke” | P1; MB-9; RED; preserve minimality/no diagnosis |
| A19 | **G-A4-dep-danger** | ARCH:1400–1407: “a late-arriving danger is a first-class emergency entry” | P1; DG-1; RED |
| A20 | **G-A2-coherence** | ARCH:709–727: “a detected contradiction holds the send and raises an operator reconciliation task” | P1; CH-1; RED; clock/page conditions travel with it |
| A21 | **G-A2-assertions** | ARCH:662–672: “the named human owns those facts, recorded per assertion” | P1; AS-1; RED |
| A22 | **G-A2-freeze-ceremony** | ARCH:741–777: “a correction requires two-person approval”; fallback/artifact binding/universal activation conditions retained | P1; TP-1; RED; FZ-1 source maps here |
| A23 | **SC-ACT.voice**, **SC-P2.voice** | ARCH:846–853’s voice/keypress obligation; PR-195’s fake-first disposition | ACT fake / LATER real phase; VC-1; RED / SCOPE-PHASE-2 |
| A24 | **R-S7.delivery-damper** | Ruling 202: “Ordinary recipients are held at most 30 minutes. High-need and harmed people are never held” | P1; DM-1b; RED. Do not reuse the old proposed Phase-2 deferral. |
| A25 | **R-S7.sms-accept** | Ruling 161’s carrier-receipt reach law | P1; SMS-1/U5; RED; distinguish accept and reach |
| A26 | **G-J3-unknown-reach**; J-3.delivery | Ruling 131: “A last-inch task opens so a human reaches the person, with its own reason word for an unknown outcome” | P1; IF-2/DL-5; RED plus existing AMBER |
| A27 | **G-J3-harmed-nonmember** | PR-206: “a harmed non-member gets a task and no longer refuses the whole confession” | P1; HR-1; RED; historical Book-V behavior not re-driven |
| A28 | **G-A15-confession-order** | Vision:98: “we tell that person first, in plain words, before we explain ourselves to anyone else” | P1; HR-2; RED |
| A29 | **G-J5-superseded** | ARCH:1259–1271: “marks those exports superseded … and raises a re-issue task” | P1; HR-2/EX-2; RED; real holder contact separately ACT |
| A30 | **G-LS-clarify** | ARCH:263: “operator-approved in v1”; `notice.clarify_sent`, “drafted ≠ sent” | P1; CL-1; RED |
| A31 | **R-S1.queue-age-alarm** | GROUNDWORK:791’s ten-minute alarm; ruling 196/FD dependency source | P1; OV-4; RED; emergency tighter bound must use its ruled basis |
| A32 | I-10; **SC-ACT.pager** | PR-195/S-04: “a pager that wakes a human” | P1 existing seam / ACT real gate; PG-1; AMBER / RED |
| A33 | J-3 | PR-215/NP-1 plus notice content promise | P1; NP-1; AMBER; page content remains owed |
| A34 | AC-12/G-FM-3; **R-S8.stamp-cap** | Ruling 191’s “1,200/day/campus” and ≤5-minute freshness basis | P1; AN-1/PF-4; new RED, existing floor unmeasured |
| A35 | **SC-P2.staging-floors**; I-12 | Ruling 96: “before any real use” | ACT; staging/floor owners; SCOPE-PHASE-2; preserve local claim/staging repeat distinction |
| A36 | **G-A13-export** | Vision:58: “a person's own record to that person” | P1; MB-2/AP-1/EX-2; RED; F-005 disclosure boundary survives |
| A37 | **SC-EXAM.outside-reader** | Vision:110: “the outside reader who examines our governance before the first fictional gate … remains required” | EXAM; founder act 12; RED; distinct from co-keeper |
| B1 | **SC-P3.shadow** | ARCH:1436–1456: “cannot enter shadow”; zero machine sends and human relays remain together | LATER; shadow card; SCOPE-PHASE-3 |
| B2 | **G-J3-harmed-reach** | Ruling 183/PR-206’s harmed-person tasks and reopening conditions | P1; HR-1; RED; A27 is a distinct non-member sub-obligation |
| B3 | **SC-standing.optouts** | Ruling 116’s recorded reading; PR-204: “opt-outs” in the member family | P1; MB-2/ST-1; RED |
| B4 | **G-A13-contest** | Vision:100: “contest it, and be answered by a named human being” | P1; MB-4/AP-1; RED; distinct from “was I covered?” |
| B5 | **G-A13-any-person** | Ruling 206: “Every person has a named human from the first claim” | P1; AP-1; RED; no invented non-member self-service |
| B6a | **G-J2.proxy-ack** | FORKS:330–334: “a proxy acknowledgment opens the resolve track”; “nothing mints the absent person's words” | P1; PX-1; RED |
| B6b | **R-S7.roster-withdrawal** | F-011(A), withdrawal-at-drive obligation | P1; RW-1; RED; precise original operative words must be copied from F-011, not this short selector |
| B7a | **G-A4.crisis-line** | PR-203’s grave-class/duty-seat disposition and ruling 201’s seating rule | P1; TW-3/WS-1; RED; real resource slot stays unset |
| B7b | **G-A4.confidential-route** | PR-212: “SV-1 (the confidential route) in Phase 1” | P1; SV-1; RED; protected route distinct from fire route |
| B8 | **SC-ACT.wire-words** | Ruling 201: “no real person ever reads a word you did not seat” | ACT; WS-1/U5/ACT-0; RED |
| B9 | **R-S7.two-workers** | PR-16’s two-worker window; PR-207’s measurement disposition | P1; WIT-1/IF-2b; RED; historical behavior unverified |
| B10 | **R-S8.cross-campus-staging** | Saved audit’s cross-campus staging gap; PR-207 | P1; WIT-1/INS-1; RED; no claim the saved result was re-driven |
| B11a | **R-S1.receipt-expiry** | PR-210/RET-1’s “receipts” retention class | P1; MB-1/RET-1/KY-1; RED |
| B11b | **R-OP.session-secret** | Saved 4818 A5 process-key disclosure; PR-195’s current-plus-previous keyring | P1; KY-1/OP-1; RED; no secret is read |
| B12a | **SC-P2.counsel** | GROUNDWORK:375: “counsel items 1–5 and 7 closed” | LATER; founder/counsel card; SCOPE-PHASE-2 |
| B12b | **SC-P2.soc2** | GROUNDWORK:374: “SOC 2 roadmap opened” | LATER; assurance card; SCOPE-PHASE-2 |
| B12c | **SC-P2.partner-checklist**; SC-P2.hecvat-vpat | GROUNDWORK:404–407’s entire design-partner checklist | LATER; assurance/seating card; SCOPE-PHASE-2; existing HECVAT/VPAT overlap retained |
| B12d | **SC-P5.second-campus** | GROUNDWORK:394–395: “second campus (onboarding cost must trend down” | LATER; second-campus card; SCOPE-PHASE-5; retain the stop-rule condition |

A2, A37, B8 and B12 are not discarded because an earlier report called them governance or activation rather than capability. They receive visible scope rows, an owner, a gate and an explicit evidence limit.

### 1.5 Inventory 4834(a)’s thirteen residual identifiers

All are new HAND-marked rows, RED. The source map preserves the saved report’s precise historical claim and the named PR; it does not convert that claim into a fresh measurement.

| Inventory id | Proposed ledger id | Authority/wording anchor | Tier; owner; remaining act |
|---|---|---|---|
| E-14 | G-A4.un-nominated | PR-122’s “un-nominated, paged, visible” class | P1; WIT-1/governed-handoff follow-on; measure then cure/qualify |
| E-15 | G-A4.paged-visible | Same source, separately retained | P1; same owner; distinct failure leg |
| E-16 | G-A4.clock-regression | PR-123; mirror arm keyed to `recovery_pending` | P1; governed-handoff follow-on/RS-1 |
| E-18 | SC-EXAM.export-gloss | `verifier/EXPORT_FORMAT.md:203` gloss; PR-207/HYG-1 | EXAM; HYG-1/RS-5; append truthful correction |
| E-21 | R-S1.enclosure | PR-127; stale `sweep_pages` arm reads no enclosure | P1; governed-handoff follow-on/RS-1 |
| E-22 | R-ALL.rollback-idle | PR-127; IDLE after rollback | P1; WK-1/WIT-1; measure |
| E-23 | R-ALL.commit-bound | PR-127; `statement_timeout` does not bound COMMIT | P1; WK-1/WIT-1; bounded recovery witness |
| E-24 | R-S1.escaped-nomination | PR-127; escaped nomination skips pass 5 | P1; governed-handoff follow-on/RS-1 |
| E-26 | R-ALL.worker-wait | PR-207/PR-216 block 21 | P1; WK-1; fictional bound under 209 |
| E-29 | SC-EXAM.reviewed-bytes | PR-207: “binding evidence to bytes”; PR-216 block 18 | EXAM; INS-1/RS-3 |
| E-30 | R-S8.seq-time | PR-145; `recorded_at`/`seq` relation | P1; RS-4/IF-6; measure before relying on it |
| E-31 | G-A4.confirm-race | PR-150(4); human confirmation during discovery | P1; WIT-1/governed-handoff follow-on; independent measurement |
| E-32 | R-ALL.human-clock | PR-155(3); human-act stamp before FK wait | P1; WK-1/WIT-1; measure/cure clock relation |

### 1.6 Nine prior-candidate additions

These are absent from main and are added under ruling 199, RED. Their old evidence is authority, not completion evidence.

| Proposed id | Authority | Tier; owner; required correction |
|---|---|---|
| G-A4-sms-reserved | 127; PR-202 | P1; EM-2/EM-2x; preserve the original token rule and record the later all-channel/spelling extension |
| G-A4-page-count | 128 | P1; EM-3; “coalescing merges pages, never episodes” |
| G-A4-page-transfer | 129 | P1; governed-handoff follow-on; do not edit contract 4650 here |
| G-A10-refused-ended | 130 | P1; IF-2; visible dead-letter, page, fresh approval |
| G-J3-unknown-reach | 131 | P1; IF-2/DL-5; A26 overlap |
| G-LS-no-reopens | 134/135 | P1; IF-3/MD-2; main already has partial mechanism—qualification is in flight; do not claim absent behavior |
| G-LS-ask-standing | 136/209 | P1; VR-3; preserve the specific real-SMS question |
| G-LS-ask-web-door | 207, superseding 137’s web half | P1; VR-4; email plus door, after MB-2 |
| R-S1.phone-matched | 145 | P1; MB-2/intake owner; “never counts as authentication and opens no door by itself” |

For a new row whose underlying partial mechanism is already present, RED describes its evidence qualification in flight; the row explicitly says so and may name the main mechanism. Its later move requires its own landed qualification. The plan must not write “nothing exists” for the already-landed No edge.

### 1.7 Settlement promises beyond the A/B and residual mappings

Each proposed row below enters RED. Quoted phrases are selectors into the named settlement/ruling, with the original conditions copied into the source map. `SC-LATER.learning` has LATER tier but no guessed phase number.

| Proposed id | Source wording/basis | Tier; owner |
|---|---|---|
| G-A2.routine-correction | PR-194/S-03: “a routine correction re-reaching its audience” | P1; RN-1 |
| G-J2.named-escalation | ARCH:353–355: “visible escalation to backup owner + manager” | P1; ES-1 |
| SC-P1.degraded-banner | ARCH:1424: `Console banner “AI assist degraded — raw triage”` | P1; BN-1/WS-1 |
| G-J5.human-report | ARCH:1238: “human PDF + machine JSON” | P1; EX-1 |
| G-A2.ratification-queue | PR-194: ratification queue, within-guard departure | P1; RA-2 |
| G-A2.envelope-fence | PR-194: fence learns the band before send; ARCH envelope law | P1; FB-1 |
| G-A4.web-unconfirmed | S-03/PR-194: web `engaged` card discovered and paged | P1; EM-6/EH-1; distinct from control routing |
| SC-ACT.offline-reach | PR-215: “coordinator relay and the posted outage page” | ACT; PO-1 |
| SC-ACT.link-keyring | PR-195/S-04: “current-plus-previous keyring for receipts and opt-out links” | ACT; KY-1 |
| SC-ACT.capability-log | PR-195/S-04: “capability paths kept out of the access log” | ACT; LG-1 |
| SC-ACT.access-logging | PR-195: access logging | ACT; LG-1 |
| SC-ACT.people-view | PR-205: “each view sealed” | ACT; AV-1 |
| SC-ACT.export-holders | PR-195/S-04: “registered holders told” | ACT; EX-2; G-J5-superseded overlap |
| SC-ACT.identity-diff | PR-195/S-04: “SEC-7's identity-diff guard” | ACT; SEC-7 |
| SC-ACT.hard-bounce | PR-195/S-04: “hard-bounce suppression” | ACT; U5 |
| SC-ACT.dlr-coverage | PR-195/S-04: “which carriers return no delivery report” | ACT; U5/activation measurement; no carrier list invented |
| SC-ACT.flip-inventory | PR-195: “the flip inventory, regenerated at every landing” | ACT; ACT-0 |
| SC-ACT.campus-activation | 209/215: activation refuses unset/unratified settings and published seat names | ACT; ACT-1 |
| SC-ACT.presence | PR-212: “presence, on simulated signals” | ACT; PRES-1 |
| SC-ACT.canonical-format | PR-211: “before any real record”; “Old fictional records verify under the old version” | ACT; JC-1 |
| SC-EXAM.honesty | PR-212: “the honesty battery, three-way grading” and ten points | EXAM; HON-1 |
| SC-EXAM.admitted-cases | PR-212: “the 86 admitted cases enter the corpus” | EXAM; CP-2b; no hidden case read |
| SC-EXAM.hidden-grader | 208: “prints only totals per stratum” | EXAM; CP-3; folder/authorship/fire remain his |
| SC-EXAM.stranger | PR-207/216: “every-landing clone/real-clock ceremony” | EXAM; STR-1 |
| SC-EXAM.witness-office | PR-208: “the witness office's monthly run is scheduled” | EXAM; witness-office owner; scheduling is a separate authorized act |
| SC-EXAM.instruments | PR-207: “INS-1 hardens the instruments that cannot tell” | EXAM; INS-1 |
| SC-EXAM.counts | PR-207: “counts written by instruments” | EXAM; CG-1 |
| SC-EXAM.archive | PR-207: “the evidence archive” | EXAM; EVA-1 |
| SC-EXAM.boot | PR-207: “the thirteen boot files” | EXAM; BOOT-13 |
| SC-EXAM.hygiene | PR-207: “stale ‘his’ sentences on main” | EXAM; HYG-1 |
| SC-EXAM.reconciliation | Settlement D-3/PR-216 | EXAM; REC-1 |
| SC-LATER.learning | PR-212: “LL-1 (the learning lane) LATER” | LATER; LL-1; RED until phase placement is actually recorded |
| G-A1.adoption-atomic | PR-216(4): “same-human adoption, authorization-preserving discharge, atomic writer/proof ordering and crash consistency” | P1; A1-2a; G-A1-b overlap |
| G-A5.onset | PR-216(5): breaker-closed onset; per-call/per-report waits; floor preserved | P1; PF-1b |
| R-S4.queue-recovery | PR-216(7): “selected queue-library recovery guarantees in the producer” | P1; IF-2b |
| SC-EXAM.inspect | PR-216(6): Inspect conformance; “No weaker substitute may silently discharge the promise” | EXAM; INS-1/WIT-1/EVA-1; sealed runner change is act 5 |

The last four are PR-216 placements, not proof of completed work.

### 1.8 Disjoint candidate count

Proposed identifiers were enumerated and checked for duplicates in memory:

| Disjoint set | Count |
|---|---:|
| Existing main identifiers | 212 |
| Prior candidate’s nine additions | 9 |
| Additional A/B identifiers in §1.4 | 48 |
| E-residual identifiers in §1.5 | 13 |
| Supplementary settlement identifiers in §1.7 | 36 |
| **Candidate total** | **318** |

The A/B set excludes its overlaps with the nine candidate additions. All **106** proposed new identifiers are distinct and absent from the existing-id set by design. The maker must rerun this exact membership check against the landing base.

Conditional existing-row state projection, after the eight B moves, nine W moves, four GREEN corrections and `G-LS-3` correction:

`55 GREEN + 71 AMBER + 65 RED + 3 WAITS-FOUNDER + 17 scope + 1 superseded = 212`.

The new set has eight explicit scope states and 98 RED rows. Thus the proposed 318-row projection is:

`55 GREEN + 71 AMBER + 163 RED + 3 WAITS-FOUNDER + 25 scope + 1 superseded`.

This is a planning projection, **not** the ledger’s generated Counts block. Actual counts are generated after the exact candidate bytes exist.

## 2. What the machine may not do

LED-1 must refuse or prevent:

1. Dropping an original or appended identifier, jointly dropping its id-file line, or using a supersession to hide unfinished work.
2. Moving a Phase-1 obligation to ACT/LATER merely because it requires money, an unseated sentence or a real wire. Its fake/software leg and real act receive explicit, separate gates.
3. Inventing a floor enumeration, AC-3 condition, harm-critical list, authoritative class table, carrier-coverage list or hidden evaluation case.
4. Treating a test name, a lexical `OK`, a drafted script or a helper initializer as executed evidence.
5. Treating a door’s unlanded tree as main, or promoting a could-not-verify into approval.
6. Replacing the four GREEN corrections with broader PII or privacy repairs inside this unit.
7. Seating words, selecting real recipients, creating accounts, opening provider sockets, spending money, erasing real person-data or authorizing real use.
8. Editing any sealed file or contract.
9. Re-binding the source contract before act 1; routing around a guard refusal.
10. Using PR-216’s classification to lift a prior specific hold.

Preserve the held verifier/external sequence, PR63/PR76 witness-write refusals, rejected token/database maintenance, rejected proof/status/register promotions, missing authoritative AC3 material, sealed governance and real-use restrictions.

## 3. What a person sees

LED-1 changes no member, recipient or operator screen.

A maintainer/examiner reading the ledger sees:

- The exact capability promised.
- Its present mechanism and the limitations of that mechanism.
- Whether its witness is merely named, admitted E*, carved out, or actually recorded green.
- The measured floor or explicit `UNMEASURED`.
- The source, tier, owner, hold and next act in the source map.

The hand’s new row mark is:

> **HAND — ruling 199; pending keep/strike.**

A presumed interpretation also carries its PR number. This is record metadata, not a sentence claimed to be seated for a product surface.

`exchange/WORDS-TO-SEAT-2026-10-01.md` receives a unit entry saying LED-1 introduces no product-surface sentence. Any later ledger viewer must send its words through WS-1, display **DRAFT — not seated** on the fictional campus and refuse unseated wording on a real one.

No design door is required for this text-only ledger cut. A later screen representation requires the existing design system, **DRAFT, not locked**, and an independent design door.

## 4. The paths

### 4.1 Exact LED-1 maker paths

| Path | Owner and purpose |
|---|---|
| `exchange/CAPABILITY_LEDGER.md` | Ledger maker: dated corrections and proposed rows; preserve historical disclosure. |
| `exchange/CAPABILITY_LEDGER_IDS.txt` | Same maker: append 106 ids in the exact ledger order; never remove/reorder the original prefix. |
| `exchange/LEDGER_SOURCE_MAP_2026-10-01.md` | Same maker: exhaustive selectors, overlaps, tiers, owners, evidence distinctions and holds. |
| `packages/spine/tests/test_led1_disposition.py` | Separate witness maker: new coverage/state/omission refusal instrument. |
| `packages/spine/tests/test_capability_ledger.py` | Instrument maker, after act 1: advance `IDS_PINNED`; remove the nine superseded WAITS allowances and settled `G-LS-3` allowance. No general INS-1 hardening bundled here. |
| `tools/stranger_sources.json` | Accountable hand only, after act 1 and both source-contract doors; exact digest of the changed bound checker. |
| `exchange/CHECKER_CHANGES.md` | Records maker: new LED-1 instrument entry, doors, revert and digest. No rejected historical register promotion. |
| `ARCHITECTURE_MAP.md` | Generated update if required by the new test module; not a manually composed canon change. |
| `exchange/WORDS-TO-SEAT-2026-10-01.md` | Records maker: no new LED-1 product wording; record future viewer dependency. |
| `exchange/TESTING_DOCTRINE.md` | Only a independently checked, dated admission if the new witness actually meets §2. An unrun proposal receives no admission. |
| `evidence/witnesses/led1-2026-10-01/WITNESS.md` | Proposed witness record path. |
| `evidence/makers/led1-2026-10-01/MAKER.md` | Proposed maker record path. |
| `evidence/doors/led1-2026-10-01/PLAN-DOOR.md` | Independent plan door, including presumed-ruling challenge. |
| `evidence/doors/led1-2026-10-01/DOOR.md` | Independent ordinary door. |
| `evidence/doors/led1-2026-10-01/BYPASS.md` | Independent bypass/source-contract door. |
| `evidence/doors/led1-2026-10-01/LANDING.md` | Landing evidence, limits and two signatures. |

The evidence paths are proposed destinations, not existing files or proof.

The accountable hand separately appends the work manifest, digest and next firing to `fix_plan.md`/`session/HANDOFF_LOG.md`. They are not witness-maker paths.

No migration is needed. No sealed path appears on the maker list. No canon promise is rewritten or narrowed.

### 4.2 Instruments met

- **Direct:** capability ledger; new disposition guard; id-prefix protection; stranger source binding; checker-change register; testing doctrine; suite integrity; architecture map.
- **Preserved without edit:** migrations, tenant coherence, RLS probe, access matrix, assignment words, console lexicon, human-act census, notice templates, statespec, living loop, apply harness and third-party verifier.
- **Owned by other units:** E* membership derivation, evidence-to-bytes binding, fake/seam GREEN refusal and other broad checker hardening remain INS-1.
- **Bound-file dependency:** `test_capability_ledger.py` is bound. The other thirteen bound files remain untouched.
- **Sealed dependency:** no sealed runner/workflow edit. Any later Inspect or browser/shard change goes to act 5.

The new test module’s static six-way partition was derived from main’s tracked module names and heavy-module byte sizes, without importing or executing the runner:

- Baseline modules: 154.
- With `test_led1_disposition`: 155.
- New module is index 72, the 73rd dealt module, on **shard 1**.
- `test_capability_ledger` stays on **shard 4**.
- **82** following module names re-deal.
- Runtime and shard headroom are unmeasured.

## 5. The witnesses, red-first

The witness maker writes none of the ledger correction or checker implementation.

### W1 — a promised capability cannot disappear from the main ledger

**Journey:** a maintainer takes the pinned inventory and current main ledger, resolves each source obligation through the source map, reads the actual ledger row and receives a finite refusal identifying every omitted, duplicated or wrongly retired obligation.

**Construction:** new `test_led1_disposition.py`; use text fixtures and the existing `test_capability_ledger::parse`, `check` and `_id_refusals` interfaces. Do not replace those interfaces with copied parser logic.

**First red:** the current ledger/source-map pair cannot account for the inventory’s proposed missing rows. The failure must name missing source ids/row ids, not fail by import or fixture error.

**Artifact:** boundary refusal list containing the lost source/row identifier; honest candidate produces an empty list.

**Sabotage:** delete one source obligation and its ledger/id-file entry together. The witness must still refuse the loss.

**End-to-end reach:** run the existing ledger guard and the unit’s end-to-end disposition witness on each sabotage. A new obligation is not discharged by an unrelated old green row.

**Finite:** static text/AST work, no database, network, clock override, skip or trigger alteration. Runtime to be measured, not predicted.

### W2 — the four GREEN corrections cannot be silently undone

Plant each original overstated GREEN state into an otherwise honest candidate. The source map’s required correction and reason must be checked against the actual row.

- First red: restoring `R-S7.token` GREEN while the source map still identifies the missing wire-path qualification.
- Then the other three exact identifiers.
- Controls: a corrected AMBER row preserves its mechanism and incumbent test names; an unrelated legitimate GREEN remains lawful.
- Sabotage: remove the correction predicate for one identifier. W1/W2’s boundary artifact must fail, not error.

The plan door must first judge the narrower scanner/shield objections in §0.3. The witness may enforce only the adjudicated correction, not a planner’s unsupported PII assertion.

### W3 — state words cannot hide hand-buildable or later-phase work

Plant:

1. One of the nine superseded founder waits.
2. `G-LS-3` with its obsolete unsettled reason.
3. A Phase-1 source mapped solely to a later-phase scope row.
4. LA-2’s Phase-1 language obligation swallowed by `SC-P5.multilingual`.
5. AU-2’s doubt obligation swallowed by `SC-P2.criteria-v2`.
6. A real act relabeled as a fake completion.
7. A source-map duplicate that inflates completeness.

First red: the source-to-tier/state mismatch is refused by source id. Sabotage each relevant predicate independently; run each against the entire unit witness list.

### W4 — the enlarged id prefix cannot be jointly rewritten

Use `_id_refusals`’ existing fixture/control pattern at :751 and the incumbent self-check’s deletion/swap controls.

- Before the pin advances, deleting a newly appended row and its id line exposes the known blind spot.
- The witness commit records that red first.
- After the bound checker advances the prefix, the same corruption must produce “not the pinned ones” or the applicable explicit refusal.
- Sabotage: restore the old prefix or omit the appended segment from digest input.
- Preserve the original 212-id prefix and all existing deletion/duplicate controls.

This is an instrument change and a bound-file change.

### W5 — authority, witness and measured floor remain distinct

Plant:

- An unlanded report described as main evidence.
- A test name with no E*/carve-out classification.
- A retained could-not-verify described as approval.
- A measured AC value with no floor record.
- A fabricated floor enumeration in place of the founder’s publication.
- A draft or selected option described as completed runtime.

The first red must identify the specific mismatched field/source. It must not require opening a prohibited source. Floor records remain absent; no positive measured-floor fixture is fabricated here. The future first genuine floor unit supplies its positive case.

### W6 — preserve incumbent refusals

Run the actual incumbent ledger self-check and truth test, then the enlarged candidate through the same interface. Preserve every existing `LIES`, `PLANTED`, table-shape, wall, static-witness, class, state, supersession, floor, evidence and hedge control.

Every sabotage carries its one-hunk diff and the named result lines. The ordinary door runs each against the end-to-end set required by PR-207. Bound/guard mutation receives the separate bypass door.

No test or sabotage was run in this investigation. No seconds are claimed. Later unit runs are static-only unless an independently authorized broader gate requires its normal database suite.

## 6. Decisions for the orchestrator

These are ordinary placement/implementation choices, not reopened founder questions.

1. **One owner for ledger, ids and source map.**  
   First recommendation: one LED-1 data maker owns all three; other units supply evidence requests. Second: separate record makers with serialized edits. The first avoids row/id drift.

2. **Split data preparation from the bound checker landing.**  
   First: prepare complete data and red witnesses immediately, then land the combined honest cut after act 1 and re-binding. Second: an earlier data-only landing, explicitly retaining the appended-prefix vulnerability. The first gives one reviewed, protected 318-id cut; neither route attempts a refused re-binding.

3. **Document-only rows.**  
   First: retain RED here and assign executable artifact validation/preflight to SC-4/INS-1 and BOOT-13. Second: prepare a narrowly scoped contract/vocabulary issue if a meaningful executable mechanism cannot represent the fulfilled documentation alternative. Do not add `document:` merely to earn GREEN.

4. **Later-family card names.**  
   The owners marked “proposed” in §1.2 are explicit root placements under settlement Part VIII. Root records their names and cards. They are not evidence that those cards or plans already exist.

5. **G-J3-e.**  
   First: retain RED until HR-1/HR-2/WIT-1 identifies a landed mechanism and exact witness. Second: reconcile a specifically supplied admitted artifact at the plan door. A general “landed stack” sentence cannot move it.

## 7. Forks for the founder

No already-answered question is reopened.

### 7.1 Preserved specific acts

- **Act 1:** permission rule or founder keystrokes for the source re-binding.
- **Act 3:** authoritative floor/class publication. No hand-authored replacement.
- **Act 5:** sealed changes, including the floor re-pin.
- **Act 6:** seating words for real people.
- **Acts 8–13:** hidden set, paid fires, real SES/authority acts, contracts, governance seats and campus seating.
- **Act 14:** examination-readiness authorization after the stated evidence exists.

Data preparation, row creation, fake/software planning and red witnesses continue without these acts where their dependency permits.

### 7.2 Judge-charter wording collision remains explicit

The main row and GROUNDWORK say the charter precedes **any feature that judges a person**, while settlement act 12 says before **any real judging feature**. The saved inventory identifies throttles/declines as possible judges.

LED-1 retains `SC-P1.judge-charter`’s admitted unsettled state and records the exact conflict. REC-1 and the relevant plan door first determine whether current features fall within the constitutional term. If the resolution would narrow “any feature” to “real feature,” that narrowing is his.

First recommendation: draft the charter/precise classification now and preserve the broader guard until the conflict is answered. Second: retain the explicit unresolved classification while building work that exercises no judging authority. Neither option hides the row or changes the constitution.

### 7.3 PR-216’s three contract candidates

Fake identity, backend-conflict observation/route and proof-refusal closed reason remain the root’s concrete amendment batch. LED-1 does not seat their proposed options as promised capabilities.

The source map attaches those candidates to the governed-handoff rows/residuals and preserves the hold. Their eventual engineering work belongs to the combined governed-handoff follow-on after IF-2, with 0127 amendment 3, in one migration slot. PR-213’s first-due choice is already answered and is not a fourth contract question.

### 7.4 Words-file update specification

For this unit:

- Source: ruling 199.
- Record mark: “HAND — ruling 199; pending keep/strike.”
- Presumed reading: include exact PR number and source selector.
- Seating status: no product-surface sentence introduced.
- Future viewer: unseated label is a draft under 201/WS-1, not a seated operator sentence.

The owning product units draft their sentences, with source and seating status; LED-1 inventories those debts without inventing their final words.

## 8. The cut

### 8.1 Unit order and ownership

1. **Plan door:** a checker that wrote none of this plan challenges PR-193/194/209/216 and the row mappings before any witness maker is briefed.
2. **LED-1-W:** independent witness maker writes W1–W6 red first. No ledger or checker cure.
3. **LED-1-D:** data maker writes the ledger, ids and exact source map. No witness authorship.
4. **LED-1-I:** instrument maker changes the bounded checker allowances/pin only after act 1 is available. INS-1’s larger hardening remains separate.
5. **Ordinary door:** checks capability words, every overlap, evidence scope, all incumbent teeth and each sabotage’s end-to-end reach.
6. **Bypass/source-contract door:** independently answers whether the change weakens an instrument or binds unreviewed bytes.
7. **Accountable hand:** records the refusal first, performs the exact approved re-binding, adds the new checker register entry, work manifest/revert/digest.
8. **Landing door and oracle:** verify the final integrated tree. Two independent checkers that built none of it sign before the hand merges in a live turn.

No two units concurrently write ledger/ids/source map, the bound checker, or source manifest. LED-1 preparation can proceed beside QG-1 because product paths are disjoint. Actual landing re-bases on then-current main and re-derives row evidence and ids.

### 8.2 Plan-door challenge obligations

The door must specifically challenge:

- **PR-193:** each tier preserves the original gate; ACT is not an escape from a P1 obligation.
- **PR-194:** the added P1 rows are actual canon/ruling promises, with their complete conditions; no invented expansion.
- **PR-209:** exact four membership; scanner/shield sub-capability distinction; eight partial-main moves; no G-J3-e promotion without evidence.
- **PR-216:** A1-2a/PF-1b/Inspect/IF-2b placement, remaining acts and contract holds; no assignment presented as runtime.
- **Ruling 199:** exact source words, HAND mark, initial states and digest.
- **Ruling 125:** moves based on landed capability/witnesses.
- **123/194:** bound checker and act-1 dependency.
- **200:** no invented authoritative acceptance lists.
- **201/209:** draft words and fictional settings do not require another routine question; real seating still does.
- **157/108:** the row cut makes no completion/readiness/real-use claim.

### 8.3 Future validation commands and expected artifacts

These are planned commands, not commands executed here:

| Check | Expected result |
|---|---|
| New disposition module’s red witness run before data/checker cure | Named assertion failures for current omissions/overstatements/pin blind spot; no import error/skip |
| `python3 -m unittest packages.spine.tests.test_led1_disposition` after cure | All exact source obligations mapped; planted omissions and false states refused |
| `python3 -m unittest packages.spine.tests.test_capability_ledger` | Honest fixture, planted-lie controls and current ledger truth check pass |
| `python3 -m packages.spine.tests.test_capability_ledger` | Generated counts match exact candidate rows |
| Architecture-map regeneration and guard | Generated map matches tracked tree |
| Each one-hunk sabotage against W1–W6 and E* | Required witness FAILs; end-to-end reach recorded, never assumed |
| Stranger source-contract verification after lawful re-binding | Changed bound checker’s exact bytes match the reviewed digest |
| Ordinary+bypass doors | Written SAFE and written NO to weakening/unreviewed-byte binding |
| Full authorized oracle and CI | Green at final integrated tree; limitations and environment stated |
| Landing record | Two independent signatures, basis, manifests, reversible landing, digest and next firing |

The register gives the actual integrated revert command once the commit exists. Reverting data and its checker/source binding is one coordinated operation; no guessed commit hash is written now.

### 8.4 Done

LED-1 is done when:

- All 212 original identifiers remain.
- Every enumerated inventory/source obligation has an explicit row mapping and owner.
- The final appended identifiers and projected counts are re-derived from actual bytes.
- The four corrected rows retain their exact narrow evidence and honest reasons.
- The eight partial-main moves preserve their limitations.
- Founder waits, later scope, P1 overlaps and specific holds remain visible.
- No floor, runtime, admission, authority or seating is invented.
- The instrument and binding changes pass their independent doors.
- The final integrated oracle/CI is green and two independent checkers sign.
- The digest and next firing are recorded.

This completes the accounting unit. It does not complete the 318 capabilities or authorize an examination.

## 9. What could not be established

1. No runtime, test, sabotage, provider, floor, cost or CI measurement was performed.
2. The static shard placement does not establish runtime headroom.
3. The historical claims 4834 itself did not re-drive remain unverified here, including the cross-campus staging result, two-worker window, proxy/withdrawal implementation status and several residual races.
4. Named current-main test definitions for the eight partial rows were found by AST; that proves names/lines, not behavior or outcome.
5. Exact E*/carve-out qualification and complete main evidence for each B move remain the independent door’s job. No admission is inferred from a test’s name.
6. The original F-011 operative words, PR-16’s full original window conditions and certain residual PR texts require exact copying at data preparation. The source map must mark them UNVERIFIED until the permitted source bytes are copied and checked; this report’s short selectors are not substitute quotations.
7. Broad INS-1 evidence-byte and E* enforcement are not implemented by this plan.
8. Act 1’s present permission-rule status was not inspected. The recorded dependency remains; no settings or secrets were opened.
9. The final 318-row count is an enumerated proposal. Later main landings can alter it; the maker must reconcile overlaps against its actual base.
10. Requested model/effort is not proof of served model/effort.

## Closure

No file was written or edited. No tests or test imports, network/gh, containers, provider calls, paid runs, worktrees, commits or pushes were used. No subagent was spawned. No vault, held lane, secret source or prohibited directory was traversed. No guard refusal occurred.

**Source-output constraint deviation:** bounded reads of permitted existing test files printed fictional phone-shaped fixture literals into tool output. The root was informed. Subsequent necessary fixture reads used redaction before display. Those literals are not repeated in this report and are not treated as real activation data.

Ordered report manifest:

1. **Basis** — authority, clock, main tip and corrected premises.
2. **§0** — current ledger/instrument, populations, four GREEN corrections and evidence distinctions.
3. **§1** — exhaustive 153-row disposition, eight partial moves, A1–A37/B1–B12 mappings, thirteen residuals, nine prior additions, 36 settlement additions, 318-id projection.
4. **§2** — refusals and preserved holds.
5. **§3** — record visibility and wording status.
6. **§4** — exact maker paths, instrument/bound dependencies and static shard placement.
7. **§5** — six red-first witness designs.
8. **§6** — ordinary orchestrator choices.
9. **§7** — preserved founder acts, narrow unresolved charter collision, contract candidates and words specification.
10. **§8** — independent ceremony, PR challenges, verification and done definition.
11. **§9** — unmeasured and unverified facts.
12. **Closure** — no mutations, no refusals, disclosed output deviation and hand-back manifest.