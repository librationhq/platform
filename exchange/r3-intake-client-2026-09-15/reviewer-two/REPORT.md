# Member intake client: independent review two

**REFUSED on response integrity and focus continuity.** This is an independent review of three prospective frontend targets, not an R3 enactment, integration approval, formal door or landing. I authored none of the candidate targets and read no peer review.

## Exact subject

- Manifest: `dc565b971ca33b8c3fd4efe87c1369ab86283fc70258c8e00367c4ec5e71afe4`.
- Three-target patch: `5665461b964b835e5ccb7a8655ecacdefde0ed052f3898bb08d314e7af57e69e`.
- ReportPage: `1495c685b42e237ab05219a407a33e6ddd9029007b9e5555b23448c5df1feb77`.
- Submission owner: `0f0757b2df6cbeeec586d7680a81c4de3ab3c415fef25f9934adc3c8cd8eb20b`.
- Maintained nine-test module: `930d2fa1b2a0186953705d6b9a8c5e3a8b62946125b84324d23a7432ad327721`.

I read all three candidate sources, the complete current ReportPage, README, manifest, evidence manifest, dependency-boundary correction, and named package/config/runner inputs. All13 maker evidence bindings and all three sources match. The patch reconstructs exactly, with zero fuzz and no offsets. The current product ReportPage remains unchanged.

## P1 — A non-string admission state becomes a received report

`reportSubmission.ts:37` tests the enum with `String(v.admission_state)` and later casts the original value into the receipt. The JSON value `["pending"]` therefore passes the allowlist while remaining an array. With otherwise valid receipt/request IDs, generation, queued disposition, null card/report IDs and boolean redirect, the owner publishes `received` rather than uncertainty.

The independently executed first test observes `phase === 'received'`. The source then clears the retained request/narrative and presents “Received.” with the receipt reference; no admission-detail branch matches the array. A malformed result thus becomes acceptance and discards the same-submission retry state. This is actual JSON input, not a custom JavaScript object or forged test-only method.

Require the wire enum's actual type and allowed value before publishing acceptance; do not normalize malformed values into a valid category. Preserve uncertainty and the exact original request on invalid shape. This is a validation cure, not a new policy choice. Probe: `web/src/Independent.test.tsx`, first test; exact execution in `run01/tests.log`.

## P2 — Explicit new-report and retry actions drop focus to BODY

Three independent DOM probes focus a real rendered control, activate its actual handler and observe `document.activeElement`:

1. “Start another report” after a valid receipt removes that button, mounts the empty form, and leaves focus on BODY.
2. “Start a separate report” after uncertainty does the same; the earlier-unconfirmed banner is preserved, but usable input focus is not.
3. “Try again” removes the focused retry control while the next response is pending; focus becomes BODY instead of remaining on a meaningful retained status. The test captures focus during the wait, then settles its transport before asserting.

The only focus effect covers received/uncertain/preparation_failed, not explicit return to editing or the pending retry. Preserve focus when an owned control disappears and move to the newly requested input after explicit new-report intent. Scope that behavior to actual focus ownership; an unconditional focus effect on every store update could introduce separate focus theft. No runtime was edited here.

These are reproduced jsdom node-removal/focus failures. Native keyboard, browser layout and assistive-technology behavior remain to be qualified; I do not substitute these DOM checks for that work.

## Actual tests and positive controls

Strict finite TypeScript passes. Vitest runs14 tests: **10 pass,4 fail**. The split is9 unchanged maker tests passing, plus5 independently authored tests with1 pass and4 failures corresponding to P1 and the three P2 paths. Do not describe this as a green14-test suite. Type checking takes0.913s; the test process takes1.399s, with Vitest reporting1.04s. All seven copied source/config inputs remain unchanged.

The independent passing control checks two same-tick retry calls, attempted edit/new-report calls while sending, and affirmative guidance. Only one retry goes out; its body equals the original; the affirmative fact and visible emergency guidance persist; only `/api/reports` is called. There is no legacy render-attestation or contact call. The nine maintained cases additionally pass their declared remount, uncertainty, malformed-result, no-browser-storage-call, preparation-failure and explicit-new-identity checks; these do not cover the malformed enum or focus cases above.

The in-memory owner uses one frozen request and a synchronous sending guard, preserves uncertainty through route remounts, keeps request text read-only after an attempted send, and clears request/narrative only on its acceptance path. Those properties are useful, but the acceptance-path bug prevents approval. A receipt, admission, a human accepting responsibility, contact and comprehension remain distinct facts; the candidate generally describes those distinctions honestly.

## Copy classification, not ratification

Classification concerns intended meaning and actual predicates, not maker labels. D10 delegation was selected; its initial guard enactment remains reserved.

| Exact text or complete group | Assessment |
|---|---|
| “AI helps organize reports. People remain responsible for decisions.” | Exact founder-approved D5 sentence, retained without claiming anyone has already read this report. |
| “I am asking for emergency help with this report.” | Reserved prospective affirmative authority wording. A labeled native checkbox records an explicit fact; it does not itself make a call. No ratification here. |
| “If someone may be in danger, call 911 now”; “Call 911, or Campus Safety at 555-0199 (demo).”; “Submitting this report does not confirm that someone has responded. Do not wait for a receipt to seek emergency help.” | Reserved protective guidance, including the carried heading's new trigger context. The fictional number is labeled and the prior immediate-answer promise is removed. No qualified campus destination, staffing or new contact authority is established. |
| “This receipt does not confirm that a person has read the report or accepted responsibility.” | Reserved prospective responsibility statement; truthful distinction, not ratified by this review. |
| “Starting a separate report leaves this submission unconfirmed and may create another report.” | Reserved prospective new-submission consequence; it describes a real abandonment of the old retry owner rather than resolving its uncertainty. |
| “The report could not be prepared. No request was sent. Try again.” | Routine local preparation status: this branch is reached before transport is invoked. |
| “Waiting for confirmation. Receipt has not been confirmed on this page.” | Routine bounded pending status; no assertion of loss or acceptance. |
| “Receipt is unconfirmed. Your report may already have been received. Try again to check the same submission.”; “An earlier submission remains unconfirmed. It may already have been received.” | Routine uncertainty/retry status. Same-ID/body retry is implemented; server idempotence and exact response association still need actual integration qualification. |
| “Received.” / “Reference”; “The report has been admitted for processing.”; “The report is saved and waiting for admission.”; “The report is saved. Admission is pending.”; “The report is saved. Its admission status is unavailable.” | Routine factual receipt/admission labels only when a valid bound receipt establishes them. P1 currently allows these semantics on an invalid response; their classification does not waive that defect or prove backend persistence. |
| “Try again”; “Start a separate report”; “Start another report” | Routine control labels; the separate-report control remains coupled to its reserved consequence paragraph. They describe retry/reset intentions, not successful creation. P2 prevents accepting their interaction finish. |
| “This page keeps the current submission only while this tab remains open. Reloading or closing it loses this page’s retry information.” | Routine explanation of this page's continuity limit. It does not establish server erasure or a complete privacy/persistence guarantee. The abandoned earlier request is already discarded when starting another; its remaining uncertainty flag is not a recovery record. |
| “Invalid receipt”; “Invalid request identity”; “No acceptance confirmation” | Routine internal validation diagnostics, not shown to the reporter. Internal server failure details are likewise not reflected. |

Existing heading, fictional development identity line, narrative label and Send report/Sending controls remain neutral carried copy. No consequence or safety paragraph is accepted merely because one of its words existed previously.

## Boundaries

The new request/receipt contract is prospective; the README's backend agreement is not implemented-API evidence. Legacy success without the new receipt shape correctly remains uncertain. `request_id` is currently an optional echo checked only when present: do not call this unconditional echoed-request binding. The coupled backend must establish the receipt's association, durable acceptance and idempotent retry contract before the user-facing saved/retry claims are qualified.

The module is explicitly limited to the present single-campus in-memory page. No actual reload durability, campus/session-switch invalidation, historical recovery record, receipt lookup, guidance observation/proof or complete handoff is implemented or accepted here. The outer safety line was not changed or tested by this component suite. No real API, browser, screen reader, language, layout, performance or full-application claim follows.

The dependency correction is valid: the symlink reuses the installed dependencies; it is not a read-only mount or a measured whole-tree integrity boundary. This run installs nothing, uses cached Node22.23.2 and Vitest4.1.10, and places its copies/config/cache/logs in this reviewer lane. No network service, database, provider, product/canon/Git, protected/vault/parked or full-oracle action occurred.

Preserve this refusal and qualify a separately frozen cure. Reserved wording remains reserved even after technical defects are fixed.

NOT SAFE TO LAND
