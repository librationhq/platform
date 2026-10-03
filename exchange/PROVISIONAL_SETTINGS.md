# PROVISIONAL SETTINGS — the append-only register ruling 72 named (created 2026-10-01 under ruling 188; ruling 72 of 2026-09-24 said "created by the first provisional number", and eleven numbers were set without it — the audit of forks, T-4781 B1)

*Rules (ruling 72; SR-13): a provisional number is set by the hand, marked PROVISIONAL where it lives, entered here with its value, its reason, what would change it and where it is read, and ratified or retired by the founder in the weekly batch. A provisional row never replaces a ratified value (RULINGS_2026-09-24.md:453–454). Entries are appended, never edited; a change is a new entry pointing back. "Brought" = put to him with its derivation; "ratified" = his word by ruling number.*

| # | value | where it lives (at the commit named) | set by · date | reason / derivation | what would change it | brought? | ratified? |
|---|---|---|---|---|---|---|---|
| PS-1 | `BEAT_SECONDS = 30` | `packages/spine/worker.py:341-343` @ aec4670b — "Unratified and deliberately a knob"; never marked PROVISIONAL | the build · before 2026-08-21 | the worker's cadence; every "per beat" bound derives from it | a measured beat cost on the pinned box | no | no |
| PS-2 | first-progress budget 6.0 s; card landing 4.5 s | `ARCHITECTURE.md:246-248` @ aec4670b (D-135; carried into canon "by the hand under ruling 98") | the hand · 2026-08-26 → 09-24 | the 4 s → 6 s move ruling 72 named | the floors' graded runs | yes (ruling 72's text) | carried into canon under ruling 98; not separately ratified |
| PS-3 | the governed handoff's fourteen clocks: `first_deadline` 60 s, `next_contact` 60 s, `artifact_validity` 604,800 s, `queue_age` 60 s, `max_starts` 10 per 60 s, `lease` 10 s, and the rest of the settings row | `db/migrations/0127_governed_emergency_handoff.sql:80-90` (CHECK `provisional`), `triage/handoff.py:36-46` @ aec4670b | the hand (PR-81) · 2026-09-29 | a fake's rehearsal cadence; **Registry row 15 (GROUNDWORK.md:792) is ratified at "2 min per contact, 3 attempts before next rung"** — a provisional row sits where a ratified value exists | ratifying needs a migration (the row is CHECKed and immutable) | no (T-4781 B2) | no — **owed to the weekly batch first** |
| PS-4 | `UNSENT_ASK_SECONDS = 900`; `STALE_SENDING_SECONDS = 300`; `RIDE_BACK_NEGATIVES_BEFORE_ESCALATION = 2` | `packages/spine/ride_back.py:122-133` @ r17 d3c31be4 | the hand · 2026-09-30 | "must exceed a beat widely"; "must exceed the adapter's slowest call"; ruling 134's provisional count | the beat and the adapters' measured timings | yes (digest 2026-09-30-0900:75) | no |
| PS-5 | ending a repeatedly refused send: 3 counted refusals over 1,800 s (`REFUSED_AFTER_ATTEMPTS`, `DEAD_LETTER_MIN_AGE_SECONDS`); 60 s to call a send unknown; 30 s lease grace | the send-crash plan v5 (`P/investigations/send-crash-recovery-PLAN-INV-4684/PLAN-V5.md:819, :1006, :1416`); not yet in any tree | the planner under ruling 130 · 2026-09-30 | ruling 130's first option; the beat (PS-1) | IF-2's build and its measured races | the 3 / 1,800 s pair only (digest :75) | no |
| PS-6 | 100 timestamp stamps a day | ruling 139 (RULINGS_2026-09-30.md:121-125); no tree enforces it (`tsa.py` sets no ceiling) | the hand · 2026-09-30 | a first ceiling for a public authority | **ruling 168's arithmetic: the ≤5-minute cadence needs 576 stamps a day at two authorities for one busy campus** | yes (digest :75; ruling 168) | ruled provisional in 139; **conflicts with the ratified cadence — a replacement is owed** |
| PS-7 | `FRESHNESS_THRESHOLD = timedelta(days=2)` | `packages/spine/notify/draft.py:54` @ aec4670b ("SUPPLIED VISIBLY — see Q-23") | the build · Q-23 | a day-old departure list may never silently narrow (canon step 2) | AU-2a makes it decide inclusion; it becomes PROVISIONAL 48 h under ruling 72 there | no | no |
| PS-8 | ruling 7's ambiguity-sweep and dead-letter settings ("set as settings, marked PROVISIONAL") | never created (`mark_ambiguous(older_than_seconds)` has no beat caller, `send.py:1751`; `worker.py:197`) | ruled 2026-09-03; unbuilt | — | superseded by rulings 130–131 and PS-5 | — | retired here by pointer: superseded (T-4781 B6) |
| PS-9 | member code lifetime, length, throttle (ruling 144); the standing-ask threshold (ruling 136); the finished flood-row removal age (ruling 172); the work-order cadence (ruling 140); storm N = 10 and a 30-minute hold (DM-1 plan); adapter timeouts 5.0 / 20.0 / 5.0 / 10.0 / 300 s (adapters plan v2 and errata); the stamp cadence per campus (TH-1 plan); `lock_timeout` 250 ms for RA-1's record step (RA-1 errata) | plans only, no tree | the planners · 2026-09-30/10-01 | each plan's own derivation | each unit's build | not yet | no — each enters its own row when built |
| PS-10 | cascade and quiet windows | `db/migrations/0075`, `0076`, `0082`; `notify/cascade.py:11-14` still says "SEEDS AWAITING RATIFICATION" | seeded 2026-08-07; ratified 08-08 | Registry row 13 | — | yes | **yes** (slate G ratified as seeded; slate H withdrawn for row 13's value) — the stale comment is a words-only correction owed |
| PS-11 | the emergency handoff's daily stamp budget bound (≤ 5,760 per campus per day, 0 without a card-free record) | TH-1 plan §6 (door 4760 A9) | the planner · 2026-09-30 | at most two `_seal` calls per beat per worker | AN-1 or a cap in code | no | no |

*Every number above that a person's protection depends on (PS-3, PS-5, PS-6, PS-7) is put to the founder in the next batch with its derivation, per ruling 72's weekly ratification.*

| PS-12 | (amends PS-3) the handoff's clocks follow Registry row 15 ("2 min per contact, 3 attempts before next rung"); the fake's 60 s is a test fixture only | the next 0127 amendment, in the stack's queue | ruling 189 · 2026-10-01 | the ratified value governs; ruling 72's "a provisional row never replaces a ratified value" | — | yes | **yes — ruling 189** (executed by the amendment's landing) |
| PS-13 | (amends PS-5) `REFUSED_AFTER_ATTEMPTS = 3`; `DEAD_LETTER_MIN_AGE_SECONDS = 1800` | IF-2's build (the send-crash plan v5) | ruling 190 · 2026-10-01 | the beat (PS-1) and the approval's age | the pilot's measured failure shapes | yes | **yes — ruling 190**, provisional for Phase 1 |
| PS-14 | (amends PS-6) 1,200 timestamp stamps a day per campus across two authorities (two per five-minute window with headroom); ruling 139's 100 a day superseded | TH-1 / AN-1: a cap in code before any real authority is switched on | ruling 191 · 2026-10-01 | the ≤5-minute freshness cadence: 576 a day at two authorities for one busy campus (ruling 168), with headroom | the real authorities' measured quotas | yes | **yes — ruling 191**, provisional |
| PS-15 | (amends PS-7) `FRESHNESS_THRESHOLD` = 48 h, deciding inclusion (AU-2a) | `packages/spine/notify/draft.py:54` → AU-2a | ruling 192 · 2026-10-01 | canon step 2: "a day-old departure list may never silently narrow" | the pilot's measured roster feed; the real 60-minute run (168) | yes | **yes — ruling 192**, provisional, weekly revisit |

*Ruling 209 (2026-10-01) replaces ruling 72's weekly ratification: every number below binds the fictional campus only; a real campus's values are set with its staff and ratified by him at its seating; ACT-1 makes activation refuse until then. He strikes any number at any time. PS-1, PS-2, PS-4, PS-9 and PS-11 stand on that basis.*

| PS-16 | `CLAIM_AGE_BOUND_SECONDS = 600`; `INBOUND_RECEIPT_SECONDS = 86400` | FD-1 / FD-2 plans | the planner · 2026-10-01 | Registry row 14's 10-minute seed; a wide margin over the carrier's retry defaults |
| PS-17 | the storm hold: settle 15 min, cohort 10, `max_hold` 30 min | DM-1b (ruling 202) | the planner · 2026-10-01 | an ordinary held person gets a human at most 30 minutes later than today |
| PS-18 | `TEXTER_RECEIPT_WAIT_SECONDS = 120` | TL-1 plan | the planner · 2026-10-01 | the ladder's wait for a carrier receipt |
| PS-19 | finished flood-row removal age 30 days | OV-3 (ruling 172) | the hand · 2026-10-01 | a finished row holds no words; no value existed |
| PS-20 | member code: six digits, ten minutes, five attempts per fifteen minutes | MB-2 (ruling 144) | the hand · 2026-10-01 | common one-time-code practice; no value existed |
| PS-21 | `CARDS_PER_BEAT = 10`; `RATIFIED_PER_BEAT = 10`; intake `TICK 5 s`, `BACKOFF 30 s`, `MAX_ROWS 50`, `_DRAIN_BATCH 3`; `SESSION_TTL 12 h` | `worker.py:334-340`, `:900`; `intake/worker.py:89-99`; `damper.py:124`; `session.py:205-208` | the build · never registered | knobs the code calls unratified |
| PS-22 | the mind: `min_confidence 0.4`, `min_candidate_gap 0.15`; breaker window 10, error rate 0.5, min samples 4, open 30 s | `understand/pipeline.py:111-134` ("INVENTED") | the build · never registered | they decide machine routing versus a human; calibrated by HON-1, then set at seating (deferral D-4) |
| PS-23 | a notice's default expiry 7 days | `notify/send.py:654-659` | the build · never registered | PR-215: a standing notice on an unresolved card never expires silently |
| PS-24 | `oncall_page_ack` 30 min | `0120…:223-229` ("BORROWED INTERIM") | the build · never registered | it clocks emergency pages; replaced by ruling 189's row 15 values where they apply |
| PS-25 | presence placeholders: ack 10 min, page 15 min | his answer 4 of 2026-09-14 | him · 2026-09-14 | fictional rehearsal placeholders only |
| PS-26 | the adapters' caps and timeouts; RA-1's 250 ms and `IMPACT_WINDOW`; AU-2's one doubt hop; the $200-a-month breaker seed; the any-person answer clock; the margin's park clock; RET-1's retention clocks | their plans | planners · values entered when each plan is next opened | named here so that none is unregistered; the value is written into this row's successor at the unit's plan door |
| PS-27 | six topic send classes ("SEED AWAITING RATIFICATION") | `db/migrations/0085…:36-51`; no product reader | the build · 2026-08-09 | ratified or retired at REC-1 |


## Offline audit instrument exercise settings — 2026-10-01T22:19:34.918353+00:00

T0, off cliff, records only. Root records PS-28 through PS-68 under ruling209 and PR230 for the fixed fictional offline instrument. These are UNMEASURED provisional exercise settings, not production thresholds, ratified floor changes, provider prices, monetary exposure or measured expected cost. Every value is challengeable at the independent plan door and revisable by an appended reason. This registration alone authorizes no implementation or execution. Exact candidate: session-prepared-2026-09-25/investigations/CODEX-HON-OFFLINE-C1-C5-CORRECTION-2026-10-01.md,61972bytes SHA2567e36d71b56406a3be2b92be217ece75de15be47b4004b9705277ebc327938e33, section5.

Setter: accountable root on the date above. Scope: fixed-data offline metadata, synthetic mathematics and synthetic allocation controls only. Each row preserves its reason, revision trigger, required observation and consumers. The actual resource manifest must bind exact entry IDs, values and record-version digest; absent/mismatched registration refuses dispatch. Any observation must be produced and independently checked before it can support a runtime guarantee. The withdrawn64MiB native arena remains withdrawn. Existing ratified floors and every expected denominator remain unchanged on resource refusal.

| Registered ID / candidate ID | Exact value/unit/scope | Reason; history | Revision trigger and required observation | Source/control consumers |
|---|---|---|---|---|
| PS-28 / HOC01 |1live fixed child/parent |Retained ownership boundary |Actual fork/descriptor/reap evidence; revise only with complete process delta |Launcher;22,25,27 |
| PS-29 / HOC02 |45s absolute supervised budget/invocation, before first child setup; no phase reset |Previously stated45s, scope clarified |Observed baseline, setup/detection/termination delays; no hard total-command claim |Launcher;25 |
| PS-30 / HOC03 |30s soft CPU/child |Previously stated |Actual support,set/readback,signal/counters |Launcher;25,27 |
| PS-31 / HOC04 |35s hard CPU/child |Previously stated |Actual support,set/readback,exit evidence |Launcher;25,27 |
| PS-32 / HOC05 |8MiB requested stack/child |Previously stated |Supported setting/readback and baseline fit |Launcher;27 |
| PS-33 / HOC06 |256MiB observed live-child RSS trigger |Previously stated; not a hard ceiling |Verified API/units/identity, actual samples and overshoot |RSSbinding/launcher;27 |
| PS-34 / HOC07 |25ms target RSS monitoring interval |Previously stated; not guaranteed scheduling |Actual interval distribution and missed/delayed samples |Launcher;27 |
| PS-35 / HOC08 |16MiB maximum individual input |Retained byte bound |Positive fit and oversize admission control |Inputs;05,26,27 |
| PS-36 / HOC09 |64MiB aggregate input/invocation |Retained byte bound; not arena |Measured bytes and aggregate refusal |Inputs;26,27 |
| PS-37 / HOC10 |8MiB canonical result |Retained |Actual result size, boundary/excess refusal |Analysis/schema;26 |
| PS-38 / HOC11 |256KiB captured diagnostics |Retained |Capture cap and no raw-fragment emission |Protocol;24,26 |
| PS-39 / HOC12 |20,000rows/input analysis |Retained |Exact row count, excess/refusal, preserved denominator |Inputs/analysis;26,30 |
| PS-40 / HOC13 |16nesting levels |Retained |Malformed/deep decode supervision and depth refusal |Inputs/schema;19,25,26 |
| PS-41 / HOC14 |4096UTF-8bytes/general string |Retained |Boundary/excess and Unicode controls |Inputs/schema;26,28 |
| PS-42 / HOC15 |128bytes/fixed ID |Retained |Canonical encoding/padding/boundary controls |Protocol/schema;24,28 |
| PS-43 / HOC16 |64keys/object |Retained |Duplicate/excess/nested controls |Inputs/schema;26,28 |
| PS-44 / HOC17 |18digits/ordinary nonnegative integer input |New literal arithmetic bound |Usage/quantity extremes and exact refusal |Schema/analysis/allocation;17,28,31 |
| PS-45 / HOC18 |64digits/typed-control and aggregate integer |New; bounded parent arithmetic |Aggregate/overrun/framing controls |Protocol/allocation;16,17,24 |
| PS-46 / HOC19 |9fractional digits/probability; integer digit0or1 |Retained |Canonical probability and bin controls |Schema/analysis;28,29 |
| PS-47 / HOC20 |18integer+18fractional digits/synthetic rate; exponent forbidden |New literal rate bound |Exact pricing/range controls |Schema/analysis;28,31 |
| PS-48 / HOC21 |4096decimal digits/numerator and denominator/intermediate |New replacement for native128-bit claim |Pre-operation size guard and boundary/refusal |Analysis;28 |
| PS-49 / HOC22 |1,000,000counted exact operations/invocation |New finite arithmetic budget |Actual count/baseline fit and visible refusal |Analysis;28,30 |
| PS-50 / HOC23 |80Decimal digits/irrational approximation |New literal precision |Method/rounding/error disclosure and controls |Analysis;29 |
| PS-51 / HOC24 |12fractional display digits/irrational approximation |New literal output rule |Declared rounding and exact-rational separation |Analysis;29 |
| PS-52 / HOC25 |64bytes/fixed protocol header |New literal framing |Header/enum/reserved-field controls |Protocol;24 |
| PS-53 / HOC26 |4096bytes/maximum frame payload |New literal framing |Length-before-read and excess controls |Protocol;24,26 |
| PS-54 / HOC27 |4096frames/child operation |New finite framing |Sequence/count/excess controls |Protocol;24,26 |
| PS-55 / HOC28 |512bytes/typed record |New fixed parent record |Padding/field/digit controls |Protocol;24 |
| PS-56 / HOC29 |1024typed records/child operation |New parent allocation bound |Admission/count/excess controls |Protocol;24,26 |
| PS-57 / HOC30 |9MiB total framed output/operation |New total transport bound |Canonical+typed+header accounting and excess |Protocol;26 |
| PS-58 / HOC31 |256directory entries/inspected directory |New bounded recovery inspection |Unknown/excess entry refusal without open/echo |Generations;02,19 |
| PS-59 / HOC32 |5known case/run directories/recovery invocation |New finite scanner scope |No wider traversal; exact case plus fourruns |Generations;02,19 |
| PS-60 / HOC33 |256runtime-asset receipt slots/production;256/witness |New bounded external allotment |Actual exact paths/hashes/closure; excess blocks dispatch |Runtime manifest;01,23 |
| PS-61 / HOC34 |32control cases;4run slots/case;8generation slots/run;32allocation slots/case |Retained finite exercise scope |Literal7744file-slot manifest; exhaustion controls |Generations/output manifest;30 |
| PS-62 / HOC35 |3repeat observations for synthetic safety-repeat controls |Retained illustrative repeat contract |Pass/fail/missing controls; no independent-n inflation |Cohorts/analysis;30 |
| PS-63 / HOC36 |10equal-width probability bins, final bin includes1 |Retained synthetic methodology |Boundary/constant/empty controls |Cohorts/analysis;28,29 |
| PS-64 / HOC37 |Synthetic selection score≥0.8; gap≥0.1; equality passes; ties nonselected |Retained illustrative operating point |Independent fixture freeze; no production threshold promotion |Operating-points/analysis;28–30 |
| PS-65 / HOC38 |95%two-sided Wilson;95%one-sided zero-failure method |Retained named illustrative inference |Sampling-family justification/assumptions and approximate output |Analysis;29,30 |
| PS-66 / HOC39 |Synthetic accounting cap10; competing ceilings7; final-charge example5; over-ceiling example9; refresh example cap4 |Retained/new fixed counterexample amounts |Independent fixture freeze and exact section2outcomes |Allocation fixture;09–17 |
| PS-67 / HOC40 |Synthetic inclusive quantities1000input/400cached/200output including50reasoning; rates2/1/4per million |Retained pricing example |Independent inclusive-category controls; no actual-rate claim |Pricing fixture;31 |
| PS-68 / HOC41 |Synthetic rounding: two.004request charges→.02; invoice.008→.01under declared upward scope |Retained arithmetic example |Independent scope/rounding controls |Pricing fixture;31 |


## Fixed single-pass rehearsal settings — 2026-10-02T07:40:54.028637+00:00

T0/off cliff, ordinary registration under R209 and PR263; fictional rehearsal only. These entries are UNMEASURED. Candidate: session-prepared-2026-09-25/investigations/CODEX-REHEARSAL-PRODUCER-ACCOUNTING-PLAN-2026-10-02.md,42477bytes SHA2565d45fcd164ac364821b0e1aee02d158eca1b59e6a91bd117499c4156efbc6de0, with different F's recheck. Setter: accountable root. No production limit, ratified floor change, service-cap guarantee, measured price/exposure or paid authorization is implied. The exact record identity and selected entry content must bind the future consumer; a missing/mismatched binding refuses that rehearsal. Later revisions append reasons and preserve these entries.

| Registered ID | Exact value/unit/scope | Reason and derivation | Revision trigger and required observation | Proposed consumers |
|---|---|---|---|---|
| PS-69 | N7: at most7 unique POST admissions in one fixed pass, only U1,U2,U3,U4,U6,U7,U8; U5 has zero permits | Seven fixed call sites after structural U5 omission; a maximum, not7 accepted/billed requests. No retry, rerun, reset or arbitrary callable inherits it | Independently count actual request-boundary admissions and force duplicate/eighth/U5/re-entry refusal; any call-graph/factory/replay change requires requalification and, where appropriate, a new entry | RehearsalSpec; reserve_execution; post_start; fixed factory/client observer; independent count/interleaving controls |
| PS-70 | M2048: requested maximum completion tokens=2048 for each admitted request in this fictional rehearsal | Finite exercise exposure preparation; no claim that all reasoning/generated output is covered by the service cap or that the model completes promised work within it | Observe exact serialized setting and truncation/refusal/usage; independently verify actual service semantics before any numeric real exposure; insufficient quality or changed service/cap behavior requires a reviewed revision, never a forced completion claim | RehearsalSpec; reviewed factory/body; accounting charge basis; independent body/usage controls |

Inherited source settings are not changed by these entries:6s first progress/4.5s card landing retain PS-2's status;30s hard and4/8MiB transport settings still need their exact existing source/registration/consumer binding. They are not token or charge ceilings. Witness-specific timing, count and synthetic accounting values remain unregistered until the distinct witness maker supplies the finite exact list. Prior offline PS-28–68 values are not silently reused.


## Independent rehearsal exercise settings — 2026-10-02T08:15:25.785124+00:00

T0/off cliff; root registration under R209 and PR264. All values bind this fictional LOCAL_FAKE witness exercise only and are UNMEASURED. D's11343-byte proposal SHA256a74972b04bcac69029625b40508981cb91321a1f616cedf471d905f5d3463631 supplies the values; F's4376-byte independent check SHAd6e431be58ca1464a2f08183afe605a22307c23169a19df98be06297f1751a8e qualifies the remaining proposal while requiring two case corrections before code. These entries register its stable values; they do not accept the uncorrected witness contract, an implemented control or runtime result. Monetary-overrun replacement examples remain unregistered pending D's selected correction. The existing PS-69/70 record and every real-authority/measurement/fire hold remain.

| Registered ID | Exact value and scope | Reason / consumer | Required observation and revision trigger |
|---|---|---|---|
| PS-71 | Requested supervisory budget60 seconds per case, including5 seconds cleanup allocated2 seconds graceful,2 termination,1 kill/reap | Finite owned-child supervision; event ordering supplies the behavioral evidence | Measure elapsed supervision and cleanup. Exceeding budget, lost ownership or incomplete reap is ERROR, never green or proof of a hard OS timing guarantee. Revise by a new reasoned entry if actual safe setup/cleanup cannot fit |
| PS-72 | Requested complete26-case run budget1800 seconds, including setup and cleanup | Bound the one complete exercise;26*60=1560 is arithmetic, not a new performance floor | Actual whole-run clock and all case outcomes; expiration is ERROR. No unaccounted setup phase or silent increase |
| PS-73 |2 claimant processes;3 A/B/C workers in the accepted owner/gate topology | T04 independent database claims and T07–T11 forced publication/admission order | Actual identities and event/barrier order; sleeps or watchdog expiry do not prove the order. Change only with reviewed topology/control delta |
| PS-74 |1 uniquely owned PostgreSQL instance;26 isolated case databases;26 named test methods | One finite instance and one case database per T01–T26; owned fixture adapter only | Verify actual immutable resource identity/ownership and restricted sessions. Missing safe setup is ERROR. No fixed-resource reuse/deletion; commands/dependencies/cleanup need separate review |
| PS-75 | Synthetic input ceiling65536 tokens per slot, with fake upper basis1 token per serialized UTF-8 byte and body refusal above65536 bytes; completion ceiling2048 inheritsPS-70 | Exact finite fictional tranche accounting; not a real tokenizer/service bound | Observe actual serialized byte counts and refusal; changed fixture/mapping needs requalification. Unknown real cap semantics cannot inherit this basis |
| PS-76 | Currency TEST; input/output rates1/1000000 TEST per token; cached-input rate1/2000000; other/shared charges known0 in the positive fixture | Exact rational synthetic charge basis; no provider price or actual account fact | Verify inclusive subsets, exact rational calculations and separate UNKNOWN variants; never replace absent terms with0 |
| PS-77 | Allocation1 TEST; prior incurred1/10; bounded pending1/5; insufficient-allocation variant7/10. Derived seven-slot tranche7392/15625 | T04 reserve/parallel/headroom and T05 recovery controls | Exact stored/returned quantities, pending retention and insufficient refusal; allocation1 residual7091/31250,7/10 shortfall1142/15625. No fresh process or claim may reset them |
| PS-78 | Numeric input/output examples:(12,0),(12,absent),(absent,0),(12,5), repeated(12,5),(12,8), regressive(12,4), cap-only(12,2049); cache4 is inside input12; reasoning2 inside output8 | T16–T19 distinguish presence, cumulative use, subsets and output-cap excess | Preserve type/path/raw lexeme and original attempt; assert no duplicate counting. The2049-output example alone proves no monetary overrun. Null/boolean/malformed/negative/exponent cases need explicit finite fixtures before use |
| PS-79 | Accumulated-stream fault8 MiB+1 raw bytes, i.e.8388609; canonical synthetic SSE terminal data: [DONE] followed by two LF | Actual client framing/stream fault, retaining inherited read/stream limits | Observe actual raw bytes and refusal/uncertainty. Do not infer a complete-event cap merely from readline's size argument |
| PS-80 | System Aé, user 𝄞BC:5 Unicode codepoints total; missing-input cases with known output0 and8 | T25 actual PR247 A/B paths | Count both Prompt turns while preserving Prompt; keep known output, including0, when input is missing. No exact-token or invoice claim |
| PS-81 | Inherited first-progress6.0 seconds, hard timeout30.0 seconds, card landing4.5 seconds, unchanged | Actual pipeline BUDGETS95–122 and matching future factory transport;6/4.5 retain PS-2's existing status | Bind the source/settings consumer and observe actual clock starts/cleanup. These are not a whole-pass or charge bound; no canonical floor/authority is changed by this fictional exercise entry |
| PS-82 | Inherited MAX_FRAME_BYTES=4*1024*1024 and MAX_STREAM_BYTES=8*1024*1024, unchanged | Current client.py117/119 read-size/accumulated-stream meanings | Exercise exact boundary/over-bound behavior through the real client; no unsupported complete-event, token or monetary ceiling is inferred |
| PS-83 | Explicit LOCAL_FAKE endpoint127.0.0.1, OS-assigned port, HTTP/TLS=false, path /v1/chat/completions, model LOCAL_FAKE_ACCOUNTING_V1, reasoning medium; synthetic key LOCAL_FAKE_NOT_A_CREDENTIAL | T12/T13/T23 real factory/client against loopback fake only | Observe exact route/settings/body, prevent remote substitution and receipt leakage. No real credential or REAL authority. Changed route/factory needs requalification |
| PS-84 | Synthetic positive claims use confidence1.0; U3 candidate rank1 and score1.0 | T20/T21 real parser/natural prior claims; not a production confidence threshold | Validate exact schema and frozen vocabulary/entity; U1 uses campus_relevant. All applicable real authority and policy checks remain distinct; changed response fixture is reviewed and bound |

Setter is accountable root on the recorded date. The future fixture/runner must bind these exact selected entries and their record identity; missing or mismatched bindings refuse dispatch. Values and reasons are append-only; founder may strike any value. None of the prior offline PS-28–68 values are reused implicitly. Actual ownership/privilege/SQL/transport/interleaving evidence, literal API compatibility and the two required witness corrections remain gates before executable acceptance. No source/test/DB/container/provider/paid action occurs through this registration.


## Monetary-retention variants and auxiliary tenant control — 2026-10-02T08:19:48.862335+00:00

T0/off cliff, R209/PR265. D's corrected17454-byte proposal SHA2562883019d742f875efd1fefc06ab5ac0b49256a5489c78720a5370add035492f2 preserves the11343-byte original. Root independently reproduced the exact rational values below. They remain fictional and UNMEASURED; different recheck, literal API compatibility and actual setup/runtime evidence remain owed. The proposal's historical claim that onlyPS69/70 were registered predates the root append above:PS71–84 are now registered, without accepting code or changing prior evidence.

| Registered ID | Exact value and scope | Reason / consumer | Required observation and revision trigger |
|---|---|---|---|
| PS-85 | T19.money_slot: input65536, output2049, cached0, reasoning0. Charge13517/200000 TEST; slot excess1/1000000. Prior1/10 + pending1/5 + six remaining slots + charge =773089/1000000 | Smallest selected synthetic slot overrun; distinguish exact incurred amount from cap-only blocking | Original attempt/sequence attribution, full charge and pending liabilities must survive. Clipping or omission must fail the numeric assertion even if output-cap blocking succeeds. No isolated money-trigger claim |
| PS-86 | T19.money_pool_subsets: input65536, output228963, cached4, reasoning2. Charge294497/1000000 TEST; six remaining slots405504/1000000. With prior1/10 and pending1/5, subtotal1000001/1000000, exceeding allocation1 by1/1000000 | Whole-allocation excess while exercising inclusive cache/reasoning subsets | Preserve uncached65532 + discounted-cache equivalent2 + output228963, with no extra reasoning charge. Assert retained pending sums and rejection of clipping, omission and duplicate subset charges. Subtotal precedes any additional unresolved liability; no assumed zero or invoice settlement |
| PS-87 | T02.cross_tenant_existing:2 synthetic tenant contexts total in its owned case database: the unchanged seed plus1 auxiliary tenant, with1 auxiliary pool and1 card only if the actual ledger schema requires it;0 auxiliary provider requests; NULL activation for both | Effective cross-tenant ledger visibility/operation witness, isolated from the positive frozen fixture | Witness author prepares exact minimal fixture descriptor/UUID allocation and distinct authenticated runtime scope; different review precedes executable setup. Positive frozen fixture data/hash and producer seed remain unchanged. No real tenant, seat, admission or activation is created |

PS-85/86 inherit only the explicit TEST basis ofPS75–78. PS-87 authorizes preparation of a witness-only auxiliary fixture, not product tenant creation or a current database command. All setup/installation/ownership/cleanup and runtime gates remain. New fixture details or counterexamples receive attributed, reviewed updates; no silent limit or authority enlargement.


## QG-1 route-census instrument settings — 2026-10-02T09:42:32.342735+00:00

T0/off cliff; accountable root registration underR209 after audit closurePR271. These two values were proposed in the accepted QG plan/erratum1 and implemented at9af00f68464b22a6a066f31b8e5426199b9acdbc. The maker explicitly reported their registration as unfinished. This append repairs that record debt; it does not retroactively claim prior registration or independent runtime acceptance. Values remain UNMEASURED provisional instrument limits, not campus behavior, a ratified floor or a founder spending ceiling. R233 withdraws founder-imposed spending ceilings on this work; no test/instrument value recreates one.

| Registered ID | Exact value and scope | Reason / consumer | Required observation and revision trigger |
|---|---|---|---|
| PS-88 | QG-1 census maximum10000 route occurrences/yielded children, within one traversal | Bound pathological route metadata while preserving substantial headroom over current static declarations; packages/spine/tests/test_console_route_guard.py::_resolved, accepted plan erratum1§3.3 | Charge while enumerating, not after unbounded list materialization; exhaustion emits explicit unknown remainder/locationNone and refuses complete-green census. Existing witness/maker evidence is historical, not independent acceptance. Ordinary and bypass doors must judge retained behavior/adequacy; actual topology/runtime or insufficient lawful coverage requires reviewed revision. No preemption of arbitrary nonreturning resolver code is promised |
| PS-89 | QG-1 census maximum256 ancestry levels, branch-local ancestry | Bound pathological nesting without suppressing repeated occurrences under distinct mount contexts; same::_resolved consumer | Preserve effective mount context, inherited dependencies and duplicate observations; depth/cycle refusal and unknown reach require independent ordinary/bypass evidence. It is not a global seen-set or silent omission. Revise only with concrete topology/coverage/adequacy evidence and full retained controls |

The exact consumer candidate, these selected entries and their source record must be bound in the unit evidence. Prior PS1–87 retain their independent scopes/statuses. Copying this register into a candidate activates no unrelated setting, parked cost task or real authority. All applicable unit doors, bindings and landing gates remain owed.


## FD1 retained-cohort exercise settings — 2026-10-02T14:20:57.145766+00:00

T0/off cliff, accountable root under R209 and PR282. These settings bind only the fictional F10/F11/F12/F19/F22 queue witnesses and remain PROVISIONAL, UNMEASURED. The complete correction is P/investigations/CODEX-FD1-WEB-BINDINGS-AND-RETAINED-COHORT-CORRECTION-2026-10-02.md,27958 bytes SHA256cc5d8472baafa2f43e99e38762c6da5ea0536bbd09a4981bb19f51a23548b70e. B's independent final is P/doors/CODEX-FD1-RETAINED-COHORT-FINAL-RECHECK-2026-10-02.md,8168 bytes SHA2564280ffee1147b20407b61f7c8f8827599ab7f596c805c5a0dd204fcb64248b92. Root independently checked the tenant-wide backlog mechanism and cohort arithmetic. This registration changes no production floor, R212 obligation, spending authority or held execution.

| ID | Exact value and scope | Reason / consumer | Required observation and revision trigger |
|---|---|---|---|
| PS-90 | Exercise admission cap20 per scope; unchanged admission window60 seconds | Actual damper admission/window functions; permits real retained overflow preparation without production clock substitution | Fill every participating scope before creating any tenant backlog; record20 distinct committed admitted fillers per scope, then all overflow before any filler leaves the window. Any mismatch is FIXTURE_PREPARATION_FAILED. No direct queue fabrication |
| PS-91 | Exercise overdue bound2 seconds | Actual overdue candidate predicate in the selected fictional cases; all selected ordinary rows must qualify after aging | Observe actual retained timestamps and eligibility under a fresh transaction snapshot. No backdating, patched clock or production waiting-time change. Revise only through a reviewed fixture change |
| PS-92 | Entire filler-plus-overflow preparation at most30 seconds | Keep all fillers within PS-90 while the complete cohort is enqueued | Retain monotonic/UTC boundaries and zero nonempty preparation claims. Exceeding30 seconds stops the case with preserved setup evidence; no refill, silent retry or replacement cohort |
| PS-93 | Aging wait at least60.4 seconds after last committed enqueue completion | Let PS-90's admission window expire only after the whole retained cohort exists | Record actual elapsed time; verify retained IDs/order, eligibility, zero landed count and headroom20 immediately before release. No arrivals during aging. Longer wait consumes PS-94; elapsed time alone is not a qualified snapshot |
| PS-94 | Whole case supervision envelope240 seconds | Finite test supervision including preparation, aging, release and verification;30+60.4+12*10=210.4 leaves29.6 seconds under the minimum-wait arithmetic | Measure actual whole-case time. Deadline/setup/cleanup failure is ERROR or FIXTURE_PREPARATION_FAILED as applicable, never behavioral red/green. No hard OS timing guarantee. Revise with concrete setup evidence if the lawful case does not fit |
| PS-95 | Child readiness and each commanded operation deadline10 seconds | Bound the actual process/barrier protocol; ordering comes from receipts, not sleeps | Preserve actual child identities, sent/received command IDs, timeout and cleanup. No missed-deadline continuation or substituted claim receipt |
| PS-96 | Worker max_rows1 per controlled call; arrival _DRAIN_BATCH1 in F12/F19 only | One observed selection per controlled call, discriminating local phase/key behavior | Bind actual arguments and fixture-scoped override; restore override and preserve exact SQL/fetched IDs. A count return cannot replace row, lock or commit evidence |
| PS-97 | F10/F11:3 continuing processes,4 serial rounds,12 retained rows (6 O/6 E). F12A:48 initial (24 O/24 E),4 claims,2 incoming,46 final. F12B:3 scopes,48 initial and final per scope,4 total arrivals/claims,144 final. F22:4 retained rows per separately reset N/L/T atom. F19:web/SMS12 each initially,5 selected cohort rows and2 web incoming; final web11/SMS10,total21 | Fixed witness topology and discriminating original-cohort accounting; the four-cure report and correction appendix retain the full ID/lane/release contract | Record actual original and incoming IDs separately, qualified selection order and independent committed state. F19 headroom17/18 is checked in the actual admission window, not inferred from arithmetic. Setup loss/extra drainer stops; post-release mismatch is behavioral evidence. Any topology/count change requires a reasoned reviewed append |

The future witness must bind the exact selected entries and source record identity before a run. Missing/stale bindings refuse that dispatch. Readiness is only for authoring: interpreter/imports, owned database and lawful sessions, resource ownership and cleanup still need qualification before runtime. No Docker/DB command is authorized here. FD1b durability remains mandatory before Phase1. Prior PS entries retain their distinct status; no parked cost work is reactivated.


## FD1 bounded web witness runtime settings — 2026-10-02T14:42:42.003028+00:00

T0/off cliff, accountable root under R209/PR281/PR284. These are PROVISIONAL, UNMEASURED harness values for the separate actual frontend witness selections. F proposed them in the unexecuted capture/source package; independent D verified their literal scope during actual source review. Registration does not accept the still-freezing instrument, grant a runtime slot, prove containment or set a person's response deadline. Root must bind the final accepted manifest and exact entries before dispatch.

| ID | Exact value and scope | Reason / consumer | Required observation and revision trigger |
|---|---|---|---|
| PS-98 | Explicit waitFor timeout2000 milliseconds | Bounded actual DOM/router/fetch-effect observations within the independent web tests | Retain the specific missed condition and test failure. A timeout alone cannot establish the intended behavioral cause. Revise with concrete setup/ordering evidence; no silent threshold growth or weakened assertion |
| PS-99 | Production-mount case deadline15000 milliseconds; production-error case10000 milliseconds | Actual one-main-import tests in their separate fresh processes | Preserve complete selected outcomes and actual cleanup. Exceeding the test deadline is separately diagnosed, never counted as the specified static/banner/focus red solely because it is nonzero |
| PS-100 | Captured child deadlines: production-mount90 seconds; production-error90 seconds; component selection180 seconds; exact incumbent failure-case selector90 seconds | One normal native Vitest child for each named selection, including its startup and test execution | Retain UTC/monotonic start/end, timeout, raw stdout/stderr, exit and owned-process termination. Timeout/setup/inventory failure remains distinct from a meaningful assertion failure. No hard OS bound is promised. Any necessary revision is an attributed append based on actual evidence |
| PS-101 | maxWorkers1; one child invocation at a time; four named selections in separate sequential normal processes | Prevent overlapping runtime and cached production-main reuse; root owns the sole run slot | Exact argv, selected-file/case inventory and exclusive outputs must match the final reviewed manifest. A selected-case mismatch refuses acceptance. No full-suite, watch, browser or alternate loader inherits the slot |

These settings do not change inherited production timing, queue PS-90–97, frontend floors, model/provider budgets or paid-run authority. Final manifest identities, actual cache/entry compatibility, instrument findings, independent acceptance and explicit runtime dispatch remain required. The only prospective data and requests are the declared fictional local fixtures. Browser/AT, served deep links, F03, queue/FD1b and full gates remain separate.


## RA1 cure witness exercise settings — 2026-10-02T19:53:27.290679+00:00

T0 ordinary registration under R209/PR293; source-authoring values only, PROVISIONAL and UNMEASURED. These exercise the accepted two-defect plan at builder767a9d419ae8dfb4b1f623baa3d1c6da863add77. They alter no production timing, guard or floor and grant no runtime. The frozen witness and independent source review must bind these rows before any later authorized run.

| ID | Exact value and scope | Reason / consumer | Required observation and revision trigger |
|---|---|---|---|
| PS-102 | Post-acquisition barrier10 seconds; future-result wait30 seconds; existing observer connection statement timeout10 seconds and lock timeout8 seconds | Reuse test_living_audience.py W4/_connection's bounded exercise settings for the new real two-observer comparison; new test_living_audience_cure.py | All real participants and commits must be observed; setup/timeout/connection failure is distinct from intended behavioral red. No retry, silent increase or hard OS timing claim. Revise only on concrete qualified setup evidence by appended review |
| PS-103 | Two concurrent observer connections. Withdrawal/departure controls: approved counts4 and20, one affected person. Same-delta transition:17 institutional+3 declaration-only=20 approved, one newcomer; withdraw the three declarations one at a time, preserving that new identity, then add a distinct newcomer. Four legacy-history variants: within, open, answered, unknown | Discriminate false departures, strict20-to19 boundary, duplicate/reopened task errors and invented legacy handling; fixture-only populations, not campus capacity or policy limits | Require exact synthetic row identities and before/after counts, real commit ordering and original history preserved. Any topology change requires a reasoned ordinary appended review; R178's actual guard values remain unchanged |


## L12-A2 local composition supervision settings
T0/off cliff ordinary root registration under PR300. PROVISIONAL and UNMEASURED for this A2 invocation; no person-facing wait, cost ceiling, runtime activation or gate exemption.

| ID | Exact value and scope | Reason | Evidence and revision trigger |
|---|---|---|---|
| PS-104 | Composer direct-child timeout60seconds | Finite supervision of the exact local13-source composition; prior A1 completed in1.329seconds but does not predict this run | Capture actual UTC/monotonic duration and native exit. Timeout is not successful copy or behavioral evidence. Preserve any partial candidate; no retry or silent extension |
| PS-105 | Termination grace5seconds before owned process-group kill | Permit ordinary child exit while bounding cleanup after PS104 | Capture actual process-group/direct-child cleanup. Surviving group or cleanup failure refuses success; no hard OS timing guarantee |
| PS-106 | Each post-copy native Git call timeout15seconds | Bound31 exact read-only local status/diff/check receipts without network | Preserve partial native streams, actual code and timeout/setup status. Stop before success accounting on failure; no substituted command or silent extension |

Only the separately qualified r2 source, exact bound invocation, exclusive candidate/projection and independent root dispatch may use these values. Raw capture archive/publication remains separately scoped; Q41's refused raw37 is untouched.


## L12 B1/B2 local copy supervision — ordinary PR300 registration
T0/off cliff. PS107–109 are PROVISIONAL infrastructure values for the already reviewed B1/B2 composer/capture. A2's observed child3.205seconds is context, not a duration promise. No person's deadline, spending ceiling, gate exception or runtime grant follows.

| ID | Exact value and consumer | Failure and revision rule |
|---|---|---|
| PS-107 | Direct composer child timeout60seconds for each separately bound B1/B2 invocation | Retain actual time/streams/exit and any partial candidate. Timeout is not copy success; no automatic retry or silent increase |
| PS-108 | Owned-group termination grace5seconds | Retain cleanup outcome; surviving group/cleanup failure refuses success; no hard OS timing promise |
| PS-109 | Each post-copy native Git call timeout15seconds; B1seven/B2seventeen calls | Preserve actual stdout/stderr/code and stop on command-specific fatal/setup statuses; never rewrite a diagnostic as clean |

Only an actual qualified projection, startup/argv/environment, exclusive candidate and separate root dispatch may fire. Raw capture custody and Q39–Q41 remain separate. Source/input/receipt review is still complete; the800000 limit is the actual inlined PR diff under corrected PR300, not an aggregate archive ceiling.


## RET1/RX2 report-family provisional settings — PS26 successor, PR298
T1 ordinary registration under founderR209, read directly at RULINGS_2026-09-30.md:488. All rows bind fictional scope only. Root selects the independently reviewed plan's finite values; no real campus may inherit these without its own staff-set, founder-ratified values. This registers policy meaning for source authoring, not an installed policy, actual clock, performer, runtime grant or floor measurement.

| ID | Selected value and source rule | Person-based reason and revision trigger |
|---|---|---|
| PS-110 | report_content30days from retained first system receipt; ai_prose inherits the exact effective source clock with no additional lifetime | Supports fictional report follow-through without indefinite narrative retention. Queue delay, corrections, retries and new prose do not restart it. Real staff/counsel seating or demonstrated purpose change requires a new reviewed version |
| PS-111 | intake metadata7days from retained first system receipt | Bounded technical troubleshooting; does not claim the report-content performer erases metadata. Its own performer and missing-actor/hold controls remain owed |
| PS-112 | reporter identity for the card's life plus30days from its actual terminal act | Preserve accountability while help is live, then retire identity under its own performer. Unknown terminal facts are explicit duties, not an invented expiry or indefinite retention permission |
| PS-113 |2-second report-content policy for only the future owned fictional RET1/RX2/U4 expiry fixture; derived prose inherits it | Exercise real nonzero expiry through the actual database-clock producer, with no mocked ELIGIBLE/EXPIRED flag. It must be a separately named/versioned exercise policy that cannot replace the30-day fictional-campus policy. Exact fixture/install/role/source identity and bounded waits must be qualified and bound before runtime; none is supplied by this row |

Maintained home will be packages/spine/retention/fictional_schedule.json; imported immutable DB rows are execution receipts of its exact version, not a second editable schedule. Current sources retain their version unless an attributed lawful correction selects them. Lawful interval-union tolling, exhaustion precedence, hold-purpose limits, no resurrection and append-only corrections follow the accepted composed plan. Other classes keep existing ratified values or explicit UNBOUND obligations; no all-class RET/RX closure. R209 permits the founder to strike these numbers at any time. Values remain PROVISIONAL and UNMEASURED.


## RET1/U4 one native-library probe bounds — 2026-10-03T10:46:52.534525+00:00
T0/off cliff ordinary root registration under PR298/R209. PROVISIONAL, UNMEASURED infrastructure supervision for exactly the independently reviewed probe; no person deadline, paid authority or product claim.

| ID | Exact value and scope | Purpose and failure/revision rule |
|---|---|---|
| PS-114 | Each ordinary Docker image/listing/label/create/state call30seconds | Bound local owned-probe supervision. Preserve actual status/partial streams; timeout is failure, never success or permission to retry |
| PS-115 | Attached initialization/start/SQL/shutdown120seconds total; native pg_ctl startup20 and shutdown15 within it | Measure actual embedded libraries in one fresh owned server. No silent increase or alternate attempt; retain primary and shutdown results separately |
| PS-116 | One failure-log recovery15seconds; exact owned-container removal15seconds; ownership/absence checks retain PS114 | Retain failed cleanup/custody rather than claim clean. No broad deletion, foreign resource adoption or hard OS guarantee |

The exact one-shot brief binds actual sources, immutable image, externally measured complete volume set, clean configuration and exercise scope. Only that dispatch arms runtime. A concrete native failure may justify a separately reviewed correction; these values do not block unrelated authorized work.


## RET1/U4 complete native installation bounds — 2026-10-03T11:50:38.744136+00:00
T0/off cliff ordinary root registration under PR298/R209. PROVISIONAL infrastructure values for the independently reviewed R3 baseline/Python-seed/R2 installer; no person's deadline, paid-run authority or acceptance floor. These explicitly extend the relevant supervision values to this separate complete-installer exercise; PS114–116 were limited to the already finished small probe.

| ID | Exact value and consumer | Failure/revision rule |
|---|---|---|
| PS-117 | Each ordinary Docker metadata/create/start/custody/cleanup call30seconds | Preserve native outcome, partial streams and actual ownership. Failure/timeout is not success or automatic permission to retry; no foreign adoption/removal |
| PS-118 | Attached initialization120seconds; each of the exact128 baseline SQL submissions and one successor SQL submission120seconds | Stop sequence on failed/partial capture or nonzero/unknown result. No omission, replay, continuation after failed seed or silent bound increase |
| PS-119 | Total readiness60seconds, each check at most min(30seconds, remaining), retry interval at most1second | A late check cannot exceed the total and then claim readiness; retain actual times and stop on expiry |
| PS-120 | One isolated Python preinstall child120seconds; its literal host-connect timeout5seconds | Partial committed seeds remain actual/UNKNOWN; no reconnect or producer replay to create a cleaner outcome |
| PS-121 | Exercise worker41 maps only to host127.0.0.1 port5542 through5501+worker; isolated server max_connections150 | New exclusive UUID names/labels, internal network and exact owned volume. Port conflict fails without adopting or altering its occupant; no real-campus capacity claim |

A later exact source/config/launcher review and root dispatch is still required. include_public_u3=false selects the original twenty-method allocation and does not execute those tests. Whole product/fixture/ACL/deferred behavior remains separately owed. No automatic paid/provider/held-source/main/CI or sealed grant follows.

## ACT0 native lock-observation poll — PS-122, PR-219

T0 ordinary registration under founder ruling209 (RULINGS_2026-09-30.md:488). PROVISIONAL and UNMEASURED, for the fictional ACT0 E3 exercise only. This is an observation interval inside the already proposed bounded lock-wait check, not a person's deadline, activation permission, runtime qualification or performance floor.

| ID | Selected value and consumer | Reason and failure/revision rule |
|---|---|---|
| PS-122 | Nominal0.02-second pause between native backend-lock observations in ActivationEnclosure.test_E3_actual_tenant_lock_orders_close_before_flip | Permit repeated observation of the actual second connection waiting on the terminal owner without a tight Python spin. The enclosing monotonic deadline remains binding; a delayed observation cannot restart it or prove an unobserved lock. This value guarantees neither scheduling precision nor SQL-call duration. Native statement/outer supervision, owned fixture retirement and actual run capture still require separate qualification. Revise on measured fixture behavior with an attributed register entry; no silent increase or real-campus inheritance |

The source candidate and its independent door are still under review. Registering this finite proposed setting closes only the missing-number-record obligation; it does not resolve any source finding or U3/U4 runtime hold. Existing retained _room, standalone, join and module bounds remain their actual reviewed proposals/authorities, with measurement and dispatch separately owed. The founder may strike this number at any time.

## ACT0 Q01 pure ownership test — PS-123 to PS-126, 2026-10-03 19:01:29 UTC

T0/off cliff ordinary root registration under R209 and the existing ACT0 PR-219 preparation. These are PROVISIONAL local supervision bounds for one exact, independently qualified stdlib-only Q01 firing. They are not a person's deadline, a spending ceiling, provider or database permission, an ACT acceptance floor, or an observed runtime. D's successor-support door15772/dcf27c18997fe1991b526a00e847a06ec157d9c4c9386b0ed7ed0811d20efe6c closes QP-F1/F2 at source/operation scope; actual evidence remains UNRUN at registration.

| ID | Exact value and consumer | Purpose and failure/revision rule |
|---|---|---|
| PS-123 | Child wait15seconds in the frozen Q01 parent10530/1732b588e20c78d39fb3984276119e0f157ec22ba2c5cba8f38f147fb9ab6a12 | Bound the single isolated one-method test. Timeout stays a setup failure even if later retirement succeeds; retain native status and partial output. No automatic retry or silent extension |
| PS-124 | Owned child process-group TERM grace2seconds | Allow retirement of the process actually created; record signal/wait errors separately. A late successful test cannot erase a supervisor failure |
| PS-125 | Owned child process-group KILL/reap grace2seconds after PS124 | Bound the next retirement observation. Live or unreaped custody remains owed and nonpositive; this is not an OS scheduling guarantee or arbitrary-descendant containment |
| PS-126 | Outer parent wait30seconds in frozen outer5820/188bdfc0a2f96ac15df3fde3042e321fe461a1371eeb8702492106d0e9fbfc10 | Nonterminating observation only: the outer sends no signal and cannot pre-empt the parent's retirement. A live parent leaves partial streams, its PID and explicit executing-hand/root responsibility. Missing or inconsistent receipts cannot pass |

Only root's separate exact run charge arms execution. Proposed bounds allow finite evidence collection without treating a hung or failed test as protection proven; resource responsibility remains visible. Retain actual elapsed times, native exits and capture identity/mode evidence. Revise only after a concrete observed need and a reviewed successor; do not repeat the test merely to improve its reported result. The founder may strike these settings. Q39-Q44 and all specific safety, privacy, real-world and paid-run holds remain.


## ACT0 owned-support pure incumbent baseline — PS-127 to PS-131

T0/off cliff ordinary registration under founderR209 and ACT0 PR-219. These are PROVISIONAL local test values for the exact two-method, intercepted-native baseline in witnesses/act0-owned-support-2026-10-04. They are not person-facing clocks, real-campus values, paid-run permission, acceptance floors or observed runtime. Source/operation review and the separate exact root dispatch still precede execution. The Q01 settings and completed capture homes confer no authority for this exercise.

| ID | Exact value and consumer | Reason and failure/revision rule |
|---|---|---|
| PS-127 | Child wait15seconds in proposed parent10927/fbdf68d38757cebe4688507abe72dd98dd778525c4de283f08eb307f93ae569f | Bound one isolated two-method baseline with no actual Docker/SQL/native fixture. Timeout remains setup failure even after eventual retirement; preserve raw evidence, no automatic replay or silent extension |
| PS-128 | Owned child process-group TERM grace2seconds | Observe retirement of the child actually created. Record signal/wait errors; a later child result cannot erase supervisor failure |
| PS-129 | Owned child process-group KILL/reap grace2seconds after PS128 | Bound subsequent retirement observation. Live/unreaped custody remains owed and nonpositive; no arbitrary descendant or OS scheduling guarantee |
| PS-130 | Outer parent wait30seconds in proposed outer5898/f314a7e01fb2622909db2c31aa7f43fdb83a4d65befbeb5ff5c86b529a7efb72 | Nonterminating observation only. Never signal the parent or interrupt its child retirement. A live parent retains explicit executing-hand/root responsibility and partial output; missing/inconsistent receipts cannot pass |
| PS-131 | Synthetic baseline worker33 and derived port5534, with exactly two fictional migration buffers and five intercepted command intents per selected method | Make the incumbent's actual planning deterministic while intercepting every subprocess.run. These are mocked command operands only: no port is bound, image selected for use, Docker command executed or migration installed. The unchanged helper's600/120second call operands and mocked readiness/sleep are retained source facts, not armed native budgets. Unexpected sequence/input is setup debt, never intended red |

A child native1 and full expected final AssertionError may establish the narrow incumbent defect only after independent source-located evidence review. Parent/outer native0 BASELINE_CAPTURED denotes custody, never passing unit tests or repaired support. Future owner/capture unit fixtures, their provisional numbers and the actual ACT apparatus require their own exact qualification/registration; this entry grants none. The founder may strike these values. Q39-Q44 and all specific holds remain unchanged.


## ACT0 future pure support units — PS-132 to PS-136

Clock: 2026-10-03 22:01:33 UTC. T0/off cliff ordinary root registration under R209 and PR-219. These PROVISIONAL numbers govern the prepared local stdlib-only support-unit operation and its separately reviewed focused IS-F1/IS-F2 regression addition. They do not constrain platform ambition, impose a spending ceiling, select a person's deadline or authorize any actual database, provider, paid run, activation or native ACT fixture. All future execution remains unarmed until the actual complete source and operation are independently qualified and dispatched.

| ID | Exact value and consumer | Reason and failure/revision rule |
|---|---|---|
| PS-132 | Child wait60seconds for the one future-only support-unit invocation | Permit the 24 existing controls and the separately qualified two focused regression methods, including fresh mocked128-migration fixtures and real stdlib observer cases. No actual DB readiness wait occurs. Timeout remains setup/supervision failure; retain actual partial output and do not omit a control or weaken an assertion to fit. No automatic retry or silent extension; concrete measured need permits a reviewed successor |
| PS-133 | Owned child process-group TERM grace2seconds | Observe retirement of the process actually created. Signal/wait errors remain separate failures; later test completion cannot erase them |
| PS-134 | Owned child process-group KILL/reap grace2seconds after PS133 | Bound the next observation while retaining live or unreaped responsibility. This is neither arbitrary-process authority nor an OS scheduling guarantee |
| PS-135 | Outer controller wait90seconds, with no termination signal | Exceed the nominal60+2+2 child supervision path while preserving controller custody. A live controller leaves PID and partial streams and explicit executing-hand/root responsibility. No pre-emption, abandonment, alternate home or reconstructed success |
| PS-136 | Pure owner fixtures: synthetic worker33/derived port5534; mocked command timeout7seconds; at most2 scripted readiness attempts; nominal scripted elapsed0.001seconds or7.0seconds for timeout | These are deterministic fictional command/result inputs in the pinned R2-A1 fixture, and may be reused unchanged by the focused regression. No port is bound, Docker socket opened, migration installed or actual duration measured. The128 fictional migration buffers,2 declared generations and actual operation counts are source inventory, not real capacity or policy. Native ACT settings require their own selection and qualification |

The current future-operation proposal53248/6185a8cc9c14f910b6a06d01dde6e5b93aac257706e2ba11cf14acbaad985eff is source-ready with explicitly unbound source/admission/final-command inputs. Extending its selector/input closure to the two new controls requires a distinct reviewed successor; this registration alone does not alter or execute that proposal. The accepted R2-A1 oracle55237/1589c1760ea7597c6702035875c07e8e34d9cea748e35c9272274bbb0bccc0c8 remains unchanged. Old Q01 and baseline PS123-131/capture homes are complete and not reused. The founder may strike these settings; Q39-Q44 and all specific holds remain.
