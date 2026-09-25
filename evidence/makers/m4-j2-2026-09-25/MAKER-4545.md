*Landed copy: 5 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` in this copy (records door 4537, B4: the account name in such a path is person-data by shape); nothing else differs from the report the agent wrote.*

# MAKER REPORT — M-4, journey rehearsal 2 of 5: Operator, accepting responsibility (maker 4545)

Maker: Opus 5.5 (xhigh), worker 4545. I spawned no agents. I wrote only in my worktree `~/Work/.libration-platform-worktrees/m4-j2-4545`, in `<scratchpad>/4545/` and in this report. Here `<scratchpad>` is `/private/tmp/claude-501/-Users-<user>/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad`. I used my own container, `spine-intake-test-pg-4545`, and no other. Before any command chain I read the brief whole, `exchange/THE_HANDOFF.md` §2, §3 and §8 (with §8.8), `exchange/TESTING_DOCTRINE.md` whole, the three base modules whole, the six ledger rows and doors 4549 and 4550's refusals of the sibling units.

## The tip

- **Pinned at `2026-09-25T10:37:19Z`** (`date -u`), after `git fetch origin`. `git rev-parse origin/main` returned `d96e4277c8b1bf72ea762a0dcefe0bf117b00764`.
- **U11i is on it.** `git show origin/main:packages/spine/notify/correction.py` at lines 203–206 reads `RETURN_HOLDS = ("reopen_not_sealed", "correction_not_sealed", "correction_unreadable", "awaiting_confession", "last_inch_open", "never_sent", "no_last_inch", "unreached", "reach_unreadable")`. That is nine words, counted in the quoted tuple.
- **Worktree.** The brief's command, `git -C "~/Work/Libration AI Platform" worktree add -b claude/m4-j2-operator-accepts-4545 ~/Work/.libration-platform-worktrees/m4-j2-4545 origin/main`, printed `HEAD is now at d96e4277 evidence, exchange: M-2b + M-3b's doors (4535 SAFE, bypass 4536 NO), the maker's report, register entry 4, the log line`.
- **Main moved while I worked** (see open concern 1). At commit time `origin/main` was `94a280e3`. `git log --oneline d96e4277..94a280e3` lists 4 commits: journey 5's three commits `91c21ce9`, `e85babfc` and `c4e937b7`, and its evidence commit `94a280e3`. They touch `ARCHITECTURE_MAP.md` (+2/−1 on the same count line mine moves), `exchange/CAPABILITY_LEDGER.md` and `test_journey_5_verifier_establishes.py`. I built on the pinned tip, as the brief says.

## The unit

One module, `packages/spine/tests/test_journey_2_operator_accepts.py`: 792 lines, one class `OperatorAccepts`, one method `test_an_OPERATOR_ACCEPTS_RESPONSIBILITY_and_a_STRANGER_VERIFIES_IT`. It is ONE fictional morning on the living loop's campus (Loop Hall), in the order of the table below.

**Which side of the line each act is on:**
- Every human act is an HTTP route with a session cookie behind it.
- Every machine act is `worker.beat`, whose calendar seam is the REAL campus window: `window.assemble_window` over 0119's ratified row. That window says `after_hours` at the story's 07:00 local time, and the module asserts it.
- Three things are neither, and the docstring names each:
  1. The fixture. It is the living loop's campus, lifted with attribution: hall, annex, desk, four residents with SMS numbers, and the hall's timezone. It adds one on-call contact and one extra seat.
  2. A mid-story directory UPDATE that marks the extra seat as left. This is an HR act no organ performs.
  3. An aged token minted with `session.mint_token`'s `now`.
- Everything else is a read.

**Reused, not re-typed.** The module reuses the living loop's `_sign_in`, `_report`, `_notice_of`, `_work_orders_of`, `_authority`, `_skeptic` and `tearDownClass`, and its `_confident`, `_scripted_prompt`, `FakeWire`, `EP`, `SEAT`, `OTHER_SEAT`, `PW` and `RELEASE`. It also reuses the verifier arc's `VERIFIER`.

| leg | ledger row | property asserted | refusal asserted |
|---|---|---|---|
| ① the routed card | J-2 | BEAT 1: understood 1, drafted 1, work order drafted 1. The card is `(active, owner_assigned)`. The draft notice is `('draft', 'seat-loop-desk')`. One work order, `linked`, with `their_ref == wo_id` (our own store). In the verified bundle, `route.resolved`'s `owner_ref` is the desk. | The next beat drafts 0 work orders, opens 0 routed clocks and sends 0 pages, and the card still has one work order. |
| ② unavailable staff | J-2.unavailable | At 07:00 the routed clock opens one task and the page lane sends one page: `(card, 'escalation_task', 'seam', 'loop-oncall')` on the gated dispatcher read. The page's sealed payload keys are exactly `ack_deadline, channel, contact, kind, page_id, subject_id, subject_kind`, so it carries no member. A named seat answers the page. | A body on the page ack is 422 and a second ack is 409. After the ack, `/stale` still lists exactly `['card_waiting_owner_assigned']` for the card. The clock is resolved once (200); a second resolve is 409. `resolved_by` is the assignee. |
| ③ the interrupted session | J-2.interrupted | Sign-in's `Set-Cookie` carries `Max-Age=43200`, `HttpOnly`, `SameSite=strict` and `Path=/`. Signing in again restores the act. | No cookie, a token minted 12 h + 1 s ago and a forged token (first character changed) give one identical `(401, text)` set on `POST …/assign`. Zero assignment rows are written. A seat signed in, then disabled in the directory, answers `whoami` 401. **The seam, witnessed:** after `logout` the client's `whoami` is 401, but the copied token still answers 200. |
| ④ acceptance | J-2 | The dispatcher assigns (`assigned_by` = dean-rivera). The seat never answers, so the dispatcher redirects with a typed reason (`reassigned_by` = dean-rivera). `r-okafor` signs in and acknowledges. The card is `('active', 'acknowledged')`. The rows are `[(ops-lead, reassigned), (r-okafor, assignee_acknowledged)]`. | Refusals and statuses: `assigned_by` in the body 422; a ghost seat 409; a departed seat 409, with no assignment written by these three; a second assignment 409; the dispatcher acknowledging 403; a blank redirect reason 422; acting on the redirected-away row 409. |
| ⑤ the ten acts with no screen | J-all.inaccessible, J-1.ambiguity | Each act moves what it exists to move. **instruction:** the column holds the line and `typed_by` is the session. **close:** `done` → `('active','work_done')`. **attest-verification:** → `verified_resolved`. **corrections:** `issued_by` is the session, and the correction is sealed after a beat. **confessions:** posted by `ops-lead`, but `approved_by` is dean-rivera, the correction's human (C1b); it flies to the harmed resident. **ratify:** card B → `triaged`, then organ 6 routes it to `(active, owner_assigned)`. **withdraw:** B's signed notice → `withdrawn`. **route:** card C `routing_exception` → `(active, owner_assigned)`. **not-campus:** card D → `closed_not_campus`. **reopen:** D → `reopened_for_correction`. | Per act: the instruction after signature is 409 and the line stands; a close cause `fixed` 422, a second close 409; attest before done 409; a correction naming an event not on the card 404, and the id is not echoed; a confession with a past expiry 422, a second confession 409; ratify with no session 401 and with `actor_ref` in the body 422; withdraw of an unsigned draft 409; a manual route on card A 409; not-campus with no session 401; reopen of card A 409. **The screens:** `{seg for seg in NO_SCREEN + WITH_SCREEN if re.search(rf"/{seg}\b", s) for some non-test .ts/.tsx s under web/src}` equals exactly `{assign, acknowledge, reassign, dispatch}`. None of the ten is found, and the dispatcher lane's four routes are. |
| ⑥ the stranger | J-2, J-all.privacy | Cookieless `GET` on `/dispatch`, `/escalations`, `…/ledger` and `…/export` each answer the same flat text as ③'s 401. BEAT; then `_skeptic`: the route's export is written to a file and the published CLI runs in its own process with `--ca` and `--head`, giving exit 0, `GREEN:` and `head pinned and reached`. Card A's 19-word story is in order. EVERY human-actor event on the campus, plus every event whose word is in the module's `spoken` set (15 words, which include the machine's `route.resolved`), is compared as a sorted list of `(card, literal, actor_type, actor_ref)` against 23 expected tuples (A: 13, B: 5, C: 2, D: 3). `assign.reassigned` is from ops-lead to r-okafor. | A copy of the bundle with `assign.acknowledged`'s `actor_ref` changed to dean-rivera goes through the same CLI in its own process with the same pins: exit 1, `RED [canonical]`. |

The three counts above are driven by an `ast` walk of the committed module, not typed. The walk found the story tuple (19 words), the `spoken` set (15), and the expected list (23 tuples, split by card label A 13 · B 5 · C 2 · D 3 = 23). Its output was `card A story words: 19`, `spoken set size: 15` and `expected tuples: 23 {'A': 13, 'B': 5, 'C': 2, 'D': 3}`.

**RED-first, measured (the doctrine's rule):** 27 one-hunk sabotages of product code, each applied in my worktree, the module run alone on container 4545, the file restored by `git checkout --` and its blob proven equal to `HEAD:<file>` before the next hunk. **All 27 RED on the final bytes; none survived.** Counts driven: `grep -c '^s[0-9][0-9]-' sab3.log` → 27; lines with `exit=1` → 27; `restored: blob==HEAD:True other-dirty=[]` → 27. The driver is `<scratchpad>/4545/sab.py` (never committed); each run's full output is `<scratchpad>/4545/<σ>.run.txt`.


| σ | file (one hunk) | run line (copied from `sab3.log`) | first failure (truncated at 150 chars) |
|---|---|---|---|
| s01-notice-owner-not-the-route | `packages/spine/worker.py` | `exit=1 Ran 1 test in 25.393s FAILED (failures=1)` | ["AssertionError: Tuples differ: ('draft', 'seat-nobody') != ('draft', 'seat-loop-desk')"] |
| s02-no-work-order-drafted | `packages/spine/worker.py` | `exit=1 Ran 1 test in 27.967s FAILED (failures=1)` | ['AssertionError: Tuples differ: (1, 1, 0) != (1, 1, 1)'] |
| s03-routed-clock-never-breaches | `packages/spine/escalation.py` | `exit=1 Ran 1 test in 25.239s FAILED (failures=1)` | ["AssertionError: 0 != 1 : {'notice_tasks': 0, 'card_tasks': 0, 'ack_tasks': 0, 'routed_tasks': 0}"] |
| s04-page-window-gate-inverted | `packages/spine/paging.py` | `exit=1 Ran 1 test in 28.484s FAILED (failures=1)` | ["AssertionError: 0 != 1 : {'stale_pages': 0, 'pages_sent': 0, 'quarantine_pages': 0, 'high_need_pages': 0, 'reason': 'window_open'}"] |
| s05-page-seal-carries-a-reporter | `packages/spine/paging.py` | `exit=1 Ran 1 test in 32.136s FAILED (failures=1)` | ["AssertionError: Lists differ: ['ack[31 chars]', 'kind', 'page_id', 'reporter', 'subject_id', 'subject_kind'] != ['ack[31 chars]', 'kind', 'page_id', |
| s06-page-ack-closes-the-task | `packages/spine/paging.py` | `exit=1 Ran 1 test in 25.541s FAILED (failures=1)` | ["AssertionError: Lists differ: [] != ['card_waiting_owner_assigned']"] |
| s07-page-acked-twice | `packages/spine/paging.py` | `exit=1 Ran 1 test in 29.676s FAILED (failures=1)` | ['AssertionError: 200 != 409'] |
| s08-expired-token-accepted | `packages/spine/api/session.py` | `exit=1 Ran 1 test in 24.479s FAILED (failures=1)` | ['AssertionError: Items in the first set but not the second:'] |
| s09-directory-disable-ignored | `packages/spine/api/session.py` | `exit=1 Ran 1 test in 24.575s FAILED (failures=1)` | ['AssertionError: 200 != 401 : a seat that has left still acts on the token it held'] |
| s10-session-ttl-24h | `packages/spine/api/session.py` | `exit=1 Ran 1 test in 23.803s FAILED (failures=1)` | AssertionError: 'Max-Age=43200' not found in '<the Set-Cookie header — a test token signed with the fixture secret; not reproduced>; HttpOnly; Max-Age=86400; Path=/; SameSite=strict' |
| s11-logout-leaves-the-cookie | `packages/spine/api/session.py` | `exit=1 Ran 1 test in 22.233s FAILED (failures=1)` | ['AssertionError: 200 != 401'] |
| s12-expired-told-apart | `packages/spine/api/session.py` | `exit=1 Ran 1 test in 23.168s FAILED (failures=1)` | ['AssertionError: Items in the first set but not the second:'] |
| s13-validate-at-assign-off | `packages/spine/assign/store.py` | `exit=1 Ran 1 test in 22.966s FAILED (failures=1)` | ['AssertionError: 200 != 409 : {\'assignee_ref\': \'loop-nobody\', \'ack_minutes\': 30}: {"assignment_id":"b98bb356-c1c2-4819-a05b-e77fcd73fdf1","assi |
| s14-anyone-acknowledges | `packages/spine/api/console_api.py` | `exit=1 Ran 1 test in 24.694s FAILED (failures=1)` | ["AssertionError: 200 != 403 : the dispatcher minted the assignee's acceptance"] |
| s15-acceptance-sealed-as-dispatcher | `packages/spine/assign/store.py` | `exit=1 Ran 1 test in 28.881s FAILED (failures=1)` | ["AssertionError: Lists differ: [('A'[30 chars]n', 'dean-rivera'), ('A', 'assign.assigned', '[1128 chars]du')] != [('A'[30 chars]n', 'r-okafor'), ('A' |
| s16-instruction-typist-not-session | `packages/spine/api/console_api.py` | `exit=1 Ran 1 test in 24.859s FAILED (failures=1)` | ["AssertionError: 'the-machine' != 'dean-rivera'"] |
| s17-done-close-walks-nothing | `packages/spine/workorder/store.py` | `exit=1 Ran 1 test in 27.445s FAILED (failures=1)` | ["AssertionError: Tuples differ: ('active', 'acknowledged') != ('active', 'work_done')"] |
| s18-confession-approver-another-seat | `packages/spine/notify/confession.py` | `exit=1 Ran 1 test in 27.204s FAILED (failures=1)` | ["AssertionError: Tuples differ: ('ops-lead', 'ops-lead') != ('dean-rivera', 'ops-lead')"] |
| s19-approval-sealed-as-machine | `packages/spine/notify/compose.py` | `exit=1 Ran 1 test in 31.805s FAILED (failures=1)` | ["AssertionError: Lists differ: [('A'[272 chars]d', 'system_job', 'worker.beat'), ('A', 'notic[898 chars]du')] != [('A'[272 chars]d', 'human', 'dean-r |
| s20-extra-approval-by-second-seat | `packages/spine/notify/compose.py` | `exit=1 Ran 1 test in 31.806s FAILED (failures=1)` | ["AssertionError: Lists differ: [('A'[353 chars]A', 'notice.approved', 'human', 'ops-lead'), ([943 chars]du')] != [('A'[353 chars]A', 'page.acknowledg |
| s21-export-ungated | `packages/spine/api/console_api.py` | `exit=1 Ran 1 test in 31.435s FAILED (failures=1)` | ['AssertionError: \'{"events":[{"event_id":"b96dcc75-7e40-4098-[137099 chars]6}]}\' != \'{"detail":"this seat has no witnessed sessi[118 chars]y."}\'  |
| s22-dispatch-lane-ungated | `packages/spine/api/console_api.py` | `exit=1 Ran 1 test in 26.796s FAILED (failures=1)` | ['AssertionError: 200 != 401 : {"pages":[{"page_id":"da5c2522-38fd-4468-bc16-2d05460e1f10","subject_kind":"escalation_task","subject_id":"49b1d40a-2d1 |
| s23-verifier-canonical-skipped | `verifier/verify_libration_export.py` | `exit=1 Ran 1 test in 30.248s FAILED (failures=1)` | ['AssertionError: 0 != 1 : GREEN: 4 anchored card(s); all 84 events covered and verified against your CA bundle(s) (head pinned and reached)'] |
| s24-correction-miss-echoes-id | `packages/spine/api/console_api.py` | `exit=1 Ran 1 test in 28.974s FAILED (failures=1)` | ['AssertionError: \'00000000-0000-4000-8000-00000000d0e2\' unexpectedly found in \'{"detail":"no sealed correction is readable for that id on that car |
| s25-stale-answered-twice | `packages/spine/escalation.py` | `exit=1 Ran 1 test in 27.896s FAILED (failures=1)` | ['AssertionError: 200 != 409'] |
| s26-reopen-guard-open | `packages/spine/statespec/model.py` | `exit=1 Ran 1 test in 35.290s FAILED (errors=1)` | ERROR: psycopg.errors.CheckViolation: new row for relation "cards" violates check constraint "cards_prior_terminal_check" (at the reopen of card A) |
| s27-ratify-ignores-a-named-actor | `packages/spine/api/console_api.py` | `exit=1 Ran 1 test in 33.187s FAILED (failures=1)` | ['AssertionError: 200 != 422'] |

**Not sabotaged, so not measured:**
- the manual route's refusal and attest-before-done's refusal (each, as read, a guard beside the engine's compare-and-swap);
- withdraw of a draft (its layers were not read);
- the instruction's 409 (0106's trigger, a migration);
- one page per subject (0120's `page_one_per_subject`);
- one work order per card (0040's lease).

## Legs not walked (row, and the mechanism missing)

| ledger row | leg | why it is not walked |
|---|---|---|
| J-2.unavailable | the assignment's own ack clock (`assign.stale_escalated`) | **Nothing is missing; this was my choice.** `AssignIn.ack_minutes` is `gt=0`. `console_assign_card` sets the deadline as `datetime.now(timezone.utc) + timedelta(minutes=…)`, and `escalation.sweep_stale`'s third arm compares `a.ack_deadline < now()` on the database clock. A breach therefore needs at least a real minute. The rehearsal does not sleep. Walking it would add a 61-second wait to shard 6. |
| J-2.unavailable | the page's own ack clock (`page.stale_escalated`) | Built, not walked, for the same reason: 0120's `oncall_page_ack` is 30 minutes on the database clock. |
| J-2.unavailable | a delivered page | **Missing:** a pager wire. 0120's CHECK admits only `channel = 'seam'`, and `paging.py` says a page row claims "never that anything physical was sent". ② witnesses the seam. |
| J-2.unavailable | backups and the shield officer's backup seat | **Missing:** no organ reads the `backups` that `route.resolved` seals (the journeys map, J2 (c)). The shield officer's backup seat does not exist (G-A16-b). |
| J-2.interrupted | server-side session revocation | **Missing:** a session store, or a short TTL with refresh. `session.py::logout` says "Server-side revocation … is the T1 seam". ③ witnesses its absence: a copied token outlives logout. |
| J-all.inaccessible | screens for the ten acts; an assistive-technology run | **Missing:** both. ⑤ pins each screen's absence. No AT run exists (AC-7). |
| J-1.ambiguity | a U3 step that ABSTAINS | Walkable and not walked; card B walks only the ambiguity gap. |
| J-1.outsider (card D) | the return of a reopened not-campus card | **Missing:** a performer for `reopen_verdict_error` (ruling 117). Card D stays `reopened_for_correction`. |
| J-2 | a CMMS vendor | **Missing:** a live adapter. `workorder/stub.py`'s `StubbedVendor` refuses every create. Card A's order is in our own store, closed by a person. |
| J-2 | card A's terminal | Not this journey's walk. D-7's walk to `resolved` is the living loop's; card A stops at `(active, verified_resolved)`. |

## Ledger (verbatim row text proposed; the hand applies it at the landing — I did not edit the ledger)

**No state move is proposed.** Every row stays AMBER, for two reasons:
- The new test is not in E\*. E\* grows only by a dated append to `TESTING_DOCTRINE.md` §8.
- It drives the verifier path that doors 4506 and 4510 could not verify on CI's OpenSSL 3.0.x.

Two companion edits for the hand, both stricter and none weaker:
- (a) Add `"tests/test_journey_2_operator_accepts.py": _OPENSSL,` to `HEDGED` in `packages/spine/tests/test_capability_ledger.py`, as for journey 1 (door 4550 A6).
- (b) If the orchestrator admits the test to E\*: a dated append to `TESTING_DOCTRINE.md` §8. By §2's letter it qualifies. Its entries are the console routes and the worker's beat, and its artifact is the published verifier's verdict in its own process, exit 0 and `GREEN:` asserted. That admission is the orchestrator's decision, not mine.

The evidence column should gain this unit's door report at the path it lands under. It cannot be named now, because the ledger test refuses an untracked path.

W2 below is `tests/test_journey_2_operator_accepts.py::OperatorAccepts::test_an_OPERATOR_ACCEPTS_RESPONSIBILITY_and_a_STRANGER_VERIFIES_IT`.

```
| J-2 | journey | Operator, accepting responsibility (essential journey 2). The journey can be walked by API, and one rehearsal walks it on the campus's real window: the routed card and its work order, the page, the assignment, the redirect, the assignee's acknowledgment, the work closed and attested, ending in an export the published CLI verifies in its own process. Ten console acts have no screen | route:POST /api/console/session/login; route:POST /api/console/cards/{card_id}/assign | tests/test_living_loop.py::LivingLoop::test_the_LOOP_ENDS_AT_RESOLVED_and_a_SKEPTIC_VERIFIES_THE_ROUTE_EXPORT; tests/test_console_dispatch.py::Dispatch::test_the_ASSIGN_act_lands_row_seal_and_the_ack_clock; W2 | n/a | evidence/maps/journeys-2026-09-24.md; evidence/doors/r1-engine-unit-2026-09-24/DOOR-4522.md; <this unit's door report, at landing> | AMBER |
| J-2.interrupted | journey | Failure path, interrupted session for an operator (J2). A 12-hour stateless cookie and re-sign-in; an absent, an expired and a forged session are refused alike; a seat the directory disables stops resolving at once; server-side revocation is a seam (a copied token outlives logout) | route:POST /api/console/session/login; packages.spine.api.session::mint_token | tests/test_session.py::SessionSeamTest::test_an_EXPIRED_session_token_is_refused; W2 | n/a | evidence/doors/u2g-console-text-2026-09-24/DOOR-4472.md; <this unit's door report, at landing> | AMBER |
| J-2.unavailable | journey | Failure path, unavailable staff (J2, J3). Stale clocks open escalation tasks (the routed-unassigned arm is walked by rehearsal; the assignment-ack arm needs a real minute and is not). The after-hours page is a seam with no pager wire. A named dispatcher redirects an unanswered hand-off. The shield officer's backup seat is missing (G-A16-b) | organ:stale; organ:page; route:POST /api/console/escalations/{task_id}/resolve; route:POST /api/console/assignments/{assignment_id}/reassign | tests/test_console_escalations.py::Escalations::test_a_SECOND_close_refuses_409_and_NAMES_THE_OPERATOR_not_the_person; W2 | n/a | evidence/doors/r1-engine-unit-2026-09-24/DOOR-4522.md; <this unit's door report, at landing> | AMBER |
| J-1.ambiguity | journey | Failure path, ambiguity (J1, J2). U3's ambiguity or abstention lands in `triage_review`, and a human ratifies or routes by API; there is no screen | route:POST /api/console/cards/{card_id}/ratify; organ:ratified | tests/test_triage_exits.py::TriageExits::test_the_ratify_route_REFUSES_without_a_witnessed_session; W2 | n/a | evidence/doors/r1-engine-unit-2026-09-24/DOOR-4522.md; <this unit's door report, at landing> | AMBER |
| J-all.inaccessible | journey | Failure path, inaccessible interfaces (every journey). There is automated axe and readability only. Ten acts have no screen, each pinned by the J-2 rehearsal's scan of web/src. No assistive-technology run exists (AC-7) | packages.spine.notify.templates::render_body | tests/test_readability_floor.py::ReadabilityFloorTest::test_EACH_SURFACE_SEPARATELY_meets_AC7s_SENTENCE_LENGTH_floor; W2 | n/a | evidence/doors/w1b-reader-guard-2026-09-24/DOOR-4514.md; <this unit's door report, at landing> | AMBER |
```

(`W2` stands for the witness named above; the hand writes it out in full. J-all.privacy: I propose no change. ⑥ asserts four gated reads and the page seal's key set, which the row's text already covers; J1's pending row text is in flight.)

## Evidence

**1 · the module green, the three base modules green.** Command: `SPINE_TEST_WORKER=4545 PYTHONPATH=<worktree> python3 -m unittest packages.spine.tests.<module>`, from the scratch script `final.sh`, sequential on container 4545. Each line is copied from its own log, `<scratchpad>/4545/final-<module>.log`:
- `test_journey_2_operator_accepts`: `Ran 1 test in 27.257s` / `OK`
- `test_full_loop_rehearsal`: `Ran 1 test in 26.524s` / `OK`
- `test_living_loop`: `Ran 20 tests in 54.721s` / `OK`
- `test_walk_join`: `Ran 1 test in 24.190s` / `OK`

The walls' two for added SQL, run although `test_tenancy_guard` skips `/tests/` (its lines 566 and 618):
- `test_tenancy_guard`: `Ran 11 tests in 23.116s` / `OK`
- `test_suite_integrity`: `Ran 6 tests in 28.470s` / `OK`

**Disclosed: `test_suite_integrity` was RED on my first cut.** `FAIL: test_every_DB_TOUCHING_TestCase_BUILDS_ITS_OWN_DATABASE … ['test_journey_2_operator_accepts.py::OperatorAccepts'] != []`. My class borrowed the living loop's `setUpClass` (which calls `start_db()`) but spelled `psycopg.connect(db_util.DSN …)` in its own body, and the AST rule cannot see a `start_db()` inside a borrowed classmethod. I did not change how the database is reached to get past the scan. I gave the class its own `setUpClass` with an explicit `db_util.start_db()` and lifted the campus with attribution, as journey 1 does. Then I re-ran everything, including all 27 sabotages, on the final bytes.

**2 · discovery and the map.**
- **Discovery.** I did not run `python3 evals/statespec_shards.py` bare: that runs every shard on containers 1–6, which is the full suite and other workers' names. I called its own `discover()`, `partition(m, 6)` and `check_complete()` (sys.path pointed at `<worktree>/evals`). Output, verbatim: `discovered modules: 126 | names it: True` · `shard sizes (6): [21, 21, 21, 21, 21, 21]` · `its shard: [6]` · `check_complete problems: []` (exit 0). On main after journey 5's landing the count will be 127 and the partition moves (open concern 1).
- **The map.** `python3 tools/archmap.py --check` before regeneration gave exit 1, with `committed: **131 files** (… 125 match test*.py …)` / `generated: **132 files** (… 126 match test*.py …)`. The map lists test files, so the brief's "expect unchanged" does not hold here, as it did not for journey 1. I regenerated it with `python3 tools/archmap.py > ARCHITECTURE_MAP.md` (exit 0). After that, `--check` printed `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration` (exit 0). The diff is `2 1 ARCHITECTURE_MAP.md`: the count line 838 and one added line 903, `- \`test_journey_2_operator_accepts.py\``.

**3 · the separate-process verification.** The driver `<scratchpad>/4545/stranger.py` runs the module unchanged and records each call the module makes to the published verifier through `subprocess.run`. Output, verbatim (temp paths as the module made them):
```
STRANGER CMD: ~/Work/.libration-platform-worktrees/m4-j2-4545/verifier/verify_libration_export.py /var/folders/m_/gyw4n2rx4dx5c8w0cb4690lm0000gn/T/libration-terminal-proof-ako93r3b/proof.json --ca /var/folders/m_/gyw4n2rx4dx5c8w0cb4690lm0000gn/T/libration-terminal-tsa-d_bsi0fm/ca.crt --head 84:f345c3dfac1657bb6f4ef55f6e4a44ae8b54461a56448029b0647fb2e9ce81d2
  pid-separate: argv[0] = /opt/homebrew/opt/python@3.14/bin/python3.14
  exit: 0
  verdict: GREEN: 4 anchored card(s); all 84 events covered and verified against your CA bundle(s) (head pinned and reached)
STRANGER CMD: … verify_libration_export.py …/libration-journey-2-9qlfxsy7/re-attributed.json --ca …/ca.crt --head 84:f345c3dfac1657bb6f4ef55f6e4a44ae8b54461a56448029b0647fb2e9ce81d2
  exit: 1
  verdict: RED [canonical]: event seq 23 — the canonical bytes do not reflect the event's own columns
RESULT: OK 1
```

**4 · the commit and the push.**
- `git -C <worktree> status --porcelain` after the commit: empty (`porcelain lines: 0`).
- `git log --oneline d96e4277..HEAD`: `497263af test: essential journey 2 — an operator accepts responsibility, walked as one story to a stranger's verified export (M-4, maker 4545)`.
- The brief names `origin/main..HEAD`. Main moved to `94a280e3`, so I give the range from the pinned tip.
- **The checker, as its own command, gating the push (§3.19).** `python3 evals/check_landing.py --base d96e4277c8b1bf72ea762a0dcefe0bf117b00764 --head 497263af…` (exit 0). Its lines:
  - `check_landing: base d96e4277c8b1  head 497263afc8e6  1 commit(s)  2 path(s)`
  - `• sealed set: ✓ none of the 12 sealed paths touched, no never-open lane touched`
  - `• append-only: ✓ 2 path(s) checked; 2 standing, 0 declared …`
  - `• trailers: ✓ 1 commit(s) …` / `· 497263a declares: unattended · rulings 89 99 · exchange/RULINGS_2026-09-24.md at d96e427`
  - `• digests: ✓ 0 claim(s) added …`
  - `• person-data: ✓ clean over 794 added line(s) in 2 file(s) …`
  - `check_landing: ✓ all five checks clean`
- **The push**, gated with `|| exit 1` on a second run of the checker. `git push -u origin claude/m4-j2-operator-accepts-4545` (exit 0) printed `* [new branch]        claude/m4-j2-operator-accepts-4545 -> claude/m4-j2-operator-accepts-4545`. `git rev-parse HEAD origin/claude/m4-j2-operator-accepts-4545` returned `497263afc8e62bb27a55610f81a1cfedb46ffff8` for both.
- **The container.** `docker ps -a --format '{{.Names}}' | grep -c -x spine-intake-test-pg-4545` returned 0: `stop_db()` in `tearDownClass` removed it after each run. I touched no other worker's container.

**5 · files changed** (`git diff --numstat d96e4277 HEAD`; `wc -l`; `shasum -a 256`, first 16 hex):

| file | + / − | lines | sha256 (16) |
|---|---|---|---|
| `packages/spine/tests/test_journey_2_operator_accepts.py` | 792 / 0 | 792 | `6b484332d8cf0bd0` |
| `ARCHITECTURE_MAP.md` | 2 / 1 | 1417 | `47dbae52c680babc` |

No product file, migration, ledger or sealed path changed. The checker agrees: "none of the 12 sealed paths touched".

**Module runs on container 4545:**
- 5 green runs: run1, run2 and run3 while building, then `final` and `final2`.
- 2 green runs through the stranger driver.
- 56 sabotage runs:
  - 27 in the first pass, on the borrowed fixture;
  - 1 re-run of s06 after I gave leg ② a named assertion;
  - 1 run of s01 in a pass my driver stopped (its clean-tree guard flagged my own regenerated map; the restore itself verified);
  - 27 in the final pass, on the final bytes.
- Base and wall modules, each run twice: `test_full_loop_rehearsal`, `test_living_loop`, `test_walk_join` and `test_tenancy_guard`.
- `test_suite_integrity` 3 times: once RED, then twice OK.

## Cost

- **Tokens:** about 494,000 (15,000,000 − 14,506,014 = 493,986), by the session counter's remaining-budget figure. It read 15,000,000 at my start and 14,506,014 at `11:39Z`, before this report was written. This is the counter's figure, not a per-call meter.
- **Tool uses:** about 100, counted by hand from this transcript; not instrumented.
- **Wall time:** about 62 minutes to the last measurement, `10:37:19Z` → `11:39:29Z` by `date -u`, plus the time to write this report. Most of it was the three sabotage passes, about 14 minutes each.
- **Not delegated:** nothing. I spawn no agents.

## What the brief asked that I did not do, and why

1. **`python3 evals/statespec_shards.py` was not run as a program.** Run bare, it executes the whole suite on containers 1–6. That is the full oracle's slice and other workers' container names, both outside my walls. I called its own `discover`, `partition` and `check_complete` functions instead (evidence 2).
2. **"archmap unchanged" did not hold.** The map lists test files, so I regenerated it and gave the diff (evidence 2).
3. **`git log --oneline origin/main..HEAD`** would today read against `94a280e3`, which is not my base. I gave `d96e4277..HEAD`.
4. **One built leg is left out by choice:** the assignment's ack clock needs a real minute (legs not walked, row 1). The brief says witness what is built. I witnessed the routed clock and the page instead, and I say so rather than stretch it.
5. **J-all.privacy** is walked only as far as ⑥ asserts: four gated reads and the page seal's keys. I propose no row change for it.

## Revert

- Before landing: nothing is on main; the branch is simply not landed.
- After landing: `git revert <the landed commit>`. On this branch that is `git revert 497263afc8e62bb27a55610f81a1cfedb46ffff8`, which removes the module and restores the map's two lines.

## Open concerns

1. **The landing must be re-cut.** Journey 5 landed on main (`91c21ce9`…`94a280e3`) and moved `ARCHITECTURE_MAP.md`'s count line, the same line this branch moves. Cutting from current main and cherry-picking will conflict on that line. The map must then be regenerated: expect 133 files, 127 matching `test*.py`, and one more listed test. The shard partition moves with 127 modules. Both are mechanical, and both are the hand's per the landing-branch rule.
2. **Any witnessed seat can answer a page addressed to the on-call contact.** This is an observation, read and not ruled on. `console_acknowledge_page` stamps the session's handle and never compares it with the page's `contact_ref`, which is free text (`loop-oncall` here). ② asserts only that a named seat answered. If canon means the on-call must answer, that is a product question for the orchestrator, not this unit.
3. **Reopen's refusal is two layers deep, and the second answers 500.** Under s26 (the statespec guard opened), the reopen route answered 500 with 0003's `CheckViolation` instead of a 409. `console_reopen_for_correction` catches `LookupError` and `ValueError` but not `psycopg.errors.IntegrityError`, unlike `ratify` and the manual route. It is reachable only if the statespec guard breaks. Advisory.
4. **The mixed clock.** The routed clock breaches on BEAT 1 only because routing seals its deadline from the story's `NOW` (2026-08-12), while the sweep reads the database's `now()`. The living loop documents the same thing. The page fires because the real window says 07:00 local is after hours. If 0119's ratified row ever changes, ② goes RED, by design.
5. **Ceilings, marked with `ponytail:` in the code:**
   - The web scan is a text scan of `web/src`, not a census of the built bundle's fetch targets.
   - One method, so the first red leg hides the legs after it.
6. **The instruction is asserted at the column and the signature, not in the words a resident receives.** Whether the notice's template renders the `{instruction}` slot was not asserted.
7. **The OpenSSL hedge applies.** I ran on this machine's OpenSSL and Python 3.14.3 only. CI's OpenSSL 3.0.x path is not verified: the could-not-verify of doors 4506 and 4510 stands.
8. **The module is 792 lines,** longer than journey 1's 640 at `97bb1f45`. The extra length is ⑤'s ten acts, each with its refusal, and the measured red-first list in the docstring.
9. **Only the committed bytes were measured.** The first sabotage pass was on the earlier fixture (the living loop's borrowed `setUpClass`, which also carried Nadia's STOP, a declared dependency and email contacts). Only the final pass (`sab3.log`) is on the committed bytes. Both passes were 27 of 27 RED, and the table above is the final pass.

## The branch pushed

`claude/m4-j2-operator-accepts-4545` at `497263afc8e62bb27a55610f81a1cfedb46ffff8`.

---

## THE CURE FOR DOOR 4552's REFUSAL — B1, B2, B3 (appended 2026-09-25T12:35Z, from `date -u` in the writing command)

The door's report is `<scratchpad>/doors/m4-j2-operator-accepts-DOOR-4552.md`; I read it whole. It refused `497263af` on three blocking findings, and I accept all three as written. What the door showed in each case:
- **B1:** my "forged" token changed the payload's first character. `json.loads` refuses such a token before any signature is read. With the HMAC compare deleted (its m01), the module stayed GREEN.
- **B2:** my "exact list" filtered on a hand-typed set of the story's fifteen words. A human-act word outside them, sealed under the machine's name (its m07), passed.
- **B3:** my correction miss named an id on no card at all. With the card predicate dropped (its m11b), the module stayed GREEN.

My report's claims above for these three legs ("a forged token", "EVERY human act", "an event not on the card") were wrong in exactly the door's measure. This section corrects them; the text above stands as it was written.

**The one new commit.** `3ab46adb6a76f9a1fa2dace9e6aacb96412e2497` sits on `497263af`. It is a fast-forward: `git merge-base --is-ancestor 497263af… HEAD` → exit 0, and the push line reads `497263af..3ab46adb`. It carries the Landing-Basis trailer and touches only the module: `git diff --numstat 497263af HEAD` → `110 73 packages/spine/tests/test_journey_2_operator_accepts.py`. No product file and no map change: `python3 tools/archmap.py --check` → `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`.

### What changed, finding by finding

- **B1 — leg ③ forges the signature, never the shape.**
  - The refused set is now four cookies: none; the 12-hour-old token; `resigned`, which is this seat's own live payload with the signature's first character changed; and `foreign`, which is `mint_token(me, T1)` minted under `mock.patch.dict(os.environ, {"SPINE_SESSION_SECRET": "another-campus-key"})`. Per `session._secret()`'s docstring, the secret is read from the environment on every call.
  - For both forgeries the module asserts the payload half parses, names this seat and this tenant, and has `exp` in the future. It also asserts `foreign`'s signature differs from the real one. So only the signature can refuse them.
  - The set of `(status, text)` must still be exactly `{(401, <the flat sentence>)}`, and no assignment may be written.
- **B2 — leg ⑥'s vocabulary is the product's.**
  - The filter is now `e["actor_type"] == "human" or e["literal"] in HUMAN_ACT_LITERALS | actors.MIXED_ACTOR_LITERALS`.
    - `HUMAN_ACT_LITERALS` is `packages/spine/store/fold.py`'s set: the words the fold refuses without a human.
    - `MIXED_ACTOR_LITERALS` is `test_human_act_actor.py`'s set of words a human or the machine may seal. That module's tooth two holds it complete against every production site that seals a human actor. It is imported as a module, so its TestCase is not collected here.
  - The typed `spoken` set is gone. The exact-list comparison stays.
  - With the product's vocabulary, three events the story always sealed now enter the list: `workorder.linked` for cards A, B and C, each `("system_job", "workorder.link")`. That actor is `workorder/store.py:262` (`**_actor("workorder.link")`), which is organ 9 linking each routed card's order in our own store. The expected list grew from 23 to 26 tuples: A 14, B 6, C 3, D 3 (an `ast` walk of the committed module printed `expected tuples: 26 {'A': 14, 'B': 6, 'C': 3, 'D': 3}`).
- **B3 — leg ⑤'s miss names another card's sealed event.**
  - The correction section moved after card B's section. Its probe is now `[elsewhere] = self._sealed(b, "report.received")`: card B's own folded report, read through the gated ledger route. It is used as `corrects_event_id` for card A with card A's own notice.
  - The module expects 404 and asserts the id is not echoed.
  - Per the door's report, the campus in this fixture is one tenant. I did not add a second tenant's sealed event. Writing one would mean building another campus's chain by hand, a mechanism the rehearsal does not own, so that probe is not made.
- **Advisories taken, all wording in the docstring:**
  - A4: the "not walked" header now says some items are walkable and left out by choice.
  - A5: "every seat's act" is a session route, and the members' reports go through the intake route, which takes no session.
  - A6: the list is "every SEALED human act". Answering the clock and posting the confession seal no word and are asserted at their rows.
  - The red-first paragraph now lists 30 sabotages, and s26 is described as RED as an ERROR (the door's A2: a raised `CheckViolation`; the 500 is not observed).
- **Advisories not taken in the module:**
  - A1 is a product finding. It goes into the J-2.unavailable row text below.
  - A7 is the row's anchor, also below.
  - A3, A8, A9 and A10 are noted without a change: no leg claims an expired notice; privacy is hedged, not listed; the page key-set check fits arm 1; the 403 guard is one equality.

### Red first, on the door's own hunks (read from the door's driver, not retyped)

My driver `<scratchpad>/4545/sab.py` now evaluates the door's `MINE` table from `<scratchpad>/4552/sab.py` by `ast`, not by retyping, and plants m01, m07 and m11b exactly as the door planted them. Each run was alone on container 4545, and each file was restored with `blob==HEAD:True other-dirty=[]`. The first run (`door-red.log`) was on the cured module before its docstring's red-first list was final. The runs below are from the final pass (`sab4.log`), on the committed bytes. Failures are verbatim from `<scratchpad>/4545/<name>.run.txt`, and the failing line is the module's line in that run.

- **m01-forged-signature-accepted** (`session.py`: `if not oidc.ct_eq(sig, _sign(msg)):` → `if False:`). `exit=1 Ran 1 test in 20.659s FAILED (failures=1)`, at module line 439 (③'s refused-set assertion):
  ```
  AssertionError: Items in the first set but not the second:
  (200, '{"assignment_id":"2a45aa3e-42a0-49a7-8199-bedef2bcdcbd","assigned_by":"dean-rivera"}')
  (409, '{"detail":"this card already carries an assignment: … not a write that quietly wins"}') : an absent, an expired and a forged session are told a…
  ```
  With no signature check, a forged token ASSIGNED the card (200). The next forgery then met the store's "already carries an assignment" (409).
- **m07-machine-seals-an-extra-human-word** (`assign/store.py`: an extra `assign.acknowledged_on_behalf` staged beside the real acknowledgment with `_actor {system_job, assign.sweep}`). `exit=1 Ran 1 test in 23.711s FAILED (failures=1)`, at module line 768 (⑥'s exact list):
  ```
  First differing element 1:
  ('A', 'assign.acknowledged_on_behalf', 'system_job', 'assign.sweep')
  ('A', 'assign.assigned', 'human', 'dean-rivera')
  First list contains 1 additional elements.
  ```
- **m11b-correction-card-predicate-dropped** (`correction.py`: `AND tenant_id = %s AND card_id = %s` → `AND tenant_id = %s AND %s::text IS NOT NULL`). `exit=1 Ran 1 test in 21.986s FAILED (failures=1)`, at module line 634 (⑤'s correction miss):
  ```
  AssertionError: 200 != 404 : card A was corrected by card B's event: {"staged":true,"harm_correction":true,"issued_by":"dean-rivera"}
  ```

**All 30 on the committed bytes** (`<scratchpad>/4545/sab4.log`): the maker's 27 and the door's three. Counts are driven, not typed:
- `grep -c -E '^(s[0-9][0-9]|m[0-9]+b?)-' sab4.log` → 30;
- lines with `exit=1` → 30;
- `restored: blob==HEAD:True other-dirty=[]` → 30;
- `driver exit=0`.

None survived. The 27 again include s08 and s12 on ③'s changed refusal set, and s24 on the changed correction probe. The echoed id is now card B's event id: `AssertionError: '5736cb8c-d13e-401…' unexpectedly found in …`.

### Green after, with every plant restored

Sequential on container 4545 (`final.sh`), each line copied from its own log:
- `test_journey_2_operator_accepts`: `Ran 1 test in 24.230s` / `OK`
- `test_full_loop_rehearsal`: `Ran 1 test in 20.259s` / `OK`
- `test_living_loop`: `Ran 20 tests in 40.707s` / `OK`
- `test_walk_join`: `Ran 1 test in 18.399s` / `OK`
- `test_tenancy_guard`: `Ran 11 tests in 20.038s` / `OK`
- `test_suite_integrity`: `Ran 6 tests in 27.888s` / `OK`

**The stranger's process** (`stranger.py`, the module unchanged, the verifier calls recorded):
- `STRANGER CMD: …/verifier/verify_libration_export.py …/libration-terminal-proof-qg6ycpbe/proof.json --ca …/libration-terminal-tsa-h31saqtk/ca.crt --head 84:9fa100055e61a555932e8010322d5d26dd05becb8dc3c16e90bd3d62c99bcc06` · `exit: 0` · `verdict: GREEN: 4 anchored card(s); all 84 events covered and verified against your CA bundle(s) (head pinned and reached)`
- `STRANGER CMD: … re-attributed.json --ca … --head 84:9fa10005…` · `exit: 1` · `verdict: RED [canonical]: event seq 23 — the canonical bytes do not reflect the event's own columns`
- `RESULT: OK 1`

**The checker over the whole range**, as its own command: `python3 evals/check_landing.py --base d96e4277c8b1bf72ea762a0dcefe0bf117b00764 --head 3ab46adb…`, exit 0. Verbatim:
```
check_landing: base d96e4277c8b1  head 3ab46adb6a76  2 commit(s)  2 path(s)
• sealed set: ✓ none of the 12 sealed paths touched, no never-open lane touched
• append-only: ✓ 2 path(s) checked; 2 standing, 0 declared by this landing's landing-append-only trailer
• trailers: ✓ 2 commit(s), parsed by `git interpret-trailers --parse`
  · 3ab46ad declares: unattended · rulings 89 99 · exchange/RULINGS_2026-09-24.md at d96e427
  · 497263a declares: unattended · rulings 89 99 · exchange/RULINGS_2026-09-24.md at d96e427
• digests: ✓ 0 claim(s) added, 0 checkable against the tree
• person-data: ✓ clean over 831 added line(s) in 2 file(s) (…)
check_landing: ✓ all five checks clean
```

**The push**, gated `|| exit 1` on a second run of the checker. `git push origin claude/m4-j2-operator-accepts-4545` (exit 0) printed `497263af..3ab46adb  claude/m4-j2-operator-accepts-4545 -> claude/m4-j2-operator-accepts-4545`. `git rev-parse HEAD origin/claude/m4-j2-operator-accepts-4545` → `3ab46adb6a76f9a1fa2dace9e6aacb96412e2497` for both. It was not a force-push.

**Files at the new tip** (vs `d96e4277`):

| file | lines | sha256 (16) | change in this commit |
|---|---|---|---|
| `packages/spine/tests/test_journey_2_operator_accepts.py` | 829 | `92a3f82843eeb566` | +110 / −73 |
| `ARCHITECTURE_MAP.md` | 1417 | `47dbae52c680babc` | none (byte-equal to regeneration) |

**The container:** `spine-intake-test-pg-4545` count = 0 after the runs.

### The ledger rows, restated verbatim (their words change)

These supersede my rows under §"Ledger" above. The changes:
- J-2.interrupted now names the two forgeries exactly (B1).
- J-2.unavailable anchors the route W2 walks, `route:POST /api/console/stale/{task_id}/resolve` (the door's A7), and carries the door's A1 product finding as a disclosed fact.
- J-2, J-1.ambiguity and J-all.inaccessible are unchanged from §"Ledger" and not repeated.

No state move: all stay AMBER. W2 is `tests/test_journey_2_operator_accepts.py::OperatorAccepts::test_an_OPERATOR_ACCEPTS_RESPONSIBILITY_and_a_STRANGER_VERIFIES_IT`, and the hand writes it out in full.

```
| J-2.interrupted | journey | Failure path, interrupted session for an operator (J2). A 12-hour stateless cookie and re-sign-in; no cookie, an expired token, a changed signature and a token signed with another key are refused alike, and the refused act writes nothing; a seat the directory disables stops resolving at once; server-side revocation is a seam (a copied token outlives logout) | route:POST /api/console/session/login; packages.spine.api.session::mint_token | tests/test_session.py::SessionSeamTest::test_an_EXPIRED_session_token_is_refused; W2 | n/a | evidence/doors/u2g-console-text-2026-09-24/DOOR-4472.md; <this unit's door report, at landing> | AMBER |
| J-2.unavailable | journey | Failure path, unavailable staff (J2, J3). Stale clocks open escalation tasks (the routed-unassigned arm is walked by rehearsal; the assignment-ack arm needs a real minute and is not). The after-hours page is a seam with no pager wire, and any witnessed seat may answer a page addressed to the on-call contact (no seat binding). A named dispatcher redirects an unanswered hand-off. The shield officer's backup seat is missing (G-A16-b) | organ:stale; organ:page; route:POST /api/console/escalations/{task_id}/resolve; route:POST /api/console/stale/{task_id}/resolve; route:POST /api/console/assignments/{assignment_id}/reassign | tests/test_console_escalations.py::Escalations::test_a_SECOND_close_refuses_409_and_NAMES_THE_OPERATOR_not_the_person; W2 | n/a | evidence/doors/r1-engine-unit-2026-09-24/DOOR-4522.md; <this unit's door report, at landing> | AMBER |
```

### Open concerns for this cure

1. **B2's vocabulary is only as complete as its two sources.** I import `MIXED_ACTOR_LITERALS` from a test module because no product constant holds it; `fold.py` names the mixed words only in a comment. That module's tooth two keeps the set complete against the code. If someone thinks a product constant should hold it, that is a product unit, not this one.
2. **The second-tenant probe is not made.** B3 is cured with another card of the same campus. The coordinator's "one from another tenant if the campus allows" is not done: the fixture is one campus, and sealing another tenant's event would mean building its chain by hand.
3. **The landing must still be re-cut** onto current main (concern 1 above, and the door's A12). This commit does not touch the map. The landing regenerates it: expect 133 files, 127 matching `test*.py`.
4. **Cost of this cure:**
   - **Tokens:** about 57,000 by the session counter, 14,493,708 when the coordinator's message arrived and 14,435,713 before this section, so 57,995.
   - **Wall time:** `12:13:50Z` → `12:35:08Z` by `date -u`, about 21 minutes, most of it the 30-sabotage pass.
   - **Container runs:** 3 of the module while curing (`cure1`, `cure1-diff`, both RED on the three machine-linked events; `cure2` green), 3 with the door's hunks, 30 in the final sabotage pass, then the six-module evidence set and one stranger run.
   - **Agents spawned:** none.
