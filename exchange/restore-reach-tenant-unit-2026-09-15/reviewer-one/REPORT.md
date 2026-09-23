# Restore-reach tenant-unit: independent review one

**REFUSED for the submitted current-authority boundary.** The tenant owner and ordinary rollback changes work in the focused controls, but a real PostgreSQL wait after the last authentication callback still permits an expired session to commit a closure. This is a bounded candidate review, not an oracle, door identity, enactment or landing.

## Exact subject and independence

Four-target patch `b6594822a5dcb9b891b25a25959800196a4235af635513c3425f2b6c1bccc5c4`; selected62 manifest `98509bc4e97ada29b56cd703a80827ac278dbf9a77cf929dc391cab4fcdb8a39`; README `4282151505d63190b1d95b0964b1f9dc5ba0a599ed0adcb9a1778070b5aa2e4f`; maker evidence manifest `8dec47cbfab0827d7338675cf77488ad6ebf8c3f54259dad4644e29cf0d84cb0`.

I authored none of these four changed targets, including the reused Escalations/RestoreReachReview methods. My earlier independently authored deferred-approval probe was adopted into an unchanged, unrelated parent test target; this review does not approve that parent or claim independence from every selected ancestor. I read no current peer review. The two new probes here are mine; the deferred-COMMIT method and finite lifecycle/collection instruments are disclosed replays of other authors' existing code.

Candidate API: `fbc601cc5b15cf648cde83a38ea606288dfc3e582d17fe5c16dcfa6a8eef9364`. Relevant unchanged helpers: restore-reach review `b4464656ab671710313d5641b9be4b7a71019823e535b387f261b9f52fef4e99`; performer `ad7fdfdf28a7e31113da7c7afdbf82f2f6394fb0c4fd73b72c20a466c4281229`.

## P1 — Event-literal FK wait outlives the last session check

`console_api.py:1920` returns the performer's result from inside the tenant unit. The performer verifies the reviewed context/session, updates the held task, then inserts `restore_reach.resolved` into `event_staging` (`restore_reach.py:922`). Migration `0002_sealed_store.sql:160` makes `event_staging.literal` a foreign key to `event_literals`. That insertion can wait after the callback; no session check follows it before the owner commits.

Independent actual-PG witness:

1. Prepare a real fictional task review through HTTP. Use the existing single-slot `spine_app` pool: nonowner, NOSUPERUSER, NOBYPASSRLS, FORCE RLS checked on the four action tables.
2. A separate fixture connection locks only `event_literals`' existing `restore_reach.resolved` row `FOR UPDATE`; it neither edits the literal nor replaces a performer.
3. Start the real final HTTP request. Observe its exact backend blocked by that fixture PID in `INSERT INTO spine.event_staging`. Both authentic signature/expiry checks have already returned valid.
4. Advance only the existing token verifier's clock beyond the signed token expiry, then release the actual lock. No third verification runs.
5. **Actual result: HTTP 200, closed task and one staged human claim committed.** Expected: current-session refusal and rollback of this request's task/event effects. The identical schedule without expiry returns200 and one staged claim, the valid control.

The result is not a mock success, fabricated SQL exception, skipped ownership guard or initial invalid cookie. Time is accelerated rather than waiting twelve hours; signature verification, SQL, RLS, transaction and HTTP execution remain real. The blocker is an explicitly privileged fictional fixture, representing contention on an actual referenced catalog row; this does not establish the frequency of such contention in deployed operation.

Exact probe: `probes02.py::IndependentRestoreReach.test_event_literal_fk_wait_requires_current_session`, SHA `98343d908e442c8548a925e61e7f244a61c15f8259bf55ba0a176933b01f65d4`. Capture `run02/results.json` SHA `53eeb3322e0af0bd39b3bf188fc3c8ba9f3aae7ad1e9b53d0a6fb9a740898c0e`; failing assertion `run02/tests.txt` SHA `7ef0d4b3d9576e9dbcd58eafdb5bae92ee5afa0fadea4313dc61e5b8fc7a3988`.

This sequencing gap is inherited in the unchanged helper and remains applicable to the new wrapper's promised current authority. The remedy needs a fresh same-connection session decision after these remaining body waits and before the owned unit can commit, with the existing actor/artifact and rollback requirements retained. Assess real deferred waits separately; a check before COMMIT must not be narrated as eliminating every possible later wait. I made no implementation change.

## Other actual evidence

| Execution | Result | Meaning |
|---|---|---|
| `run01`: independently authored key-rotation/closed-task wait method | Pass, both prepare/final | Key rotation after a measured task-row wait yields the existing flat401, no prior-operator disclosure, no second claim; fresh login/review recovers and records once. |
| `run01`: maintained deferred-COMMIT method replay | Pass, P0001 / 23514 / XX000 | Each actual deferred trigger exception occurs after body completion, remains500, leaves task/event unchanged, restores pooled context and permits one successful retry. |
| `run01`: initial independently proposed card-FK wait | Two failed subcases, **invalid probe premise** | No blocking relationship occurred. The schema has no `event_staging.card_id` FK. This is not a product refusal; original probe and capture remain preserved. |
| `run02`: corrected event-literal FK method | Valid control passes; expiry subcase fails | The controlling P1 above. |
| Finite collection/lifecycle instruments | 2 pass | Normal discovery gives37 unique methods:20 Escalations +12 review +5 transactions, only those three paths considered. |

`run01` executed3 methods, with2 passed and1 carrying the two failed-premise subcases;26.385s including cleanup. `run02` executed1 method with1 actual failing expiry subcase;16.892s including cleanup. These are not the maker's37-test execution and do not form a claimed green aggregate. Both runs bind286 inputs, find zero changed inputs and zero unbound repository imports, and record label-checked removal with volumes of the exclusively owned worker4317/9818. Image was the prescribed cached digest, no pull; loopback,1GiB,2CPU,256PIDs. Python3.12 and existing dependencies only.

Independent reconstruction verifies all62 selected hashes, all four patched targets with zero fuzz/no offsets, and compiles the four changed Python files. API AST differences are exactly the two named routes. All20 existing Escalations and12 review method bodies are identical; the extracted fixture body also matches. Ordinary discovery/lifecycle checks use the unchanged, hash-bound instrument restricted to three changed test paths, not a full scanner or oracle.

## Copy, authority and acceptance limits

The runtime delta adds no outward or internal diagnostic text and changes no body fields, reason normalization, resolver identity, authority or refusal mapping. Existing flat401 reuse is factual admission wording, with no new D10 wording decision. Existing review-consequence text remains inherited; this review does not ratify it or attribute new approval to the founder. Docstring edits explain the outer transaction and inner savepoint; they do not prove folding. A committed task closure is a **named human claim** with a staged event, not confirmed delivery, comprehension, physical contact or an already sealed chain record.

Helper savepoints still fit the autocommit connection mode and the explicit tenant owner; mapped domain failures are reauthenticated before their details escape, and unknown PostgreSQL commit errors remain visible. Those strengths do not cure P1. No current migration sequence, real transaction proxy, full ancestry, Holds/Freeze composition, browser/client durable reconciliation, historical proof, real data or platform completion is qualified here. No product/canon/Git/provider/parked/protected access or mutation occurred. No gate or safeguard was enacted.

The exact candidate remains refused pending a separately frozen and independently checked cure.

NOT SAFE TO LAND
