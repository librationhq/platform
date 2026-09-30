*Landed copy: 49 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

# Independent door 4645 — late-disposition preflight

## Verdict

**REFUSED for source SAFE at `cb37bcd2aa1c1b8bf6e1c7bd50e662e5a7dfdcba`: one reproduced P1 ordinary sign-in lifecycle defect blocks the new operator slice.** The backend read and the explicit unavailable-capability language are otherwise consistent with the bounded PR-30 design in the inspected source and tests. Passing regressions do not erase the new failing ordinary-console witness. This is a T1, off-cliff, report-only source/runtime review. No source repair, admission, ledger change, external action or authority to finalize follows from it.

G-A1-b remains RED. The connected real-store late not-campus performer, full G-1 fulfillment, AC-1, E* witness admission and platform GREEN remain unearned. This report does not resolve the prior automatic approval rejection concerning a different records action, and is not permission to retry that action.

## Exact scope and orientation

Assigned checkout only: `~/.codex/worktrees/platform-landing/Libration AI Platform` (R/ below). It began clean on `codex/walked-reach-fixture-owner` at `3314aa485c715f59c51c2bad6fcc1b7603fbc521`. That branch and commit remain intact. I created `codex/late-preflight-door-4645` at exact candidate `cb37bcd2aa1c1b8bf6e1c7bd50e662e5a7dfdcba`, used detached red `761497f69795d9a19b325e7ff8e94d9be3cd2f7d` in finally-restored runs, and finish clean on the review branch at cb37. Base is `ac26388c7d8173a6d0942dbbfb351a58ace913b3`.

Card first and pins were read/pasted before runtime. START_HERE, Codex adapter and applicable THE_HANDOFF walls were already read in the immediately preceding assignment; their Git object identity, constitution and Vision are independently equal between3314 and cb37, so the orientation is reused, not silently assumed. THE LAWS bind; source/canon is not mine to edit. The local report, scratch test/config and execution scripts are the only authored text. No vault, .env, sheets, founder/sealed-lane, DOSSIER, crucible/ANSWERS, session.py status, recursive report search, held verifier exercise or legacy-helper work was performed. No agents, fetch, gh, push, PR, merge, install, new worktree or real person-data were used.

Pins (also reproduced in the source-audit appendix):
```
CARD_SHA256 = "e6859954cfd6defc38cb2a1768b70a55060fa63f6e8075175727b415ed23923a"
512407f882187748aefa54ac0fb413b154f8800224cfa559200f72bf0179fd21  ~/.codex/worktrees/platform-landing/Libration AI Platform/1_Vision.md
```

I read the complete maker account `makers/late-disposition-preflight-MAKER-4644.md`, all1,734 lines/154,576 bytes, including full long test/DOM sections and final outputs. No conclusion relies on a truncated portion. I previously read the entire194-line original `makers/late-not-campus-PLAN-4644.md` and authored the full `doors/late-not-campus-REVIEW-4645.md`; here I re-read the review and the appended plan§11 correction. PR-30's whole five-field record was read at `~/Work/.libration-platform-worktrees/claude-continuation-20260923/exchange/PRESUMED_RULINGS.md`, under its actual heading. The correction properly replaces the stale after-hours high-need description with current any-hour behavior. PR-30 authorizes only the facts-only panel, not the larger terminal design.

The full eight-path diff is +594/−4. All161 previously existing files in the audited backend-test tree and frontend `.test.tsx` set have byte-identical Git blobs between base and candidate. Only the two new test files join that set. Existing assertions, names, guards and tests were not weakened. CaseRoom's sole change exports its existing `chan` helper; its body is unchanged. The architecture map is generated and matches regeneration. No API session, migration, model/effect engine, dispatcher, reporter reader or terminal performer changed.

## F1 — P1: successful ordinary sign-in leaves the selected card refused

**Trigger and result:** open the ordinary console for one card while signed out; allow the new panel's initial401 to settle; sign in through its existing operator form. `whoami` succeeds and the masthead names the signed-in seat, but the new panel still says “Sign in to read this card.” There is no new late-disposition request. The user cannot obtain the promised facts through that normal sign-in flow without a remount/reload or card change.

**Exact source:** R/web/src/console/LateDisposition.tsx:53–68 accepts only `cardId`, stores its response/refusal and fetches only in an effect keyed by `[cardId]`. R/web/src/console/ConsoleShell.tsx:83–109 refreshes only seat state; successful SignIn calls `onSignedIn` at:166. The shell remains mounted and renders the same LateDisposition child with the same card prop at:912. This is a missing session-lifecycle dependency, not an API authentication failure.

**Independent runtime witness:** `/private/tmp/preflight-session-4645.test.tsx` uses the actual candidate router and ConsoleShell, Testing Library form interaction, and ordinary mocked HTTP results. It waits for the initial refusal, fills the fictional seeded handle/password, clicks Sign in, waits for the signed-in masthead, then expects the late facts. The desired assertion fails. Its evidence prints `signedIn:true`, masthead `fictional signed-in seat`, `lateRequests:1`, and the old401 panel. The full call list ends in `/session/login` and a second `/session/whoami`, with no second `/late-disposition`. This is a scratch regression witness, not a product-source edit or a new security mechanism. The complete failed test, DOM and output are retained below. A mock supplies the authenticated response that would answer a second read; no second read is made.

Parent separately reported a real-browser reproduction on cb37 with anonymous401, login200, whoami200, no subsequent panel GET and a normal reload recovering it. Parent owns that browser evidence (`visuals/preflight-signed-in-stale.png`, `preflight-browser-login-network.log`); I did not operate or inspect that browser/runtime and do not relabel their measurement as my own.

**Required correction:** bind this panel's read/display lifecycle to the actual authenticated seat/session as well as card identity, and add an ordinary full-shell sign-in regression that fails on cb37. Prevent a response for a prior identity/card from repainting a new identity/card, and clear old authorized facts when the shell knows the seat is no longer valid. Do not fix by loosening require_operator, manufacturing empty facts or changing the existing held capabilities. The maker owns the correction, and final affected checks/full web/build must be repeated on its exact new source.

**Scope of the finding:** login is reproduced. No ordinary logout control was found in the inspected ConsoleShell source; I did not manufacture or exercise a logout path. Retained facts across a future seat-out transition are a source-derived lifecycle concern and a correction condition, not a separately reproduced logout finding, confidentiality exploit or measured session-expiry behavior. No cross-tab/SSO/AT claim is made.

## Backend and language assessment

The new route at R/packages/spine/api/console_api.py:1324 requires the existing witnessed operator dependency. Session resolution at session.py:497 rejects a different token tenant and resolves a currently active operator in the deployment tenant. `_conn` is autocommit, explicitly sets that tenant GUC, and closes its connection. `read_disposition_facts` starts one transaction, issues `SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY` before its data reads, and reuses `read_holds` for canonical card identity, loud session-tenant assertion and actual model-derived holds. The route maps LookupError to the same flat404; no-auth401 is demonstrated. Every new query predicates the tenant; joins bind both tenant and notice identity. This is not an RLS/grants measurement: the fixture uses postgres, and no deployment-role permissions or full shield/seat matrix were independently exercised.

All card-base, holds, audience, notice/delivery, work-order/cause and restore-task reads share that snapshot. There is no card lock/reservation, write, lease, send, receipt fabrication or eligibility change. Query errors propagate instead of becoming empty inventories. Repeated read tests compare complete relevant tenant rows in ten named domain/staging/outbox/task tables, not merely counts; the transaction's read-only property is source evidence in addition to that bounded row comparison. This does not claim exhaustive mutation or concurrency stress testing, nor that a later action sees the same snapshot.

Every audience slot is enumerated with all linked notice generations. Dispatch classification derives from the existing DISPATCHED lifecycle set, recorded delivery aggregates and unknown served history, not from the newest notice only. Lifecycle-dispatched is not a claim of physical reach. Delivery rows are counted by channel/state, never projected as raw recipient identities, contact addresses or tokens. Resolved old notices still display an unavailable final update; a withdrawn/rejected draft does not discharge a slot. The stored valid notice_active fixture followed by the real resolve act proves that read behavior, not a provider dispatch. Harm-correction facts remain labeled as such, never promoted into a routine corrected final update. Missing, suppressed, ambiguous and email-provider-accepted records cannot become final-update reach.

Discharge handles and reason-presence are shown as existing named operator claims; unrestricted reason text is not projected. A different operator reading another person's discharge does not adopt or rewrite it. Future same-human disposition evaluation remains unevaluated. This is not evidence that different-human ratification has been settled or implemented.

All local work-order generations are read chronologically. Close causes come from actual staged/sealed event payloads with duplicate cause values removed, and the UI calls them local causes rather than sealed vendor receipts. Staging is not represented as a seal. Foreign provenance remains unknown, including rows whose references resemble OwnStore, and empty local orders do not rule out foreign work. Local release/closure is not foreign cancellation; the read does not pause ordinary work or prevent a subsequent generation.

All linked restore-reach tasks retain their open or named-human-resolution evidence. The UI calls a resolution a human claim, never a delivery receipt. Open high-need paging is correctly described as any-hour when configured. The full unchanged12-case PageLane runs, including the two high-need cases; this confirms its fictional stored-page behavior, not a physical paging provider, member receipt, accepted task, transfer or completed human contact.

The visible summary always says late completion is unavailable, including empty observed holds. Nonactive cards explicitly mark the scope as inapplicable. The panel labels its result a snapshot, says clearing generic holds is not readiness, offers no Close action, and does not redefine the existing Holds panel. Incomplete/mismatched/card-changing reads refuse or clear rather than calm-empty. The validator checks every rendered list/field shape and exact unavailable capability markers; it is not an exhaustive schema/version validator for every unused nested field or unknown enum. There is no readiness authority in those unrendered dimensions.

Reporter return, appeal, accepted-work/transfer, late proof, same-human final evaluation and finalizer remain explicitly unavailable/unevaluated. No durable intent, work pause, approved corrected final update, signed-population accounting, reporter token/telling, appeal performer, acceptance clock consumer, transfer, vendor cancellation or proof execution was added. Existing outsider report-read scope is exercised unchanged in the new narrow fixture and ordinary JourneyOne. No expansion of reporter access or actual late terminal follows. The later mandatory store guard, common writer ordering/version protocol and valid predecessor-proof join remain design debts; an optional engine belt, generic manifest or model edge alone does not discharge them. The ratified four-hour accepted-last-inch obligation and all remaining G-1/AC floors are unchanged.

## Independent executions and resources

| Exact source/check | Result and measured limit |
|---|---|
| Red761497f, new backend module | 5 failures in15.983s, each404 at the absent read endpoint; no fixture/setup error in this independent red |
| Red761497f, new UI module | 1 failed suite; no tests collected because `./LateDisposition` is absent;520ms |
| Finalcb37, new backend + unchanged Holds + entire Paging + JourneyOne | 44 tests pass in70.217s:6+25+12+1 |
| Finalcb37, lexicon/design | 37 tests pass in0.456s |
| Finalcb37, whole existing web suite | 11 files /290 tests pass in29.85s |
| Finalcb37, new scratch ordinary-login check | 1 test fails in1.89s; reproduced F1 |
| Finalcb37, production build | TypeScript and Vite8.2.0 pass,117 modules; build102ms reported by Vite |
| Finalcb37, architecture map | Byte-equal regeneration |
| Baseac26388→finalcb37, check_landing | All five pass: sealed, append-only, trailers, digests, person-data |

Python3.14.3/macOS26.6.2 arm64; Node26.0.0/npm11.12.1; existing local pgvector/pgvector:pg18; Vitest4.1.10. Only worker4645, container `spine-intake-test-pg-4645` / host port10146, was used. Docker absence and existing local image were checked before acquisition. Existing class cleanups and an outer fallback cleanup were registered before starting tests. Red restoration and final cleanup use finally. After both backend phases the own worker was absent; a separate final Docker ps command returned exit0 with no rows. Stop uses `rm -f -v`; **volumes were not enumerated in this review, so no volume-inventory/no-orphan claim is made.** No root7000/7002 or other agent resources were touched.

`web/package.json` and lock bytes matched the allowed dependency target before reuse. Only the authorized temporary `web/node_modules` link was created; it was checked for its exact target and removed in finally. The target was retained, no dependency install/version change was made, and source status is clean. Vite's ordinary temporary/cache outputs were permitted for these runs; generated web/dist remains ignored. This environment is reused local tooling, not a clean lockfile install or CI equivalence.

Error/warning record, not silently discarded:

- Initial unprivileged Git branch creation was denied on index.lock; the ordinary permission escalation succeeded. Initial npm test stopped before collection because the sandbox denied Vite's temporary config output; the allowed escalation ran the same full suite. These were normal filesystem permission denials, **not automatic approval-review rejections**.
- My runner initially guessed `tools/check_landing.py`, which does not exist. That command and runner failed with exit2/1 respectively after successful backend/design/map checks. I located tracked `evals/check_landing.py` and ran only that missing check successfully; I did not repeat green runtime tests or mislabel the first runner as globally green.
- My first UI-red orchestration stopped before switching because its clean-tree precondition did not account for the one authorized untracked symlink. The scratch runner precondition was corrected to require exactly that path, the real red then ran, and the finally block restored cb37 and removed the exact link. This was a harness precondition failure, not a product red. Both outputs survive.
- A guessed scratchpad/plans directory listing failed; the known maker plan path from the prior report was used. One combined read exceeded the output cap; the load-bearing source/test/report sections were recovered or read separately, and the complete logs are appended below.
- Backend output retains the existing Starlette/httpx deprecation and fictional ephemeral-session-secret warning. Web output retains unimplemented jsdom scrollTo/canvas messages, ReportPage act warnings, and axe color-contrast **INCOMPLETE**, never pass. No dependency was installed to suppress them.

Maker's earlier wrong draft-withdraw fixture red, browser-location fixture failure, channel-map failure and duplicated-fallback failure are preserved in the fully read maker report as historical setup/design findings. They are not this checker's current feature red. Maker's290-test full run preceded its final shared-helper/summary changes; this checker filled that exact-source gap by running all290 on cb37. None of those green counts includes or excuses the independent F1 test.

## Ceilings and handback

This review is source plus local fictional database, jsdom and build evidence. I used no real browser, screenshot, assistive technology, layout/reflow/network profile, physical provider, real campus/person, CI, full combined oracle or deployed grant measurement. Parent's real browser has its own evidence and ceiling. Existing axe results do not establish AC-7. No full8-scenario/at-least30-clean-run AC-1 floor, shield matrix, G-A1 completion, E* admission or platform GREEN is claimed. The unchanged JourneyOne was authorized ordinary coverage; it is not a new held verifier exercise. Any future published-CLI proof witness retains the ledger's qualified OpenSSL/platform dependency; this preflight neither measures nor discards it.

Maker correction and an independent re-door on its new exact bytes are required before source SAFE. No fix was applied here. Final review checkout is clean on cb37, prior3314 branch remains preserved, own container is absent and own dependency link is removed. **Explicit stop: bounded review complete; no further runtime, maker action, metadata change or external action is armed by this report.**

## Complete checker outputs

The following appendices reproduce the complete saved checker outputs, including expected reds, the additional failing ordinary-login witness, warnings, orchestration mistakes and corrected checks. They do not replace the exact qualifications above. ANSI sequences are retained as captured. The standalone log files remain beside this report.

### Backend red, final regression, design, map and initial landing-path error

Capture: `/private/tmp/claude-501/-Users-<user>/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad/doors/preflight-4645-runtime-full.log`

```text
PREFLIGHT own worker absent; existing local pg18 image
HEAD is now at 761497f6 test: require a visible facts-only late disposition snapshot
COMMAND backend-red ["/opt/homebrew/opt/python@3.14/bin/python3.14", "-m", "unittest", "-v", "packages.spine.tests.test_disposition_preflight"] EXIT 1
~/Library/Python/3.14/lib/python/site-packages/fastapi/testclient.py:1: StarletteDeprecationWarning: Using `httpx` with `starlette.testclient` is deprecated; install `httpx2` instead.
  from starlette.testclient import TestClient as TestClient  # noqa
test_disposed_drafts_leave_the_audience_owed (packages.spine.tests.test_disposition_preflight.DispositionPreflight.test_disposed_drafts_leave_the_audience_owed) ... SPINE_SESSION_SECRET is unset — signing operator sessions with an EPHEMERAL per-process key. Sessions will not survive a restart, and this is NOT for production; set SPINE_SESSION_SECRET at deploy.
FAIL
test_empty_and_nonactive_are_not_readiness_and_refusals_stay_flat (packages.spine.tests.test_disposition_preflight.DispositionPreflight.test_empty_and_nonactive_are_not_readiness_and_refusals_stay_flat) ... FAIL
test_last_inch_claim_is_not_a_receipt_and_read_writes_nothing (packages.spine.tests.test_disposition_preflight.DispositionPreflight.test_last_inch_claim_is_not_a_receipt_and_read_writes_nothing) ... FAIL
test_named_discharge_and_all_work_order_generations (packages.spine.tests.test_disposition_preflight.DispositionPreflight.test_named_discharge_and_all_work_order_generations) ... FAIL
test_served_history_still_needs_a_final_update (packages.spine.tests.test_disposition_preflight.DispositionPreflight.test_served_history_still_needs_a_final_update) ... FAIL

======================================================================
FAIL: test_disposed_drafts_leave_the_audience_owed (packages.spine.tests.test_disposition_preflight.DispositionPreflight.test_disposed_drafts_leave_the_audience_owed)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "~/.codex/worktrees/platform-landing/Libration AI Platform/packages/spine/tests/test_disposition_preflight.py", line 68, in test_disposed_drafts_leave_the_audience_owed
    facts = self.read(card)
  File "~/.codex/worktrees/platform-landing/Libration AI Platform/packages/spine/tests/test_disposition_preflight.py", line 58, in read
    self.assertEqual(r.status_code, 200, r.text)
    ~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: 404 != 200 : {"detail":"Not Found"}

======================================================================
FAIL: test_empty_and_nonactive_are_not_readiness_and_refusals_stay_flat (packages.spine.tests.test_disposition_preflight.DispositionPreflight.test_empty_and_nonactive_are_not_readiness_and_refusals_stay_flat)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "~/.codex/worktrees/platform-landing/Libration AI Platform/packages/spine/tests/test_disposition_preflight.py", line 145, in test_empty_and_nonactive_are_not_readiness_and_refusals_stay_flat
    facts=self.read(card)
  File "~/.codex/worktrees/platform-landing/Libration AI Platform/packages/spine/tests/test_disposition_preflight.py", line 58, in read
    self.assertEqual(r.status_code, 200, r.text)
    ~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: 404 != 200 : {"detail":"Not Found"}

======================================================================
FAIL: test_last_inch_claim_is_not_a_receipt_and_read_writes_nothing (packages.spine.tests.test_disposition_preflight.DispositionPreflight.test_last_inch_claim_is_not_a_receipt_and_read_writes_nothing)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "~/.codex/worktrees/platform-landing/Libration AI Platform/packages/spine/tests/test_disposition_preflight.py", line 120, in test_last_inch_claim_is_not_a_receipt_and_read_writes_nothing
    facts=self.read(card)
  File "~/.codex/worktrees/platform-landing/Libration AI Platform/packages/spine/tests/test_disposition_preflight.py", line 58, in read
    self.assertEqual(r.status_code, 200, r.text)
    ~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: 404 != 200 : {"detail":"Not Found"}

======================================================================
FAIL: test_named_discharge_and_all_work_order_generations (packages.spine.tests.test_disposition_preflight.DispositionPreflight.test_named_discharge_and_all_work_order_generations)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "~/.codex/worktrees/platform-landing/Libration AI Platform/packages/spine/tests/test_disposition_preflight.py", line 99, in test_named_discharge_and_all_work_order_generations
    facts = self.read(card)
  File "~/.codex/worktrees/platform-landing/Libration AI Platform/packages/spine/tests/test_disposition_preflight.py", line 58, in read
    self.assertEqual(r.status_code, 200, r.text)
    ~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: 404 != 200 : {"detail":"Not Found"}

======================================================================
FAIL: test_served_history_still_needs_a_final_update (packages.spine.tests.test_disposition_preflight.DispositionPreflight.test_served_history_still_needs_a_final_update)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "~/.codex/worktrees/platform-landing/Libration AI Platform/packages/spine/tests/test_disposition_preflight.py", line 85, in test_served_history_still_needs_a_final_update
    facts = self.read(card)['audiences'][0]
            ~~~~~~~~~^^^^^^
  File "~/.codex/worktrees/platform-landing/Libration AI Platform/packages/spine/tests/test_disposition_preflight.py", line 58, in read
    self.assertEqual(r.status_code, 200, r.text)
    ~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: 404 != 200 : {"detail":"Not Found"}

----------------------------------------------------------------------
Ran 5 tests in 15.983s

FAILED (failures=5)
Previous HEAD position was 761497f6 test: require a visible facts-only late disposition snapshot
Switched to branch 'codex/late-preflight-door-4645'
CLOSURE worker4645 absent; volumes not enumerated
COMMAND backend-final ["/opt/homebrew/opt/python@3.14/bin/python3.14", "-m", "unittest", "-v", "packages.spine.tests.test_disposition_preflight", "packages.spine.tests.test_console_holds", "packages.spine.tests.test_paging", "packages.spine.tests.test_journey_1_member_reports"] EXIT 0
~/Library/Python/3.14/lib/python/site-packages/fastapi/testclient.py:1: StarletteDeprecationWarning: Using `httpx` with `starlette.testclient` is deprecated; install `httpx2` instead.
  from starlette.testclient import TestClient as TestClient  # noqa
test_disposed_drafts_leave_the_audience_owed (packages.spine.tests.test_disposition_preflight.DispositionPreflight.test_disposed_drafts_leave_the_audience_owed) ... SPINE_SESSION_SECRET is unset — signing operator sessions with an EPHEMERAL per-process key. Sessions will not survive a restart, and this is NOT for production; set SPINE_SESSION_SECRET at deploy.
ok
test_empty_and_nonactive_are_not_readiness_and_refusals_stay_flat (packages.spine.tests.test_disposition_preflight.DispositionPreflight.test_empty_and_nonactive_are_not_readiness_and_refusals_stay_flat) ... ok
test_last_inch_claim_is_not_a_receipt_and_read_writes_nothing (packages.spine.tests.test_disposition_preflight.DispositionPreflight.test_last_inch_claim_is_not_a_receipt_and_read_writes_nothing) ... ok
test_named_discharge_and_all_work_order_generations (packages.spine.tests.test_disposition_preflight.DispositionPreflight.test_named_discharge_and_all_work_order_generations) ... ok
test_reporter_read_keeps_its_existing_triage_only_scope (packages.spine.tests.test_disposition_preflight.DispositionPreflight.test_reporter_read_keeps_its_existing_triage_only_scope) ... ok
test_served_history_still_needs_a_final_update (packages.spine.tests.test_disposition_preflight.DispositionPreflight.test_served_history_still_needs_a_final_update) ... ok
test_BOTH_new_acts_and_the_read_are_behind_the_ACTING_PLANE_GUARD (packages.spine.tests.test_console_holds.Holds.test_BOTH_new_acts_and_the_read_are_behind_the_ACTING_PLANE_GUARD)
STRUCTURAL, not behavioural — `test_console_approve.py`'s law: a ... ok
test_ONE_of_TWO_notices_on_a_slot_serves_the_audience_and_clause_3_STILL_HOLDS (packages.spine.tests.test_console_holds.Holds.test_ONE_of_TWO_notices_on_a_slot_serves_the_audience_and_clause_3_STILL_HOLDS)
**THE SERVE WRITE IS PER-NOTICE, because `model.py::_serve` is** — ... ok
test_THE_LOOP_CLOSES (packages.spine.tests.test_console_holds.Holds.test_THE_LOOP_CLOSES)
**THE WHOLE ARC, IN ONE WITNESS.** An emergency card carrying all ... ok
test_TWO_OF_THE_FOUR_HOLDS_ARE_ADVISORY_AND_THE_STORE_LETS_A_CARD_PAST_THEM (packages.spine.tests.test_console_holds.Holds.test_TWO_OF_THE_FOUR_HOLDS_ARE_ADVISORY_AND_THE_STORE_LETS_A_CARD_PAST_THEM)
**THE VACUITY, PINNED RATHER THAN DESCRIBED — and it is the ... ok
test_a_DISCHARGED_audience_is_never_downgraded_by_a_notice_ending (packages.spine.tests.test_console_holds.Holds.test_a_DISCHARGED_audience_is_never_downgraded_by_a_notice_ending)
The serve write's one guard, driven: a named human's own ruling ... ok
test_a_DISCHARGE_over_a_LIVE_NOTICE_REFUSES_and_NAMES_THE_HONEST_ACT (packages.spine.tests.test_console_holds.Holds.test_a_DISCHARGE_over_a_LIVE_NOTICE_REFUSES_and_NAMES_THE_HONEST_ACT)
**THE DOOR'S F1, PINNED — a permanent false seal was reachable.** ... ok
test_a_RECALL_that_lands_the_LAST_notice_out_of_flight_completes_the_track (packages.spine.tests.test_console_holds.Holds.test_a_RECALL_that_lands_the_LAST_notice_out_of_flight_completes_the_track)
Door 4450 A4, probe K's shape: the law can turn true on an act ... ok
test_a_REJECTED_draft_leaves_the_obligation_OWED_and_the_axis_GUIDING (packages.spine.tests.test_console_holds.Holds.test_a_REJECTED_draft_leaves_the_obligation_OWED_and_the_axis_GUIDING)
Leg 10's other half, FX-1's shape through the console: the ... ok
test_a_SECOND_discharge_refuses_and_a_SERVED_audience_is_never_RE_SPELLED (packages.spine.tests.test_console_holds.Holds.test_a_SECOND_discharge_refuses_and_a_SERVED_audience_is_never_RE_SPELLED) ... ok
test_a_SERVING_end_moves_ONLY_an_ACTIVE_GUIDING_card (packages.spine.tests.test_console_holds.Holds.test_a_SERVING_end_moves_ONLY_an_ACTIVE_GUIDING_card)
Door 4450 A5 (ii): `complete_protect`'s compare-and-swap is the ... ok
test_a_body_that_names_the_human_is_REFUSED_and_nothing_is_written (packages.spine.tests.test_console_holds.Holds.test_a_body_that_names_the_human_is_REFUSED_and_nothing_is_written) ... ok
test_a_card_still_holding_ONE_of_the_four_is_still_REFUSED (packages.spine.tests.test_console_holds.Holds.test_a_card_still_holding_ONE_of_the_four_is_still_REFUSED)
The negative control, without which leg 8 proves only that the ... ok
test_a_card_with_NO_holds_reports_four_empty_answers (packages.spine.tests.test_console_holds.Holds.test_a_card_with_NO_holds_reports_four_empty_answers)
§7.1's calm, and it must be a real answer rather than a blank: ... ok
test_an_UNSET_session_tenant_REFUSES_rather_than_reading_EMPTY (packages.spine.tests.test_console_holds.Holds.test_an_UNSET_session_tenant_REFUSES_rather_than_reading_EMPTY)
The silent-zero law: a card's holds reported as "none" about the ... ok
test_resolving_a_notice_ENDS_ITS_AUDIENCE_TOO (packages.spine.tests.test_console_holds.Holds.test_resolving_a_notice_ENDS_ITS_AUDIENCE_TOO)
`model.py::_serve` — declared by the statespec since 0002's ... ok
test_the_DISCHARGE_seals_a_HUMAN_act_and_REACHES_THE_CHAIN (packages.spine.tests.test_console_holds.Holds.test_the_DISCHARGE_seals_a_HUMAN_act_and_REACHES_THE_CHAIN) ... ok
test_the_DISCHARGE_that_ends_the_LAST_obligation_completes_the_track (packages.spine.tests.test_console_holds.Holds.test_the_DISCHARGE_that_ends_the_LAST_obligation_completes_the_track)
Door 4450 A3, driven. Slot 0 is SERVED by its notice's honest end ... ok
test_the_HOLDS_read_is_GATED_and_the_refusal_NAMES_NOTHING (packages.spine.tests.test_console_holds.Holds.test_the_HOLDS_read_is_GATED_and_the_refusal_NAMES_NOTHING) ... ok
test_the_IN_FLIGHT_refusal_is_PER_SLOT_and_the_honest_act_CLEARS_BOTH (packages.spine.tests.test_console_holds.Holds.test_the_IN_FLIGHT_refusal_is_PER_SLOT_and_the_honest_act_CLEARS_BOTH)
The predicate is the STORE's mirror of what the surface shows, ... ok
test_the_LAST_TWO_obligations_ending_AT_ONCE_still_complete_the_track (packages.spine.tests.test_console_holds.Holds.test_the_LAST_TWO_obligations_ending_AT_ONCE_still_complete_the_track)
The race `complete_protect`'s card lock closes. Two named humans ... ok
test_the_LAST_obligation_ending_moves_the_PROTECT_AXIS_to_protect_complete (packages.spine.tests.test_console_holds.Holds.test_the_LAST_obligation_ending_moves_the_PROTECT_AXIS_to_protect_complete)
Leg 10's positive half, through the console's own doors, one ... ok
test_the_REOPEN_door_refuses_401_422_404_FLAT_409_writing_nothing (packages.spine.tests.test_console_holds.Holds.test_the_REOPEN_door_refuses_401_422_404_FLAT_409_writing_nothing)
The family's four refusals, and the store's own: a card outside ... ok
test_the_REOPEN_door_reopens_a_RESOLVED_card_in_the_SESSIONS_name (packages.spine.tests.test_console_holds.Holds.test_the_REOPEN_door_reopens_a_RESOLVED_card_in_the_SESSIONS_name)
§5.9's reopen row, performed: the base moves, the prior terminal ... ok
test_the_new_doors_refuse_FLAT_with_no_enumeration_oracle (packages.spine.tests.test_console_holds.Holds.test_the_new_doors_refuse_FLAT_with_no_enumeration_oracle) ... ok
test_the_notice_resolve_refuses_a_notice_that_is_not_ACTIVE (packages.spine.tests.test_console_holds.Holds.test_the_notice_resolve_refuses_a_notice_that_is_not_ACTIVE) ... ok
test_a_after_hours_a_breach_pages_the_oncall (packages.spine.tests.test_paging.PageLane.test_a_after_hours_a_breach_pages_the_oncall)
The 2:14 AM gas leak, carried the last inch: the floor's task ... ok
test_b_one_page_per_subject_never_a_second (packages.spine.tests.test_paging.PageLane.test_b_one_page_per_subject_never_a_second)
Re-sweeping an already-paged breach sends nothing: telling the ... ok
test_c_business_hours_send_nothing_and_say_why (packages.spine.tests.test_paging.PageLane.test_c_business_hours_send_nothing_and_say_why)
During the window the campus watches itself — the sending arms ... ok
test_d_unconfigured_oncall_reports_itself (packages.spine.tests.test_paging.PageLane.test_d_unconfigured_oncall_reports_itself)
A campus with no on-call row gets an honest gap in every beat ... ok
test_e_acknowledgment_is_a_named_humans_act (packages.spine.tests.test_paging.PageLane.test_e_acknowledgment_is_a_named_humans_act)
The on-call answers BY NAME; an unnamed or doubled answer is ... ok
test_f_the_stale_arm_is_window_blind_and_seals_once (packages.spine.tests.test_paging.PageLane.test_f_the_stale_arm_is_window_blind_and_seals_once)
A page unanswered past its clock seals `page.stale_escalated` ... ok
test_g_a_fold_quarantined_row_pages_and_fills_the_reserved_seam (packages.spine.tests.test_paging.PageLane.test_g_a_fold_quarantined_row_pages_and_fills_the_reserved_seam)
The F5 owed pager: a quarantined seal pages the on-call and ... ok
test_h_the_fold_accepts_all_three_ratified_words (packages.spine.tests.test_paging.PageLane.test_h_the_fold_accepts_all_three_ratified_words)
End to end into the chain: the three words fold — the human ... ok
test_i_a_rebreached_subject_pages_anew (packages.spine.tests.test_paging.PageLane.test_i_a_rebreached_subject_pages_anew)
Resolve the task, let the same card breach again: a NEW task ... ok
test_j_the_beat_carries_the_page_organ (packages.spine.tests.test_paging.PageLane.test_j_the_beat_carries_the_page_organ)
The worker's beat runs the lane behind the window seam, and an ... ok
test_k_an_unreached_high_need_member_pages_the_oncall (packages.spine.tests.test_paging.PageLane.test_k_an_unreached_high_need_member_pages_the_oncall)
His 'Both, staged' ruling (2026-08-28), the on-call leg: the ... ok
test_l_only_the_open_high_need_class_pages (packages.spine.tests.test_paging.PageLane.test_l_only_the_open_high_need_class_pages)
A resolved task and a non-high-need task page nothing — and ... ok
test_A_MEMBER_REPORTS_and_a_STRANGER_VERIFIES_EVERY_LEG (packages.spine.tests.test_journey_1_member_reports.JourneyOne.test_A_MEMBER_REPORTS_and_a_STRANGER_VERIFIES_EVERY_LEG) ... ok

----------------------------------------------------------------------
Ran 44 tests in 70.217s

OK
CLOSURE worker4645 absent; volumes not enumerated
COMMAND design ["/opt/homebrew/opt/python@3.14/bin/python3.14", "-m", "unittest", "-v", "packages.spine.tests.test_console_lexicon", "packages.spine.tests.test_console_design"] EXIT 0
test_every_detail_a_page_can_render_passed_the_typeof_rule (packages.spine.tests.test_console_lexicon.NoReaderRendersARawDetail.test_every_detail_a_page_can_render_passed_the_typeof_rule) ... ok
test_the_scan_reads_code_not_comments_or_strings (packages.spine.tests.test_console_lexicon.NoReaderRendersARawDetail.test_the_scan_reads_code_not_comments_or_strings)
The witness of the scan's own failure mode: a comment or string ... ok
test_every_DELIBERATELY_RAW_word_is_ON_the_lines_it_cites (packages.spine.tests.test_console_lexicon.TheLexiconIsTotal.test_every_DELIBERATELY_RAW_word_is_ON_the_lines_it_cites)
The drawings really do write these raw, on those lines. ... ok
test_the_DELIBERATELY_RAW_words_are_real_and_are_NOT_in_the_map (packages.spine.tests.test_console_lexicon.TheLexiconIsTotal.test_the_DELIBERATELY_RAW_words_are_real_and_are_NOT_in_the_map)
An exclusion must be a decision about a word that exists. ... ok
test_the_RULED_RAW_words_are_real_and_are_NOT_in_the_map (packages.spine.tests.test_console_lexicon.TheLexiconIsTotal.test_the_RULED_RAW_words_are_real_and_are_NOT_in_the_map)
Same two teeth as the drawn-raw set: a decision about a word that ... ok
test_the_derivation_SEES_every_shape_a_migration_may_seed (packages.spine.tests.test_console_lexicon.TheLexiconIsTotal.test_the_derivation_SEES_every_shape_a_migration_may_seed)
**THE DOMAIN IS ONLY AS TOTAL AS THE READ THAT DERIVES IT.** ... ok
test_the_map_is_TOTAL_over_every_registry_a_surface_reads (packages.spine.tests.test_console_lexicon.TheLexiconIsTotal.test_the_map_is_TOTAL_over_every_registry_a_surface_reads) ... ok
test_no_surface_composes_prose_where_the_map_answers_null (packages.spine.tests.test_console_lexicon.TheMapIsTheOnlyHome.test_no_surface_composes_prose_where_the_map_answers_null)
**RE-GRADED, NEVER LOOSENED (E19.7) — the re-door's c9f0232 F3.** ... ok
test_no_surface_renders_a_CHANNEL_without_asking_the_map (packages.spine.tests.test_console_lexicon.TheMapIsTheOnlyHome.test_no_surface_renders_a_CHANNEL_without_asking_the_map)
**A CALL SITE THAT NEVER ASKS HAS NO `??` TO FIND.** ... ok
test_A20_carries_the_DERIVED_counts_and_not_last_months (packages.spine.tests.test_console_lexicon.TheRegisterAgreesWithTheMap.test_A20_carries_the_DERIVED_counts_and_not_last_months)
**A20 QUOTES SIX NUMBERS ABOUT THE MAP AND NOTHING HELD ANY OF ... ok
test_A35_carries_exactly_the_unmapped_words (packages.spine.tests.test_console_lexicon.TheRegisterAgreesWithTheMap.test_A35_carries_exactly_the_unmapped_words) ... ok
test_every_RATIFIED_sentence_is_recorded_in_the_register (packages.spine.tests.test_console_lexicon.TheRegisterAgreesWithTheMap.test_every_RATIFIED_sentence_is_recorded_in_the_register)
**WHAT MAKES THE NEW CITE SHAPE CHECKABLE.** ... ok
test_every_cited_line_really_carries_those_words (packages.spine.tests.test_console_lexicon.TheSentencesAreHis.test_every_cited_line_really_carries_those_words)
The strongest form of "his, verbatim": read the HTML. ... ok
test_every_sentence_cites_a_drawing_line_or_declares_itself_mine (packages.spine.tests.test_console_lexicon.TheSentencesAreHis.test_every_sentence_cites_a_drawing_line_or_declares_itself_mine)
**EXTENDED, NOT LOOSENED, FOR THE RATIFICATION (E19.7).** ... ok
test_the_DRAWN_sentences_are_HIS_EXACT_WORDS_and_no_other (packages.spine.tests.test_console_lexicon.TheSentencesAreHis.test_the_DRAWN_sentences_are_HIS_EXACT_WORDS_and_no_other)
**THE SECOND LOCK ON HIS AUTHORITY** — the residual `cite_refusal` ... ok
test_the_authority_check_REFUSES_a_fragment_of_the_cited_line (packages.spine.tests.test_console_lexicon.TheSentencesAreHis.test_the_authority_check_REFUSES_a_fragment_of_the_cited_line)
**THE P1, PLANTED AND REFUSED — IN MEMORY, NEVER ON THE MAP.** ... ok
test_the_sentences_that_are_NOT_his_are_named_as_such (packages.spine.tests.test_console_lexicon.TheSentencesAreHis.test_the_sentences_that_are_NOT_his_are_named_as_such)
**THE DECLARATION IS GONE, AND ITS TEETH ARE NOT.** ... ok
test_both_themes_actually_redeclare_tokens (packages.spine.tests.test_console_design.ConsoleContrastLedgerTest.test_both_themes_actually_redeclare_tokens) ... ok
test_every_declared_pair_meets_its_floor (packages.spine.tests.test_console_design.ConsoleContrastLedgerTest.test_every_declared_pair_meets_its_floor) ... ok
test_every_light_pair_is_mirrored_in_dark (packages.spine.tests.test_console_design.ConsoleContrastLedgerTest.test_every_light_pair_is_mirrored_in_dark) ... ok
test_the_THREE_CURED_defects_are_still_CATCHABLE (packages.spine.tests.test_console_design.ConsoleContrastLedgerTest.test_the_THREE_CURED_defects_are_still_CATCHABLE) ... ok
test_the_TIGHTEST_translucent_pair_is_pinned_to_its_VALUE (packages.spine.tests.test_console_design.ConsoleContrastLedgerTest.test_the_TIGHTEST_translucent_pair_is_pinned_to_its_VALUE) ... ok
test_the_ledger_is_wired_at_all (packages.spine.tests.test_console_design.ConsoleContrastLedgerTest.test_the_ledger_is_wired_at_all) ... ok
test_ACT_PANELS_names_only_files_the_console_HAS (packages.spine.tests.test_console_design.ConsoleTokenDisciplineTest.test_ACT_PANELS_names_only_files_the_console_HAS)
A census entry for a file that is gone is a floor nobody will ever ... ok
test_NO_DECLARED_PANEL_HAS_STOPPED_MATCHING_THE_MARKER (packages.spine.tests.test_console_design.ConsoleTokenDisciplineTest.test_NO_DECLARED_PANEL_HAS_STOPPED_MATCHING_THE_MARKER)
**COMPLETENESS, DIRECTION TWO — and this is the direction the ... ok
test_NO_PANEL_COLLECTS_A_TYPED_REASON_WITHOUT_BEING_DECLARED (packages.spine.tests.test_console_design.ConsoleTokenDisciplineTest.test_NO_PANEL_COLLECTS_A_TYPED_REASON_WITHOUT_BEING_DECLARED)
**THE COMPLETENESS HALF, DIRECTION ONE — the reason the list is ... ok
test_a_console_COMPONENT_never_carries_an_inline_style (packages.spine.tests.test_console_design.ConsoleTokenDisciplineTest.test_a_console_COMPONENT_never_carries_an_inline_style)
§2.0's "the palette has exactly one home", and §3.2's closed ... ok
test_colour_literals_live_ONLY_in_the_token_sheet (packages.spine.tests.test_console_design.ConsoleTokenDisciplineTest.test_colour_literals_live_ONLY_in_the_token_sheet) ... ok
test_every_font_size_comes_from_the_closed_ladder (packages.spine.tests.test_console_design.ConsoleTokenDisciplineTest.test_every_font_size_comes_from_the_closed_ladder) ... ok
test_font_family_is_only_ever_one_of_the_two_voices (packages.spine.tests.test_console_design.ConsoleTokenDisciplineTest.test_font_family_is_only_ever_one_of_the_two_voices) ... ok
test_no_console_act_commits_on_an_INLINED_setTimeout_literal (packages.spine.tests.test_console_design.ConsoleTokenDisciplineTest.test_no_console_act_commits_on_an_INLINED_setTimeout_literal)
R2 door F1: the hold guards bind the CONSTANT, but the act commits ... ok
test_the_CLOCK_THAT_COMMITS_matches_the_ring_it_draws (packages.spine.tests.test_console_design.ConsoleTokenDisciplineTest.test_the_CLOCK_THAT_COMMITS_matches_the_ring_it_draws) ... ok
test_the_MACHINE_COMPOSED_reason_stays_in_the_MACHINE_VOICE (packages.spine.tests.test_console_design.ConsoleTokenDisciplineTest.test_the_MACHINE_COMPOSED_reason_stays_in_the_MACHINE_VOICE)
**C5-8's ONE REAL DECISION, MADE MACHINE-CHECKABLE** (the fifth ... ok
test_the_UNREACHED_row_is_amber_attention_NEVER_alarm (packages.spine.tests.test_console_design.ConsoleTokenDisciplineTest.test_the_UNREACHED_row_is_amber_attention_NEVER_alarm) ... ok
test_the_font_guards_CATCH_the_three_sneaks_they_now_claim_to (packages.spine.tests.test_console_design.ConsoleTokenDisciplineTest.test_the_font_guards_CATCH_the_three_sneaks_they_now_claim_to)
**THE DOOR ON THE TWO GUARDS ABOVE AND BELOW, and it is not ... ok
test_the_literal_guard_CATCHES_every_form_it_claims_to (packages.spine.tests.test_console_design.ConsoleTokenDisciplineTest.test_the_literal_guard_CATCHES_every_form_it_claims_to) ... ok
test_the_two_SAFETY_durations_survive_REDUCED_MOTION (packages.spine.tests.test_console_design.ConsoleTokenDisciplineTest.test_the_two_SAFETY_durations_survive_REDUCED_MOTION) ... ok

----------------------------------------------------------------------
Ran 37 tests in 0.456s

OK
COMMAND archmap ["/opt/homebrew/opt/python@3.14/bin/python3.14", "tools/archmap.py", "--check"] EXIT 0
archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration
COMMAND landing ["/opt/homebrew/opt/python@3.14/bin/python3.14", "tools/check_landing.py", "--base", "ac26388c7d8173a6d0942dbbfb351a58ace913b3", "--head", "HEAD"] EXIT 2
/opt/homebrew/Cellar/python@3.14/3.14.3_1/Frameworks/Python.framework/Versions/3.14/Resources/Python.app/Contents/MacOS/Python: can't open file '~/.codex/worktrees/platform-landing/Libration AI Platform/tools/check_landing.py': [Errno 2] No such file or directory
CLOSURE worker4645 absent; volumes not enumerated
Traceback (most recent call last):
  File "/private/tmp/claude-501/-Users-<user>/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad/doors/preflight-runtime-4645.py", line 42, in <module>
    run('landing',[sys.executable,'tools/check_landing.py','--base','ac26388c7d8173a6d0942dbbfb351a58ace913b3','--head','HEAD'])
    ~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/private/tmp/claude-501/-Users-<user>/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad/doors/preflight-runtime-4645.py", line 12, in run
    assert p.returncode==expected,(label,p.returncode)
           ^^^^^^^^^^^^^^^^^^^^^^
AssertionError: ('landing', 2)

```

### Initial web sandbox refusal

Capture: `/private/tmp/claude-501/-Users-<user>/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad/doors/preflight-4645-web-final.log`

```text

> libration-member-web@0.1.0 test
> vitest run --reporter=verbose

failed to load config from ~/.codex/worktrees/platform-landing/Libration AI Platform/web/vitest.config.ts

⎯⎯⎯⎯⎯⎯⎯ Startup Error ⎯⎯⎯⎯⎯⎯⎯⎯
Error: EPERM: operation not permitted, open '~/.codex/worktrees/platform-landing/Libration AI Platform/web/node_modules/.vite-temp/vitest.config.ts.timestamp-1790559693283-b499d1a0667998.mjs'
    at async open (node:internal/fs/promises:1281:25)
    at async Object.writeFile (node:internal/fs/promises:1899:14)
    at async loadConfigFromBundledFile (file://~/Work/Libration%20AI%20Platform/web/node_modules/vite/dist/node/chunks/node.js:37009:3)
    at async bundleAndLoadConfigFile (file://~/Work/Libration%20AI%20Platform/web/node_modules/vite/dist/node/chunks/node.js:36864:21)
    at async loadConfigFromFile (file://~/Work/Libration%20AI%20Platform/web/node_modules/vite/dist/node/chunks/node.js:36824:42)
    at async resolveConfig (file://~/Work/Libration%20AI%20Platform/web/node_modules/vite/dist/node/chunks/node.js:36433:22)
    at async _createServer (file://~/Work/Libration%20AI%20Platform/web/node_modules/vite/dist/node/chunks/node.js:26269:65)
    at async createViteServer (file://~/Work/Libration%20AI%20Platform/web/node_modules/vitest/dist/chunks/cli-api.BK8pd4xc.js:8835:17)
    at async createVitest (file://~/Work/Libration%20AI%20Platform/web/node_modules/vitest/dist/chunks/cli-api.BK8pd4xc.js:14221:18)
    at async prepareVitest (file://~/Work/Libration%20AI%20Platform/web/node_modules/vitest/dist/chunks/cli-api.BK8pd4xc.js:14588:14) {
  errno: -1,
  code: 'EPERM',
  syscall: 'open',
  path: '~/.codex/worktrees/platform-landing/Libration AI Platform/web/node_modules/.vite-temp/vitest.config.ts.timestamp-1790559693283-b499d1a0667998.mjs'
}




```

### Full final web suite

Capture: `/private/tmp/claude-501/-Users-<user>/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad/doors/preflight-4645-web-final-escalated.log`

```text

> libration-member-web@0.1.0 test
> vitest run --reporter=verbose


 RUN  v4.1.10 ~/.codex/worktrees/platform-landing/Libration AI Platform/web

 ✓ src/console/Storm.test.tsx > §7.3 — a FAILED read is an amber admission, NEVER the calm > admits the failure and does NOT say "no cards waiting" 81ms
 ✓ src/console/Storm.test.tsx > §7.3 — a FAILED read is an amber admission, NEVER the calm > admits a FALSY 200 body rather than a blank storm 7ms
 ✓ src/console/Storm.test.tsx > §7.3 — a FAILED read is an amber admission, NEVER the calm > admits a 200 missing the contract (rows without total/backlog) 7ms
 ✓ src/console/Storm.test.tsx > §7.3 — a FAILED read is an amber admission, NEVER the calm > LOADING IS NOTHING (§7.2, DON'T 10) — never a spinner sentence 1ms
 ✓ src/console/Holds.test.tsx > §7.2 — loading materializes, it never spins > renders NOTHING while the read is in flight 15ms
 ✓ src/console/Holds.test.tsx > §7.1 / §7.3 — the calm is EARNED, the admission is AMBER > speaks the calm only when all four clauses are clear 10ms
 ✓ src/console/Holds.test.tsx > §7.1 / §7.3 — the calm is EARNED, the admission is AMBER > a card held at REST or at its RETURN is never read as calm (door 4613 A1) — the panel stays silent 11ms
 ✓ src/console/Holds.test.tsx > §7.1 / §7.3 — the calm is EARNED, the admission is AMBER > a FAILED read is an amber admission and never the calm 4ms
 ✓ src/console/Holds.test.tsx > §7.1 / §7.3 — the calm is EARNED, the admission is AMBER > the gated read's ORDINARY 401 rides the amber branch, and the sentence says what to do 6ms
 ✓ src/console/Holds.test.tsx > §7.1 / §7.3 — the calm is EARNED, the admission is AMBER > a 200 that is NOT the contract is admitted, never read as calm 3ms
 ✓ src/console/Holds.test.tsx > the four clauses, each named as its own standing card > renders every hold from the full contract 26ms
 ✓ src/console/Holds.test.tsx > the four clauses, each named as its own standing card > THE OVERLAY IS A HOLD ONLY WHEN THE READ SAYS SO — this surface keeps no copy of OVERLAY_LIVE 4ms
 ✓ src/console/Holds.test.tsx > the four clauses, each named as its own standing card > an ENGAGED overlay says why there is no act, and offers none 5ms
 ✓ src/console/Holds.test.tsx > the four clauses, each named as its own standing card > an APPROVED notice says which act owns it, and offers none 9ms
 ✓ src/console/Quarantine.test.tsx > §7.2 — loading materializes, it never spins > renders NOTHING while the read is in flight 16ms
 ✓ src/console/Quarantine.test.tsx > THE MACHINE-COMPOSED REASON stays in the MACHINE VOICE (§3.1) > renders the reason VERBATIM in the mono slot — never re-worded 12ms
 ✓ src/console/Quarantine.test.tsx > THE MACHINE-COMPOSED REASON stays in the MACHINE VOICE (§3.1) > renders an UNKNOWN reason exactly as well — the domain is unbounded 6ms
 ✓ src/console/Quarantine.test.tsx > a DESTROYED EMERGENCY lands LOUDLY (the amber attention register) > flags the tripwire-lane row with the amber classification 7ms
 ✓ src/console/Quarantine.test.tsx > a DESTROYED EMERGENCY lands LOUDLY (the amber attention register) > does NOT flag an ordinary destroyed row — loud is EARNED 5ms
 ✓ src/console/Quarantine.test.tsx > a DESTROYED EMERGENCY lands LOUDLY (the amber attention register) > NEVER takes the alarm register — §2.3 reserves it for breakage 7ms
 ✓ src/console/Quarantine.test.tsx > a DESTROYED EMERGENCY lands LOUDLY (the amber attention register) > shows the payload's CLAIMS as claims, and SAYS a missing one 9ms
 ✓ src/console/Quarantine.test.tsx > a DESTROYED EMERGENCY lands LOUDLY (the amber attention register) > renders the destruction as an ELAPSED AGE, never a wall clock 12ms
 ✓ src/console/Quarantine.test.tsx > §7.1 — an empty dead-letter is the calm best-state > renders a calm sentence, no card, no alarm 3ms
 ✓ src/console/Quarantine.test.tsx > §7.3 — a FAILED read is an amber admission, NEVER the calm > admits the failure and does NOT say the machine destroyed nothing 5ms
 ✓ src/console/Quarantine.test.tsx > §7.3 — a FAILED read is an amber admission, NEVER the calm > admits a 200 that PARSES TO A FALSY BODY rather than sitting blank 3ms
 ✓ src/console/Quarantine.test.tsx > §7.3 — a FAILED read is an amber admission, NEVER the calm > a 401 admits the SEAT is needed, never the calm and never blank 2ms
 ✓ src/console/Quarantine.test.tsx > DON'T 11 / §5.9 — asking is free; acting signs your name > names the human who will be recorded, on the button itself 11ms
 ✓ src/console/Dispatch.test.tsx > §7.2 — loading materializes, it never spins > renders NOTHING while the read is in flight 15ms
 ✓ src/console/Dispatch.test.tsx > §7.3 — a FAILED read is an amber admission, NEVER the calm > admits the failure with the bold LEAD and the server sentence 8ms
 ✓ src/console/Dispatch.test.tsx > §7.3 — a FAILED read is an amber admission, NEVER the calm > admits a FALSY 200 body rather than sitting blank 7ms
 ✓ src/console/Dispatch.test.tsx > §7.3 — a FAILED read is an amber admission, NEVER the calm > admits a 200 missing half the contract (pages without assignments) 3ms
 ✓ src/console/Dispatch.test.tsx > §7.3 — a FAILED read is an amber admission, NEVER the calm > 401 admits the SEAT is needed, never the calm and never blank 5ms
 ✓ src/console/Dispatch.test.tsx > §7.1 — the calm speaks only on a wholly empty success > renders the calm sentence when BOTH lists are empty 4ms
 ✓ src/console/Dispatch.test.tsx > §7.1 — the calm speaks only on a wholly empty success > one open assignment forbids the calm even with zero pages 5ms
 ✓ src/console/Dispatch.test.tsx > the lane, drawn whole in the ceremony's grammar > renders both organs from the full contract — the page's subject in the mono voice, its card, its contact; the assignment's card and seat 14ms
 ✓ src/console/Dispatch.test.tsx > the lane, drawn whole in the ceremony's grammar > marks a STALE page loud — and ordinary rows stay quiet 8ms
 ✓ src/console/Dispatch.test.tsx > DON'T 11 / §5.9 — asking is free; acting signs your name > offers NO act at all when no one is at the seat — on all three 8ms
 ✓ src/console/Dispatch.test.tsx > DON'T 11 / §5.9 — asking is free; acting signs your name > names the human who will sign, on each button itself 7ms
 ✓ src/console/Escalations.test.tsx > §7.2 — loading materializes, it never spins > renders NOTHING while the read is in flight 19ms
 ✓ src/console/Escalations.test.tsx > the unreached HIGH-NEED person lands LOUDLY (safety fork #2) > flags the high-need row with the amber attention register 18ms
 ✓ src/console/Escalations.test.tsx > the unreached HIGH-NEED person lands LOUDLY (safety fork #2) > does NOT flag an ordinary unreached row — loud is EARNED 8ms
 ✓ src/console/Escalations.test.tsx > the unreached HIGH-NEED person lands LOUDLY (safety fork #2) > NAMES the person — the §11-A26 departure, the machine voice 6ms
 ✓ src/console/Escalations.test.tsx > the unreached HIGH-NEED person lands LOUDLY (safety fork #2) > NEVER takes the alarm register — a person unreached is not breakage 10ms
 ✓ src/console/Escalations.test.tsx > the unreached HIGH-NEED person lands LOUDLY (safety fork #2) > carries the reason in words (DON'T 5) and the notice context 3ms
 ✓ src/console/Escalations.test.tsx > the unreached HIGH-NEED person lands LOUDLY (safety fork #2) > speaks the THIRD reason in HIS words — the bare token is gone (A35) 4ms
 ✓ src/console/Escalations.test.tsx > §7.1 — no one unreached is the calm best-state > renders a calm sentence, no card, no alarm 3ms
 ✓ src/console/Escalations.test.tsx > §7.3 — a FAILED read is an amber admission, never the calm > admits the failure and does NOT show "no one unreached" 5ms
 ✓ src/console/Escalations.test.tsx > §7.3 — a FAILED read is an amber admission, never the calm > admits a 200 that PARSES TO A FALSY BODY rather than sitting blank 6ms
 ✓ src/console/Escalations.test.tsx > §7.3 — a FAILED read is an amber admission, never the calm > R3 — a 401 admits the SEAT is needed, never the calm and never blank 4ms
 ✓ src/console/Escalations.test.tsx > F4 — opened_at renders the ELAPSED AGE, never a wall clock > renders a days-old task as its age ("3d"), not a HH:MM time 4ms
 ✓ src/console/Escalations.test.tsx > DON'T 11 / §5.9 — asking is free; acting signs your name > names the human who will close it, on the button itself 7ms
 ✓ src/console/CaseRoom.test.tsx > §7.2 — loading materializes, it never spins > renders NOTHING while the read is in flight 22ms
 ✓ src/console/CaseRoom.test.tsx > §5.6 — the triad, and the named human (DON'T 11) > shows owner · the NAMED approver + reason + time · expiry 12ms
 ✓ src/console/CaseRoom.test.tsx > §5.6 — the triad, and the named human (DON'T 11) > a DRAFT says no human has signed — never an anonymous gravity 9ms
 ✓ src/console/CaseRoom.test.tsx > §5.6 — the triad, and the named human (DON'T 11) > never renders "valid until None" for a notice with no expiry 6ms
 ✓ src/console/CaseRoom.test.tsx > §5.6 — presumed ≠ confirmed, on the surface (DON'T 4) > renders a gateway_accepted rung with ALL THREE presumption signals 14ms
 ✓ src/console/CaseRoom.test.tsx > §5.6 — presumed ≠ confirmed, on the surface (DON'T 4) > a gateway_accepted rung NEVER claims a read; confirmed_read does 8ms
 ✓ src/console/CaseRoom.test.tsx > §5.6 — presumed ≠ confirmed, on the surface (DON'T 4) > renders the withheld variant — the audience's people, not shown 7ms
 ✓ src/console/CaseRoom.test.tsx > §7.3 — the fates that did not go carry their reason > shows a suppression (◦, held) and a failure (✕, gone), each with why 17ms
Not implemented: HTMLCanvasElement's getContext() method: without installing the canvas npm package
Not implemented: Window's scrollTo() method
 ✓ src/console/Storm.test.tsx > the queue, drawn whole in the ceremony's grammar > keeps the SERVED order (the ascending-rank re-sort would flip it) 9ms
 ✓ src/console/Storm.test.tsx > the queue, drawn whole in the ceremony's grammar > renders the three content states as DIFFERENT FACTS — and the member's own act outranks the shield 6ms
 ✓ src/console/Storm.test.tsx > the queue, drawn whole in the ceremony's grammar > says WHY the floor lifted a card (the warn kicker), the holds, and the pattern count 10ms
 ✓ src/console/Storm.test.tsx > the queue, drawn whole in the ceremony's grammar > the BANNER rides verbatim and the BRIEF tells the whole arithmetic — shown, total, and the backlog behind the page 12ms
 ✓ src/console/Storm.test.tsx > the queue, drawn whole in the ceremony's grammar > a non-empty BACKLOG forbids the calm even with zero rows 4ms
 ✓ src/console/Storm.test.tsx > the queue, drawn whole in the ceremony's grammar > the TRUE calm: only a successful, WHOLLY empty read says it 5ms
 ✓ src/console/Storm.test.tsx > the queue, drawn whole in the ceremony's grammar > has no serious axe violations 38ms
 ✓ src/console/Storm.test.tsx > W-1 — a LIST detail is no sentence, never "[object Object]" > the queue read: a LIST detail earns the existing fallback 5ms
 ✓ src/console/Storm.test.tsx > W-1 — a LIST detail is no sentence, never "[object Object]" > the queue read: a STRING detail is still the server's own words 6ms
 ✓ src/console/Quarantine.test.tsx > DON'T 11 / §5.9 — asking is free; acting signs your name > offers NO act at all when no one is at the seat 3ms
 ✓ src/console/Quarantine.test.tsx > DON'T 11 / §5.9 — asking is free; acting signs your name > shows a row the act REFUSES, and offers no button on it 4ms
 ✓ src/console/Quarantine.test.tsx > §7.5 — the hold IS the ceremony, on this queue row too > refuses to arm without a typed reason 7ms
 ✓ src/console/Holds.test.tsx > the four clauses, each named as its own standing card > the live notice row says its DISPATCH is live — never that a person is reading it 8ms
 ✓ src/console/Holds.test.tsx > the four clauses, each named as its own standing card > an audience whose slot carries a LIVE NOTICE offers NO discharge and points at the resolve 6ms
 ✓ src/console/Holds.test.tsx > the four clauses, each named as its own standing card > the audience row is PER-SLOT — a live notice on one slot says nothing about another 9ms
 ✓ src/console/Holds.test.tsx > the four clauses, each named as its own standing card > the clock act PROMISES NOTHING about the card closing 11ms
 ✓ src/console/Holds.test.tsx > the four clauses, each named as its own standing card > an ENGAGED overlay says the row will OFFER ITS ACT — never that it clears 6ms
 ✓ src/console/Holds.test.tsx > DON'T 11 — asking is free; acting signs your name > offers no ceremony at all when nobody is at the seat 4ms
 ✓ src/console/Holds.test.tsx > DON'T 11 — asking is free; acting signs your name > names the human who will sign, on each button itself 10ms
Not implemented: Window's scrollTo() method
Not implemented: Window's scrollTo() method
Not implemented: Window's scrollTo() method
 ✓ src/console/Escalations.test.tsx > DON'T 11 / §5.9 — asking is free; acting signs your name > offers NO act at all when no one is at the seat 4ms
 ✓ src/console/Escalations.test.tsx > §7.5 — the hold IS the ceremony, on the last inch too > refuses to arm without a typed reason 7ms
Not implemented: Window's scrollTo() method
 ✓ src/console/CaseRoom.test.tsx > §7.3 — the fates that did not go carry their reason > renders a fate with NO sentence as the wire's own word, never prose 14ms
 ✓ src/console/CaseRoom.test.tsx > §5.3 — the kicker speaks his sentence for the state (R8) > reads "awaiting signature", not the column's word 5ms
 ✓ src/console/CaseRoom.test.tsx > §5.3 — the kicker speaks his sentence for the state (R8) > the ACT card asks the SAME home — one state, one sentence 7ms
 ✓ src/console/CaseRoom.test.tsx > §5.3 — the kicker speaks his sentence for the state (R8) > speaks his ratified sentence for draft 8ms
 ✓ src/console/CaseRoom.test.tsx > §5.3 — the kicker speaks his sentence for the state (R8) > speaks his ratified sentence for approved 6ms
 ✓ src/console/CaseRoom.test.tsx > §5.3 — the kicker speaks his sentence for the state (R8) > speaks his ratified sentence for dispatching 4ms
 ✓ src/console/CaseRoom.test.tsx > §5.3 — the kicker speaks his sentence for the state (R8) > speaks his ratified sentence for notice_active 4ms
 ✓ src/console/CaseRoom.test.tsx > §5.3 — the kicker speaks his sentence for the state (R8) > speaks his ratified sentence for notice_resolved 4ms
 ✓ src/console/CaseRoom.test.tsx > §5.3 — the kicker speaks his sentence for the state (R8) > speaks his ratified sentence for expired 4ms
 ✓ src/console/CaseRoom.test.tsx > §5.3 — the kicker speaks his sentence for the state (R8) > speaks his ratified sentence for withdrawn 4ms
 ✓ src/console/CaseRoom.test.tsx > §5.3 — the kicker speaks his sentence for the state (R8) > speaks his ratified sentence for rejected 6ms
 ✓ src/console/CaseRoom.test.tsx > §5.3 — the kicker speaks his sentence for the state (R8) > keeps the URGENCY raw — the axis he ruled, not a gap 4ms
 ✓ src/console/CaseRoom.test.tsx > §5.6/§5.7 — the confession linkage points back > names the corrected event and its same-audience reach 4ms
 ✓ src/console/CaseRoom.test.tsx > §5.6/§5.7 — the confession linkage points back > keeps a literal he never drew RAW, rather than inventing one 4ms
 ✓ src/console/CaseRoom.test.tsx > §5.6/§5.7 — the confession linkage points back > says so honestly when the corrected event is not readable 5ms
 ✓ src/console/CaseRoom.test.tsx > §7.3 — a refusal is quiet, and it carries its reason > shows the API's FLAT refusal without narrowing it 3ms
 ✓ src/console/CaseRoom.test.tsx > §7.3 — a refusal is quiet, and it carries its reason > admits a 200 that PARSES TO A FALSY BODY rather than sitting blank 2ms
 ✓ src/console/CaseRoom.test.tsx > §5.2 — the consequence is stated IN PEOPLE, beside the button > says how many phones will ring, from the WIRE's count 7ms
 ✓ src/console/CaseRoom.test.tsx > §5.2 — the consequence is stated IN PEOPLE, beside the button > follows the count the read carries — never a number of its own 5ms
 ✓ src/console/CaseRoom.test.tsx > §5.2 — the consequence is stated IN PEOPLE, beside the button > is a TO-BE-REACHED count and never claims a delivery (DON'T 4) 4ms
 ✓ src/console/CaseRoom.test.tsx > §5.2 — the consequence is stated IN PEOPLE, beside the button > offers NO signature when the lineage has no assessed count 4ms
Not implemented: Window's scrollTo() method
Not implemented: Window's scrollTo() method
stderr | src/a11y.test.tsx > AC-7's two NAMED failures > moves FOCUS to the status region when the async result lands
An update to ReportPage inside a test was not wrapped in act(...).

When testing, code that causes React state updates should be wrapped into act(...):

act(() => {
  /* fire events that update state */
});
/* assert on the output */

This ensures that you're testing the behavior the user would see in the browser. Learn more at https://react.dev/link/wrap-tests-with-act

 ✓ src/console/ConsoleShell.test.tsx > §6 — the two permanent strips > renders THE SANDBOX STRIP, which nothing rendered before 32ms
 ✓ src/console/ConsoleShell.test.tsx > §6 — the two permanent strips > keeps the STANDING SAFETY LINE above the console 44ms
 ✓ src/console/ConsoleShell.test.tsx > §6 — the masthead keeps the SESSION operator on screen (A14 closed) > renders the wordmark and the SESSION seat — never a constant 9ms
Not implemented: Window's scrollTo() method
 ✓ src/a11y.test.tsx > §5.1a leg (i) — the standing safety line > renders inside the BANNER landmark on a matched route 65ms
 ✓ src/a11y.test.tsx > §5.1a leg (i) — the standing safety line > reaches a MATCHED route, not only the failure paths 14ms
 ✓ src/console/Ledger.test.tsx > §7.2 — loading materializes, it never spins > renders NOTHING while the read is in flight 11ms
 ✓ src/console/Ledger.test.tsx > §5.7 — the header states the chain's condition > shows entries AND breaks, in the seal register, when clean 11ms
 ✓ src/console/Ledger.test.tsx > §5.7 — the header states the chain's condition > names WHAT IT DID NOT CHECK, so "verified" is not a soft claim 9ms
 ✓ src/console/Ledger.test.tsx > §2.3 — alarm-red is truth-of-breakage, and here it is true > renders a BREAK as breakage, and REFUSES the sealed mark 7ms
 ✓ src/console/Ledger.test.tsx > §5.7 — every entry is attributed, in the voice its kind earns > reads a human's act as `act of` and a machine's as `by` 6ms
 ✓ src/console/Ledger.test.tsx > §5.7 — every entry is attributed, in the voice its kind earns > carries the seal chip with the event id and its sealed time 6ms
 ✓ src/console/Ledger.test.tsx > §5.7 — every entry is attributed, in the voice its kind earns > renders a literal HE HAS NOT RULED ON as the machine wrote it, in mono 5ms
 ✓ src/console/Ledger.test.tsx > §5.7 — every entry is attributed, in the voice its kind earns > renders a RATIFIED headline in his words, and drops the machine voice 5ms
 ✓ src/console/Ledger.test.tsx > §5.7 — every entry is attributed, in the voice its kind earns > renders HIS SENTENCE where he drew one, and drops the machine voice 4ms
 ✓ src/console/Ledger.test.tsx > §7.3 — a refusal is quiet, and it carries its reason > shows the API’s FLAT refusal without narrowing it 4ms
 ✓ src/console/Ledger.test.tsx > §7.3 — a refusal is quiet, and it carries its reason > admits a 200 that PARSES TO A FALSY BODY rather than sitting blank 3ms
 ✓ src/console/Ledger.test.tsx > §5.7 — the export is the one act that is only asking > points at the export route and downloads a file 5ms
 ✓ src/console/Ledger.test.tsx > §5.7 — the export is the one act that is only asking > WITHHOLDS the link with a reason when nobody is signed in 3ms
 ✓ src/console/Ledger.test.tsx > the shell mounts it, and only when a card was asked for > renders no ledger on a bare /console 18ms
Not implemented: Window's scrollTo() method
Not implemented: Window's scrollTo() method
Not implemented: Window's scrollTo() method
stderr | src/a11y.test.tsx > AC-7's two NAMED failures > ANNOUNCES the async result in a live region whose text CHANGES
An update to ReportPage inside a test was not wrapped in act(...).

When testing, code that causes React state updates should be wrapped into act(...):

act(() => {
  /* fire events that update state */
});
/* assert on the output */

This ensures that you're testing the behavior the user would see in the browser. Learn more at https://react.dev/link/wrap-tests-with-act

Not implemented: Window's scrollTo() method
Not implemented: Window's scrollTo() method
Not implemented: Window's scrollTo() method
Not implemented: Window's scrollTo() method
Not implemented: HTMLCanvasElement's getContext() method: without installing the canvas npm package
Not implemented: Window's scrollTo() method
Not implemented: HTMLCanvasElement's getContext() method: without installing the canvas npm package
Not implemented: Window's scrollTo() method
stdout | src/console/Ledger.test.tsx > axe — the necessary layer, never the sufficient one > finds no violation on the ledger, clean or broken
axe ledger: 1 rule(s) INCOMPLETE (not passes): color-contrast

 ✓ src/console/CaseRoom.test.tsx > §5.6 — only a DRAFT is offered a signature > shows NO signature on a notice already in flight or ended 16ms
 ✓ src/console/CaseRoom.test.tsx > DON'T 11 / §5.9 — asking is free; acting signs your name > names the human who will sign, on the button itself 4ms
 ✓ src/console/CaseRoom.test.tsx > DON'T 11 / §5.9 — asking is free; acting signs your name > offers NO act at all when no one is at the seat 4ms
 ✓ src/console/CaseRoom.test.tsx > §7.5 — the hold IS the ceremony > refuses to arm without a typed reason 8ms
Not implemented: Window's scrollTo() method
 ✓ src/console/ConsoleShell.test.tsx > §6 — the masthead keeps the SESSION operator on screen (A14 closed) > says NO OPERATOR SIGNED IN and offers sign-in when the session is absent 25ms
 ✓ src/console/ConsoleShell.test.tsx > §6 — the masthead keeps the SESSION operator on screen (A14 closed) > shows the RETIRED password door and the crossing that replaced it 44ms
 ✓ src/console/ConsoleShell.test.tsx > §6 — the masthead keeps the SESSION operator on screen (A14 closed) > admits it could not read the seat rather than showing a name 13ms
 ✓ src/console/ConsoleShell.test.tsx > §5.5 — the rail's `This seat` reads the send posture live > paints the card and materializes NOTHING while the read is in flight 7ms
 ✓ src/console/ConsoleShell.test.tsx > §5.5 — the rail's `This seat` reads the send posture live > renders the OPEN state in the seal register 9ms
 ✓ src/console/ConsoleShell.test.tsx > §5.5 — the rail's `This seat` reads the send posture live > renders a FROZEN switch with the named human and the reason 11ms
 ✓ src/console/ConsoleShell.test.tsx > §5.5 — the rail's `This seat` reads the send posture live > says NO EPISODE RECORDED rather than naming nobody 7ms
 ✓ src/console/ConsoleShell.test.tsx > §5.5 — the rail's `This seat` reads the send posture live > admits it could not read rather than claiming a state 7ms
Not implemented: Window's scrollTo() method
stdout | src/a11y.test.tsx > axe — the necessary layer, never the sufficient one > finds no violation on /, and REPORTS what it could not judge
axe /: 1 rule(s) INCOMPLETE (not passes): color-contrast

 ✓ src/a11y.test.tsx > AC-7's two NAMED failures > moves FOCUS to the status region when the async result lands 66ms
 ✓ src/a11y.test.tsx > AC-7's two NAMED failures > ANNOUNCES the async result in a live region whose text CHANGES 11ms
 ✓ src/a11y.test.tsx > axe — the necessary layer, never the sufficient one > scans EVERY route the router declares — the census, not a list 0ms
 ✓ src/a11y.test.tsx > axe — the necessary layer, never the sufficient one > reaches a GRANDCHILD route, which the retired census could not 1ms
Not implemented: Window's scrollTo() method
Not implemented: Window's scrollTo() method
Not implemented: HTMLCanvasElement's getContext() method: without installing the canvas npm package
Not implemented: Window's scrollTo() method
Not implemented: Window's scrollTo() method
 ✓ src/console/Ledger.test.tsx > the shell mounts it, and only when a card was asked for > renders it when `?card=` names one 13ms
stdout | src/console/Ledger.test.tsx > axe — the necessary layer, never the sufficient one > finds no violation on the ledger, clean or broken
axe ledger: 1 rule(s) INCOMPLETE (not passes): color-contrast

Not implemented: Window's scrollTo() method
 ✓ src/console/Ledger.test.tsx > axe — the necessary layer, never the sufficient one > finds no violation on the ledger, clean or broken 114ms
 ✓ src/console/Ledger.test.tsx > §5.7 — the VOICE moves with the answer, in the cascade > an UNMAPPED headline really renders mono, not merely asks to 6ms
 ✓ src/console/Ledger.test.tsx > §5.7 — the VOICE moves with the answer, in the cascade > a MAPPED headline really renders Switzer — the law's other half 3ms
 ✓ src/console/Ledger.test.tsx > the lexicon answers only what it holds > does not walk Object.prototype for a key the map never had 0ms
 ✓ src/console/Ledger.test.tsx > W-1 — a LIST detail is no sentence, never "[object Object]" > the ledger read: a LIST detail earns the existing fallback 3ms
 ✓ src/console/Ledger.test.tsx > W-1 — a LIST detail is no sentence, never "[object Object]" > the ledger read: a STRING detail is still the server's own words 3ms
Not implemented: HTMLCanvasElement's getContext() method: without installing the canvas npm package
stdout | src/a11y.test.tsx > axe — the necessary layer, never the sufficient one > finds no violation on /console, and REPORTS what it could not judge
axe /console: 1 rule(s) INCOMPLETE (not passes): color-contrast

Not implemented: HTMLCanvasElement's getContext() method: without installing the canvas npm package
Not implemented: Window's scrollTo() method
Not implemented: Window's scrollTo() method
Not implemented: HTMLCanvasElement's getContext() method: without installing the canvas npm package
stdout | src/a11y.test.tsx > axe — the necessary layer, never the sufficient one > finds no violation on /emergency-help, and REPORTS what it could not judge
axe /emergency-help: 1 rule(s) INCOMPLETE (not passes): color-contrast

stdout | src/console/ConsoleShell.test.tsx > axe — the necessary layer, never the sufficient one > finds no violation on /console, and REPORTS what it could not judge
axe /console: 1 rule(s) INCOMPLETE (not passes): color-contrast

Not implemented: Window's scrollTo() method
Not implemented: Window's scrollTo() method
Not implemented: Window's scrollTo() method
Not implemented: Window's scrollTo() method
 ✓ src/console/ConsoleShell.test.tsx > §5.5 — the rail's `This seat` reads the send posture live > admits it could not read when a 200 PARSES TO A FALSY BODY 8ms
 ✓ src/console/ConsoleShell.test.tsx > §5.5 — the rail's `This seat` reads the send posture live > REFUSES the four rows that have no read behind them 8ms
 ✓ src/console/ConsoleShell.test.tsx > §5.5 — the rail's `This seat` reads the send posture live > renders the LAST BEAT as an elapsed AGE, never a wall clock 9ms
 ✓ src/console/ConsoleShell.test.tsx > §5.5 — the rail's `This seat` reads the send posture live > says NO HEARTBEAT RECORDED when there is none — never amber, never blank 7ms
 ✓ src/console/ConsoleShell.test.tsx > axe — the necessary layer, never the sufficient one > finds no violation on /console, and REPORTS what it could not judge 62ms
 ✓ src/console/ConsoleShell.test.tsx > §5.8 — the freeze switch, built from the drawing > keeps the ACT BEHIND A COVER — nothing to hold until it is lifted 9ms
Not implemented: HTMLCanvasElement's getContext() method: without installing the canvas npm package
Not implemented: Window's scrollTo() method
 ✓ src/a11y.test.tsx > axe — the necessary layer, never the sufficient one > finds no violation on /, and REPORTS what it could not judge 50ms
 ✓ src/a11y.test.tsx > axe — the necessary layer, never the sufficient one > finds no violation on /console, and REPORTS what it could not judge 58ms
 ✓ src/a11y.test.tsx > axe — the necessary layer, never the sufficient one > finds no violation on /emergency-help, and REPORTS what it could not judge 20ms
Not implemented: Window's scrollTo() method
Not implemented: Window's scrollTo() method
Not implemented: Window's scrollTo() method
Not implemented: Window's scrollTo() method
 ✓ src/a11y.test.tsx > axe — the necessary layer, never the sufficient one > scans the console DEGRADED state too, which is what it used to scan 29ms
 ✓ src/a11y.test.tsx > the FAILURE paths — never rendered by any test until now > the stranded page carries the line IN ITS OWN SUBTREE 7ms
 ✓ src/a11y.test.tsx > §5.1a leg (ii) — the affirmative emergency control > is a real LINK, reachable by keyboard 8ms
 ✓ src/a11y.test.tsx > what this harness CANNOT do > proves jsdom cannot measure layout, so REFLOW is owed 0ms
 ✓ src/a11y.test.tsx > what this harness CANNOT do > records the SCREEN-READER half as a HUMAN duty 0ms
 ✓ src/console/ConsoleShell.test.tsx > §5.8 — the freeze switch, built from the drawing > states the CONSEQUENCE in his own words, and keeps it on screen 8ms
 ✓ src/console/ConsoleShell.test.tsx > §5.8 — the freeze switch, built from the drawing > refuses to arm without a typed reason 8ms
 ✓ src/console/reason.test.tsx > hasVisibleCharacter — the shared gate > refuses zero-width space U+200B 1ms
 ✓ src/console/reason.test.tsx > hasVisibleCharacter — the shared gate > refuses zero-width joiner U+200D 0ms
 ✓ src/console/reason.test.tsx > hasVisibleCharacter — the shared gate > refuses byte-order mark U+FEFF 0ms
 ✓ src/console/reason.test.tsx > hasVisibleCharacter — the shared gate > refuses ideographic space U+3000 0ms
 ✓ src/console/reason.test.tsx > hasVisibleCharacter — the shared gate > refuses two ASCII spaces 0ms
 ✓ src/console/reason.test.tsx > hasVisibleCharacter — the shared gate > refuses mixed invisibles 0ms
 ✓ src/console/reason.test.tsx > hasVisibleCharacter — the shared gate > refuses empty 0ms
 ✓ src/console/reason.test.tsx > hasVisibleCharacter — the shared gate > passes a real reason 0ms
 ✓ src/console/reason.test.tsx > hasVisibleCharacter — the shared gate > passes a real reason carrying an invisible, and never edits it 0ms
 ✓ src/console/reason.test.tsx > hasVisibleCharacter — the shared gate > pins what the old spelling would have done 0ms
 ✓ src/console/reason.test.tsx > the button cannot arm on a reason nobody can see > stays disabled for zero-width space U+200B 28ms
 ✓ src/console/reason.test.tsx > the button cannot arm on a reason nobody can see > stays disabled for zero-width joiner U+200D 4ms
 ✓ src/console/reason.test.tsx > the button cannot arm on a reason nobody can see > stays disabled for byte-order mark U+FEFF 4ms
 ✓ src/console/reason.test.tsx > the button cannot arm on a reason nobody can see > stays disabled for ideographic space U+3000 4ms
 ✓ src/console/reason.test.tsx > the button cannot arm on a reason nobody can see > stays disabled for two ASCII spaces 4ms
 ✓ src/console/reason.test.tsx > the button cannot arm on a reason nobody can see > stays disabled for mixed invisibles 4ms
 ✓ src/console/reason.test.tsx > the button cannot arm on a reason nobody can see > stays disabled for empty 3ms
 ✓ src/console/reason.test.tsx > the button cannot arm on a reason nobody can see > arms for a real reason — the cure shut no lawful door 4ms
 ✓ src/console/reason.test.tsx > the button cannot arm on a reason nobody can see > arms for a real reason carrying an invisible 2ms
Not implemented: Window's scrollTo() method
 ✓ src/console/LateDisposition.test.tsx > late disposition facts > empty observed holds never offer closure 21ms
 ✓ src/console/LateDisposition.test.tsx > late disposition facts > a 401 refuses without empty facts 3ms
 ✓ src/console/LateDisposition.test.tsx > late disposition facts > a 404 refuses without empty facts 1ms
 ✓ src/console/LateDisposition.test.tsx > late disposition facts > a 503 refuses without empty facts 3ms
 ✓ src/console/LateDisposition.test.tsx > late disposition facts > partial successful data remains unknown 3ms
 ✓ src/console/LateDisposition.test.tsx > late disposition facts > history and human claims do not turn into final-update receipts 6ms
 ✓ src/console/LateDisposition.test.tsx > late disposition facts > switching cards removes stale facts even when the next read fails 5ms
 ✓ src/console/LateDisposition.test.tsx > late disposition facts > nonactive scope is stated without a close control 2ms
 ✓ src/console/LateDisposition.test.tsx > late disposition facts > the real console mounts the panel for its selected card 22ms
 ✓ src/console/Dispatch.test.tsx > §7.5 — the hold IS the ceremony, on every act of this lane > a full hold on the page row POSTS to the page's own path with an EMPTY body naming nobody 916ms
 ✓ src/console/Holds.test.tsx > §7.5 — the hold IS the ceremony, on all four acts > a full hold on "confirm the handoff" POSTS to its own path with the reason and NOBODY'S NAME 917ms
 ✓ src/console/Quarantine.test.tsx > §7.5 — the hold IS the ceremony, on this queue row too > commits NOTHING on an early release 1034ms
 ✓ src/console/Escalations.test.tsx > §7.5 — the hold IS the ceremony, on the last inch too > commits NOTHING on an early release 1029ms
 ✓ src/console/CaseRoom.test.tsx > §7.5 — the hold IS the ceremony > commits NOTHING on an early release 1028ms
 ✓ src/console/Dispatch.test.tsx > §7.5 — the hold IS the ceremony, on every act of this lane > a full hold on the assignment row POSTS to the assignment's own path — offered only to the assignee's OWN seat 910ms
 ✓ src/console/Dispatch.test.tsx > §7.5 — the hold IS the ceremony, on every act of this lane > a seat that is NOT the assignee gets the ON-BEHALF ceremony, never the plain ack — the lead clause still names whose act an ack is 5ms
 ✓ src/console/Holds.test.tsx > §7.5 — the hold IS the ceremony, on all four acts > a full hold on "discharge the obligation" POSTS to its own path with the reason and NOBODY'S NAME 912ms
 ✓ src/console/Quarantine.test.tsx > §7.5 — the hold IS the ceremony, on this queue row too > a full hold POSTS a reason and NOTHING that names an operator 908ms
 ✓ src/console/Escalations.test.tsx > §7.5 — the hold IS the ceremony, on the last inch too > a full hold POSTS a reason and NOTHING that names a resolver 908ms
 ✓ src/console/CaseRoom.test.tsx > §7.5 — the hold IS the ceremony > a full hold POSTS a reason and NOTHING that names an approver 912ms
 ✓ src/console/Dispatch.test.tsx > §7.5 — the hold IS the ceremony, on every act of this lane > the on-behalf hold arms only on a visible reason, POSTS it to its own path, and names nobody in the body 915ms
 ✓ src/console/Holds.test.tsx > §7.5 — the hold IS the ceremony, on all four acts > a full hold on "resolve the notice" POSTS to its own path with the reason and NOBODY'S NAME 913ms
 ✓ src/console/Quarantine.test.tsx > §7.5 — the hold IS the ceremony, on this queue row too > never commits on Enter — pointer-hold or Space-hold only 1028ms
 ✓ src/console/Quarantine.test.tsx > §7.5 — the hold IS the ceremony, on this queue row too > keeps its SAFETY DURATION and marks itself for reduced motion 4ms
 ✓ src/console/Escalations.test.tsx > §7.5 — the hold IS the ceremony, on the last inch too > never closes on Enter — pointer-hold or Space-hold only 1028ms
 ✓ src/console/Escalations.test.tsx > §7.5 — the hold IS the ceremony, on the last inch too > keeps its SAFETY DURATION and marks itself for reduced motion 4ms
 ✓ src/console/CaseRoom.test.tsx > §7.5 — the hold IS the ceremony > never signs on Enter — pointer-hold or Space-hold only 1030ms
 ✓ src/console/CaseRoom.test.tsx > §7.5 — the hold IS the ceremony > keeps its SAFETY DURATION and marks itself for reduced motion 5ms
Not implemented: Window's scrollTo() method
 ✓ src/console/ConsoleShell.test.tsx > §5.8 — the freeze switch, built from the drawing > commits NOTHING on an early release 3213ms
 ✓ src/console/Dispatch.test.tsx > §7.5 — the hold IS the ceremony, on every act of this lane > the REASSIGN act renders on the row, arms on all three facts, and POSTS exactly them to its own path 912ms
 ✓ src/console/Holds.test.tsx > §7.5 — the hold IS the ceremony, on all four acts > a full hold on "answer the clock" POSTS to its own path with the reason and NOBODY'S NAME 912ms
 ✓ src/console/Quarantine.test.tsx > §7.5 — the hold IS the ceremony, on this queue row too > re-READS after the act — the list is the record's answer 908ms
 ✓ src/console/Escalations.test.tsx > §7.5 — the hold IS the ceremony, on the last inch too > re-READS after a close — the queue is the record's answer 910ms
Not implemented: HTMLCanvasElement's getContext() method: without installing the canvas npm package
Not implemented: HTMLCanvasElement's getContext() method: without installing the canvas npm package
 ✓ src/console/CaseRoom.test.tsx > §7.5 — the hold IS the ceremony > shows the server's refusal, quietly, and stays unsigned 909ms
 ✓ src/console/CaseRoom.test.tsx > axe — the necessary layer, never the sufficient one > finds no violation on the act panel 90ms
stdout | src/console/CaseRoom.test.tsx > axe — the necessary layer, never the sufficient one > finds no violation on the case-room
axe case-room: 1 rule(s) INCOMPLETE (not passes): color-contrast

 ✓ src/console/CaseRoom.test.tsx > axe — the necessary layer, never the sufficient one > finds no violation on the case-room 23ms
 ✓ src/console/CaseRoom.test.tsx > D-078 — the refusal is offered only where the schema accepts it > offers the refusal on pending_approval 5ms
 ✓ src/console/CaseRoom.test.tsx > D-078 — the refusal is offered only where the schema accepts it > offers the refusal on a DRAFT — D-081, the state a beat really makes 4ms
 ✓ src/console/CaseRoom.test.tsx > D-078 — the refusal is offered only where the schema accepts it > offers NO refusal on any state the schema refuses — approved and after 15ms
 ✓ src/console/CaseRoom.test.tsx > D-078 — the refusal is offered only where the schema accepts it > offers the refusal even when the consequence CANNOT be counted 4ms
 ✓ src/console/CaseRoom.test.tsx > D-078 — refusal is signing's EQUAL (§7.5's ceremony, twice) > refuses to arm without a typed reason 3ms
 ✓ src/console/CaseRoom.test.tsx > D-078 — refusal is signing's EQUAL (§7.5's ceremony, twice) > keeps its own reason — the signature's words never become the NO's 4ms
 ✓ src/console/Dispatch.test.tsx > §7.5 — the hold IS the ceremony, on every act of this lane > the assign form refuses to arm until all three facts are typed, then POSTS exactly them 913ms
 ✓ src/console/Dispatch.test.tsx > §7.5 — the hold IS the ceremony, on every act of this lane > the ack clock MOUNTS at the ratified default and RETURNS to it after a successful assign 6ms
 ✓ src/console/Holds.test.tsx > §7.5 — the hold IS the ceremony, on all four acts > the reason travels AS TYPED — never a cleaned copy 910ms
Not implemented: HTMLCanvasElement's getContext() method: without installing the canvas npm package
 ✓ src/console/Quarantine.test.tsx > §7.5 — the hold IS the ceremony, on this queue row too > shows the server's refusal quietly and leaves the row STANDING 909ms
Not implemented: HTMLCanvasElement's getContext() method: without installing the canvas npm package
stdout | src/console/Escalations.test.tsx > axe — the necessary layer, never the sufficient one > finds no violation on the last-inch surface
axe escalations: 1 rule(s) INCOMPLETE (not passes): color-contrast

 ✓ src/console/Escalations.test.tsx > §7.5 — the hold IS the ceremony, on the last inch too > shows the server's refusal quietly and leaves the person STANDING 908ms
 ✓ src/console/Escalations.test.tsx > axe — the necessary layer, never the sufficient one > finds no violation on the act on a queue row 86ms
 ✓ src/console/Escalations.test.tsx > axe — the necessary layer, never the sufficient one > finds no violation on the last-inch surface 17ms
 ✓ src/console/Escalations.test.tsx > W-1 — a LIST detail is no sentence, never "[object Object]" > the last-inch read: a LIST detail earns the existing fallback 2ms
 ✓ src/console/Escalations.test.tsx > W-1 — a LIST detail is no sentence, never "[object Object]" > the last-inch read: a STRING detail is still the server's own words 2ms
 ✓ src/console/CaseRoom.test.tsx > D-078 — refusal is signing's EQUAL (§7.5's ceremony, twice) > commits NOTHING on an early release 1030ms
 ✓ src/console/Dispatch.test.tsx > §7.5 — the hold IS the ceremony, on every act of this lane > commits NOTHING on an early release 1027ms
 ✓ src/console/Holds.test.tsx > §7.5 — the hold IS the ceremony, on all four acts > a button with NO VISIBLE reason never arms — a ZWSP is not a reason 1029ms
 ✓ src/console/Quarantine.test.tsx > OVERFLOWED is not smoothed into success (§5.6a, one law over) > says the report went back into the QUEUE, not onto the desk 912ms
 ✓ src/console/Escalations.test.tsx > W-1 — a LIST detail is no sentence, never "[object Object]" > the close: a LIST detail earns the existing fallback 909ms
Not implemented: Window's scrollTo() method
Not implemented: HTMLCanvasElement's getContext() method: without installing the canvas npm package
 ✓ src/console/ConsoleShell.test.tsx > §5.8 — the freeze switch, built from the drawing > a full hold POSTS a reason and NOTHING that names a thrower 3013ms
Not implemented: HTMLCanvasElement's getContext() method: without installing the canvas npm package
 ✓ src/console/Dispatch.test.tsx > §7.5 — the hold IS the ceremony, on every act of this lane > never commits on Enter — pointer-hold or Space-hold only 1028ms
 ✓ src/console/Dispatch.test.tsx > §7.5 — the hold IS the ceremony, on every act of this lane > keeps its SAFETY DURATION and marks itself for reduced motion 5ms
stdout | src/console/Quarantine.test.tsx > axe — the necessary layer, never the sufficient one > finds no violation on the dead-letter surface
axe quarantine: 1 rule(s) INCOMPLETE (not passes): color-contrast

 ✓ src/console/Quarantine.test.tsx > OVERFLOWED is not smoothed into success (§5.6a, one law over) > says NOTHING of the kind when the report ADMITTED 908ms
 ✓ src/console/Quarantine.test.tsx > axe — the necessary layer, never the sufficient one > finds no violation on the act on a destroyed row 82ms
 ✓ src/console/Escalations.test.tsx > W-1 — a LIST detail is no sentence, never "[object Object]" > the close: a STRING detail is still the server's own words 909ms
 ✓ src/console/Holds.test.tsx > §7.5 — the hold IS the ceremony, on all four acts > an EARLY RELEASE commits nothing 1029ms
 ✓ src/console/Quarantine.test.tsx > axe — the necessary layer, never the sufficient one > finds no violation on the dead-letter surface 19ms
 ✓ src/console/Quarantine.test.tsx > W-1 — a LIST detail is no sentence, never "[object Object]" > the dead-letter read: a LIST detail earns the existing fallback 3ms
 ✓ src/console/Quarantine.test.tsx > W-1 — a LIST detail is no sentence, never "[object Object]" > the dead-letter read: a STRING detail is still the server's own words 2ms
 ✓ src/console/CaseRoom.test.tsx > D-078 — refusal is signing's EQUAL (§7.5's ceremony, twice) > a full hold POSTS a reason and NOTHING that names a refuser 917ms
 ✓ src/console/CaseRoom.test.tsx > D-078 — refusal is signing's EQUAL (§7.5's ceremony, twice) > never refuses on Enter — pointer-hold or Space-hold only 1029ms
 ✓ src/console/CaseRoom.test.tsx > D-078 — refusal is signing's EQUAL (§7.5's ceremony, twice) > carries the SAME safety ring and the SAME 900ms clock 4ms
 ✓ src/console/CaseRoom.test.tsx > D-078 — refusal is signing's EQUAL (§7.5's ceremony, twice) > names the human who will refuse, on the button itself 4ms
 ✓ src/console/CaseRoom.test.tsx > D-078 — refusal is signing's EQUAL (§7.5's ceremony, twice) > offers NO refusal at all when no one is at the seat 3ms
 ✓ src/console/CaseRoom.test.tsx > D-078 — refusal is signing's EQUAL (§7.5's ceremony, twice) > CLAIMS NO DELIVERY — the record carries the reason, not the drafter 4ms
 ✓ src/console/Dispatch.test.tsx > §7.5 — the hold IS the ceremony, on every act of this lane > re-READS after an act — the lane is the record's answer 915ms
 ✓ src/console/Quarantine.test.tsx > W-1 — a LIST detail is no sentence, never "[object Object]" > the re-admission: a LIST detail earns the existing fallback 907ms
Not implemented: HTMLCanvasElement's getContext() method: without installing the canvas npm package
 ✓ src/console/CaseRoom.test.tsx > D-078 — refusal is signing's EQUAL (§7.5's ceremony, twice) > shows the server's refusal, quietly, and the notice stays 909ms
 ✓ src/console/CaseRoom.test.tsx > D-078 — refusal is signing's EQUAL (§7.5's ceremony, twice) > gives the second act its OWN ids — one label, one input 5ms
 ✓ src/console/CaseRoom.test.tsx > D-078 — refusal is signing's EQUAL (§7.5's ceremony, twice) > finds no axe violation with BOTH exits on the panel 29ms
 ✓ src/console/CaseRoom.test.tsx > §5.3 — the draft well shows the words, and composes none of them > renders the notice's own body in `.well.draftwell`, in typographic quotes 4ms
 ✓ src/console/CaseRoom.test.tsx > §5.3 — the draft well shows the words, and composes none of them > shows whatever the WIRE says — nothing in this file is the body 4ms
 ✓ src/console/CaseRoom.test.tsx > §5.3 — the draft well shows the words, and composes none of them > sits in §5.3's fixed order — kicker → title → draft well → terms 4ms
 ✓ src/console/CaseRoom.test.tsx > §5.3 — the draft well shows the words, and composes none of them > carries the operator's typed line inside the words it shows 3ms
 ✓ src/console/CaseRoom.test.tsx > §5.3 — the draft well shows the words, and composes none of them > shows the SERVER's reason, never a blank well, when there are no lawful words 4ms
 ✓ src/console/CaseRoom.test.tsx > §5.3 — the draft well shows the words, and composes none of them > FLAGGED, NOT RULED — a SIGNED notice is shown no well at all 3ms
 ✓ src/console/CaseRoom.test.tsx > W-1 — a LIST detail is no sentence, never "[object Object]" > the case read: a LIST detail earns the existing fallback 1ms
 ✓ src/console/CaseRoom.test.tsx > W-1 — a LIST detail is no sentence, never "[object Object]" > the case read: a STRING detail is still the server's own words 2ms
Not implemented: HTMLCanvasElement's getContext() method: without installing the canvas npm package
 ✓ src/console/Quarantine.test.tsx > W-1 — a LIST detail is no sentence, never "[object Object]" > the re-admission: a STRING detail is still the server's own words 908ms
 ✓ src/console/Dispatch.test.tsx > §7.5 — the hold IS the ceremony, on every act of this lane > shows the server's refusal quietly and leaves the row STANDING 912ms
 ✓ src/console/Dispatch.test.tsx > axe — the necessary layer, never the sufficient one > finds no violation on the lane with every act armed 110ms
 ✓ src/console/Dispatch.test.tsx > W-1 — a LIST detail is no sentence, never "[object Object]" > the lane read: a LIST detail earns the existing fallback 3ms
 ✓ src/console/Dispatch.test.tsx > W-1 — a LIST detail is no sentence, never "[object Object]" > the lane read: a STRING detail is still the server's own words 3ms
 ✓ src/console/Holds.test.tsx > §7.5 — the hold IS the ceremony, on all four acts > ENTER never commits — only a pointer-hold or a Space-hold does 1935ms
 ✓ src/console/Holds.test.tsx > §7.5 — the hold IS the ceremony, on all four acts > the ring is EXEMPT from reduced motion — deliberation is not decoration 5ms
 ✓ src/console/CaseRoom.test.tsx > W-1 — a LIST detail is no sentence, never "[object Object]" > the signature: a LIST detail earns the existing fallback 912ms
Not implemented: HTMLCanvasElement's getContext() method: without installing the canvas npm package
 ✓ src/console/Holds.test.tsx > §7.3 — a refused act shows the SERVER's sentence and the hold STAYS > renders the refusal whole and leaves the row standing 910ms
 ✓ src/console/Holds.test.tsx > axe — the necessary layer, never the sufficient one > finds no violation on the lane with every act armed 103ms
 ✓ src/console/Holds.test.tsx > W-1 — a LIST detail is no sentence, never "[object Object]" > the holds read: a LIST detail earns the existing fallback 3ms
 ✓ src/console/Holds.test.tsx > W-1 — a LIST detail is no sentence, never "[object Object]" > the holds read: a STRING detail is still the server's own words 2ms
Not implemented: Window's scrollTo() method
Not implemented: Window's scrollTo() method
Not implemented: Window's scrollTo() method
Not implemented: Window's scrollTo() method
 ✓ src/console/ConsoleShell.test.tsx > §5.8 — the freeze switch, built from the drawing > never throws on Enter — pointer-hold or Space-hold only 3210ms
 ✓ src/console/ConsoleShell.test.tsx > §5.8 — the freeze switch, built from the drawing > spends the DRAWN 3000ms and marks itself for reduced motion 12ms
 ✓ src/console/ConsoleShell.test.tsx > §5.8 — the freeze switch, built from the drawing > names the human the SERVER will record, on the button itself 10ms
 ✓ src/console/ConsoleShell.test.tsx > §5.8 — the freeze switch, built from the drawing > offers NO ACT AT ALL when nobody is at the seat 6ms
 ✓ src/console/CaseRoom.test.tsx > W-1 — a LIST detail is no sentence, never "[object Object]" > the signature: a STRING detail is still the server's own words 916ms
 ✓ src/console/CaseRoom.test.tsx > W-1 — a LIST detail is no sentence, never "[object Object]" > the refusal: a LIST detail earns the existing fallback 911ms
 ✓ src/console/CaseRoom.test.tsx > W-1 — a LIST detail is no sentence, never "[object Object]" > the refusal: a STRING detail is still the server's own words 909ms
Not implemented: Window's scrollTo() method
 ✓ src/console/ConsoleShell.test.tsx > §5.8 — the direction is the SWITCH's, never a toggle > offers only the LIFT on a frozen campus, and NOT in the alarm register 3011ms
Not implemented: Window's scrollTo() method
Not implemented: Window's scrollTo() method
 ✓ src/console/ConsoleShell.test.tsx > §5.8 — the direction is the SWITCH's, never a toggle > offers the THROW under a PLATFORM freeze this seat does not own 3015ms
 ✓ src/console/ConsoleShell.test.tsx > §5.8 — the direction is the SWITCH's, never a toggle > wears the ALARM REGISTER on the throw and only there 7ms
Not implemented: Window's scrollTo() method
 ✓ src/console/ConsoleShell.test.tsx > §5.8 — the direction is the SWITCH's, never a toggle > flips the STANDING STRIP from the act's own answer 3017ms
Not implemented: Window's scrollTo() method
Not implemented: HTMLCanvasElement's getContext() method: without installing the canvas npm package
Not implemented: Window's scrollTo() method
 ✓ src/console/ConsoleShell.test.tsx > §5.8 — the direction is the SWITCH's, never a toggle > shows the server's refusal quietly and leaves the switch WHERE IT WAS 3016ms
 ✓ src/console/ConsoleShell.test.tsx > axe — the freeze switch > finds no violation on the throw face 45ms
Not implemented: Window's scrollTo() method
 ✓ src/console/ConsoleShell.test.tsx > W-1 — a LIST detail is no sentence, never "[object Object]" > the freeze switch: a LIST detail earns the existing fallback 3013ms
 ✓ src/console/ConsoleShell.test.tsx > W-1 — a LIST detail is no sentence, never "[object Object]" > the freeze switch: a STRING detail is still the server's own words 3022ms

 Test Files  11 passed (11)
      Tests  290 passed (290)
   Start at  07:12:27
   Duration  29.85s (transform 1.23s, setup 0ms, import 4.05s, tests 74.57s, environment 10.89s)


```

### Independent ordinary-login failing witness

Capture: `/private/tmp/claude-501/-Users-<user>/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad/doors/preflight-4645-session.log`

```text

 RUN  v4.1.10 ~/.codex/worktrees/platform-landing/Libration AI Platform/web

Not implemented: Window's scrollTo() method
stdout | ../../../../../../../private/tmp/preflight-session-4645.test.tsx > ordinary login refreshes selected-card late facts after initial unauthorized read
SESSION_EVIDENCE {"signedIn":true,"masthead":"fictional signed-in seat","lateRequests":1,"panel":"Late disposition facts could not be read — Sign in to read this card.","calls":["/api/console/escalations","/api/console/quarantine","/api/console/queue","/api/console/dispatch","/api/console/cards/eeeeeeee-0000-4000-8000-000000000001/notices","/api/console/cards/eeeeeeee-0000-4000-8000-000000000001/holds","/api/console/cards/eeeeeeee-0000-4000-8000-000000000001/late-disposition","/api/console/cards/eeeeeeee-0000-4000-8000-000000000001/ledger","/api/console/send-posture","/api/console/session/whoami","/api/console/session/login","/api/console/session/whoami"]}

 × ../../../../../../../private/tmp/preflight-session-4645.test.tsx > ordinary login refreshes selected-card late facts after initial unauthorized read 1127ms
   → expected 'Late disposition facts could not be r…' to contain 'Late completion is not available.'

Ignored nodes: comments, script, style
[36m<html>[39m
  [36m<head />[39m
  [36m<body>[39m
    [36m<div>[39m
      [36m<header>[39m
        [36m<div[39m
          [33maria-label[39m=[32m"Emergency guidance"[39m
          [33mclass[39m=[32m"safety-line"[39m
          [33mrole[39m=[32m"note"[39m
        [36m>[39m
          [36m<strong>[39m
            [0mEmergency?[0m
          [36m</strong>[39m
          [0m Call [0m
          [36m<strong>[39m
            [0m911[0m
          [36m</strong>[39m
          [0m now, or Campus Safety at [0m
          [36m<strong>[39m
            [0m555-0199 (demo)[0m
          [36m</strong>[39m
          [0m. This page never waits on AI for an emergency.[0m
          [0m [0m
          [36m<a[39m
            [33mhref[39m=[32m"/emergency-help"[39m
          [36m>[39m
            [0mIs this an emergency?[0m
          [36m</a>[39m
        [36m</div>[39m
      [36m</header>[39m
      [36m<main[39m
        [33mclass[39m=[32m"console"[39m
      [36m>[39m
        [36m<div[39m
          [33mclass[39m=[32m"sandbox"[39m
        [36m>[39m
          [36m<b>[39m
            [0mSANDBOX[0m
          [36m</b>[39m
          [0m — non-production · every person and place is fictional · nothing here can reach a phone[0m
        [36m</div>[39m
        [36m<div[39m
          [33mclass[39m=[32m"surface"[39m
        [36m>[39m
          [36m<header[39m
            [33mclass[39m=[32m"mast"[39m
          [36m>[39m
            [36m<span[39m
              [33mclass[39m=[32m"wordmark"[39m
            [36m>[39m
              [0mLIBRATION[0m
            [36m</span>[39m
            [36m<span[39m
              [33mclass[39m=[32m"meta"[39m
            [36m>[39m
              [0mfictional signed-in seat[0m
            [36m</span>[39m
          [36m</header>[39m
          [36m<div[39m
            [33mclass[39m=[32m"room"[39m
          [36m>[39m
            [36m<section[39m
              [33maria-label[39m=[32m"Unreached — the last inch"[39m
              [33mclass[39m=[32m"escalations"[39m
            [36m>[39m
              [36m<p[39m
                [33mclass[39m=[32m"escrefused"[39m
                [33mrole[39m=[32m"status"[39m
              [36m>[39m
                [36m<b>[39m
                  [0mthe last inch could not be read from this seat[0m
                [36m</b>[39m
                [0m — no operator is signed in — the last inch names an unreached person, so it answers only to a witnessed seat[0m
              [36m</p>[39m
            [36m</section>[39m
            [36m<section[39m
              [33maria-label[39m=[32m"Destroyed — what the machine could not process"[39m
              [33mclass[39m=[32m"quarantine"[39m
            [36m>[39m
              [36m<p[39m
                [33mclass[39m=[32m"escrefused"[39m
                [33mrole[39m=[32m"status"[39m
              [36m>[39m
                [36m<b>[39m
                  [0mwhat the machine destroyed could not be read from this seat[0m
                [36m</b>[39m
                [0m — no operator is signed in — what a campus destroyed answers only to a witnessed seat[0m
              [36m</p>[39m
            [36m</section>[39m
            [36m<section[39m
              [33maria-label[39m=[32m"The queue — Screen 2, storm"[39m
              [33mclass[39m=[32m"storm"[39m
            [36m>[39m
              [36m<p[39m
                [33mclass[39m=[32m"escrefused"[39m
                [33mrole[39m=[32m"status"[39m
              [36m>[39m
                [36m<b>[39m
                  [0mthe queue could not be read[0m
                [36m</b>[39m
                [0m — [0m
                [0mthe read failed (401)[0m
              [36m</p>[39m
            [36m</section>[39m
            [36m<section[39m
              [33maria-label[39m=[32m"Dispatch — pages and assignments"[39m
              [33mclass[39m=[32m"dispatch"[39m
            [36m>[39m
              [36m<p[39m
                [33mclass[39m=[32m"escrefused"[39m
                [33mrole[39m=[32m"status"[39m
              [36m>[39m
                [36m<b>[39m
                  [0mthe dispatch lane could not be read[0m
                [36m</b>[39m
                [0m — no operator is signed in — pages and assignments answer only to a witnessed seat[0m
              [36m</p>[39m
            [36m</section>[39m
            [36m<section[39m
              [33mclass[39m=[32m"caseroom"[39m
            [36m>[39m
              [36m<div[39m
                [33mclass[39m=[32m"who"[39m
              [36m>[39m
                [36m<b>[39m
                  [0m✕ no case[0m
                [36m</b>[39m
                [0m — the read failed (401)[0m
              [36m</div>[39m
            [36m</section>[39m
            [36m<section[39m
              [33maria-label[39m=[32m"What holds this card open"[39m
              [33mclass[39m=[32m"holds"[39m
            [36m>[39m
              [36m<p[39m
                [33mclass[39m=[32m"escrefused"[39m
                [33mrole[39m=[32m"status"[39m
              [36m>[39m
                [36m<b>[39m
                  [0mwhat holds this card open could not be read[0m
                [36m</b>[39m
                [0m — no operator is signed in — what holds a card open answers only to a witnessed seat[0m
              [36m</p>[39m
            [36m</section>[39m
            [36m<section[39m
              [33maria-label[39m=[32m"Late disposition facts"[39m
              [33mclass[39m=[32m"holds"[39m
            [36m>[39m
              [36m<p[39m
                [33mclass[39m=[32m"escrefused"[39m
                [33mrole[39m=[32m"status"[39m
              [36m>[39m
                [36m<b>[39m
                  [0mLate disposition facts could not be read[0m
                [36m</b>[39m
                [0m — [0m
                [0mSign in to read this card.[0m
              [36m</p>[39m
            [36m</section>[39m
            [36m<section[39m
              [33mclass[39m=[32m"ledgrid"[39m
            [36m>[39m
              [36m<div[39m
                [33mclass[39m=[32m"who"[39m
              [36m>[39m
                [36m<b>[39m
                  [0m✕ no ledger[0m
                [36m</b>[39m
                [0m — the read failed (401)[0m
              [36m</div>[39m
            [36m</section>[39m
            [36m<aside[39m
              [33mclass[39m=[32m"rail"[39m
            [36m>[39m
              [36m<div[39m
                [33mclass[39m=[32m"card railcard"[39m
              [36m>[39m
                [36m<h4>[39m
                  [0mThis seat[0m
                [36m</h4>[39m
                [36m<div[39m
                  [33mclass[39m=[32m"kv"[39m
                [36m>[39m
                  [36m<span[39m
                    [33mclass[39m=[32m"k"[39m
                  [36m>[39m
                    [0mSends[0m
                  [36m</span>[39m
                  [36m<span[39m
                    [33mclass[39m=[32m"v warn"[39m
                  [36m>[39m
                    [0mcould not read[0m
                  [36m</span>[39m
                [36m</div>[39m
              [36m</div>[39m
            [36m</aside>[39m
          [36m</div>[39m
        [36m</div>[39m
      [36m</main>[39m
    [36m</div>[39m
  [36m</body>[39m
[36m</html>[39m

⎯⎯⎯⎯⎯⎯⎯ Failed Tests 1 ⎯⎯⎯⎯⎯⎯⎯

 FAIL  ../../../../../../../private/tmp/preflight-session-4645.test.tsx > ordinary login refreshes selected-card late facts after initial unauthorized read
AssertionError: expected 'Late disposition facts could not be r…' to contain 'Late completion is not available.'

Ignored nodes: comments, script, style
[36m<html>[39m
  [36m<head />[39m
  [36m<body>[39m
    [36m<div>[39m
      [36m<header>[39m
        [36m<div[39m
          [33maria-label[39m=[32m"Emergency guidance"[39m
          [33mclass[39m=[32m"safety-line"[39m
          [33mrole[39m=[32m"note"[39m
        [36m>[39m
          [36m<strong>[39m
            [0mEmergency?[0m
          [36m</strong>[39m
          [0m Call [0m
          [36m<strong>[39m
            [0m911[0m
          [36m</strong>[39m
          [0m now, or Campus Safety at [0m
          [36m<strong>[39m
            [0m555-0199 (demo)[0m
          [36m</strong>[39m
          [0m. This page never waits on AI for an emergency.[0m
          [0m [0m
          [36m<a[39m
            [33mhref[39m=[32m"/emergency-help"[39m
          [36m>[39m
            [0mIs this an emergency?[0m
          [36m</a>[39m
        [36m</div>[39m
      [36m</header>[39m
      [36m<main[39m
        [33mclass[39m=[32m"console"[39m
      [36m>[39m
        [36m<div[39m
          [33mclass[39m=[32m"sandbox"[39m
        [36m>[39m
          [36m<b>[39m
            [0mSANDBOX[0m
          [36m</b>[39m
          [0m — non-production · every person and place is fictional · nothing here can reach a phone[0m
        [36m</div>[39m
        [36m<div[39m
          [33mclass[39m=[32m"surface"[39m
        [36m>[39m
          [36m<header[39m
            [33mclass[39m=[32m"mast"[39m
          [36m>[39m
            [36m<span[39m
              [33mclass[39m=[32m"wordmark"[39m
            [36m>[39m
              [0mLIBRATION[0m
            [36m</span>[39m
            [36m<span[39m
              [33mclass[39m=[32m"meta"[39m
            [36m>[39m
              [0mfictional signed-in seat[0m
            [36m</span>[39m
          [36m</header>[39m
          [36m<div[39m
            [33mclass[39m=[32m"room"[39m
          [36m>[39m
            [36m<section[39m
              [33maria-label[39m=[32m"Unreached — the last inch"[39m
              [33mclass[39m=[32m"escalations"[39m
            [36m>[39m
              [36m<p[39m
                [33mclass[39m=[32m"escrefused"[39m
                [33mrole[39m=[32m"status"[39m
              [36m>[39m
                [36m<b>[39m
                  [0mthe last inch could not be read from this seat[0m
                [36m</b>[39m
                [0m — no operator is signed in — the last inch names an unreached person, so it answers only to a witnessed seat[0m
              [36m</p>[39m
            [36m</section>[39m
            [36m<section[39m
              [33maria-label[39m=[32m"Destroyed — what the machine could not process"[39m
              [33mclass[39m=[32m"quarantine"[39m
            [36m>[39m
              [36m<p[39m
                [33mclass[39m=[32m"escrefused"[39m
                [33mrole[39m=[32m"status"[39m
              [36m>[39m
                [36m<b>[39m
                  [0mwhat the machine destroyed could not be read from this seat[0m
                [36m</b>[39m
                [0m — no operator is signed in — what a campus destroyed answers only to a witnessed seat[0m
              [36m</p>[39m
            [36m</section>[39m
            [36m<section[39m
              [33maria-label[39m=[32m"The queue — Screen 2, storm"[39m
              [33mclass[39m=[32m"storm"[39m
            [36m>[39m
              [36m<p[39m
                [33mclass[39m=[32m"escrefused"[39m
                [33mrole[39m=[32m"status"[39m
              [36m>[39m
                [36m<b>[39m
                  [0mthe queue could not be read[0m
                [36m</b>[39m
                [0m — [0m
                [0mthe read failed (401)[0m
              [36m</p>[39m
            [36m</section>[39m
            [36m<section[39m
              [33maria-label[39m=[32m"Dispatch — pages and assignments"[39m
              [33mclass[39m=[32m"dispatch"[39m
            [36m>[39m
              [36m<p[39m
                [33mclass[39m=[32m"escrefused"[39m
                [33mrole[39m=[32m"status"[39m
              [36m>[39m
                [36m<b>[39m
                  [0mthe dispatch lane could not be read[0m
                [36m</b>[39m
                [0m — no operator is signed in — pages and assignments answer only to a witnessed seat[0m
              [36m</p>[39m
            [36m</section>[39m
            [36m<section[39m
              [33mclass[39m=[32m"caseroom"[39m
            [36m>[39m
              [36m<div[39m
                [33mclass[39m=[32m"who"[39m
              [36m>[39m
                [36m<b>[39m
                  [0m✕ no case[0m
                [36m</b>[39m
                [0m — the read failed (401)[0m
              [36m</div>[39m
            [36m</section>[39m
            [36m<section[39m
              [33maria-label[39m=[32m"What holds this card open"[39m
              [33mclass[39m=[32m"holds"[39m
            [36m>[39m
              [36m<p[39m
                [33mclass[39m=[32m"escrefused"[39m
                [33mrole[39m=[32m"status"[39m
              [36m>[39m
                [36m<b>[39m
                  [0mwhat holds this card open could not be read[0m
                [36m</b>[39m
                [0m — no operator is signed in — what holds a card open answers only to a witnessed seat[0m
              [36m</p>[39m
            [36m</section>[39m
            [36m<section[39m
              [33maria-label[39m=[32m"Late disposition facts"[39m
              [33mclass[39m=[32m"holds"[39m
            [36m>[39m
              [36m<p[39m
                [33mclass[39m=[32m"escrefused"[39m
                [33mrole[39m=[32m"status"[39m
              [36m>[39m
                [36m<b>[39m
                  [0mLate disposition facts could not be read[0m
                [36m</b>[39m
                [0m — [0m
                [0mSign in to read this card.[0m
              [36m</p>[39m
            [36m</section>[39m
            [36m<section[39m
              [33mclass[39m=[32m"ledgrid"[39m
            [36m>[39m
              [36m<div[39m
                [33mclass[39m=[32m"who"[39m
              [36m>[39m
                [36m<b>[39m
                  [0m✕ no ledger[0m
                [36m</b>[39m
                [0m — the read failed (401)[0m
              [36m</div>[39m
            [36m</section>[39m
            [36m<aside[39m
              [33mclass[39m=[32m"rail"[39m
            [36m>[39m
              [36m<div[39m
                [33mclass[39m=[32m"card railcard"[39m
              [36m>[39m
                [36m<h4>[39m
                  [0mThis seat[0m
                [36m</h4>[39m
                [36m<div[39m
                  [33mclass[39m=[32m"kv"[39m
                [36m>[39m
                  [36m<span[39m
                    [33mclass[39m=[32m"k"[39m
                  [36m>[39m
                    [0mSends[0m
                  [36m</span>[39m
                  [36m<span[39m
                    [33mclass[39m=[32m"v warn"[39m
                  [36m>[39m
                    [0mcould not read[0m
                  [36m</span>[39m
                [36m</div>[39m
              [36m</div>[39m
            [36m</aside>[39m
          [36m</div>[39m
        [36m</div>[39m
      [36m</main>[39m
    [36m</div>[39m
  [36m</body>[39m
[36m</html>[39m

Expected: "Late completion is not available."
Received: "Late disposition facts could not be read — Sign in to read this card."

 ❯ ../../../../../../../private/tmp/preflight-session-4645.test.tsx:28:111

 ❯ runWithExpensiveErrorDiagnosticsDisabled ../../../../../Work/Libration AI Platform/web/node_modules/@testing-library/dom/dist/config.js:47:12
 ❯ checkCallback ../../../../../Work/Libration AI Platform/web/node_modules/@testing-library/dom/dist/wait-for.js:124:77
 ❯ Timeout.checkRealTimersCallback ../../../../../Work/Libration AI Platform/web/node_modules/@testing-library/dom/dist/wait-for.js:118:16

⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯[1/1]⎯


 Test Files  1 failed (1)
      Tests  1 failed (1)
   Start at  07:12:48
   Duration  1.89s (transform 114ms, setup 0ms, import 213ms, tests 1.13s, environment 420ms)


```

### Final production build

Capture: `/private/tmp/claude-501/-Users-<user>/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad/doors/preflight-4645-build.log`

```text

> libration-member-web@0.1.0 build
> tsc -b && vite build

vite v8.2.0 building client environment for production...
[2K
transforming...✓ 117 modules transformed.
rendering chunks...
computing gzip size...
dist/index.html                   0.42 kB │ gzip:   0.28 kB
dist/assets/index-rEseP39a.css   15.28 kB │ gzip:   3.86 kB
dist/assets/index-CyTTeuqO.js   344.65 kB │ gzip: 102.22 kB

✓ built in 102ms

```

### Corrected all-five landing check

Capture: `/private/tmp/claude-501/-Users-<user>/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad/doors/preflight-4645-landing-corrected.log`

```text
check_landing: base ac26388c7d81  head HEAD  2 commit(s)  8 path(s)
• sealed set: ✓ none of the 12 sealed paths touched, no never-open lane touched
• append-only: ✓ 2 path(s) checked; 2 standing, 0 declared by this landing's landing-append-only trailer
  · fix_plan.md untouched
  · session/HANDOFF_LOG.md untouched
• trailers: ✓ 2 commit(s), parsed by `git interpret-trailers --parse`
  · cb37bcd declares: unattended · rulings 89 99 100 110 · exchange/RULINGS_2026-09-25.md · 
  · 761497f declares: unattended · rulings 89 99 100 110 · exchange/RULINGS_2026-09-25.md · 
• digests: ✓ 0 claim(s) added, 0 checkable against the tree
• person-data: ✓ clean over 594 added line(s) in 8 file(s) (packages/spine/pii.py; exemptions: 1 row(s) from packages/spine/tests/test_fictional_register.py)

check_landing: ✓ all five checks clean

```

### Initial UI-red orchestration precondition error

Capture: `/private/tmp/claude-501/-Users-<user>/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad/doors/preflight-4645-ui-red-full.log`

```text
Traceback (most recent call last):
  File "/private/tmp/claude-501/-Users-<user>/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad/doors/preflight-ui-red-4645.py", line 6, in <module>
    assert git('rev-parse','HEAD')==H and not git('status','--porcelain')
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError

```

### Actual absent-module red, restoration and link cleanup

Capture: `/private/tmp/claude-501/-Users-<user>/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad/doors/preflight-4645-ui-red-restored.log`

```text
HEAD is now at 761497f6 test: require a visible facts-only late disposition snapshot
UI_RED_EXIT 1

> libration-member-web@0.1.0 test
> vitest run --reporter=verbose --run src/console/LateDisposition.test.tsx


 RUN  v4.1.10 ~/.codex/worktrees/platform-landing/Libration AI Platform/web


⎯⎯⎯⎯⎯⎯ Failed Suites 1 ⎯⎯⎯⎯⎯⎯⎯

 FAIL  src/console/LateDisposition.test.tsx [ src/console/LateDisposition.test.tsx ]
Error: Failed to resolve import "./LateDisposition" from "src/console/LateDisposition.test.tsx". Does the file exist?
  Plugin: vite:import-analysis
  File: ~/.codex/worktrees/platform-landing/Libration AI Platform/web/src/console/LateDisposition.test.tsx:4:32
  2  |  import { RouterProvider, createMemoryHistory } from "@tanstack/react-router";
  3  |  import { afterEach, describe, expect, it, vi } from "vitest";
  4  |  import { LateDisposition } from "./LateDisposition";
     |                                   ^
  5  |  import { router } from "../router";
  6  |  var _jsxFileName = "~/.codex/worktrees/platform-landing/Libration AI Platform/web/src/console/Late...
 ❯ TransformPluginContext._formatLog ../../../../../Work/Libration%20AI%20Platform/web/node_modules/vite/dist/node/chunks/node.js:31011:39
 ❯ TransformPluginContext.error ../../../../../Work/Libration%20AI%20Platform/web/node_modules/vite/dist/node/chunks/node.js:31008:14
 ❯ normalizeUrl ../../../../../Work/Libration%20AI%20Platform/web/node_modules/vite/dist/node/chunks/node.js:27957:18
 ❯ ../../../../../Work/Libration%20AI%20Platform/web/node_modules/vite/dist/node/chunks/node.js:28025:30
 ❯ TransformPluginContext.transform ../../../../../Work/Libration%20AI%20Platform/web/node_modules/vite/dist/node/chunks/node.js:27993:4
 ❯ EnvironmentPluginContainer.transform ../../../../../Work/Libration%20AI%20Platform/web/node_modules/vite/dist/node/chunks/node.js:30796:14
 ❯ loadAndTransform ../../../../../Work/Libration%20AI%20Platform/web/node_modules/vite/dist/node/chunks/node.js:20594:26

⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯[1/1]⎯


 Test Files  1 failed (1)
      Tests  no tests
   Start at  07:15:00
   Duration  520ms (transform 0ms, setup 0ms, import 0ms, tests 0ms, environment 365ms)


Previous HEAD position was 761497f6 test: require a visible facts-only late disposition snapshot
Switched to branch 'codex/late-preflight-door-4645'
EXACT_TEMP_LINK_REMOVED; target retained
FINAL cb37bcd2aa1c1b8bf6e1c7bd50e662e5a7dfdcba codex/late-preflight-door-4645 clean; fixture branch 3314aa485c715f59c51c2bad6fcc1b7603fbc521

```

### Final source and preservation audit

Capture: `/private/tmp/claude-501/-Users-<user>/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad/doors/preflight-4645-source-audit.log`

```text
HEAD cb37bcd2aa1c1b8bf6e1c7bd50e662e5a7dfdcba BRANCH codex/late-preflight-door-4645 STATUS ''
PRIOR_BRANCH 3314aa485c715f59c51c2bad6fcc1b7603fbc521
NUMSTAT
20	3	ARCHITECTURE_MAP.md
16	0	packages/spine/api/console_api.py
177	0	packages/spine/console/disposition_read.py
194	0	packages/spine/tests/test_disposition_preflight.py
1	1	web/src/console/CaseRoom.tsx
2	0	web/src/console/ConsoleShell.tsx
82	0	web/src/console/LateDisposition.test.tsx
102	0	web/src/console/LateDisposition.tsx
ALL_PRIOR_TEST_FILES_BYTE_IDENTICAL 161 NEW_TEST_FILES ['packages/spine/tests/test_disposition_preflight.py', 'web/src/console/LateDisposition.test.tsx']
ORIENTATION_REUSED_IDENTICAL_FROM_PRIOR_READ 3_Engineering.md
ORIENTATION_REUSED_IDENTICAL_FROM_PRIOR_READ 1_Vision.md
ORIENTATION_REUSED_IDENTICAL_FROM_PRIOR_READ START_HERE.md
ORIENTATION_REUSED_IDENTICAL_FROM_PRIOR_READ session/harness/codex.md
ORIENTATION_REUSED_IDENTICAL_FROM_PRIOR_READ exchange/THE_HANDOFF.md
CARD_SHA256 = "e6859954cfd6defc38cb2a1768b70a55060fa63f6e8075175727b415ed23923a"
    if h == CARD_SHA256:
| 2026-07-30 | COVENANT MIRROR (§0 Card) + LAW (E17.1 · E16.2 · E16.4 · E2.1) + Registry (§18) + charter + guard | **v1.17 — the covenant slate (the arc review's cures + the Card ceremony).** THE CARD'S STOP reworded to harm-alone with the written-path continuation (the arc review's F4: the Card had mirrored the pre-Amendment-1 conjunctive stop since 07-15 while every health-check certified it; E1.1 mirror move, founder-commanded; CARD_SHA256 re-pinned everywhere in this same act). THE ARC-CLOSE LAW seated (an arc opens in the record and closes AT its review — the review comes last; review-free cures land drafted text verbatim or they are semantic; the damping ask never lapses an owed duty). Cliff 8 gains the Vision by name. E16.4's second-control sentence de-contradicted. The disclosure duty gains stated dispositions. The lock idiom swept (sovereign/discipline, not locked). The stall runner gains its vesting tripwire. The witness charter amended per its own named-change rule (triggers + steps aligned to the current regime) and its hash TRULY pinned in §18 for the first time. Vision pin re-seated post-Amendment-3. | The arc review (`audits/2026-07-29-arc-review.md`, `b2013548…`) + the triggered witness run (`e1bd6c19…`) + the founder's four ratifications in session | Founder (ratified) + delegated hand |
- Card source of truth: §0 above; its sha256 is pinned in §22's oracle (`evals/run_evals.py`, CARD_SHA256) and verified in the master and every copy. Vision copies verify against the covenant file pin above.
512407f882187748aefa54ac0fb413b154f8800224cfa559200f72bf0179fd21 ~/.codex/worktrees/platform-landing/Libration AI Platform/1_Vision.md
PYTHON 3.14.3 (main, Feb  3 2026, 15:32:20) [Clang 17.0.0 (clang-1700.6.3.2)] PLATFORM macOS-26.6.2-arm64-arm-64bit-Mach-O
NODE v26.0.0 NPM 11.12.1
TEMP_LINK_EXISTS False False
DEPENDENCY_TARGET_RETAINED True
BUILD_IGNORED web/dist/index.html

```

### Scratch ordinary-login test and config

These are review artifacts outside the checkout; they did not alter source.

`/private/tmp/preflight-session-4645.test.tsx`

```tsx
import { fireEvent, render, waitFor } from '@testing-library/react'
import { RouterProvider, createMemoryHistory } from '@tanstack/react-router'
import { afterEach, expect, it, vi } from 'vitest'
import { router } from '~/.codex/worktrees/platform-landing/Libration AI Platform/web/src/router'
const CARD='eeeeeeee-0000-4000-8000-000000000001'
const facts={card_id:CARD,base:'active',applicable:true,holds:{card_id:CARD,overlay:'none',live_overlays:[],unserved:[],in_flight:[],open_tasks:[],correction_holds:[],rest_holds:[]},audiences:[],work_orders:[],last_inch:[],capabilities:{finalizer:'unavailable',reporter_return:'unavailable',appeal:'unavailable',acceptance_transfer:'unavailable',late_proof:'not_evaluated',same_human_evaluation:'not_evaluated'}}
const response=(body:unknown,status=200)=>new Response(JSON.stringify(body),{status})
afterEach(()=>{vi.restoreAllMocks();window.history.replaceState({},'','/')})
it('ordinary login refreshes selected-card late facts after initial unauthorized read',async()=>{
 let signedIn=false
 const calls:string[]=[]
 vi.spyOn(globalThis,'fetch').mockImplementation(async(input)=>{
  const url=String(input);calls.push(url)
  if(url.endsWith('/session/login')){signedIn=true;return response({})}
  if(url.endsWith('/session/whoami'))return signedIn?response({operator_id:'fictional-operator',handle:'dean-rivera',display_name:'Dean Rivera',tenant_id:'fictional-campus',seat:'fictional signed-in seat'}):response({},401)
  if(url.endsWith('/late-disposition'))return signedIn?response(facts):response({},401)
  return response({},401)
 })
 window.history.replaceState({},'',`/console?card=${CARD}`)
 router.update({history:createMemoryHistory({initialEntries:[`/console?card=${CARD}`]})})
 const view=render(<RouterProvider router={router}/>)
 await waitFor(()=>expect(view.container.textContent).toContain('Sign in to read this card.'))
 fireEvent.change(view.getByLabelText('Operator handle'),{target:{value:'dean-rivera'}})
 fireEvent.change(view.getByLabelText('Password'),{target:{value:'meridian-sandbox'}})
 fireEvent.click(view.getByRole('button',{name:'Sign in',exact:true}))
 await waitFor(()=>expect(view.container.querySelector('.mast .meta')?.textContent).toBe('fictional signed-in seat'))
 console.log('SESSION_EVIDENCE',JSON.stringify({signedIn,masthead:view.container.querySelector('.mast .meta')?.textContent,lateRequests:calls.filter(x=>x.endsWith('/late-disposition')).length,panel:view.container.querySelector('[aria-label="Late disposition facts"]')?.textContent,calls}))
 await waitFor(()=>expect(view.container.querySelector('[aria-label="Late disposition facts"]')?.textContent).toContain('Late completion is not available.'))
})

```

`/private/tmp/preflight-session-4645.config.mjs`

```tsx
import react from '~/.codex/worktrees/platform-landing/Libration AI Platform/web/node_modules/@vitejs/plugin-react/dist/index.js'
const deps='~/.codex/worktrees/platform-landing/Libration AI Platform/web/node_modules/'
export default {
 root:'~/.codex/worktrees/platform-landing/Libration AI Platform/web',
 plugins:[react()],
 resolve:{alias:[{find:/^react(\/.*)?$/,replacement:deps+'react$1'},{find:/^react-dom(\/.*)?$/,replacement:deps+'react-dom$1'},{find:'@testing-library/react',replacement:deps+'@testing-library/react/dist/index.js'},{find:'@tanstack/react-router',replacement:deps+'@tanstack/react-router/dist/esm/index.js'},{find:'vitest',replacement:deps+'vitest/dist/index.js'}]},
 test:{environment:'jsdom',globals:true,include:['/private/tmp/preflight-session-4645.test.tsx']}
}

```

## Additive scope and citation correction before handback

The exact successful SignIn call cited in F1 is `ConsoleShell.tsx:162`, not:166; the rendered SignIn callback is:871 and the new panel is:912. This line-number correction changes no finding.

While this review ran, the maker appended a separate cure account to the same report. The fully read account governing **this cb37 review** is precisely its original lines1–1734,154,576 bytes, now independently remeasured with SHA256 `5487a0cdc97bee22cce1fd68879dfc4adb7f9f8b2cb1bbf795a176700138e8b2`. At handback the mutable maker file is4,164 lines/300,451 bytes. The earlier phrase “complete maker account” refers to the complete original assigned snapshot, not an assertion that this review read all subsequently appended material. I read only the opening of that new appendix to identify its separate source. Parent confirmed the original bytes are preserved and directed this exact-cb37 report to finish before a separately briefed cure recheck.

The new cure source `ae19132e9342c684167a677b56b9b5387204d11e` and its new red commits are **not reviewed or approved by this report**. Maker-reported cure checks remain claims awaiting that separate review. The cb37 REFUSED verdict, own final clean cb37 checkout and all limits above remain unchanged.
