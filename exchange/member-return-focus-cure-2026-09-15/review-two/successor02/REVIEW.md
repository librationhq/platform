# Independent focus successor02 review

**REFUSED for one P2 focus-intent gap.** The successor cures the selected-range
loss after preparation failure, but an old failure status can still take focus
after a person chooses another control during session verification. This is a
bounded frontend verdict, not a platform or authentication verdict.

Reviewer `/root/member_continuity_scope`, 2026-09-15; T0/off-cliff,
exchange-only. I authored neither implementation change, read no peer report
and preserved all prior review records. I read the complete successor diff,
connected owner/submission behavior, added candidate regression file and root's
baseline02/candidate02 records.

## Finding and reproduction

**[P2, confidence 10/10] `ReportPage.tsx:27–32`: returning to an existing
`preparation_failed` state can override a remembered contrary focus choice.**

The new exception is:

```tsx
if (state.phase === 'preparation_failed' && previous === state.phase
  && formRef.current?.contains(active)) return
```

But the existing ownership check includes `active === document.body`, and the
later branch calls `statusRef.current?.focus()` for `preparation_failed`.
The exception therefore works when the host restored the textarea, but not
when the host deliberately canceled restoration after another control was chosen.

My failing test uses the actual `MemberReport` and owners. A forced local UUID
failure produces an editable preparation-failed report. The person focuses and
selects its textarea, then a window-return event begins a held context check.
While checking, the person chooses the temporary **Member handle** control.
The same confirmed member returns, so that temporary control disappears.
The host correctly cancels the saved editing position, but the remounted
`ReportPage` focuses the old failure status instead. The observed state is
`activeId: "report-status", activeTag: "DIV", activeIsBody: false`.

The existing no-focus-theft regression requires the body to remain focused when
a deliberately chosen temporary control disappears. This probe applies that
same criterion to the other editable phase. No new failure or receipt occurs
during the return. The test is
`probe-web/src/ReviewerFailureFocus.test.tsx`, case
“does not take focus for an old failure after a chosen session control disappears
during return”; its failed capture is preserved in `probes01/tests.log`.

The imperative status-focus call predates this successor; this is a remaining
completeness gap exposed by the expanded editable-phase scope, not a claim that
the successor newly introduced that call or an identity leak. The next cure
must preserve the remembered contrary focus choice across the status component
as well as the host, while retaining status focus for a genuinely new failure.
No implementation fix was made in this review.

## Passing behavior and actual checks

The host now captures both editable phases and requires the exact saved phase
and submission when restoring. It still saves coordinates and an existing
submission reference, without copying narrative or credentials. The status
component's exception correctly preserves a restored field on a same-phase
failure return. Authentication, scope headers, receipt data and browser storage
are unchanged.

| Reviewer execution | Actual result |
|---|---|
| Frozen candidate suite | 58 passed; zero failed/skipped/todo; TypeScript 0 |
| Five unchanged independent probes | All 5 passed |
| Three new failure-focus probes | 2 passed, 1 failed; combined probe TypeScript 0 |

The new passing probes establish that an initial failure focuses the polite
status region; same-failure return preserves the selected field; editing and
then encountering another fresh failure focuses status again; and a new session
inherits neither old failure nor selected range. The existing in-flight receipt
regression also remains passing. DOM `role="status"` and `aria-live="polite"`
remain present; actual assistive-technology announcements are not measured.

Root's preserved baseline02 reports 57 passes and one failure among 58; its
candidate02 reports 58 passes. My rerun independently reproduces the candidate
suite result. The additional failing probe is separate and was not in that suite.

## Exact evidence and limits

All 17 entries in `REVIEW-INPUTS-v2.json` matched SHA-256
`cee71a508c6f6b7f9e24c3528948d68f21d29edd3ffc41acc205064ab01735d1`.
Only these implementation files differ from candidate01:

| File | SHA-256 |
|---|---|
| MemberReport.tsx | `d12da15baf199cbe9a81d737768fb8a1e9b7721ecac7090ac54c8babcd4ee67b` |
| ReportPage.tsx | `fb8d9e45ecf0e47029b49dde8d73feacc9cc3efd753d36a8caf460d2fc640984` |

The copied runner is evidence only and was not executed. My commands use the
existing Node/TypeScript/Vitest cache, isolated review fixtures and explicit
`--configLoader runner`. The previous five probes are byte-identical to their
earlier review version. All maker inputs and fixture implementation copies were
unchanged afterward. Commands, results and hashes are in `rerun01/`, `probes01/`
and `EVIDENCE-CHECK.json`.

No native browser, assistive technology, backend, HTTP, database, provider,
install, product or Git operation was performed. The earlier successful HTTP
focus01 run covers the previous host only; this successor still needs its own
appropriate integration verification after resolving the refusal. Existing
backend and service-stopped-path limits remain unchanged.

Review complete. The specific failed probe and passing guards are the next
acceptance evidence for root's later cure; no further runtime is armed here.
