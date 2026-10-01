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
