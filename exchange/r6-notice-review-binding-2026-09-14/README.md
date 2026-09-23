# R6 notice approval/refusal server candidate — 2026-09-14

Report-only delegated maker. T0/off-cliff exchange preparation; eventual authorization changes remain cliff-adjacent and reserved. No product/canon/Git/schema/provider action was performed. This is a maker report, not an independent review or door approval. No served model or reasoning-effort identity is asserted.

The candidate adds an outer reviewed-action commitment to notice approval and a preparation/commitment to notice refusal. Both protect the current five-field operator identity and exact proposed reason through the final write. Approval retains the existing v1 artifact, private review opening, snapshot digest and sealed-event format. Refusal still works without a sealed assessment or renderable words, as D-078/D-081 require. The exact wire and status contract is in [CONTRACT.md](CONTRACT.md).

## Basis and composition

- Approved R6 direction: `exchange/untimed-confirmation-preparation-2026-09-14/design-addendum-candidate.md` and `control-copy-candidate.md`. Enactment of the approved design/copy remains outside this packet.
- Parent-assigned bounded objective governs this delegated preparation. `get_goal` returned no subagent goal; no new goal was created or status changed here.
- All ten targets of `exchange/r6-dispatch-server-2026-09-14/candidate.patch`, SHA-256 `72a82c9637c112f73472ef0afbbcf3250bd1cc239947db87386bc9a1effb0dfc`, are included. That frozen dependency contains the Contact predecessor `a63a7805fd770ec15f220c1f61188d22bc96afb7411fbb7cf2d8e36a6ad27493`.
- The two-target `exchange/approval-refusal-wording-2026-09-14/candidate.patch`, SHA-256 `578610058c757972ce8cbe2a0089e357c10b56d245ce270cd3808ea0408a07e2`, is included. Its precise attempt-local approval mismatch sentence is preserved.
- Actual patch originals are the measured current product files, including the frozen 21-file approval submission named in `/Users/deepankerseth/Work/libration-campaign/approval-integrity-2026-09-14/code-review-two-cure-manifest-final.json`. `prepare.py` verified every `submitted_files` digest and recorded the manifest digest. It refuses original/dependency drift. Nothing from that submission was edited in place.

`candidate.patch` has 18 targets. `notice-only.patch` has 11 targets relative to the exact two composed dependencies: `api/console_api.py`; `notify/compose.py`, `freeze.py`, new `notice_action_review.py`; seven test files (`test_approval_review`, `test_console_approve`, `test_console_reject`, `test_full_loop_rehearsal`, `test_living_loop`, new `test_notice_action_review`, `test_reason_visible`). Seven other dependency targets remain byte-identical. `source-manifest.json` records each actual original, dependency candidate and final candidate hash, plus twelve explicitly named unchanged runtime source dependencies. No whole repository was copied.

## Preconditions and lock scope

Approval acquires the existing lineage advisory lock and notice UPDATE lock. The eventual approval card FK KEY SHARE is acquired before reauthentication, avoiding a later FK wait after the session check. Correction approval additionally takes shared global then shared canonical-tenant freeze advisory locks. Both notice acts then take operator SHARE and campus SHARE, reauthenticate the original cookie and compare all five public actor fields with the locked rows. Disabled/missing/session-expired operators yield the existing 401; a valid session whose identity or commitment changed yields 409. No expiry constant changes and no review lifetime is invented. The final existing business store runs before the outer transaction releases these protections.

Correction freeze inputs bind both state and version; an absent campus switch is an explicit null input. Freeze then lift therefore invalidates an earlier review. Ordinary approval under a freeze remains lawful. Refusal has no freeze prerequisite.

The freeze change is deliberately scoped to supported Python writers. `freeze.set_freeze` takes one exclusive advisory scope before its existing write; correction readers take shared global then shared tenant scopes. `compose._record_approval` acquires those shared scopes for direct internal correction signatures too. Initial confession preparation remains unchanged. The code does not expose a platform freeze action or add a second-approver/witness bypass. Global coordination is required only when changing the global switch; one campus's correction does not block another campus's freeze.

The proposed all-campus table SHARE lock was rejected after the parent's architecture challenge and replaced before freeze. The considered history is preserved in PLAN.md. The supported writer acquires no notice, lineage or directory lock, so its one-scope write cannot reverse the approval lock order. Direct approval/freezing interleavings in both directions, cross-campus progress and an absent campus's first freeze insert were exercised with actual PostgreSQL blockers. Arbitrary privileged SQL that bypasses the Python coordination is outside this guarantee, matching the explicit supported-writer scope of `approval_lock.py`. A future transaction combining unrelated freezes/signatures in a new order needs review; this packet is not a proof for arbitrary caller compositions.

Refusal uses the notice's UPDATE lock and existing `notice_read._words`, including body-null/refusal-text when rendering is unavailable. Raw selection release/id/slots and instruction are hidden commitment inputs even when the visible unavailability message is unchanged. No assessment, audience membership, count, trace or protected dependency detail is read or promised by refusal: `lifecycle._end_notice` rejection changes the draft state, checks that no delivery rows exist and records the refusal, without serving or discharging an audience obligation. Its existing CAS and delivery guard still own eligibility.

The outer approval binds the raw reason. Refusal binds both raw `reason` and `recorded_reason=reason.strip()`; the final client sends raw reason, preserving the existing store's normalization without asking JavaScript to duplicate Python whitespace behavior. Existing names/reasons are attributed by the business stores. The actor cannot come from the request body.

## Verification

Only owned worker 4278 was used, with the already available `pgvector/pgvector:pg18` image, no pulls/installs, loopback binding, 1 GiB/2 CPU/256 PID limits and label-checked removal. Python was 3.14.3 with existing psycopg. Every completed run reported the worker absent after cleanup. `run.py` overlays only the named finite Python modules in memory and disables bytecode writes.

- `old-tests.txt`: maintained regression RED on actual product sources. The old artifact-only final returned 200 and recorded an approval without an outer review of reason/full actor; the new expected result is 422. One test, 17.493 seconds, expected failure.
- `candidate-tests-initial.txt`: 42 tests, four failures in older refusal error-text assertions. The narrower mismatch copy was checked explicitly and unchanged state assertions retained/added; no state edge or test subject was removed. The no-assessment assertion now compares case-insensitively because preparation owns that early refusal.
- `candidate-tests-v2.txt`: 59 tests, five test-fixture errors: four missing synthetic assessment threshold entries and one test-local variable typo. Corrected in the tests without changing the mechanism.
- `candidate-tests-v3.txt`: **59/59 passed in 74.977 seconds**: 18 new method-level regressions + 15 existing approval-review + 12 console approval + 14 console refusal. Subcases are not counted as extra tests. Coverage includes missing commitments; raw reason/token changes; full actor/campus/key changes; session expiry after actual notice/card-FK/freeze locks; disabled/renamed operator after directory waits; unchanged wait controls; unavailable rendering and absent assessment; hidden selection change with an identical public view; same-count new assessment; exact existing artifact/opening; final attribution; duplicate simultaneous confirmation; atomic event-write rollback; direct correction/freeze ordering; independent-campus progress; first campus-switch insertion; and freeze/lift ABA invalidation.
- The finite compatibility run also exercises existing loop consumers whose approval bodies now require both commitments, the changed reason guards, and the existing freeze writer. Its final result is appended below when complete.

All copied Python sources were parsed with the standard AST parser. Bounded tests do not constitute the full oracle, a landing gate, browser verification or a Q13 scanner permission. No such claim is made.

## Limits and pending review

The existing approval v1 record can still reconstruct its artifact commitment with the retained private opening after key rotation. The new full-actor/raw-reason outer commitment is not separately persisted as an historical review event. The approval row retains the recorded reason and actor handle; refusal retains its normalized reason and actor handle in its existing event. Those records do not prove the new full five-field review historically occurred. The transient commitment is neither an authentication credential nor a durable receipt.

Repeated concurrent finals yield one recorded notice transition through the existing CAS. A lost response still requires consumer reconciliation; there is no new durable receipt or browser-navigation recovery endpoint. This server packet alone is not complete R6 delivery. The client must retain uncertain attempts and verify the actual success response, and root coordinates that separately.

New routine factual refusal mismatch copy is proposed under the selected D10 direction, pending two independent classifications: “This review cannot be used for this notice refusal. This attempt did not record a notice refusal. Review it again before confirming.” No founder authorship or enactment is claimed. The equivalent approval copy is the separately reviewed predecessor. Existing freeze, no-assessment, rendering and session refusal text remains its source's responsibility.

Independent review, integrated consumer verification and all reserved enactment/landing decisions remain pending. This maker grants no SAFE verdict or door identity.

## Final freeze record

The finite compatibility run completed: **58/58 passed in 95.203 seconds** in `compatibility-tests.txt`: 18 new notice regressions repeated + one full-loop rehearsal + 18 living-loop cases using their existing fictional/fake adapters + five reason routes + two reason-model cases + 14 existing freeze-history cases. The distinct union of the two passing runs is **99 method-level tests** (59 + 58 − 18 repeated), not 117 distinct tests. No provider call occurred. Owned worker 4278 was removed and verified absent.

All 18 finite candidate Python sources parse; all 21 frozen approval-submission originals and twelve additional runtime dependency hashes verified unchanged. Candidate code and tests are now frozen pending independent review. The manifest and `verification.json` pin the exact evidence.

- Cumulative 18-target patch SHA-256: `5275a42863a2b676c16e1c26a9c5126cf2e631067d0bae23f4a095dabbb27827`.
- Own 11-target delta SHA-256: `0ac47cbefd0b7b35b44371f78ec35eb64ef040856f77b6c3aaad7b1e1d51d161`.
- Source/dependency manifest SHA-256: `465e0e06b41bf19e9f663952c13b2d0025dd9766285aa56eb561805bcc974350`.
