# Independent second review — report-first layout candidate05

**REFUSED for the composed candidate05 surface pending credential-lifecycle cleanup.** Two new probes expose the same inherited password-retention defect across different authentication boundaries. This review does not allege that the disclosure/layout change introduced it. I built none of candidate05 and did not read reviewer ONE before forming this verdict.

Basis: `REVIEW-INPUTS.json` SHA-256 `700234caff76bce2e3d83bb408099e7e9eb4e302e0f4c4bdabf79be85699bc3d`; MemberReport `735374deb687b55d03158f7f4d584401b502d276a7c03bc89d43e87be730ab45`; ReportPage `901cb8770fd26217f00f9674e77f8a8949e0f468282ecdb64d3d36ab12b43e94`; tokens `ef1be068b640c29e8d7cb037ea744ba35ee47cebc4ccbe7ff628da2e7177fc52`. I read the complete components, styles, rehearsal entry, controller, implementation diff, disclosure test setup changes and preserved focus tests. All frozen bindings and nine finite dependency witnesses remained unchanged.

## P2 — password state survives identity transitions outside disclosure closing

`MemberReport` owns the password above the conditional credential form. It clears that state on form submission and native disclosure closing, but not when verified context removes the form or when the user chooses sign-out recovery.

1. Start in a verified anonymous context, open credentials and type a fictional password. A fresh context recognizes a member, removing the complete credential subtree. A later context returns to anonymous; reopening the recreated disclosure restores the old password from host state. The probe expected an empty password and actually received `fictional-private-password`.
2. Begin with an invalid-session response, open credentials, type a fictional password and choose the available **Sign out** recovery control. The password remains in the disabled field while logout is pending. The probe captures that immediate value, completes the fictional logout and subsequent context read, then fails the captured-value assertion. The later empty-value assertion is present but not reached after the first failure; this run must not be described as independently asserting both moments.

These are unnecessary secret retention across an authenticated-context boundary and an explicit clearing action. The tests establish retained fictional bytes in the component; they do not establish external disclosure, a real credential compromise or an unauthorized network request. Clear credential state at the relevant identity/action boundaries while preserving ordinary report ownership and deliberate focus choices. Root should decide and implement the narrow cure; this reviewer has changed no candidate code.

Both probes also fail on the original pre-layout MemberReport `d12da15baf199cbe9a81d737768fb8a1e9b7721ecac7090ac54c8babcd4ee67b`. The predecessor run selects only those two probes and adapts their setup to the original always-open credential form. It does not count the original suite as rerun. The finding is inherited and remains material to the composed surface.

## Evidence and passing boundaries

Final corrected reviewer instrument: **TypeScript exit 0; 71/73 tests passed, 2 failed, 0 skipped.** All 68 frozen candidate tests passed unchanged. Three further reviewer probes passed: a deliberately focused sign-in summary remains focused through same-scope verification of an existing preparation failure; jsdom computed styles distinguish 18px checkbox geometry from full-width text fields and retain the grouped label's 44px minimum height; StrictMode disclosure closing/reopening preserves the exact report owner and makes no authentication request.

The predecessor check independently ran **0/2 passing, 2 failing**, with TypeScript exit 0 and the same retained-password failure values. Both named check children were reaped in every run. Commands use only cached Node/TypeScript/Vitest, explicit `--configLoader runner`, one worker, finite named sources and a 60-second per-child bound. No installs, browser, API, database, HTTP server, product/canon, Git, parked package or protected-source work occurred.

Exact final probes: `ReviewerLayoutFinal.test.tsx`, SHA-256 `775da46c9274c8e433688a6e482f00bbe7f712439713d582f988eff09e56e9f0`.

Credential-only predecessor probes: `ReviewerPasswordsPredecessor.test.tsx`, SHA-256 `9b46b8b3e372dc6d9b7fe9a981ccf2bbe41f315e8fce75fab0e1f3f07befef31`.

`final-instrument/RESULTS.json`: `70e0889774dd6ce8758a621e8646a483a3023031cac4c9de4635477da025d022`.

`predecessor/RESULTS.json`: `10f11305d4e0da524f5688dd964613acba9cdc2ca902591db4fb7e3aa3a7cf3c`.

Source inspection supports the intended structural correction: one persistent main/heading, no CSS order rearrangement, native details and checkbox semantics, grouped clickable checkbox label, and sign-in controls outside the report-only focus region. Session errors and clearing warnings remain available outside a collapsed credential form when their actions apply. Old preparation failure is not treated as a fresh focus event. Existing controller bytes and focus logic are retained. Header/report widths and control-edge token are coherent by source inspection; this is not a native layout or complete contrast finding.

## Reviewer instrument corrections and limits

The first run preserved under `review-two/` had 70/73 passes and three failures: the two real password failures plus my CSS-loading error. Its TypeScript exit 2 came from my new Node `fs` import lacking declarations, and its CSS probe received a transformed non-file URL. `corrected-instrument/` replaced only that CSS-loading mechanism with a string generated from the exact frozen CSS; TypeScript then passed, but my expected literal `1.125rem` was wrong because this jsdom computes it to `18px`. `final-instrument/` corrects that expected computed value. The earlier instruments/results remain intact. Neither CSS instrument failure is charged to candidate05; neither credential probe's assertion or triggering sequence changed between these three runs.

jsdom does not establish native details tab-order exclusion, pointer/keyboard activation fidelity, visual layout, responsive reflow, selected-text return, assistive-technology behavior or comprehensive accessibility. No browser/AT, native cookie, real identity, full product router, hosting, full oracle or landing acceptance is claimed. Root's native recheck and separate reserved enactments remain necessary after the credential cure is independently reviewed.

Explicit stop: this review is complete. Candidate05 remains refused; no cure or subsequent runtime is armed by this delegated reviewer. A later reviewed successor must retain this refusal and answer it with new evidence.
