# FD1 — proposed web handoff design addendum

**Status:** T0, off-cliff, read-only plan preparation. No files, prototypes, tests, imports, browser, dependency/config inspection or Git mutation were performed. No guard refusal occurred. Final clock: `2026-10-02 13:08:43 UTC`.

This addendum fills §6 of the preserved successor erratum. It replaces the inside-`#root` static-banner design where that design conflicts with the cure below. Other obligations remain. B/root must judge this proposal; I do not accept it or make its witness/product.

## 1. Source findings

At fixed main `f05c1bc6be77437b03643cf3e9b7aac83a8eb36b`:

- `main.tsx:7–11` calls `createRoot` on `#root`, rendering StrictMode and the production router.
- `router.tsx:62–73` owns the standing header on normal routes. Root errors replace that component.
- `Stranded:40–60` supplies another safety line inside its main. A not-found page can therefore repeat the root line.
- `/console` is a child of that root. `ConsoleShell:742–760` explicitly inherits its safety line; the shell does not render a separate standing line.
- `SafetyLine` contains two untappable numbers and a router link to `/emergency-help`.
- `ReportPage` has an existing result live region, `#report-status`, with `role="status"` and `aria-live="polite"`. Its completion effect focuses that region.
- Submit presently ignores returned `safety_line_elevated`. The initial posture read can still resolve after submit.
- Emergency redirect replaces the report view with `Deflection`; the ordinary status region then does not exist.
- Existing accessibility witnesses test the production router, result focus/live text, standing banner, failure paths and late posture replies. Their old failure-subtree test encodes the current ownership mechanism and requires an explicit instrument change.

## 2. First recommendation: retain the original static nodes

### Permanent banner

Place the complete fictional static header **before and outside `#root`** in `web/index.html`.

Give it the fixed identity `standing-safety`, retaining:

- A page-level `<header>`.
- `.safety-line`, `role="note"` and `aria-label="Emergency guidance"`.
- Existing safety words.
- Native anchors to `tel:911`, `tel:555-0199` and `/emergency-help`.
- The existing proposed DRAFT mark inside the header landmark.

React mounts only the application below it. **Do not hydrate, replace, move, hide or remove this header during startup.** Its links remain the same DOM nodes before, during and after mounting.

This directly removes the replacement operation responsible for the historical focus loss and banner gap. No focus-transfer timer or delayed deletion is needed.

### One owner, with a standalone fallback

Add a small shared `SafetyFrame` and banner-presence context in `SafetyLine.tsx`.

Its interface is:

- The context states whether a standing banner already exists outside the frame.
- `SafetyFrame` renders a standing header only when none is inherited.
- Its children receive “banner present,” including when the frame emitted that header.
- The context’s default is false, allowing standalone component/router renders to retain their safety protection.

In `main.tsx`, establish the external-banner context from the actual document header before rendering `RouterProvider`. A missing header selects the fallback; do not assert that an absent node exists.

In `router.tsx`:

- Root component: `SafetyFrame` around `Outlet`.
- `Stranded`: `SafetyFrame` around its main, removing its redundant inline `SafetyLine`.
- Keep all existing matched, not-found and error route assignments.

The resulting ownership is:

| Render | Standing banner |
|---|---|
| Production document, before scripts | Static header |
| Production document, normal route | Same static header |
| Production document, root or child error | Same static header |
| Standalone router, normal route | Root frame’s header |
| Standalone router, nested not-found | Root frame’s header; nested frame emits none |
| Standalone root-error component | Error frame’s header |

“One banner” means one **page-level standing safety banner**. It does not remove the report’s elevated guidance or mistake the console’s header inside its main for that page-level landmark.

The console retains the safety strip above its main. No console panel or session behavior changes.

### Navigation and person consequences

The permanent document’s emergency-help anchor uses ordinary document navigation. Its destination remains `/emergency-help`; the production route still resolves to `EmergencyHelp`.

This changes that anchor’s scripted navigation from client navigation to a document load. It costs another document request and may discard unsaved in-memory form state. The destination and immediate telephone links remain available before JavaScript. The actual served deep-link/back-navigation behavior must be exercised; source inspection alone does not prove the server response.

The scripted `SafetyLine` used in elevated guidance and standalone frames keeps its existing router link.

## 3. Returned elevation and announcement

### Ordinary result

In `ReportPage.tsx`:

1. Read the successful POST body once.
2. Only a valid object carrying `safety_line_elevated === true` raises the response-elevation latch and the existing elevated guidance.
3. False, absent, string, numeric or malformed values do not lower guidance.
4. Once that response latch is set, a late reply to the **initial** posture read cannot lower the newly raised guidance.
5. Preserve the existing abort/departure guard and focused-guidance protection.

For a nonredirect result, include the raised guidance in the **existing result live region**, alongside the actual result. Use the existing conditional heading and safety words; do not expose provider/breaker explanations or echo response text.

The status region remains mounted before the response. Its changed content supplies both the result and the safety guidance, and the existing result-focus behavior directs the person to it. This avoids depending solely on a newly inserted live region or silently focusing the distant form guidance.

Give each completed response a local completion identity. The completion-focus effect depends on that identity, and the result-content group changes identity on each completion. This ensures a repeated identical response remains an observable completion rather than relying on a different string. This is local UI state, with no server claim or persisted event.

The response latch remains raised for the current report-page instance. A later submit’s false or absent field does not undo it.

### Emergency redirect

`Deflection` replaces the ordinary status region. Give its existing “If someone may be in danger, call 911 now” heading a programmatic focus target and focus it on entry.

Do not depend on the missing report-status node to announce this branch. Preserve the existing deflection seal effect, its queued/null-report guard and its once-only behavior. StrictMode must not produce repeated result announcements or additional seal requests.

The resulting announcement mechanisms are:

- **Nonredirect:** existing result live region changes and receives result focus.
- **Redirect:** existing emergency heading receives entry focus.
- **Initial guidance already present:** remains immediately available; there is no new assertion that initial static text was dynamically announced.

DOM semantics and focus targets are proposed mechanisms. Browser/AT evidence must establish their actual announcement behavior.

## 4. Scripts and route transitions

| Condition | Required behavior |
|---|---|
| Scripts disabled, blocked or never loaded | Static banner and native links remain usable. No no-script form is claimed. |
| Slow imports or pending router render | Static banner remains visible and unchanged. |
| Import/bootstrap failure | The banner survives independently of application startup. |
| Successful mount | Static nodes retain identity; no duplicate standing header. |
| Client route change | The external banner remains; root and nested frames suppress duplicates. |
| Router error or not-found | Same protection remains, with an appropriate fallback in standalone renders. |
| Full document navigation | The next document supplies its initial banner before scripts. |

FD1c continues to own script-independent submission and receipt/refusal. This addendum does not complete it.

## 5. Exact proposed file/owner changes

| File | Proposed change | Owner |
|---|---|---|
| `web/index.html` | Permanent static header outside `#root` | Different product maker |
| `web/src/main.tsx` | Supply actual external-banner presence around the production router; mount only `#root` | Product maker |
| `web/src/SafetyLine.tsx` | Tappable numbers; shared presence context and `SafetyFrame`; retain existing guidance wording | Product maker |
| `web/src/router.tsx` | Root/error/not-found frame ownership; remove redundant failure-page line; dated comment correction | Product maker |
| `web/src/ReportPage.tsx` | Returned-elevation latch, late-initial-read guard, result announcement/completion identity and deflection focus | Product maker |
| `web/src/console/ConsoleShell.tsx` | Dated clarification of inherited banner ownership only; no executable change | Product maker |
| `web/src/FrontDoor.test.tsx` | Independent handoff/announcement witnesses | Different witness maker |
| `web/src/a11y.test.tsx` | Explicit, independently reviewed replacement of the failure-subtree ownership assertion | Instrument owner/witness maker |

Existing map, app-comment, design, instrument and landing obligations remain. No additional layout component is needed.

## 6. Independent controls

These refine F01–F06 in the successor erratum; they do not discard earlier coverage.

### Banner and focus

- Parse the actual document, focus each static link, then mount the production entry at its actual root.
- Assert the header and focused link retain **object identity**, attachment and usable semantics throughout startup and settlement.
- Assert one page-level standing banner on `/`, `/emergency-help`, `/console`, not-found, child-error and root-error paths.
- Test standalone rendering with no external header, including the root-error frame.
- Preserve actual matched-route assertions; a not-found main cannot impersonate `/emergency-help`.
- Exercise disabled/blocked/slow/failing scripts in the browser.
- Verify native emergency-help navigation, return/back behavior and initial banner delivery.

Negative controls:

- Move the static banner back inside the replacement root.
- Delete or hide it before the router settles.
- Remove the presence context, duplicate a fallback or omit root-error fallback.
- Replace a link node during mount.
- Change static/scripted words, links, role or label.

A final DOM containing a banner is insufficient to pass continuity or focus preservation.

### Announcement and races

- Posture false, returned elevation true: guidance raises; result live text includes the safety guidance; completion focus is correct.
- A late initial false cannot undo returned true.
- False/missing/malformed fields retain the existing conservative behavior.
- Initial true and focused-guidance controls survive.
- Repeated identical successful responses produce separately observable completions.
- Redirect focuses its emergency heading, including queued/null-report cases.
- StrictMode does not duplicate announcements or seal requests.
- Departure still ignores the late posture response.

Negative controls independently remove the raising path, warning content, live semantics, completion focus, completion identity, redirect focus and late-read latch.

Browser/AT must test the announcement itself. Axe and DOM text changes cannot discharge that duty.

### Existing instrument

The current `a11y.test.tsx:351–370` requires the safety words inside the stranded main because the old root-error strategy depended on that copy.

Replace it through the instrument ceremony with stronger ownership witnesses:

- Actual production not-found has one standing banner.
- Root-error rendering without an external banner supplies its own page-level fallback.
- Production root error retains the permanent document banner.
- Removing either required fallback or the permanent banner reddens the corresponding case.

Do not simply delete the old test or let the normal root banner satisfy a supposed root-error witness.

## 7. Second engineering road

A genuine alternative is an **independent hydrated banner root outside the application root**, using a native-link variant of the same safety component.

The static banner remains initial HTML; its separate hydration preserves matching nodes, while the application root uses the same presence context and frame fallback.

This buys React ownership of the banner for later reviewed-language changes. It adds a second root and requires exact initial markup agreement, explicit hydration-error handling, focus/continuity controls and teardown tests. A recovered hydration mismatch must not be called continuous safety merely because a replacement banner eventually appears.

The permanent unmanaged header is recommended first because it requires no hydration success to preserve the original links. Neither road needs a new founder policy choice.

## 8. Draft, language and evidence boundaries

- Preserve fictional contacts and the DRAFT marker.
- Static and scripted copies must use the same seated or lawfully drafted words and reviewed language version.
- Current document language is English. This proposal does not authorize automatic translation, an unreviewed locale fallback or an English document described as another reviewed language.
- R214’s reviewed-language mechanism and R201’s real-campus seating/capability gates remain required. This frontend proposal does not establish their actual enforcement.
- No real-campus rendering or activation is authorized.
- F owns runner qualification. Its dependency/bootstrap/config investigation was not repeated.
- Actual browser/AT, served-document, end-to-end, design-door, instrument-door and final unit evidence remain owed.

## 9. Source identities

All product reads used `git -C C show origin/main:<path>` at the fixed main basis.

| Path | Read scope | Bytes / SHA256 |
|---|---|---|
| `web/src/main.tsx` | Whole | 326 / `dd37d6b7c1f4ee6dd7ee869afb772984d365d0cf3744f7f82d18e2991a348129` |
| `web/src/router.tsx` | Whole | 4,648 / `26dae1ab07c335bef0a54aae0deec57d74a6ef56f26dad4625a2966138f6ff3d` |
| `web/src/SafetyLine.tsx` | Reused complete prior read | 766 / `8a8ad2f2b62f504bd3ebe1d570de3d46c6bb4a310d1ea7713281c05543ccfa17` |
| `web/src/ReportPage.tsx` | Reused complete prior read | 8,878 / `4e7012b1d368474ae382bfda8479bac7535230438bf59b5a4e1a1e7436e78c51` |
| `web/index.html` | Reused complete prior read | 327 / `8a0d2b445a0d2fdc913182177e01c7638f58c5be49e3bfc500ec71682618e8c7` |
| `web/src/a11y.test.tsx` | 1–218, 299–389, 430–575 | 29,418 / `14568d2d4d6d0fb9b3bcc8108d8e4a06eb61beb3c208327ca9bd10803fcb25ae` |
| `web/src/console/ConsoleShell.tsx` | Literal imports and complete component 726–957 | 47,919 / `b75f2ca3972c514a9265f082011d8e38c6b19571526fc44b3c008df2484aa03a` |
| `web/src/EmergencyHelp.tsx` | Whole, from literal router import | 745 / `603462b0eaec7488b0b455c66a881ad7806979dfca0e5d3435aa66dd2f033d41` |

Controlling brief: 3,432 bytes, SHA256 `0954c26c6d1bc13c7369dca9af1a18518ee3614ff50c9d139a922f10d8da1586`.

**STOP:** complete proposed design addendum returned for root preservation and different review. No runtime result or acceptance is claimed; all holds remain.