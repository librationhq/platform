*Saved verbatim from the report of investigator 9014 on F-1; nothing below this line is added or removed.*

# F-1 receipt reuse: read-only design challenge

Basis: isolated clone `platform-resume-20261111`, `origin/main` and HEAD `bca8520b1773a049ea24eb84044f570d43d38c22`. No tests or project code run; no governed repo file edited. Requested Sol/high; observed model/effort unavailable to this agent.

## Finding

The existing receipt can stop a caller who knows only a report ID. `receipt_door.token(tenant_id, report_id)` signs a domain-separated, 16-byte report ID and tenant ID with a 16-byte HMAC prefix. `receipt_door.read(receipt, tenant_id)` verifies canonical spelling and MAC, then returns that signed report ID without a database read. The deflection route can require a JSON receipt and compare the returned ID with the path UUID before its existing card-row lock, source-channel check, live-overlay check, and seal. A missing, malformed, wrong-report, or wrong-tenant receipt should receive the same refusal as an unknown report, including on an already-sealed retry. Preserve the current `POST /api/reports/{report_id}/deflection-rendered` method and path.

`create_report` mints the receipt for an admitted report on a synthetic campus and includes it in `ReportOut`. `ReportPage` already holds that same response receipt in component state and passes it to `Deflection`; the render effect can send it in JSON on its existing POST and retry. A queued report has no report ID or receipt, and must still show guidance without attempting a seal. The server-rendered receipt-page contest path (`_contest_from_page`) validates the incoming receipt, then calls `deflection_rendered` when an admitted emergency contest engages the card. With a mandatory receipt body, that direct call must pass the **original incoming receipt**; otherwise that route silently loses its seal.

## Material limits and authority question

- The receipt is a reusable bearer capability for the status link and the already-authorized contest. It appears in `/r/{receipt}` and can be shared or logged. Adding render-seal authority means any holder of that link can claim a render for a live report. It proves possession of the receipt, **not** that the original submitting page rendered guidance or that the reporter saw it. The earlier J2 `render_token` stayed in the initial submit response and page state, and was issued only for a live deflection; it had a narrower exposure and purpose. This is a real security/authority difference, even though neither token proves human viewing.
- The receipt module's governing description says it opens status for one report; ruling 261 later explicitly adds contest authority. The F-1 change should disclose that the receipt would also authorize a render seal. Treat approval of a capability on the same receipt as a design choice, not as an implication of existing status/contest authority.
- `create_report` returns no receipt for a non-synthetic campus, or when minting fails, while the emergency deflection can still be rendered. Mandatory receipt would then refuse or prevent a render seal. That is a bounded capability gap if F-1 is intended beyond the current fictional campus. A dedicated render token would not depend on the campus's synthetic flag.
- Receipts depend on `SPINE_SESSION_SECRET`; rotation invalidates them, and an unset secret is process-local, so a restart or another worker can invalidate them. The receipt module already records this as owed before a real campus. Reusing the receipt for F-1 inherits that availability limit. The J2 stored-digest token did not depend on this signing-key lifecycle.

Recommendation: reuse is a viable **fictional-campus, report-ID-forgery cure** if the current authority accepts expanding the link's power and the missing-receipt behavior is stated. It is not equivalent to J2's narrower render capability and does not establish a universal render seal for non-synthetic campuses. No new migration is needed for this bounded design. No sealed executable or never-open path is required by the route, page, and test changes identified here.

## Main's route-naming test modules

Derived with `git grep -l -e 'deflection-rendered' -e 'deflection_rendered' origin/main -- 'packages/spine/tests/**' 'web/src/**'`, filtering test module filenames. The second term includes underscore-form direct calls.

- `packages/spine/tests/test_api.py`
- `packages/spine/tests/test_deflection_channel.py`
- `packages/spine/tests/test_governed_handoff.py`
- `packages/spine/tests/test_governed_handoff_races.py`
- `packages/spine/tests/test_journey_1_member_reports.py`
- `packages/spine/tests/test_overlay_release.py`
- `packages/spine/tests/test_sms_inbound.py`
- `packages/spine/tests/test_wire_gate_done_bar.py`
- `web/src/FrontDoor.test.tsx`
- `web/src/ReportPage.test.tsx`
- `web/src/a11y.test.tsx`

`packages/spine/tests/test_member_door.py` is also a receipt/contest integration witness even though that exact route-name grep does not select it.
