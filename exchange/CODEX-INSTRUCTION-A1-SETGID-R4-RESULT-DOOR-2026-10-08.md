# Independent GID r4 failed-result and diagnostic door — 2026-10-08

## Disposition

**Witnessed fixture setup failure before native launch; diagnostic observations accepted within their narrow scope. No product/refusal or successful collection credit.** Root operated the once-only primary; this checker authored neither source nor operation. T2, effect cliff off, report-only. Accepted r12 source and exact-command findings are reused without a new source audit.

The actual selected SETGID method starts and stops with one failure, no pass event, no errors/skips and testsRun 1. At r12:1169 its unchanged prerequisite assertion expects 02600 (1408) and observes 0600 (384). This occurs before raw_recipe_run. Native launch/capture/refusal arrays are empty; the zero-child retired flag does not establish that a native child existed. Actual parent bc29d0 returns outer exit 2 with no live session.

## Exact observed boundary and inference

All three actual special-fixture rows are complete and record mode 0600:

| Phase | Actual method | Result |
| --- | --- | --- |
| Before fchmod, after the existing flush | fstat | 0600 |
| Immediately after the existing fchmod returns | fstat | 0600 |
| After successful stream-context close | lstat | 0600 |

The first two rows use the same actual descriptor. Device/inode/owner/group/link-count/size match across all three, establishing the recorded same-object join. The post-close row's complete metadata equals the final .gitignore destination observation. Raw descriptor, owner/group and identity values remain private.

**The bit is already absent at the first returned post-fchmod fstat. This is not evidence of a loss occurring only after stream close.** It does not prove whether the bit never became visible or changed before that fstat; it does not identify an OS cause, account/process-group membership or portable semantics. No group query, corrective ownership/mode action or runtime repair is prescribed or accepted here.

The separately recorded coherent reference returns 0 under INERT_TEST_ONLY authority. That preliminary reference is not a SETGID product run. No actual native operation/effect receipt exists for this failed method.

## Complete actual custody

The complete RESULT, stdout/stderr, qualification, execution custody and post-parent records were read. Captured hex bodies were decoded and hashed against their pins. Original private preparation custody is the already checked 10116-byte record, SHA-256 `41f64da1c0899bd34dac3ece512e3f40be72a6f081e1bfafd104215bd9d49299`; execution custody joins it exactly.

Actual fresh preflight fc16d9 and full launch request equal the saved proposal/request. Saved command joins the actual launch and RESULT pin: 1025 bytes/`e0b09297bc3857b8046f26b678c7d75bf2f5b1d45cac7385af86ea51e16aa8bc`. Saved request joins qualification: 1690 bytes/`dd85a9ea15f4870bd1a5c0df11cbab131863dd71e38f0b56b7f5772134f9a4eb`. Complete execution custody retains the actual result and diagnostic read request/returns as well as the actual parent exit-2 receipt.

| Private actual object | Bytes | SHA-256 |
| --- | ---: | --- |
| RESULT | 1527001 | `125c29af033d9b4ca43fca01f297ea7d470033ff744f9284f42660689e2384f7` |
| stdout | 413 | `aacfa697396aa31cf44a2be2aee31afc44e32ad5702e02e93dcebcd95c5f5dea` |
| stderr | 1316 | `91079d4eb8ad4f6e01c2ec64ae53f0a3e90de0901ba57e38579b15372283ffc1` |
| QUALIFICATION | 2317 | `ed0a5249cc360669a6a75bdf504494cce9637d36707a92431d67535735f94452` |
| EXECUTION-CUSTODY | 21361 | `bce149abf995851504746b9b31a781e1008e5c27f723338b7c5ee6d484932ca2` |
| POST-PARENT | 22753 | `cf0e9c9d215b28b79dfb5c729440b52e097007e3753b64d3235164a1479ba86b` |

All named current artifacts are owned regular single-link 0600 files. Full stdout records COLLECTION_INCOMPLETE_HELD and joins the complete RESULT digest, successful write/close, parent fsync and full readback. Full stderr confirms the exact prerequisite failure. These are actual saved records, not reconstructed results; no native process interval or crash-durability guarantee is inferred.

## Current retained originals and stop

POST-PARENT's two complete populations equal RESULT's populations. Independent current inert checks match all 61 originals: 21 directories and 40 regular files, split into populations of 33 and 28. Registered device/inode/type/mode/owner/link-count/size, every file body, every immediate directory child set and the exact fixture-root names match. No symlinks are present. All 33 nominated source/runtime inputs also match complete body digests and registered metadata, including exact mtime/ctime. Named restoration and constructor binding/wrapper restoration are recorded.

Collection readiness, complete and full_cycle_complete remain false; status stays COLLECTION_CANDIDATE_HELD. Cleanup is not attempted, declared cleanup effects are empty and physical originals remain held after normal parent return. This failed collection is cleanup-ineligible. Its diagnostic completeness changes none of those immutable facts.

No failed fixture was mutated, no native temporary storage or other capsule was inspected, and no runtime, group query, cleanup, source repair, C/Git action or publication occurred. Old failures and successful observations retain their original source-bound scopes. No wider cohort, A1, product, platform, amendment or main acceptance follows.

**Finite stop:** failure and the first recorded post-fchmod absence are independently verified. Cause and any future repair remain unresolved; originals and complete private custody remain retained.
