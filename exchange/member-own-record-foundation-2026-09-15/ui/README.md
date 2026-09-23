# Ready-member record body — bounded candidate

T0/off-cliff, exchange-only. `MemberRecordBody` is a prospective body for an **already ready, authenticated** host. The host must unmount it on context pause, identity uncertainty, logout or route departure. That host, navigation and authentication integration is not implemented here. No product/layout/canon/Git change, API/DB/HTTP/native/browser service, provider or parked-package action occurred.

```tsx
<MemberRecordBody scope={readyMemberScope} />
```

The optional `transport` prop is the finite test seam; default transport is the exact approved adapter's same-origin fetch. `memberRecord.ts`, `reportSession.ts` and `reportSubmission.ts` are unchanged captures. The latter two are type dependencies, not new session logic. The caller's expected tenant/member/session values are not displayed or sent as authentication authority.

The body is keyed by the complete scope. Scope replacement unmounts the previous owner and removes its rendered records synchronously. Each mounted owner creates its reader during effect setup and disposes it during cleanup, including StrictMode replay. A new page/filter request cancels the earlier read, removes the earlier page during rendering and accepts results only for its exact query and scope. A late result cannot restore a previous page. No records, credentials, cursor history or UI state enter browser storage. Cancelling cannot undo a completed server read or access audit.

Native Reports/Notices buttons select one view. Next page uses only the returned opaque cursor; it replaces the current page rather than accumulating a purported complete history. Refresh newest resets pagination within the selected kind. A rejected cursor calls for that reset; ordinary unavailable responses offer retry. No dead sign-in, appeal, download or acknowledgment controls are supplied.

Report disposition states and withheld/unavailable reasons remain distinct. Notice guidance is plain React text with preserved whitespace, beneath `Recorded guidance — {lifecycle}`; expired and withdrawn states remain explicit. The component never labels retained text current guidance. It shows the server's recorded lifecycle/expiry rather than deriving new authority from the client clock. Delivery labels distinguish carrier delivery and recorded read confirmation without inferring comprehension. Timestamps retain UTC microseconds and distinguish entry cutoff from read start; later status is not portrayed as a historical snapshot.

The small live status region announces loading, errors and page counts; it does not announce the whole guidance text. Initial loads and asynchronous completions make no focus call. When an activated Next page or retry button owns focus and is about to disappear, focus moves synchronously to the persistent status region. Later focus choices elsewhere are untouched. Reports/Notices/Refresh controls persist. No layout system or global CSS was added; whitespace preservation is local to the guidance text.

## Evidence

`candidate01/inputs/` freezes all eight runtime inputs. Cached TypeScript exited 0 and the single finite jsdom suite passed **18/18**, zero skipped, with no input drift. Its cases cover empty/loading states, disposition/availability/timestamps, expired/withdrawn plain-text guidance, one-page pagination/reset, supersession, all three scope-change dimensions, unmount, StrictMode, 401/409/503 recovery, scope mismatch, and deliberate focus recovery/no later theft. `tests-before-implementation.json` records the test source written before implementation; it makes no runtime red-first claim. No prior candidate or failure was overwritten.

Exact commands/logs/results live under `candidate01/`; Vitest used explicit `--configLoader runner`, jsdom and one worker. Each child had a 60-second timeout with owned process-group termination/reaping on timeout. This is maker unit evidence with fictional fetch, not independent review or actual host/server/native/assistive-technology acceptance. Root separately reported actual adapter/API evidence; this packet does not relabel that as UI integration.

## Wording and remaining boundaries

**All interface strings are prospective; D10 enactment is not claimed.** Routine control wording still needs its applicable review. Meaning/privacy-sensitive candidates requiring the reserved classification/enactment include `Not campus-related.` for `not_campus`; `Reason withheld.` / `Guidance withheld.`; the recorded-guidance/lifecycle presentation; `Carrier delivery recorded` / `Read confirmation recorded`; and the coverage/time/error statements. No disclosure is justified merely because a string passed a render test. The source is the exact candidate copy for root's review; no additional wording packet is necessary.

The body does not implement full redacted-content access, qualified notice producers, retained ownership after comparison retirement, appeals, departed-member access, caller session ownership, route/safety-shell composition, layout qualification or the complete platform. Backend scope, audit/sealing and live-session limitations are unchanged. Root must read the full candidate and arrange independent review before composition. This delegated unit stops at that handoff; nothing else is armed.
