# Independent second review — credential-lifetime successor

**APPROVED for this exact bounded exchange successor.** This new verdict disposes my two credential-lifecycle findings for the reviewed source; it does not rewrite the refused candidate05 report. I built none of the successor implementation and did not read the other successor review before forming this verdict.

Review binding: `REVIEW-INPUTS.json` SHA-256 `e6431d529482e6668d96c0e1e29b823f0408fdb9deded935288aec46043eda64`. MemberReport source: `1e8c2c5906cd9405faa350bf526d65cd1c86a06e8b0252a377238fa04e90c3ef`. I read the complete candidate, its implementation diff, eight new credential tests, frozen evidence, runner and configurations. The only baseline-to-successor source change is the six-line layout effect. No remaining supported defect in that change was found by this review.

The effect binds the entered password to the current owner and its published snapshot. Context refresh, pause, authentication action, closure and owner replacement cause clearing; local typing and independent report-state changes retain the current snapshot and do not repeatedly erase the password. React layout-effect clearing occurs before the resulting screen is painted; this statement does not claim that JavaScript string bytes are securely overwritten or that an already authorized login request is recalled. Existing form-submit capture still passes the freshly entered password to the explicit login action before clearing the UI value. Controllers, report focus/selection rules, disclosure closing behavior and other layout bytes remain unchanged.

## Disposition of the preserved refusal

The prior report at `../../review-two/REVIEW.md`, SHA-256 `3a0e3002d91861831f4f303f203569aa5f7185f4eccb1d8216247611c4dd05e3`, refused candidate05 for inherited P2 credential retention. Both exact reviewer probes survive unchanged and now pass:

1. A recognized-member context can remove the credential form and a later anonymous context can recreate it without restoring the old password. The successor clears at snapshot changes, including transitions batched before intermediate UI commits.
2. Sign-out recovery clears the password while its request is pending. In this passing rerun, the same test proceeds past the formerly failing captured-value assertion and also executes its completed-logout empty-value assertion. The maker additionally supplied a separate completed-logout test, which passes. The old failing test still establishes only the pending observation, as the preserved refusal accurately records.

These dispositions are bounded to this implementation and fictional frontend evidence. They are not a native-browser, credential-store, memory-erasure or real authentication qualification.

## Independent execution

**85 distinct tests passed, 0 failed, 0 skipped; TypeScript exit 0.** This consists of the frozen 81 tests unchanged—68 layout/session/report tests, my previous five probes and eight maker credential cases—plus four new independent probes:

- Rapid pause and refresh clears credentials while retaining the same-scope report owner and draft.
- Revalidation clears entered credentials while preserving deliberately chosen password-field focus, including fresh typing during the pending check.
- Explicit login sends exactly the newly entered credential once, even though the displayed value is cleared immediately.
- An independent report preparation failure does not erase stable-view credential typing or steal chosen password focus.

The reviewer-owned runner copied exact frozen inputs, used cached Node 22.23.2, TypeScript and Vitest with explicit `--configLoader runner`, one worker and named test files. Each child had a 60-second bound and both exited/reaped normally. All frozen source bindings and all nine finite dependency witnesses matched before and after execution. The test log contained no matched warning/error/unhandled-event markers in the finite check performed; this is not a native clean-console claim.

`RESULTS.json` SHA-256: `ca4eadd18f6429239109d5e5981e70f0dc6e8716ea4f2ca7ded1d4e737b721fa`.

`CredentialReviewTwo.test.tsx` SHA-256: `0518aace38f83ebc61ade06594d6e66e99654963fd205581a59313d46403211e`.

`run.py` SHA-256: `b6d190230208339fd24074ef1142587fb245695bc53f5cec5f3c52ed7335ef8c`.

I separately checked the maker's named artifact hashes and parsed the actual Vitest files: baseline01 records 72/81 passing, nine failing; candidate01 records 81/81 passing. Both report unchanged runtime inputs/dependencies. The two input maps differ only at MemberReport. Those maker runs are inspected evidence, not extra independent executions or additional distinct test coverage.

## Remaining limits and stop

All fetch behavior was fictional and stubbed. No API, database, native browser, server, build, install, network, Git, canon, parked-package, protected-source or full-oracle action occurred in this review. No native selected-text restoration, keyboard/assistive-technology disclosure qualification, rendered responsive result, full accessibility, real cookie acceptance, production-router integration or landing verdict is established. Root's native recheck and all applicable reserved enactments remain separate.

A future owner implementation that publishes new snapshots for unrelated routine edits would clear credentials more often; that is a usability concern to test if the publisher contract changes. This review observed the current stable-snapshot typing behavior and does not prescribe a second session authority or additional mechanism.

Explicit stop: independent review complete. No further delegated action is armed. Root may use this approval for the exact successor and preserve the old refusal as historical evidence.
