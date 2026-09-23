# v5 independent reviewer one — SAFE within the stated boundary

2026-09-15. T0, off-cliff, report-only. I authored none of the selected source and read no sibling reviewer-two conclusions. This is an ordinary prospective frontend review, not the later comprehensive adversarial pass, a full oracle, enactment, or permission to land.

**Verdict: SAFE for this bounded candidate. No actionable source defect found.** The source review and executed probes support the requested code-point limit, recoverable validation draft, immutable retry identity, and receipt uncertainty behavior.

## Bound inputs

Verified before execution and again afterward; [frozen-inputs.json](frozen-inputs.json) carries every exact source, parent, contract, and D10 input hash.

- v5 manifest: `46eddc7d2c7c895c32369ee8c9f3803d85911180e7a21feeb36791adb28f6f54`.
- v5 input-recovery.patch: `3b04ed33a4b03a7f263006284c2b945ebfc2232ee65b8875dbe141ea66eb14c8`.
- v4 parent manifest: `094ac728a162c1b9a3250914a2cdc75bc7855fd187d93d1da860876313821d05`.
- ReportPage.tsx: `c29c0c18ebcf5d5ac4b75b0c9e379d897328615e4b77f56cbe4f5a9cc6368e16`.
- reportSubmission.ts: `bf208f1540623e951ae0a5bbfe039da7b6ce640ec596be42e5bd5a3140e948d0`.
- ReportPage.test.tsx: `f79d5a0e1b36e2d2281e2334159a000dbac1ec43cd7f119a003407b79888a371`.

Python SHA-256 comparisons passed for all three parent/candidate pairs. Reconstructed unified diff equals the supplied patch exactly. The complete v4 test file is an unchanged byte prefix of v5: 18 existing test declarations plus seven appended declarations equals 25 ordinary tests. Prior v4 approvals are not used as v5 approval.

## Findings and semantic judgment

`reportTextTooLong` counts JavaScript string-iterator code points and stops after 20,000. The textarea has no `maxlength`. Oversize text stays editable and unmodified, with linked `aria-describedby` feedback and `aria-invalid`; both the button and submission function reject it before identity allocation or transport. Supplementary characters and combining sequences receive the requested code-point treatment, not grapheme counting or a UTF-16 ceiling. Selected private-use and newly assigned examples remain byte-preserved. No Cn/Co predicate or backend policy is introduced.

HTTP 422 records a validation observation while retaining `uncertain`, the frozen request, and the statement that receipt may already have occurred. Subsequent retry, timeout, and malformed success paths reuse that body and ID. Only the existing explicit separate-report action unlocks the draft; after a validation response it preserves text and the affirmative choice, clears the old request, and carries the earlier-unconfirmed warning. The next deliberate send allocates the next ID. Successful strict receipt decoding clears retry data; malformed fields and HTTP 422 carrying a receipt-shaped body do not. Old late responses cannot alter the newer accepted receipt or new draft in the exercised paths.

I approve the **prospective routine classification and truthfulness** of both new exact fragments, bound to the full ReportPage.tsx hash above and separately hashed in [wording-classification.json](wording-classification.json):

1. “The report is too long. Shorten it before sending.” This truthfully explains the existing input limit and an available recovery action. It changes no threshold or calibrated meaning.
2. “The server could not validate this submission. Starting a separate report keeps this text so you can edit it.” This describes the observed 422 validation response and the explicit draft-copy action. The neighboring unconfirmed-receipt and possible-duplicate statements prevent a claim of prior nonacceptance. “Keeps” describes current in-memory editing behavior, with the existing reload/tab-close limit still displayed; it is not a new retention or privacy guarantee.

These fragments fit D10's routine validation, retry, implementation-limit and accessibility bounds. They add no safety instruction, outward notice, approval consequence, legal assurance, recipient authority, or privacy policy. Existing affirmative/emergency wording remains governed by its founder selections and reserved enactment; this review supplies no new authority for it. ENTRY clauses 1, 2, 6, 8 and 10 remain the authoritative acceptance frame, including the separations between request, receipt, admission, guidance, contact and human responsibility. Their actual backend paths were not exercised.

## Executed evidence

The specified cached Node v22.23.2 binary, existing web/node_modules, reviewer-local Vitest config with `--configLoader runner`, and jsdom were used. Every capture retains its exact command and exit status.

- [ordinary01.txt](ordinary01.txt): **25/25 passed**, consisting of 18 unchanged tests and seven v5 additions.
- [independent01.txt](independent01.txt): **7/7 independently authored tests passed**. These cover code-point/category preservation, DOM and submit bypass, repeated validation/timeout retry identity, receipt-shaped 422 and fresh intent, malformed receipt recovery, abandoned late response isolation, and exact deadline-handle cleanup.
- [types01.txt](types01.txt): selected source/tests TypeScript `--noEmit`, **exit 0**.

Total executed Vitest declarations: **32 = 25 ordinary + 7 independent**. Internal fixture loops are not additional test counts. No test failed and no harness correction was needed. Timer cleanup was checked against the actual returned 30-second timeout handle, not inferred from a global React scheduler timer count.

## Limits, disclosure and stop

All transport was supplied in-memory test doubles. No actual HTTP, database, provider, browser/assistive-technology session, product integration, production build, full oracle or backend character policy was qualified. No installation/download, real data, protected-package read, source/canon edit, or landing was performed. The maker's earlier baseline result was not independently rerun here.

Orientation error: I invoked `python3 tools/session.py status` because START_HERE required it, before recognizing its internal Git/network behavior. It attempted `git fetch origin`; the reported failure was inability to open the worktree `FETCH_HEAD` due to sandbox permission. Its gh result was UNKNOWN. This was outside the task's intended finite local-only orientation; I disclosed it to the parent, did not retry or escalate, and do not treat the instrument's remote-state output as evidence. Subsequent work used direct permitted reads and cached tests only.

All selected inputs remained unchanged. [final-verification.json](final-verification.json) records successful final hash checks, all three child process exit codes, and removal of this review's cache and node_modules symlink. Captures and probes are retained; no owned process remains. Re-running requires recreating the reviewer-local symlink to the existing cached web/node_modules, as done by the captured setup in this session; no dependency install is needed.

**Explicit stop:** reviewer-one work is complete. Return this bounded verdict to the parent for ordinary adjudication. No follow-up action or automation is armed by this reviewer.
