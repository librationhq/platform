# Independent focus successor03 review

Reviewer: `/root/member_binding_review_one`, nonauthor of the product cure. T0, off-cliff, exchange-only. Original candidate captures and previous refusal records are preserved.

No unresolved finding in the bounded successor03 delta. The change suppresses focus movement when `ReportPage` mounts or replays effects already in `preparation_failed`, while retaining status focus on an actual phase transition into a new preparation failure. This resolves the return case in which a person selected a temporary session control, that control disappeared after verification, and the old failure incorrectly took focus from the body.

## Exact scope and observations

The manifest is `REVIEW-INPUTS-v3.json`, SHA-256 `a98d5f02981560af3e0ec05d18d7e34a41c3d454ebbb33d9f57c1ec542823bd4`. All 18 entries were independently hash-verified before and after the run. The 17 frozen web inputs were copied into this review's own fixture, with the two existing StrictMode probes copied unchanged as one additional file. All 18 local inputs stayed unchanged.

Compared with the prior manifest's shared web files, only `ReportPage.tsx` changed. `MemberReport.tsx` retains exact-submission and exact-editable-phase restoration, coordinate-only capture before hiding, action/identity discard, and restoration only when no other element owns focus. It holds neither the detached textarea nor a duplicate narrative. Receipt-phase transitions cannot use an obsolete editable position.

I read the new regression source and the successor delta; I did not read a peer review report. Root's preserved baseline03 evidence contains 60 passes and one failure out of 61: the temporary session-control return expected BODY but received the old status node. Root's candidate03 evidence contains 61 passes. These are inspected root artifacts, not an independently rerun baseline.

My own independent run executed **63 tests: 61 unchanged frozen cases plus two unchanged reviewer StrictMode cases; 63 passed, zero failed. TypeScript exited 0.** The source-level oracle was recovery of the person's chosen editing position without transferring an old owner's draft or taking focus for an old event.

The run observed:

- Same-scope return rebuilt the textarea, retained the draft and restored the exact selected range/direction; the old textarea was disconnected.
- A chosen temporary session control that disappeared after confirmation left focus on BODY for the existing failure, rather than moving it to the report status.
- Under StrictMode, existing failure-state editing restored the textarea with range `[4, 19, "backward"]`; editing and then encountering a genuinely fresh failure still focused the status.
- A changed session produced an empty editable report with focus on BODY and did not revive the previous submission or selection.
- Carried receipt, retry, pending-response, no-focus-theft, visibility-return and ownership cases remained green.

## Reproducible evidence

Only the cached TypeScript and Vitest/jsdom executables were used, with explicit `--configLoader runner`, a finite source configuration and one worker. The root runner was inspected and hash-verified but was not executed from a relocated path; commands target this review's fixture explicitly. No packages were installed. `run01/results.json` records commands and return codes; `run01/vitest.json` and `run01/tests.log` preserve individual outcomes and focus observations. `EVIDENCE.json` records the full local input hashes and comparison results.

| Artifact | SHA-256 |
| --- | --- |
| `ReportPage.tsx` | `91eafc15a95f5da0c7afe284e319ab0d40350a1c070fb9fbc0cbc303f747b736` |
| `MemberReport.tsx` | `d12da15baf199cbe9a81d737768fb8a1e9b7721ecac7090ac54c8babcd4ee67b` |
| Frozen new failure-focus regression | `c501ef3c7bef7991086adab3889618c5d56da531b3b515fe67289130226eb86b` |
| Unchanged reviewer StrictMode probes | `477607ce688166911f936980d9e6c2f58ac8cc8fc5fdf9ddb6ee8b5683ce9982` |
| Reviewer run results | `b6354c80140b58cc88864ff09352e453b1d2aedae5d424b12bdf3b067d663617` |

The initial attempt to read a presumed `successor02/run.py` found no such file; no runner or test was executed by that read. The reviewed command was then explicitly composed against the actual successor03 fixture.

## Limits

These are synthetic context transports and jsdom focus/selection observations. They do not establish native window event ordering, browser-specific scrolling, actual accessibility-tree announcements, keyboard usability with assistive technology, visual quality, or API/database/authentication integration. No native browser, backend, service, network, Git, protected source or parked package was touched. This approval does not supersede another reviewer's verdict or grant landing/activation authority.

APPROVED FOR BOUNDED PREPARATION
