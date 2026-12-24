# Console screen census

The census covers JavaScript and TypeScript source under `web/src/console` at any
depth, including shared helpers. The source extensions are `.js`, `.jsx`,
`.mjs`, `.cjs`, `.ts`, `.tsx`, `.mts` and `.cts`. It skips Vitest's
`.test.tsx` files and type declarations ending in `.d.ts`, `.d.mts` or
`.d.cts`. Files ending in `.spec.tsx` belong in the census. The check
reports symbolic links under the console by their own paths and leaves
their targets unread.

The [panel sentence table](../../packages/spine/tests/test_console_panel_sentences.py)
supplies the paths that already carry panel rulings. Record every other path
below with the date it first landed and its scope. Use paths relative to
`web/src/console` and remove the row when its source leaves the census.
The entries record scope and history. Authority for the wording comes from
the applicable rulings. The panel sentence tests still check their own
docket for top-level sources.

| Source | First landed | Scope |
|---|---|---|
| `Appeals.tsx` | 2026-12-13 | Open appeals operator panel (#652, Founder Ruling F3 Phase 3B PR-1). Lists unanswered appeals on this campus, offers hold-and-confirm answer or take-over per `this_seat` permission with typed reason, and carries the single F5 DRAFT mark. |
| `CardNoticeActions.tsx` | 2026-12-22 | Notice action controls sibling panel (#3747 PR B1, Founder Ruling B2 + Standing F5). Offers withdraw approved notice and draft instruction line on shared `holdToSign.ts` 900ms hold ceremony, multi-entry card banners, and single F5 DRAFT mark. |
| `CardWorkActions.tsx` | 2026-12-20 | Card-scoped triage, routing, not-campus disposition, verification attestation, reporter ride-back approval, and work-order closure controls (#3748 Group 1, Wave K). Carries the single F5 DRAFT mark and 900ms hold-and-confirm ceremony. |
| `ConsoleHealth.tsx` | 2026-12-20 | Collapsed Quiet Cockpit §8.4 console health readout (#3748 Group 4, Wave P). Reads `GET /api/console/health` only when expanded, reports factual database/beat/breaker/spend/mind posture with Refresh, surfaces HTTP 403/5xx refusals honestly inside the card without unmounting `<summary>`, and carries the single F5 DRAFT mark. |
| `Dispatch.tsx` | 2026-08-29 | The council ruled the dispatcher lane and its placement. |
| `EmergencyHandoff.tsx` | 2026-12-20 | Governed emergency-handoff controls (#3748 Group 3, Founder Ruling B2): ratify/replace, inspect, and revoke standing fictional artifacts; list campus handoff episodes with scope and cursor pagination; inspect per-card episodes; and claim open episodes behind `HoldToSign`, carrying the single F5 DRAFT mark. |
| `Entry.tsx` | 2026-08-12 | Shared evidence-entry component. A44 row 1 pins the case-room's passed wording. A44 F-A records the drawn L382 wording and the open reporter-withholding question. |
| `HoldLegibility.browser.mjs` | 2026-12-24 | Test helper for PR 3838. Builds the fictional console fixture and drives Chromium to check the action, signer and ring during a hold in system high contrast. |
| `Holds.tsx` | 2026-08-30 | Last-mile duties. Ruling 267 seated the texted overlay's W-1 through W-8 on 2026-10-13. PANEL-SITTING-1 asks about adding their pin. |
| `LateDisposition.tsx` | 2026-09-30 | Facts-only preflight. Ruling 252 seats the appeal path. The panel test retains the pending wording list. |
| `Ledger.tsx` | 2026-08-12 | Sealed-record read under §5.7, with mapped words held under R8. |
| `OnCallRoster.tsx` | 2026-12-20 | PG-1 on-call roster read/update and live manual-required pages panel (#3748 Group 2, Founder Ruling B2 + Standing F5). Reads current revision/tails, writes insert-only fictional SMS roster revisions via hold-and-confirm, lists live manual-required pages with paired manual-fallback recording, and carries the single F5 DRAFT mark. |
| `RecordRequests.tsx` | 2026-11-26 | Record request queue for the campus shield officer and named backup. Its acts include individual answers, officer-only passes to an active backup with a reason, and flood closure with or without a bulk answer for eligible marked requests. |
| `Retention.tsx` | 2026-12-20 | Institutional retention policies (two-human dual control), legal holds, and report retention clock manual pauses panel (#3743, Founder Ruling B3). Silently hides on 403 for non-authorized seats and carries the single F5 DRAFT mark. |
| `SeriousEvent.tsx` | 2026-12-14 | Bounded serious-event mode posture readout and approver activate/renew/stand-down controls inside the send-posture rail card. |
| `StaleTasks.tsx` | 2026-12-20 | Collapsed campus-wide stale tasks panel (#3748 Group 4, Wave P). Reads `GET /api/console/stale` only when expanded, directs `task_id: null` (`appeal_unanswered`) rows to Appeals without a resolve form, wires hardened 900ms hold-and-confirm `POST /api/console/stale/{task_id}/resolve` with typed reason for task rows, surfaces HTTP 403/5xx refusals honestly inside the card without showing operational forms, and carries the single F5 DRAFT mark. |
| `Storm.tsx` | 2026-08-28 | Queue screen locked on 2026-08-11. The screen lock preceded sentence sittings. |
| `WithheldWhy.tsx` | 2026-12-20 | Operator-only withheld-reason labels for non-STOP `endpoint_suppressed` delivery rungs (#515) and wire-refused delivery-rung labels (#873, including composed #483 ended notices) on the Case Room ladder, carrying the F5 `DRAFT, not locked` mark under Founder Ruling B6/F5 standing delegation. |
| `cardNoticeBanner.ts` | 2026-12-21 | Multi-entry per-act card banner store and strict fail-closed wire validators for CardNoticeActions (#3747). |
| `holdToSign.ts` | 2026-12-22 | Shared hold-to-sign and accessible two-step confirm ceremony hook and remount-persistent store for Quiet Cockpit operator acts. |
| `lexicon.ts` | 2026-08-13 | Maps console vocabulary to ruled sentences. |
| `quarantineReadmit.ts` | 2026-12-21 | Pure wire validators, geometry checks, multi-touch pointer identity guards, and seat-settlement classification helpers for Quarantine re-admission (#961). |
| `reason.ts` | 2026-08-19 | Checks whether an operator's reason has a visible character. |
| `session.ts` | 2026-11-25 | Holds the console's session, request and draft helpers. |
| `visibleText.ts` | 2026-12-16 | Shared visible-glyph predicate and refusal fallback helper (DON'T 6) rejecting whitespace, controls, combining marks, and Unicode blank fillers. |

For the baseline rows, use the committer date in the commit's recorded
offset where the path first appears in main's first-parent history.
The source history is pinned at `19ed344674b13197ebb4fdd2ce172450bc886ffe`.
