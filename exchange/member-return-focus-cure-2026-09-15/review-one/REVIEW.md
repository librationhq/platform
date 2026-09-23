# Independent focus-cure review

2026-09-15, `/root/member_binding_review_one`. I authored the original independent
two-case investigation, but none of this cure or the root's three added tests.
This review is T0/off-cliff, exchange-only. No peer review was read.

**P2: the cure still loses editing focus and selection after request preparation
fails. REFUSED pending correction.** The form deliberately remains editable in
that state. This is an ordinary recovery defect, not a new founder-policy fork.

## Exact reviewed candidate

I verified all sixteen entries in `REVIEW-INPUTS.json`, whose SHA-256 is
`5e7782bbf9ee5908dfc0aa3d4fe88e8b323136c5830438a1a1166904333351d4`.
The only product delta is the captured `MemberReport.tsx`, SHA-256
`4940767bd96a5d0d74d52ce7c023c014709c0e735bf5bd91606c6f7d60b4a87d`.
The fifteen frontend source/test/config inputs were copied unchanged into this
reviewer's directory. The root runner was read and hashed, not relocated or
executed. `source-checks.json` records exact bindings.

Source inspection supports several parts of the cure:

- Coordinates are bound to the exact submission object. No detached textarea
  or second narrative string is stored in the position record. The owner
  reference still points to its existing state; this is not a claim that no
  narrative is reachable from that object.
- The host captures a focused textarea inside its own report region before
  calling refresh/pause. Identity change cannot consume the old coordinates:
  restoration requires the identical submission owner, and the record is
  cleared when a ready result is considered.
- Auth action/closed states clear the position. Focus outside the report region
  clears it as well, and restoration additionally requires the body to hold
  focus. A new same-member session is correctly a new owner.
- The report state and HTTP/session machinery are unchanged. Their late-result
  fencing is not replaced by this focus mechanism.

## Actual independent execution

The root's JSON captures establish baseline **53 passed, 2 failed of 55**, then
candidate **55 passed of 55**. Both finite TypeScript checks passed. I independently
ran those same 55 tests plus three additional probes against my frozen copies:

| Group | Passed | Failed | Total |
| --- | ---: | ---: | ---: |
| Carried tests | 55 | 0 | 55 |
| New reviewer probes | 2 | 1 | 3 |
| Independent run | 57 | 1 | 58 |

There were zero pending tests. TypeScript exited 0; Vitest exited 1. All sixteen
local selected inputs and all sixteen original manifest entries remained
unchanged. `candidate02/results.json` records the exact argument arrays and
input hashes. Execution used cached Node and dependencies with explicit
`--configLoader runner`; no new package, service or backend was involved.

`candidate01/PREFLIGHT.json` preserves an earlier preparation error: I expected
an explicit test-list entry, but the frozen configurations already used globs
over the finite copied directory. That assertion fired before any subprocess.
I restored the unchanged original TypeScript config and used both original
configs for `candidate02`. **Zero runtime checks are counted for candidate01.**

## Falsifiable P2 finding

New test: `web/src/FocusReviewOne.test.tsx`,
`preserves a selected edit after preparation failure when the same session returns`.

1. Through the actual member host and submission owner, fill the report form.
2. Make one `crypto.randomUUID()` call throw, then submit through the actual
   form. This enters the existing `preparation_failed` recovery state; no report
   HTTP request is sent. The textarea's actual `readOnly` property is false.
3. The person refocuses that editable textarea and selects `[4,17,'backward']`.
4. Dispatch window focus, hold the context response until the checking state,
   then return the identical tenant/member/session context.

Observed: draft retained; phase still `preparation_failed`; textarea still
editable; active element **`DIV#report-status`**, not the textarea; selected range
**`[0,0,'none']`**, not `[4,17,'backward']`. Both focus/range assertions fail inside
one test. The injected failure selects an existing recovery branch; it does not
mock focus, selection or the state transition.

Two cooperating source rules explain the result. `MemberReport` captures and
restores coordinates only when phase equals `editing`. `ReportPage` explicitly
permits editing in both `editing` and `preparation_failed`, while its mount effect
focuses status for `preparation_failed`. Merely widening the host's phase test
would therefore not establish that its restored focus survives the child's
status-focus effect. The cure must coordinate those actual focus policies.

The two passing reviewer probes provide useful discrimination:

- Focusing the temporary Member handle control during verification then letting
  it disappear does **not** restore report focus afterward. This tests the
  focus-in invalidation, beyond merely leaving a permanent outside control active.
- A real pending submission receiving its stubbed receipt while context is
  checking remains hidden until context confirms, then shows Received with focus
  on report status and no textarea. Editing coordinates do not override that
  receipt transition.

## Required correction and limits

Preserve an explicitly chosen position in every state where this report control
is actually editable, while keeping the exact-owner, visibility and no-focus-theft
conditions. Coordinate restoration with `ReportPage` so a remount does not
override that deliberate editing position with old status focus. Retain the
received/uncertain behavior where the person's current action warrants status
focus. No product cure was made in this review; preserve the failing test for the
maker and rerun it with the carried cases after correction.

Evidence: `EVIDENCE.json`, SHA-256
`fa6aa84142ac03fdb63700ab9869a948d078d7eaf37a7bf216e2c74b26bb388a`.
New test SHA-256:
`62faf32450ed535e2195d16246efe971210a1a2d86b825303f054a078e9245cb`.
Independent runtime record SHA-256:
`31360fd2d0e6b46396f594941e847d41017819150becbb9407caa6e190b3eeec`.

These are finite jsdom tests with stubbed context/report transport. Native
window, browser, layout, assistive technology and real authentication behavior
remain unqualified by this review. The root's separately reported HTTP success
does not resolve this measured focus failure. No backend, browser, product,
Git, provider or frozen-packet edits occurred. This review stops with the
reproduction and refusal; the maker owns the next correction.

REFUSED
