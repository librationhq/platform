# Reviewer two — v5 ordinary source verification

2026-09-15. **SAFE**, limited to the frozen prospective client source and ordinary checks below. No blocking source finding. This is not landing permission, wording enactment, a backend/integration qualification, or the later comprehensive adversarial pass.

I made none of the selected source. I read no reviewer-one conclusions. Role: delegated, report-only; T0, off-cliff. Only this `v5/reviewer-two/` directory was written deliberately. No canon, selected candidate, parent source, Git state, protected/parked package or vault edit was made. The denied startup fetch attempt is disclosed below rather than erased from that account. Model/effort are inherited; this environment supplies no independent served-model attestation.

The applicable semantic basis is `exchange/intake-decision-preparation-2026-09-14/ENTRY-CONTRACT-CANDIDATE.md`, clauses 1, 2, 6, 8 and 10, with the parent brief's explicit statement that subsequent founder choices govern despite its historical candidate banner. D10's delegated wording boundary was used for classification, not ratified by this review. The earlier v4 approval does not cover these new bytes.

## Binding

The complete patch reconstructs byte-for-byte with Python `difflib.unified_diff` from the three frozen v4 parents and v5 candidates. All six source hashes match their bindings before/after testing. The v5 test file begins with the complete v4 test bytes unchanged: 18 existing `it` declarations followed by 7 new declarations, 25 ordinary tests in total. `binding.json` records the independent check.

| Artifact | SHA-256 |
|---|---|
| v5 source manifest | `46eddc7d2c7c895c32369ee8c9f3803d85911180e7a21feeb36791adb28f6f54` |
| v4 parent manifest | `094ac728a162c1b9a3250914a2cdc75bc7855fd187d93d1da860876313821d05` |
| v5 input-recovery.patch | `3b04ed33a4b03a7f263006284c2b945ebfc2232ee65b8875dbe141ea66eb14c8` |
| v5 ReportPage.tsx | `c29c0c18ebcf5d5ac4b75b0c9e379d897328615e4b77f56cbe4f5a9cc6368e16` |
| v5 reportSubmission.ts | `bf208f1540623e951ae0a5bbfe039da7b6ce640ec596be42e5bd5a3140e948d0` |
| v5 ReportPage.test.tsx | `f79d5a0e1b36e2d2281e2334159a000dbac1ec43cd7f119a003407b79888a371` |

## Source conclusions

- `reportTextTooLong` uses string iteration to count code points and returns above 20,000. `ReportPage` removes the native UTF-16 `maxLength`, retains the complete overlimit editing value, disables submission, sets `aria-invalid`, and associates the visible feedback using `aria-describedby`. Correcting the input removes that association and feedback. This check is applied in `send` as well as the UI, before identity allocation or transport. It does not count graphemes or claim broader Unicode validity.
- The v4 narrow whitespace policy is unchanged: only an affirmative request with `!text.trim()` sends an empty narrative; visible content is not trimmed or normalized. Cn, Co, zero-width format content and decomposed visible text are preserved in the independently tested specimens. No Cn/Co blanking or broader normalization appears in the patch.
- A recognized 422 records a validation problem while leaving phase `uncertain`, the frozen request object, original editing text and affirmative act intact. A retry reuses exactly the same serialized request and identity. A later network error, timeout or malformed success does not erase known validation history. Neither the request state nor the displayed copy says an earlier attempt was never accepted.
- Explicit `startAnother` after recognized validation retains the original editing text, including whitespace that was represented by an empty submitted payload, and retains the affirmative checkbox. It marks the old uncertainty, clears the old request/receipt and validation flag, and performs neither ID allocation nor a send. Only a later deliberate submit allocates a new identity. Ordinary unknown failure retains the prior empty-separate-draft behavior.
- A timeout aborts its controller and settles the attempt. Late outcomes from that settled attempt cannot overwrite a newer in-flight request, accepted receipt or separate corrected draft. Known validation survives a later retry timeout. The independent timer probe attributed and checked clearing of the three submission deadline handles rather than assuming a global timer count represents only this component.
- `readReceipt` is unchanged by the exact patch. Valid receipt generation, UUIDs, admission/disposition consistency, primitive admission state, boolean redirect, optional request-ID match and admitted/queued card/report shape remain checked. A malformed or mismatched success retains uncertainty and retry identity; a valid receipt clears validation state.
- Remount during an attempted submission or after validation keeps the same in-memory store. Focus reaches the status when appropriate and returns to the report field after explicit separation; a settling 422 does not steal focus from an outside control. The form remains associated with the status. These are jsdom/DOM observations, not screen-reader or native-browser qualification.
- Entry distinctions remain intact: the client submits the affirmative fact but no operator/dispatch authority; queue receipt is distinct from admission; neither receipt nor guidance claims human acceptance. The change adds no guidance-render attestation, contact callback or backend input-generation change. Existing downstream provenance/durability/overflow/cutover requirements remain outside this client proof.

## Exact added product copy classification

| Added text | D10 classification and reason |
|---|---|
| “The report is too long. Shorten it before sending.” | Routine input validation and correction feedback. No safety/outward instruction, legal/privacy assurance, approval consequence or policy meaning is added. Eligible for delegated reviewed feature work. |
| “The server could not validate this submission. Starting a separate report keeps this text so you can edit it.” | Routine validation and draft-recovery feedback describing the 422 branch and explicit correction action. The adjacent unchanged uncertainty language remains visible; this does not assert nonacceptance of an earlier attempt. Eligible for delegated reviewed feature work. |

There are exactly two added product-copy strings in this diff. Existing affirmative/emergency guidance and other reserved wording were not newly approved or enacted by this review. The exact new strings are classified under the supplied boundary; this report supplies no founder authorship or reserved authority.

## Actual verification

Copied inputs and reviewer-local configurations/caches were used with existing `web/node_modules`; no install/download occurred. Executable: `/private/tmp/libration-node22-20260914-eydpgbgg/node-v22.23.2-darwin-arm64/bin/node`. Vitest printed `v4.1.10`. Both runs explicitly used `--configLoader runner` and one worker. TypeScript used the frozen candidate's strict no-emit project configuration.

| Run | Result | Evidence |
|---|---|---|
| Ordinary candidate tests | 25 passed, 0 failed, 0 pending in 1 file; exit 0 | `ordinary.log`, `ordinary-tests.json`, `ordinary-results.json` |
| Candidate TypeScript | exit 0 | `types.log`, `ordinary-results.json` |
| Independent reviewer probes | 8 passed, 0 failed, 0 pending in 1 file; exit 0 | `independent.log`, `independent-tests.json`, `independent-results.json` |

Counts are Vitest test declarations/results, not assertions, specimen rows or browser flows. The ordinary 25 and independent 8 are separate populations. No failing source test was repaired, skipped or rerun to change its result; no source or test fix was required. The three candidate files and all frozen reviewer inputs were rehashed unchanged after both runs. I did not rerun a v4 red baseline; the exact parent/patch/prefix checks and fresh v5 runs are the independent evidence here.

The eight independent tests cover: (1) code-point versus UTF-16/grapheme boundaries, (2) Cn/Co/format/decomposed content preservation, (3) overlimit affirmative remount with no native cap and correct error association, (4) unmounted 422 with original raw-whitespace recovery, (5) known 422 followed by retry timeout and late success against a separate corrected draft, (6) late old 422 against a distinct in-flight request, (7) malformed receipt retries preserving validation history until valid acceptance, and (8) external-focus restraint and status association.

Result summary SHA-256: `af612414710f17e2e169eec16bba017064525d7b0257db7d0208672370a7d762` for `verification-summary.json`. It binds the evidence hashes, source stability and measured counts. Independent test source SHA-256: `f3500f65811824f4b1bc33008da653773742a00aa4c4c8ab5542b41dc1394f87`. Full command lines and timings are in the respective results JSON files.

## Limits and operational disclosures

No real HTTP request, API import, browser session, application server, database, provider, deployment, send or purchase was used. The fetch transports and receipts are synthetic. This does not establish real API acceptance, database durability, staffing, dispatch, privacy/legal guarantees, browser/assistive-technology compatibility, all-language behavior, reload recovery, cross-tab continuity or completed R3 integration. Late responses after the settled deadline remain ignored rather than becoming fresh validation evidence; the direct 422 recovery behavior is verified for the active attempt.

The initial required `START_HERE.md` orientation command `python3 tools/session.py status` returned exit 0 but implicitly attempted `git fetch origin`, which failed exit 255 before opening `FETCH_HEAD`: `Operation not permitted`. It also reported unauthenticated `gh` state. The stricter local-only brief should have prevented that startup fetch attempt. I disclosed it immediately to the parent, received an instruction not to repeat/escalate, and did neither. No successful fetch or intentional Git mutation is claimed. Startup tools therefore are not described as side-effect-free.

The brief's root-level `input-recovery.patch` path was absent; the actual `v5/input-recovery.patch` was subsequently found and verified against the exact expected hash. This was a path lookup failure, not a source change. A final `ps -axo pid=,comm=,args=` census was denied with `PermissionError: [Errno 1] Operation not permitted: 'ps'`; no retry or escalation was made. `operational-disclosures.json` preserves these outcomes separately from test results.

All three finite check subprocesses returned exit 0. No background product or service runtime was started or intentionally left by this review. A systemwide process census is unavailable, so this is not a zero-process claim about other agents or services.

Orientation pins, pasted from command output:

```text
CARD_SHA256 = "e6859954cfd6defc38cb2a1768b70a55060fa63f6e8075175727b415ed23923a"
19c6fc0a82a088af9187140b6eb7cd487ab3a40eaf833ab08d9e736ec1838ac0  1_Vision.md
```

Explicit stop: this bounded review is complete. The parent may use these results for ordinary client verification; any broader acceptance, reserved wording enactment and eventual landing remain their separately governed work.
