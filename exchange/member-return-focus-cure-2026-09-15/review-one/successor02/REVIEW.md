# Successor02 independent focus review

2026-09-15, `/root/member_binding_review_one`. T0/off-cliff, exchange-only.
I authored the earlier independent probes, but neither implementation file in
this cure. No peer review was read. This report applies only to successor02;
the original `review-one/REVIEW.md` remains unchanged and ends REFUSED.

**The measured preparation-failure focus defect is resolved in this successor.
No remaining material finding in the bounded focus change.** Independent finite
TypeScript and all sixty jsdom tests passed, including two new StrictMode cases.

## Exact basis and preservation

All seventeen entries in `REVIEW-INPUTS-v2.json` matched their recorded hashes.
Manifest SHA-256:
`cee71a508c6f6b7f9e24c3528948d68f21d29edd3ffc41acc205064ab01735d1`.
The reviewed product files are:

- `MemberReport.tsx`:
  `d12da15baf199cbe9a81d737768fb8a1e9b7721ecac7090ac54c8babcd4ee67b`.
- `ReportPage.tsx`:
  `fb8d9e45ecf0e47029b49dde8d73feacc9cc3efd753d36a8caf460d2fc640984`.

I inspected `successor.diff`, the captured source changes and supporting state
behavior, the root's baseline02/candidate02 captures, and `web/src/main.tsx`,
which actually wraps the router in React StrictMode. Sixteen captured frontend
inputs were copied unchanged into this review's own fixture; its runner was not
relocated or executed. The original three reviewer probes retain SHA-256
`62faf32450ed535e2195d16246efe971210a1a2d86b825303f054a078e9245cb`.

## Source assessment

The host now captures both states in which the textarea is editable,
`editing` and `preparation_failed`, and binds the captured phase as well as the
exact submission object. It restores only if both still match. The existing
visibility, body-focus and outside-focus invalidation conditions remain intact.
The position holds coordinates and the existing owner, not a detached DOM node
or second narrative string. No authority, report HTTP or session behavior changes.

The child now distinguishes an existing preparation failure from a new phase
transition. When remounted in the same failure state with focus already inside
its form, it leaves that focus in place. A newly occurring failure after editing
still moves focus to the status. On StrictMode's repeated effect setup, the
previous phase remains the same and the restored form focus is still respected.
This reasoning is exercised below rather than treated as proof by itself.

## Actual verification

| Execution | Passed | Failed | Total |
| --- | ---: | ---: | ---: |
| Root baseline02, before this cure | 57 | 1 | 58 |
| Root candidate02 | 58 | 0 | 58 |
| Independent carried tests | 58 | 0 | 58 |
| Independent new StrictMode tests | 2 | 0 | 2 |
| Independent total | 60 | 0 | 60 |

There were zero pending tests. Root's two finite TypeScript checks passed;
this review's finite TypeScript check also exited 0. Vitest exited 0. All
seventeen selected local source/test/config inputs and all seventeen original
manifest entries remained unchanged after the independent run. Exact commands,
arguments and hashes are in `run01/results.json`; the cached Vitest invocation
uses explicit `--configLoader runner` and the reviewer-owned root/config.

The previous failing probe now observes `TEXTAREA#content`, an editable retained
failure-state draft, and the original `[4,17,'backward']` range.

The two new tests use the actual host and state owners under `<StrictMode>`:

1. A real form submission encounters an injected request-ID generation failure.
   Its new failure initially focuses status.
   The person then focuses/selects the editable report and returns to the same
   confirmed scope. After repeated mount effects, focus remains on the returned
   textarea with `[4,19,'backward']`. Changing the text and causing a fresh
   preparation failure then correctly focuses `report-status` again.
2. The same failure-state edit followed by a new session of the same member
   returns a blank, different owner. Focus is BODY, neither the old nor returned
   textarea. Editing the disposed owner cannot restore its old draft.

The carried cases still establish same-scope normal-edit recovery, no focus
theft from a chosen control (including one that later disappears), different
member/session clearing, and received-status behavior when a pending receipt
arrives during context verification.

## Evidence and limits

- `EVIDENCE.json`:
  `9dcf36f63b341403f4d7cc51e23b2cbe770a736df9c9c50136496409644fd0db`.
- New `web/src/StrictFocusReviewOne.test.tsx`:
  `477607ce688166911f936980d9e6c2f58ac8cc8fc5fdf9ddb6ee8b5683ce9982`.
- Independent `run01/results.json`:
  `b1792f6edac80f4f527fadc204f9757148dfeb02357ad29a3f03d0420fe1befc`.

These are finite jsdom/TypeScript results with stubbed transport, not native
window, browser, layout, assistive-technology, full-oracle or real-use evidence.
This approval does not erase the original candidate's refusal or authorize a
landing. No product, frozen source, earlier report, backend, Git, provider or
native runtime was changed. Root owns subsequent integration and remaining
native browser/AT qualification.

APPROVED FOR BOUNDED PREPARATION
