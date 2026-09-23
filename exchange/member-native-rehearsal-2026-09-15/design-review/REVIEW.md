# Report-first member surface — proposed correction

Use one centered report page with a compact identity row and an explicitly opened sign-in form. Keep the standing safety line first. This removes the full credential form from the initial reading path while making the identity choice available before writing. Root's native observations establish the problem; this source-only review proposes the correction and makes no new browser qualification.

The current cause is structural: `MemberReport` renders its full session section before `ReportPage`'s constrained `<main>`. The session section consequently spans the viewport and precedes the task heading. Separately, `textarea, input { width: 100%; padding: … }` applies text-field geometry to the emergency checkbox.

The proposed DOM and visual order are identical:

```text
Standing SafetyLine — unchanged words and link
main, centered, existing 40rem maximum and 1.25rem side padding
  h1: Report a campus issue
  Session region: visible status + compact identity actions
    Sign-in panel, only when explicitly opened; status stays outside it
  reportRegion — a separate sibling, not the main or session region
    ReportPage form / receipt / report status and existing disclosures
```

Move the route landmark and heading into `MemberReport` so they remain visible while context is checked; `ReportPage` becomes the report body. Avoid nested `<main>` elements or duplicating the identity description. Keep the sign-in form separate from the report form. Constrain the standing-line wrapper to the same content column using layout styles only; do not change `SafetyLine` or `EmergencyHelp` wording or behavior.

**Identity and action states**

| State | Visible interface |
| --- | --- |
| Ready, unverified | Existing “Reporting without a verified member session.” plus a secondary “Sign in (optional)” disclosure button. No credential fields in the initial tab order. Report field follows immediately. |
| Ready, member | Existing signed-in identity wording, wrapping long names, with secondary Sign out. Keep the existing report-clearing warning visibly adjacent to the available identity-changing action. |
| Checking or login/logout in progress | Existing checking/action message stays visible. Keep the report draft and receipt unmounted as today; never label an unknown context unverified or retain its previous identity label. Keep existing action eligibility and disable behavior. Opening an optional identity panel must not itself start login or mutate the report. |
| Error or unavailable | Existing error and Check session / Sign out recovery remain outside the disclosure and visible. Keep a failed sign-in panel open, without automatic focus transfer. No report continuation until the owner permits it. |

The disclosure uses a real button with `aria-expanded` and `aria-controls`; it is an inline panel, not a modal or a second screen. Reuse the existing labels, optional-sign-in sentence and full report-clearing warning inside the opened panel. Show that warning before the sign-in submit control. Closing it preserves the report and clears the existing password state; create no new credential or narrative copy. Error visibility must not depend on whether the panel is open. A closed/disposed owner exposes no old draft or active identity controls.

Use the filled accent button for the current report action: Send report, then Try again for uncertainty, or Start another report after receipt. Identity actions and Start a separate report use a restrained outlined/text treatment with the existing focus outline. When session recovery blocks reporting, Check session can be the primary available action. This changes hierarchy, not the meaning of sending, retrying or starting another report. Future own-record navigation belongs beside the signed-in identity actions; add a real link only when that route is composed, with no placeholder or new entitlement promise now.

**Checkbox correction**

Exclude checkbox/radio types from the full-width text-input rule. Give the existing emergency label a dedicated flex row with a native checkbox of roughly 1.125rem, no text-input padding, top alignment and a small gap. Put the unchanged label text in a wrapping span; make the whole label comfortably clickable. The native box stays at the left edge beside the first line, rather than centered in a 350px field. Preserve checked/disabled semantics, keyboard Space behavior and visible focus. No help, safety or privacy copy changes.

**Focus boundary and acceptance**

`reportRegion` must continue to contain only the report body. The current `focusin` cancellation explicitly ignores everything inside that ref: wrapping the session controls with it would silently break contrary-focus cancellation. A disclosure button, credential field, Check session, Sign out or future record link must all remain outside it. A chosen control disappearing when context returns must not restore the old textarea range or focus an old preparation-failure status. Do not alter the exact-owner, phase-match, hidden-page, action or changed-session checks to accommodate the layout.

Before accepting the implementation:

- At 1200×561 and 390×844, the initial unverified viewport contains the report heading, identity choice, field label and a usable portion of the textarea. At 390px, preserve the 350px field and no horizontal scroll. Opening sign-in may push the report downward because the person chose it.
- Keyboard and reading order follow the DOM above; collapsed credentials are absent from tab order, both forms retain accessible names, and checkbox/label remain grouped when text wraps. No page-load autofocus or CSS visual reordering.
- Keep all existing focus/session assertions binding, including fresh versus remounted preparation failure and same-member new-session invalidation. Where a test previously selected an always-visible credential field, explicitly open the disclosure in setup; retain its substantive focus assertion. Add a case choosing the disclosure itself during checking and one where that chosen control later disappears.
- Opening/closing the panel neither clears a draft nor changes its request/session scope; actual sign-in/sign-out retain the established clearing behavior. Errors, checking states and receipts remain truthful and visible. Recheck native Tab/Space, window return and emergency-help/back navigation after composition; source review cannot establish those outcomes.

Affected implementation: `MemberReport.tsx` framing/disclosure, `ReportPage.tsx` framing and checkbox markup, scoped `tokens.css` rules, and the native `main.tsx` header wrapper if needed. No member/report controller or backend change is proposed. Root decides implementation after reading this review.

Exact source basis: candidate03 manifest `a98d5f02981560af3e0ec05d18d7e34a41c3d454ebbb33d9f57c1ec542823bd4`; MemberReport `d12da15baf199cbe9a81d737768fb8a1e9b7721ecac7090ac54c8babcd4ee67b`; ReportPage `91eafc15a95f5da0c7afe284e319ab0d40350a1c070fb9bc0cbc303f747b736` (see correction below). The four named native web sources match their `rehearsal01/web/src` captures byte-for-byte; the native README and the existing return/selection/failure-focus tests informed this proposal. No runtime, peer review, network, Git or out-of-scope source investigation was performed.

Source digest correction: the ReportPage digest immediately above has a transcription error. The verified full SHA-256 is `91eafc15a95f5da0c7afe284e319ab0d40350a1c070fb9fbc0cbc303f747b736`; this is the exact candidate03 source reviewed.
