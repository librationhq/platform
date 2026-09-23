# Count correction to the frozen client-v2 report

15 September 2026. This append-only correction applies to `REPORT.md`, SHA `93416e406272648828b3f4396573385e1f500774cb9efd49e2587b07f65aff32`. That report, its captures and its verdict remain unchanged.

The reported **22 passing tests in three suites** is correct. My prose breakdown of “eight cases in seven new independent scenarios” is wrong. The actual breakdown is:

| Selected file | Declared scenarios | Expanded cases |
|---|---:|---:|
| `web/src/console/ReviewerTwo.test.tsx` | 5 | 5 |
| `web/src/console/SuccessorProbe.test.tsx` | 6 | 7 |
| `web/src/console/QuarantineGeneration.test.tsx` | 8 | 10 |
| Total | 19 | **22** |

`SuccessorProbe.test.tsx` contains five ordinary `it` cases and one `it.each([409,200])`, totaling seven cases. The maintained generation suite contains six ordinary `it` cases and two two-item parameterized cases, totaling ten. I verified these exact declarations against the preserved selected config and `candidate-selected.txt`; no tests were rerun to correct the arithmetic. The separate `RecordedReasonTruth.test.tsx` failure remains additional to these 22 passes.

Exact failing probe path:
`/Users/deepankerseth/.codex/worktrees/c380/Libration AI Platform/exchange/quarantine-review-binding-2026-09-15/client-v2/reviewer-two/web/src/console/RecordedReasonTruth.test.tsx`

Probe SHA-256: `2187bba95e0a3a9349c26844180924667bc94c7e456e103770b99bf2ca3ed2c8`.
