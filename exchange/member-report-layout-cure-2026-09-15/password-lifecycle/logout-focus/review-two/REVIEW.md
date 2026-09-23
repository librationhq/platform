# Independent logout-focus review TWO

2026-09-15. Reviewer: delegated Codex hand `/root/member_record_client_review_two`. T0/off-cliff, fictional report-only exchange review. I authored none of this candidate. My earlier credential-predecessor review is disclosed; it is not approval of this change. I read no peer logout-focus review. All writes in this unit are confined to `logout-focus/review-two/`.

**Verdict: REFUSED for the requested logout/failure/retry focus-continuity scope.** One supported P2 remains in the explicit recovery journey. The direct Sign out fix and its truthful final status pass; this refusal does not misstate those improvements as failures. The remaining defect is inherited from the credential predecessor, not introduced by this candidate.

## P2 — Check session recovery after unconfirmed sign-out loses focus

Bound source `candidate01/inputs/web/src/MemberReport.tsx`, lines 96–97, still renders the recovery control conditionally and calls only `owner.refresh()` on deliberate activation. Once a successful context read sets ready/no-error, that focused control disappears. The newly persistent session status does not receive focus on this path.

The independent reproductions use the actual frozen MemberReport, memberReporting owner and session controller with finite fictional fetch responses:

1. Initial context returns a member. Focus and activate Sign out.
2. Logout returns HTTP 503. The candidate correctly focuses the persistent status and says sign-out was not confirmed.
3. Focus and activate the offered Check session control. The status says `Checking your session…`.
4. Complete the context read with either a valid unverified context or a valid member context.
5. Owner status becomes ready; the recovery control is detached; `document.activeElement` is `BODY`, with empty ID, in both cases.

Actual candidate observations:

```text
unverified: activeTag=BODY, activeId="", activeIsBody=true
status="Reporting without a verified member session."
member: activeTag=BODY, activeId="", activeIsBody=true
status="Signed in as Fictional review member.Reporting with your member session."
```

The asserted requirement is not a particular replacement control. The failing assertion rejects BODY as recovery of this deliberate task; it allows any meaningful connected focus target. The assertion occurs after verifying the owner is ready and the old button is disconnected. This is an actual focus-continuity failure in jsdom plus a direct source path, not a failed fixture or invented native observation. The final status is now truthful and populated, so this finding does not claim the candidate has the predecessor's empty unverified live status.

The same exact two probe cases, unchanged, fail against the captured predecessor body `1e8c2c5906cd9405faa350bf526d65cd1c86a06e8b0252a377238fa04e90c3ef`. Its active element is likewise BODY for both contexts; its unverified status is empty. That establishes inheritance. Root's preserved native observation already identifies focused-control removal on direct sign-out as a P2; this review finds the corresponding removal in the offered failure-recovery journey. It does not claim to have natively reproduced that retry path.

Recommended narrow successor: recover focus for deliberate Check session activation using the existing persistent session status, before the request, while preserving later user choices. No asynchronous success effect should unconditionally grab focus. Keep automatic/external session publications from initiating this focus behavior. No cure was implemented here.

## Exact binding and results

| Artifact | SHA-256 |
| --- | --- |
| Candidate MemberReport | `bf12fc0c92e81de9349d5d87c99d3ecdb735359d4039382917c963d1bcc7eea7` |
| REVIEW-INPUTS.json | `5b18259b36ebcddf19afe5f74165e1d8250494f77d1018cdf7ebe8476fa4ba06` |
| Maker EVIDENCE.json | `236352837b3dbec7647766d8495e4a2149b378cb7ce8d49fd57e25c6d4f0f8b3` |
| Complete implementation diff | `fc9e0ec67a4c6381578caf552e1766eb89360d8edcc8fbbea2ef4d0a57603c58` |
| Maker's unchanged 8 LogoutFocus tests | `3c311cec8007f139b4f3ae75c3951f048c931c2273a4ea2153ae09538b9f09bc` |
| Independent LogoutFocusReviewTwo.test.tsx | `76098b472d4df37549847da75306ccd6444cb267abf5092a21fa1d217f75f013` |
| Independent finite run.py | `2fcf53b7ed44c23ce130096caf77ff3c3a4e9ce44335fc6b6bb8151a973a43c4` |
| Candidate review RESULTS.json | `3c93e30c695b1153d22a6c934afb5783f8dc563fd3b6cc9379f63741d416eac6` |
| Candidate review vitest.json | `239ddbc211cf09c5998e9c6898fcc83951d13117db3719f44b82130d0f5f42a6` |
| Predecessor comparison RESULTS.json | `6a5ebd2b95d4292dd57ee7a3543ca75e3bb9b3ab9ca3bdcb1ab2155c4e5abb4b` |
| Predecessor comparison vitest.json | `14e8b0364b93d245b17cd37e5d16b1730193adbcd93e7acfe78e0c5ac07b8f99` |

Candidate review: **94/96 pass, two fail, zero skipped; TypeScript exit 0**. All 89 maker-captured tests pass unchanged. Of seven additional independent cases, five pass and the two Check session focus cases fail.

Predecessor comparison: **the two selected tests both fail; TypeScript exit 0**. The other five independent cases are intentionally skipped by an exact test-name filter. The original 89 are not selected in this narrow predecessor comparison. Its report's seven total/five pending is filter accounting, not a seven-case execution or a new claim about the full predecessor suite.

Both runs preserve exact input captures and actual failures. Each binds 57 finite source/evidence/dependency/reviewer files and 27 runtime inputs; no bound bytes changed. Every child completed and was reaped within its 55-second bound, no timeout or runner error. No test fixture, assertion or original test was changed to obtain these results.

The maker's historical artifacts were independently hash-checked and their counts read: baseline01 has 82 pass/seven fail; candidate01 has 89 pass/zero fail. The candidate run independently reproduces its full 89 passes. The original direct sign-out P2 in `exchange/member-layout-native-rehearsal-2026-09-15/NATIVE-OBSERVATIONS.md` remains preserved history.

## Passing behavior and design assessment

- Deliberate Sign out transfers focus synchronously to the persistent named session status before owner state removes the button. Its `tabIndex=-1` supports programmatic focus without inserting a new regular tab stop. The previous reporting-context paragraph is moved into that status, not duplicated or rewritten into a stronger claim.
- Pending, unconfirmed failure, successful unverified context, observed member context after a confirmed logout response, and failed post-logout context reads remain distinct. There is no inference that a logout response proves final unverified context, server revocation or safety. Private response detail is not displayed.
- A deliberate second Sign out after an unconfirmed first attempt passes the independent probe, preserves the same persistent status, and does not restore the report discarded at the authority boundary.
- Later selected controls retain focus on both success and failure. The independent Check session test with a later chosen external control also passes; a successor must preserve that behavior while curing the no-later-choice case.
- Superseded post-logout context cannot replace a later observed context. External logout publications do not themselves initiate focus transfer. Departure during a pending logout leaves no late focus transfer to the detached status and no new context request while the owner is paused.
- The implementation diff leaves session ownership/transport, credential-lifetime clearing, report editing-position logic, native sign-in disclosure, ReportPage, CSS and dependencies unchanged. The 81 inherited lifecycle/layout/credential tests and the eight maker logout tests all remain green in this candidate run. No unrelated mutation is proposed by this review.

## Scope and limits

I read root's complete native observations first, then the complete packet README/diff/evidence/manifest, candidate MemberReport and new tests, full finite runner/configs and the necessary frozen owner/session and predecessor focus/credential/style sources. The copied test list is fixed and finite. Runtime uses cached Node, TypeScript and Vitest with `--configLoader runner`, one worker, disabled environment-file discovery, a review-owned cache/TMPDIR and a fixed environment that does not repurpose HOME. No API, DB, service, browser, Docker, installation, network, product/canon, Git/index/ref/remote, vault, protected, secret, sealed/founder, parked, scanner, oracle, account or spend action occurred.

This is source and fictional jsdom evidence, not actual authentication, native keyboard, focus-ring visibility, screen-reader announcement, responsive/visual or full accessibility qualification. Moving content into a polite atomic live region is observable DOM semantics, not proof that every assistive technology announces it as intended. Native requalification remains necessary after an independently reviewed successor. No landing, wording ratification, full platform or full member-flow acceptance is granted.

Stop: this independent review is complete with the refusal and failing probes preserved. No cure or further action is armed; no owned child remains running.

REFUSED — BOUNDED LOGOUT/FAILURE/RETRY FOCUS REVIEW
