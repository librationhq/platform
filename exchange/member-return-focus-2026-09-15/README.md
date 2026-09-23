# Member return: editing position investigation

2026-09-15, `/root/member_binding_review_one`. T0/off-cliff fictional frontend
investigation, exchange-only. Root requested two discriminating regressions;
no implementation cure was authorized or prepared.

**P2 confirmed in jsdom: a same-scope window return preserves the draft but
loses the reporter's editing focus and selection.** Of exactly two new tests,
one failed and one passed. TypeScript passed. The second test establishes that
a changed member/session returns a blank report and does not restore the old
focus reference. This is not native browser or assistive-technology qualification.

## Basis and test oracle

A reporter who temporarily leaves and returns to the same confirmed session
should be able to continue the same edit without finding the control and
reconstructing their selected range. Identity uncertainty must still hide the
report; a different confirmed identity must not inherit the old draft or focus
reference. These are the recovery/accessibility requirements in the root's
assignment, consistent with the scoped in-memory owner. The tests do not require
a particular DOM retention or remount implementation.

Both cases begin with the actual `MemberReport` and its actual member-reporting,
session and submission owners. They load a fictional member context, enter a
draft, explicitly focus the textarea, and establish selection `[15,25,'backward']`.
Only context HTTP is stubbed. The second context response is deliberately held
until after the checking state is observed. No test calls `focus()` on the
returned textarea or directly edits the application state to fake recovery.

| Case | Return event and context | Actual result | Verdict |
| --- | --- | --- | --- |
| Same scope | Window `focus`; identical tenant/member/session | Same submission owner and full draft retained; old textarea disconnected; active element `BODY`; returned textarea selection `[0,0,'none']` | FAIL: focus and selection |
| Changed scope | Hidden then visible `visibilitychange`; different member and session | New submission owner and empty textarea; active element `BODY`, not the old textarea; old-owner edits have no effect | PASS |

The first case has two failing soft assertions inside **one test**. It is not
two failed tests. Draft retention passing alone does not establish focus
retention: the assertion explicitly distinguishes the body from the textarea.
The changed-scope case does not require focus to move to an empty report; it
requires that the old focus reference and report not cross the identity boundary.

## Root cause supported by source and observation

In frozen `MemberReport.tsx`, the `focus`/`pageshow`/`visibilitychange` handler
calls `owner.refresh()` or `owner.pause()`. `reportSession.ts` publishes a
checking view with no submission. The host renders `ReportPage` only for a ready
view, so this removes the focused textarea even when the held submission owner
will resume unchanged. Both observed cases show the old node disconnected.

The fresh `ReportPage` starts `previousPhase` at the current phase, `editing`.
Its focus effect handles sending/receipt/uncertainty and transitions back to
editing, but this remount is not such a transition. Neither that component nor
the session owner saves the textarea's selection. The same-scope test therefore
returns the retained draft in a new, unfocused textarea with the initial range.

This is one specific failure of editing continuity. It does not establish that
all browser focus returns behave identically, or that an assistive technology
announces any particular message.

## Exact inputs, execution and limits

The five implementation modules under `web/src/` are byte-for-byte copies of
`exchange/member-session-foundation-2026-09-15/client/candidate07/inputs/src/`:
`MemberReport.tsx`, `memberReporting.ts`, `reportSession.ts`, `ReportPage.tsx`,
and `reportSubmission.ts`. Each digest matches the frozen run's recorded input
hash. `package.json` is also copied exactly. TypeScript and Vitest configurations
derive from that capture with only a finite include list and task-local cache.
`copied-inputs.json` preserves the exact source paths and hashes.

The cached Node 22.23.2 executable ran the cached TypeScript compiler and Vitest
4.1.10 directly. `baseline01/results.json` records the complete argument arrays;
Vitest used explicit `--configLoader runner`, the task-local config/root and
only `src/MemberReturnFocus.test.tsx`. No install or service allocator was used.

The commands returned TypeScript 0 and Vitest 1. All nine selected local
source/config/test inputs and all six frozen copied source/package inputs were
unchanged afterward. The dependency directory is symlinked to the existing
cache; that is not an assertion that dependencies are filesystem read-only or
that the whole dependency tree was rehashed.

- Evidence: `EVIDENCE.json`, SHA-256
  `e550f545bc1bf160e9ab9b29ff35eb8a34ae3cf75c9ee3578376af02f371e5e8`.
- Test: `web/src/MemberReturnFocus.test.tsx`, SHA-256
  `a7473743b598e0fa0702536598f541660f043b00eaeb14fb184589b124970b27`.
- Actual test log: `baseline01/tests.log`, SHA-256
  `d76b6d25127a9b689f1e5d1eb06ba9faef2438f3761b2ca8497fb0940c9501e4`.
- Runtime record: `baseline01/results.json`, SHA-256
  `62729d5e9a6043bf7f7b01205dbf01ac6eb1dfbafb526b7886119d52b6038017`.

## Recommendation for the later cure

Prefer a small host-owned editing-position handoff, bound to the exact held
submission owner. Capture before hiding, restore only after the same owner is
confirmed, and discard on identity change, logout or disposal. Restoration must
not steal focus if the person deliberately selects another control while the
check is pending. Keep position memory local and separate from credentials,
server authority and browser persistence. The current two tests should remain
unchanged; the later cure needs an additional no-focus-theft case.

Keeping a subtree inert and hidden during revalidation is an alternative, but
it retains its DOM and requires careful proof that it cannot be exposed or
interacted with during uncertainty or after a scope change. That broader
visibility contract has no demonstrated advantage over a bounded position
handoff here. No choice of implementation is enacted by this investigation.

The investigate skill's source tracing and reproduce-before-fix discipline was
used. Its global telemetry, sync, freeze, Git and full-suite commands were not
run because this task grants only the named exchange writes and finite cached
frontend checks. The durable learning is recorded here: retaining an external
submission store does not retain browser-managed editing position when its
textarea is removed. No other documents or global state were changed.

Investigation complete; the demonstrated P2 remains uncured. Root owns the next
bounded implementation/review assignment. No native browser, database, backend,
provider, product, Git or frozen-packet mutation occurred.
