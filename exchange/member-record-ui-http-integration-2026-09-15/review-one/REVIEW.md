# Independent UI/HTTP harness and test review ONE

2026-09-15. Delegated reviewer `/root/member_record_client_review_two`; T0/off-cliff, report-only fictional exchange preparation. I made no change to the harness, fixture, tests or component sources. My writes are confined to this `review-one/` directory. No peer review was read.

**APPROVED: the exact corrected harness/test plan, within the limits below.** This is source review with a finite TypeScript check. No HTTP/DB integration test or service was executed by this reviewer, and no successful integration result is asserted. The presently selected, refused MemberReport candidate is explicitly excluded from approval. Its independently reviewed successor must be selected and the manifest refreshed before root's intended runtime.

## Binding

| Artifact | SHA-256 |
| --- | --- |
| Harness run.py | `e8c40093ac83ba8a246a6cc39d76a9d8ec7ba46aa5105145fbbc0cfdd04ac08c` |
| Harness diff | `a57ddf91fa6b55a45384fe2bc78f17a0b84e0e4adbf633a1a05b4f51700b6823` |
| New fixture verifier | `44423546af0239105037d9acca0436be8be31ccbb6a50613ccaa4701a5da73f8` |
| Inherited fixture prepare/verify module | `5d64c1ebef6d3655f5a94b21b0c59a335d7fd7b0a5064b0576269cdf9b01143b` |
| Corrected MemberRecordUiHttp.test.tsx | `e6f05771a15dcfb61eca008fe47ca9e9c49831e25c304b78603bcbcb7351ee2a` |
| Reviewed runtime-sources.json | `2fba6c38beb391be944023a61e149991faca31fec7e13cd9c2ed3dd1851678f5` |
| TypeScript configuration | `08f7a26d7c03ea6ddb0324f8e417331aa5904fb784141da2c4811b6c171c7ec5` |
| Vitest configuration | `5ca02fb7d2eb93d1a3f580829aeba3d87c5ac6129402bca136b490c2a2dcca93` |
| Reviewer check.py | `98dd708b5fdc458144ec8c54aa55746900df23e33cf92fedacd78ad08f21869a` |
| Reviewer source01/RESULTS.json | `05c886b856dab238d1b74d7f03947e3027c7e6c3efaf89110b7e3c9e90c7977a` |

The source-only capture under `source01/` preserves the exact reviewed manifest, harness, fixture, diff and 15 selected web files. I read the full harness and diff, both full fixture modules, the full new UI test, both configs, the exact manifest and its inherited comparison. I also read the preserved initial typecheck result/log. The initial `types01` failure is real instrument history: three unsupported `exact` options in role queries produced TypeScript exit 2. That history is not rewritten or described as a passing run.

Independent check: cached TypeScript exits **0**, no timeout, child reaped, 27 directly checked source/tool/manifest bindings and all 15 copied web inputs unchanged. No tests were run in this review. The runner performs AST parsing without importing or executing the Python harness/fixtures; its only child is the finite cached TypeScript command with a 25-second bound and review-owned TMPDIR. No HOME variable is set or repurposed.

## Review finding and correction

The earlier UI test `9199b879db3300806321641789bf8bc53a1502829b4539e9bf8e8eab8d8df63d` did not discriminate a leaked other-recipient delivery on the shared notice. It required two `SMS: Delivery suppressed` entries and excluded full references/private strings, but an additional `Email: Accepted by gateway` item from the other recipient would satisfy those assertions. Audit matching would not detect it because the audit payload contains notice references and times, not delivery states. The inherited fixture actually contains that other recipient's email delivery, making this a concrete gap in the proposed recipient-scope evidence.

I sent the finding to root. Root changed the test; I did not. The current `e6f05771…` test anchors each shared/corrupt notice by its full reference, selects that item's delivery list, and requires its complete child-text array to equal `['SMS: Delivery suppressed']`. Both notice references remain required. By source inspection this rejects the identified extra delivery and avoids relying on absent recipient IDs in a projection that does not contain them. The corrected source passes the independent TypeScript check. This closes the assertion gap for the proposed run; no runtime pass is inferred from it.

## What the planned evidence would establish

1. The configured four test files comprise the unchanged 18 body, 14 host and four presentation regressions plus two new HTTP journeys. The harness requires 38 tests, no failures/skips and successful TypeScript/Vitest exits. The 36 inherited frontend cases remain frontend evidence; only the two explicitly described journeys use the real HTTP bridge. The new scenarios are not counted as 38 end-to-end tests.
2. The Alpha journey exercises rendered sign-in, report submission/receipt, reading the resulting report, empty notice results, report/notices switching, route departure/return with one shared report owner and an unsent draft, then record-host sign-out and a fresh blank report. It binds the visible receipt/report IDs to one actual request and the backend verifier checks the durable receipt/report linkage, authenticated member reference, provenance, expected report-session scope and exactly one tenant receipt.
3. The notice journey reads an empty report page and two authorized notice records created by the inherited direct fixture. It requires exact permitted delivery lists, excludes the other-recipient-only notice and selected restricted values, retains guidance outside optional details and renders unavailable guidance for the deliberately corrupt artifact. This is recipient-scoped reading evidence for these fixtures; it is not a production notice-creation or delivery demonstration.
4. Revocation is a real logout HTTP call made outside the shared owner's knowledge. The synthetic bridge deliberately keeps the old cookie afterward so a subsequent real context request must encounter revocation. A synthetic window-focus event removes the old body immediately and requests context; the test requires context HTTP 401, unavailable owner status and no displayed record references afterward. This is not a real second browser, native hidden/visible transition or browser cookie-policy result.
5. Six successful record reads are required, in per-client order: Alpha reports/notices/reports/reports and notice-user reports/notices. The UI assertions expect two empty pages. The fixture verifier queries all tenant `access.member_view` staging rows and compares a multiset of whole JSON payloads to the six observed HTTP responses, preserving each payload's actor, member scope, view kind, ordered object references and both timestamp strings. Missing, extra or mismatched staged reads therefore fail this comparison. The expected rows are derived from the HTTP responses while the actual rows are read independently after those requests; the test does not manufacture access rows.
6. Exactly two login observations and two logout observations are required. The durable session set must equal those login identities with revocation true, and logout/session identifiers must agree. The request observations must contain exactly one 401, from the notice client's context request, and otherwise only 200 responses. Total request count is measured, not assigned a fictional expected constant.

These would be actual loopback HTTP/PG facts only after a successful owned runtime and verification. They remain proposed acceptance assertions in this source review.

## Boundaries and cleanup

The manifest comparison preserves all **272 inherited input entries**, every inherited import mapping and the exact **135-SQL order**. The new manifest contains 290 input entries, 105 explicit imports and 15 selected web files. Only `member_record_ui_http_fixture` is added to the import map. The old frontend entries remain provenance; the explicit `web` map selects the new composition. The operator-session cure selection remains inherited. These are manifest comparisons, not a fresh re-audit or re-hash of every historical/backend source.

The planned parent refuses an existing assigned worker, probes the assigned loopback port, requires the exact cached image, uses `--pull=never`, creates a uniquely labeled owned container with resource bounds, and applies only the manifest SQL list. It uses a fresh run directory and never discovers current migrations. Cleanup checks the exact unique ownership label before container removal and records absence afterward. It does not remove a worker whose ownership has changed.

The child accepts only the parent's assigned fictional loopback admin/app DSNs, verifies the application role is neither superuser nor RLS-bypassing, and routes application requests through the nonsuperuser connection. The import finder admits only the declared repository module map; a final loaded-module check rejects unexpected repository imports. The HTTP listener is ephemeral and loopback-bound, with a unique identity marker and only context/login/logout, report acceptance and own-record routes exposed. No admin fixture route is exposed. The API/authentication/acceptance/context responses are not replaced with server mocks.

Node receives only the fictional fixture and run/origin values; it receives no DSN or application signing setting. Its cookie bridge uses the actual server-issued value, checks returned cookie attributes and injects the cookie into same-origin Node HTTP. This bridges browser behavior synthetically, especially Secure cookies over loopback HTTP and explicit Origin setting; it cannot qualify native cookie, CSRF browser enforcement, HTTPS or production SSO.

The harness retains its bounded parent/child/type/test/request timings. Node commands remain in the owned child process group; parent completion/timeout cleanup signals that group and reaps the child. The HTTP thread gets a shutdown/join and its stop status participates in success. Input/web-copy drift and failed worker cleanup also prevent success. Cleanup time is separately bounded per cleanup command and can extend past the primary 210-second work deadline; this is not a promise that every outcome, including cleanup, finishes within exactly 210 seconds. No fault-injection cleanup drill was executed by this reviewer.

## Remaining execution conditions and limits

The reviewed manifest still selects MemberReport `bf12fc0c92e81de9349d5d87c99d3ecdb735359d4039382917c963d1bcc7eea7`, whose Check session retry focus was refused separately. This report neither overrides that refusal nor approves that component. Root plans to replace it with its separately reviewed successor and refresh the exact manifest before allocating a worker. That selection change needs its proper binding check; approval here does not silently attach to unknown future bytes.

The host `d8b1614a…`, body `9e4e3b0a…`, adapter `99d2e5a3…` and controller `0bf0b025…` are references to separately reviewed inputs, not new component approvals. The minimal memory-router composition has two rehearsal routes and no claim to the complete product route tree or standing safety-shell integration. Direct notice/approval/delivery inserts are read fixtures, not human approval, producer, dispatch or provider qualification. Historical schema assembly is not current-migration qualification. Staged access rows are not sealed evidence, immutable storage or end-to-end proof-chain acceptance.

No native/AT/visual/full accessibility, real-person/data, privacy-rights completion, full own-record capability, platform acceptance, oracle, landing or founder/wording enactment follows from this plan review. I performed no service/API/DB/Docker/browser/test execution, no network/install, and no product/canon/Git/ref/index/remote/vault/protected/secret/parked action.

Stop: source/test-plan review complete at these bindings. No runtime or successor review is armed by this reviewer.

APPROVED — BOUNDED HARNESS/TEST PLAN ONLY; COMPONENT AND RUNTIME ACCEPTANCE EXCLUDED

## Addendum — root's later source selection

After the above source01 capture and report text, root changed the live manifest to `fd348fdeb63179df4292e4fc9a896fd674e0277d13f2e44731ea9698faae4a31`. I mechanically compared it to the captured manifest: all prior 290 input entries remain unchanged; one `retry-focus-web:src/MemberReport.tsx` binding is added, selecting `536b1a9087adad728b65be6bf56ab8b13af85872bcf443971305f4c4d53da2ef`. Only the MemberReport web-map selection changes. Imports and SQL order are identical; the exact harness, fixture and corrected UI-test hashes above remain unchanged.

Accordingly, the earlier sentence that the manifest still selects the refused candidate describes the captured source01 state, not the newer live manifest. The harness/test-plan approval remains confined to the reviewed unchanged instrument. This addendum grants no approval of the newly selected component and makes no new typecheck/runtime claim for it. Its independent successor review is a separate unit requested by root. This unit stops here with its source01 evidence preserved.

APPROVED — BOUNDED HARNESS/TEST PLAN ONLY; COMPONENT AND RUNTIME ACCEPTANCE EXCLUDED
