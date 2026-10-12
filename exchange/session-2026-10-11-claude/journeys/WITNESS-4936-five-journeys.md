*Saved verbatim by the orchestrating hand from worker 4936's SubagentHandback message (the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 11:47 IST, 2026-10-11. Disclosure: the text below is the witness's own; nothing added or removed. Its scratch drivers and logs stay in the session scratchpad and are not part of the record.*

**Witness 4936: the five essential journeys and their failure paths, driven on main `a2eed0dfb`**

Every drive ran on a `git archive` export in scratch, with the walled directories deleted unopened and `SPINE_TEST_WORKER=4936`. Container `spine-intake-test-pg-4936` was removed at the end (`docker ps -a` for that name printed nothing). The worktree's `git status --short` is the same as at session start. Local Python is 3.14.3; CI runs 3.12.

**The five journey tests, one run each**, copied from the logs:

| journey | result |
|---|---|
| 1 | `Ran 1 test in 19.005s`, `OK` |
| 2 | `Ran 1 test in 18.532s`, `OK` |
| 3 | `Ran 1 test in 27.694s`, `OK` |
| 4 | `Ran 1 test in 25.216s`, `OK` |
| 5 | `Ran 1 test in 18.295s`, `OK` |

**How I drove.** Nine driver modules sit in `…/scratchpad/4936/drive/`. Each runs against the real FastAPI app through TestClient, the real `worker.beat`, and the living loop's fictional campus. J4 also started the worker as a real process (`python3 -m packages.spine.worker`) and stopped and restarted my own container under it. The model and the SMS wire are stubs.

## Journeys × failure paths

| journey | failure path | what I did | system said / record holds | verdict |
|---|---|---|---|---|
| J1 | ambiguous distress | web: stuck in the elevator; a knife threat. SMS: stranded in a wheelchair; "I want to kill myself" | all four `intake_priority=normal`, no redirect, overlay `none`. SMS reply carries the standing 911 line. The fire control → `tripwire_lexicon`, `engaged` | **gap (P2-a)** |
| J1 | half-finished | `content_text`/`body` of `" "`, `"​"`, `"\n\t"` | **HTTP 500 "Internal Server Error"** on both doors, 0 rows. SMS gets no reply. `""` → 422 fixed sentence | **defect (P2-b)** |
| J1 | resend | the same SMS 3× in one minute; the same web report 2× | SMS #3 "received and is queued — not yet processed" (deferred row). Web: two cards, two receipts | holds (as documented) |
| J1 | interrupted | `GET /api/reports/{own id}` | 404 "Nothing to tell on this report." | holds as ledgered (J-1.interrupted RED) |
| J1 | distress, web render | no session: read the open queue, then `POST /api/reports/{id}/deflection-rendered` | **200 `sealed:true`**. Overlay `engaged→contact_attempted`. Staged `redirect.deflection_sealed` and `redirect.contact_attempted` as `system_job/member_web_surface` | **defect (P1-c)** |
| J1 | distress, SMS | an SMS tripwire report, then render route, handoff, not-campus | render 409 (web-only). Handoff 409 "overlay is 'engaged'". An unowned `manual_required` handoff episode exists that anyone can claim. Card held forever | dead end as ledgered. Ledger sentence stale (P2-d) |
| J1 | flood | 20 web reports, then a distress report | `queued`, `card_id:null`, `report_id:null`, `emergency_redirect:true` | holds as ledgered ("Web, queued: dead end") |
| J1 | person-data, queue and logs | SMS carrying a fictional name and callback 555-0142. Root logging at DEBUG | open queue (no session) serves the name and number in her words, not the sender number. Logs: 2,085 bytes, no number, email or words | queue as declared (Q-13). Logs clean in this run |
| J2 | lapsed session | approve with a 13-hour-old minted token | 401, `staged_delta: 0`, notice stays `draft` | holds |
| J2 | copied session | cookie reused after logout | `GET /api/console/health` → 200 | holds as ledgered (J-2.interrupted) |
| J2 | wrong routing | `POST …/route` on a confidently routed `active` card; then assign and reassign | **409 "'manual_route' expected the card in 'routing_exception' … something else has moved it"**. Reassign works, but the notice owner stays `seat-loop-desk` and the work order stays with the routed desk | **canon gap (P1-b)** |
| J2 | no on-call seat, nobody acts | an after-hours beat with no `oncall_contacts` row | page organ `unconfigured: oncall_contact`, `pages_sent 0`. An escalation task is open. `/api/console/health` has no field for it; `/api/console/dispatch` shows `pages: []` | **gap (P2-c)** |
| J2 | on-call configured | inserted the campus contact, after-hours beat | `pages_sent: 1`, a seam row, nothing sent | holds as ledgered |
| J3 | provider refusal and STOP | approve, then dispatch with one number refused | wren `failed` plus a high-need last inch. nadia `endpoint_suppressed/opted_out`. okafor and tam `gateway_accepted`. High-need page: 0 (no contact) | holds (page: see P2-c) |
| J3 | person-data in a notice | the report carried a fictional name and number | wire bodies carry neither. Notice is template-filled from graph nodes | holds |
| J3 | guidance received | opened the reached resident's `/n/{token}` | SMS says "Open the link … for what is known". Page: "Owner: seat-loop-desk … The notice's own content is not published here yet." | ledgered in part (P2-f) |
| J3 | last inch walked | resolved wren's task, then 2 beats | one row, resolved, none reopened | contradicts G-J3-e RED (P2-d) |
| J3 | corrected notice | correction names tam; tam texts STOP; confession; beat | confession `safety_adjacent:true` → tam `endpoint_suppressed`, nothing on the wire. A last-inch task opens for a named human | holds (accountable human) |
| J3 | stale approval | a resident added to the hall after signing (seat saw `recipient_count 4`) | sent to the same 4 (3 accepted, 1 suppressed). The newcomer gets nothing and nothing surfaces it | gap, unledgered (P2-e) |
| J4 | restart between steps | standing worker, `--interval 2`; `docker stop`, 5 s, `docker start` of my container | log: "the world failed (OperationalError) — reconnecting in 30s", then a fresh beat. Mark advanced 06:06:40→06:07:12. SIGTERM exit 0 | **holds; contradicts the J-4 row (P2-d)** |
| J4 | member during the outage | `POST /api/reports`, `POST /webhooks/sms/inbound` | **both 500. Report not stored. SMS sender gets no reply and no 911 line.** Safety posture → `elevate_safety_line:true` | **defect (P1-a)** |
| J4 | operator during the outage | `GET /api/console/health` | 500, raised in `require_operator` | declared ceiling (`test_health_seam.py:483`) |
| J5 | foreign campus | a second synthetic campus's report through the real door; asked from the campus-1 app with a campus-1 seat | notices, ledger, export, holds, late-disposition, emergency-handoff, report read, render: all 404. Evidence: 200 with nothing of it. Queue: absent. Campus-1 cookie on a campus-2 process: 401 | holds |
| J5 | export reach | export of one card | 34 events, 2 distinct cards, one reporter email and one SMS number from another report. No report words | holds as ledgered (G-A16-c RED) |
| J5 | rewrites, CLI in its own process | honest bundle; tail dropped (with and without head); middle event deleted; duplicated; two payloads swapped; one card removed; a foreign CA | honest exit 0. Every rewrite exit 1. Head-pinned tail: `RED [truncation]`. Delete, duplicate, card removed: `RED [chain]`. Swap: `RED [canonical]`. Foreign CA: `[timestamp]` unverified | holds |

## Findings, in grade order

**P1-a: when the database is down, the SMS door returns no 911 line and stores nothing; the web door also 500s.**
- **Evidence:** drive D4.2: both doors answered 500. `sms_inbound` (`packages/spine/api/app.py:769-829`) catches nothing around `submit_report`. Its safety line exists only in the returned reply (`app.py:824-829`). Its own law says the line rides "ALWAYS, before any classification" (`app.py:231-235`).
- **Ledger:** no row names intake during a database outage. My search for "database down", "database outage", "dead database" and "no reply" found none.
- **Why P1:** "the standing 911 line" is claimed built under J-1.distress and AC-4.
- **Smallest cure:** catch `damper.WORLD` in both intake routes. Answer 503 with a fixed reply that leads with `SMS_EMERGENCY_REDIRECT` and says the message could not be recorded. Add a witness that stops the database and asserts that reply.

**P1-b: a confidently routed card has no human override, though canon says "a human can always override".**
- **Evidence:** `ARCHITECTURE.md:289`. `console_api.py:1212-1256` refuses unless `routing_exception`. Drive D2.3: 409 with a sentence that is false in this case ("something else has moved it"). After reassign, the notice owner and the work order still name the routed desk.
- **Ledger:** L-S3 is GREEN and reads the override as built ("J-1.ambiguity and R-S3"). No row names the narrowing. A grep of `DECISIONS.md`, `FORKS.md` and `exchange/RULINGS*` found no ruling that narrows it.
- **Cure:** this collides with canon, so it is a fork for the founder. Either rule the narrowing, or build a re-route act for routed cards that records an override with its reason and moves the notice owner and work order. Meanwhile, fix the 409 sentence and ledger the gap.

**P1-c: anyone can seal a false "the reporter was shown the 911 guidance" event on a web distress card.**
- **Evidence:** drive D1.5. With no session: the open queue serves the `report_id`, the render route answers 200, and two `redirect.*` events are staged as `system_job/member_web_surface`. The overlay moves to `contact_attempted`, the state from which a human's handoff can release the hold. The route concedes this (`app.py:421-423`: "does not authenticate its caller or prove that a person viewed guidance").
- **Ledger:** J-1.distress names only the SMS variant, now refused. R-S1.deflection is GREEN on a narrower claim.
- **Why P1:** it puts a false fact into the chain that the export proves.
- **Cure:** key the render confirmation on a one-time token returned only in the web receipt, not on the id the open queue serves. Ledger the gap now.

**P2-a: distress phrasings outside the lexicon get no redirect and no hold.**
- **Evidence:** drive D1.1. The lexicon (`packages/spine/intake/tripwire.py:49-80`) has no stuck/elevator, knife, or suicide phrasing. With the mind unconfigured on main (worker boot line: "understanding: unconfigured"), the lexicon is the only layer. The SMS 911 line holds.
- **Why it matters:** elevator entrapment is the domain's own emergency, so the orchestrator may weigh this as P1.
- **Cure:** grow the lexicon, one corpus case per phrase, under its own recall-first law (`tripwire.py:24-34`). Whether that needs his word is the orchestrator's call.

**P2-b: a whitespace-only or zero-width body answers 500, not the fixed refusal.**
- **Evidence:** `damper.py:450-452` raises `ValueError` and no handler catches it. Drive D1.2: 500 on both doors, and the SMS sender gets no reply. The route docstring promises a fixed 400 for every validation refusal (`app.py:733-743`). The web button trims whitespace but not U+200B (`web/src/ReportPage.tsx:135`).
- **Cure:** apply `has_visible_character` inside both models' validators.

**P2-c: with no on-call contact, nothing pages and no operator surface says so.**
- **Evidence:** `paging.py:155-162` returns before every sending arm, including the any-hour high-need arm. Drives D2.4 and D3.1: high-need pages 0. `ConsoleHealth` (`console_api.py:553-629`) has no field for it, and dispatch shows `pages: []`.
- **Ledger:** J-4 names only the boot line's omission (door 4553 A6).
- **Cure:** add on-call contact (and wires) configured/unconfigured to `ConsoleHealth`.

**P2-d: three ledger rows say less is built than the tree holds (all understate).**
- **J-4:** "a database restart under a standing worker is not recovered". Drive D4.3 recovered, `worker.py:1743-1754` explains why, and G-J4-d in the same ledger says "Built".
- **G-J3-e (RED):** "today the next sweep opens a NEW task". Drive D3.3 shows it does not; the cure is dated 2026-09-28 at `notify/restore_reach.py:678`.
- **J-1.distress, and `test_journey_1_member_reports.py:97-101`:** the SMS render-forgery sentence (ledger 7ce685586, 2026-09-25) predates the source refusal (83476e3d6, 2026-09-29), and the drive returned 409.
- **Why it matters:** G-rows are "the build's queue" (ledger line 57), so a cured item stays queued.
- **Cure:** a records landing with dated corrections, its door citing these drives.

**P2-e: a person who joins the affected place after the signature is never told by that notice.**
- **Evidence:** drive S.3. `notify/audience_delta.py` says of itself "Pure, unused … No caller".
- **Not a canon breach:** canon's epoch excludes the roster (`ARCHITECTURE.md:903-906`).
- **Ledger:** unledgered; "delta" appears 0 times in the ledger.
- **Cure:** a ledger row, and an operator-visible count of people affected since signing.

**P2-f: the guide step delivers no guidance.**
- **Evidence:** the SMS points to the link for "what is known", and the page says the content is "not published here yet" (`app.py:1306-1307`).
- **Ledger:** J-3 says the page has no content, but not that the SMS defers to it.
- **Cure:** say so in the J-3 row.

**P3s:**
- The SMS tripwire reply repeats itself: "Your report was still received. Your report was received." (`app.py:241` plus `app.py:814-825`). The test checks only `startswith`.
- SMS "stop." and "Stop texting me" are filed as reports, and the sender is told "Your report was received" (exact match at `app.py:750-752`).
- The recipient page names its owner by a seat id, "Owner: seat-loop-desk." (`app.py:1301`), which a resident cannot read.

## Ledger rows my drives touch

| state | row | honesty |
|---|---|---|
| AMBER | J-1 | honest |
| AMBER | J-1.distress | dead end honest; SMS sentence stale; web forgery unnamed |
| RED | J-1.interrupted | honest |
| AMBER | J-1.ambiguity | not driven |
| RED | J-1.appeals | not driven (no surface exists) |
| AMBER | J-2.interrupted | honest |
| AMBER | J-2.unavailable | honest in substance; console silence unnamed |
| GREEN | L-S3 | override narrower than canon, unnamed |
| AMBER | J-3 | honest; P2-f |
| AMBER | J-3.delivery | honest |
| AMBER | J-3.stale-approval | honest as far as it goes; roster arrival unnamed |
| RED | G-J3-e | stale |
| AMBER | J-4 | stale against G-J4-d |
| AMBER | G-J4-d | understates; it is driven |
| AMBER | J-5 | honest |
| AMBER | J-all.privacy | honest |
| RED | G-A16-c | honest |
| GREEN | R-S1.deflection | true as stated; web forgery outside it |
| AMBER | AC-4 | P1-a and P1-c bear on it |

## What I could not drive or establish

- No uvicorn process, no browser, no assistive technology, no real provider: TestClient only, as the ledger says of every door.
- A page acknowledged by a seat other than the on-call contact: not established. My request body carried an extra field and got 422.
- The page ack timeout, and an operator who never acts past the first escalation: the clocks read the database clock, and I did not backdate rows.
- The moved-out half of the stale approval: the mirror's append-only and unique constraints refused my attempts, which is itself correct.
- A send crash or abandoned claim, a restore, a crash between the pipeline seal and the advance (witnessed elsewhere), U3 abstention, SMS reserved words, appeals (no surface).
- For the tail drop without `--head`, I captured the exit code (1) but not the verdict line. That result comes from this one bundle, where the dropped event broke a card's root. It is not a general guarantee: the verifier itself says tail truncation is undetectable without `--head`.
- Log cleanliness is one run's records at DEBUG, not a scan of every path.

Scratch drivers and logs (no report file written): `/private/tmp/claude-501/-Users-deepankerseth-Work-Libration-AI-Platform--claude-worktrees-libration-phase-1-784211/aa26989d-8186-45a9-ad0a-25bf7602d819/scratchpad/4936/drive/` and `…/scratchpad/4936/d1.log`, `d1b.log`, `d2.log`, `d3.log`, `d4.log`, `d5.log`, `worker4.log`.
