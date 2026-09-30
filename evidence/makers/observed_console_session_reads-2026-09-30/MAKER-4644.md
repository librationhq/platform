*Landed copy: 7 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

# PR-34 console session reads — maker 4644

## Pre-edit witness and scope — 2026-09-28

T2, near session/display truth boundaries. Local source preparation only; no source SAFE, capability, admission, backend/auth or deployment claim. Sole checkout W3 records-part14; preserve ae19132e9342c684167a677b56b9b5387204d11e and its preflight branch. New codex/console-session-reads branch only. Parent PR-34 read in full; both complete parent browser reports read. Applicable Card and pins checked; standing walls retained. No agents.

Before product code: append actual production router/form witness to ConsoleShell.test.tsx. Begin anonymous; mock factual fictional API contracts with 401 on each gated sibling. Submit ordinary sign-in form; login and whoami succeed and actual masthead shows Dean Rivera. Require subsequent successful reads and disappearance of each old refusal for Escalations, Quarantine, Dispatch, Holds and Ledger. Preserve lawfully open queue/notices/send-posture requests and their mounted content through sign-in. No freeze/stamp action in new witnesses. Record current-source failures before product edits.

Source hypothesis: shell passes seat labels, but five gated child effects depend only on mount/action counters or card. Current API declarations require_operator for these five; queue/notices/send-posture remain open. Existing child cleanup uses live=false on unmount. Minimal proposed cure is a resolved-session read boundary around each gated sibling, keyed to tenant/operator/handle and, where relevant, selected card. Loading/error contexts hide/unmount prior facts; out runs the existing refused read. Equivalent identity objects preserve mounts; return after a non-readable context starts fresh reads. No whole-console remount; open panels and their drafts stay mounted. Existing action implementation, wording and guards remain intact.

Additional witnesses will use actual gated components within the production boundary: identity/card changes clear displayed facts, stale successes/refusals cannot replace the current context, loading/out/error clear old facts, returning to same identity refreshes, equivalent objects do not fetch again and preserve related drafts. The shell's public reads must remain open before whoami resolves. No fictional logout/expiry/cross-tab claim: the boundary only follows observed SeatState. useSeat overlap will be assessed, not redesigned absent a required ordinary witness.

Investigation skill reproduce-first method is used. Its global helper/telemetry/artifact-sync and filesystem-freeze side effects are outside this explicit bounded task; no install, global state or external sync will be run. Existing whole-module source comments are preserved; only an additive dated clarification may reconcile the Ledger comment with current API behavior. No broader report search or forbidden source reads.

Validation owed: meaningful red, focused controls, complete unchanged web suite and build, Python console lexicon/design/readability without checker edits, architecture map and all-five against ac26388c7d8173a6d0942dbbfb351a58ace913b3. Exact diff/numstat, commits with truthful contiguous trailers, final clean head and temporary dependency-link cleanup. Parent owns independent review and real-browser fixtures.


## Completed bounded implementation — 2026-09-28

Status: local implementation complete with independent review/browser limitations; no maker SAFE declaration. Original pre-code account above is preserved exactly as a 3292-byte prefix (SHA256 `486360558b613fdc2c59f427940b4ec16fca4626024eab349c426b1c7855ca51`). The historical PR-30 reports and branch remain unchanged.

### Source and failure account

Exact final head `10c831b2fe4dadd0937f688d24eb10c58ea532d5`, branch `codex/console-session-reads`, clean status. The original `codex/late-disposition-preflight` still points at `ae19132e9342c684167a677b56b9b5387204d11e`. Two additive commits, no rewrite:

- `4305a4e6`: tests only. Five actual-production-router/form witnesses all fail on unchanged ae production bytes. Ordinary mocked login and whoami succeed; actual masthead resolves to the fictional operator; each test then fails because its own gated sibling makes no new read. Exit 1, five failed/33 skipped. The complete original red output is retained below, not relabeled.
- `10c831b2fe4dadd0937f688d24eb10c58ea532d5`: bounded source cure and 27 additional context controls. Production source changes in one file only; no backend, auth/API/grant, action handler, hold duration, recipient, copy, CSS, ratification, guard, capability or ledger change.

The full unit since ae is two files, +270/-8: test +233/-2 (imports extended; every old test body preserved) and production +37/-6. A mechanical original-prefix comparison verified every preexisting test byte remains except the two import declarations; all new cases append after the old file. Source mapping follows and exact diff is embedded below.

| Existing panel | Read route | Old effect lifetime | Current context boundary |
| --- | --- | --- | --- |
| Escalations | GET /api/console/escalations | mount / resolved-action counter | observed seat identity |
| Quarantine | GET /api/console/quarantine | mount / readmission counter | observed seat identity |
| Dispatch | GET /api/console/dispatch | mount / action counter | observed seat identity |
| Holds | GET /api/console/cards/{card}/holds | selected card / action counter | observed seat identity + selected card |
| Ledger | GET /api/console/cards/{card}/ledger | selected card | observed seat identity + selected card |

The API's existing `require_operator` declarations establish that these five reads are gated. Shell comments alone were insufficient: the old Ledger open-read sentence is preserved and followed by a dated factual clarification. Queue, notices and send-posture are currently open GETs; CaseRoom, Storm and ThisSeat are not wrapped or remounted by this cure. PR-30 LateDisposition keeps its existing reviewed session behavior.

`SessionRead` returns no child for observed loading/error; for in/out it keys a React Fragment by identity plus optional card. Identity is tenant_id/operator_id/handle, never object reference or display_name. Signed-out children still read their guarded route and render its existing refusal. An identity/card change retires that affected child's read and action context synchronously; its unchanged effect cleanup ignores retired request successes and failures. Equivalent identity values preserve the existing child and draft. A return through loading/out/error to the same identity starts a new read. No provider state, credential, authority or cookie is manufactured by this key.

This is a narrow remount of each verified gated subtree, not a room remount. Related drafts are discarded when their actual identity/card context changes; stable-context drafts and unrelated open panels stay mounted. Client-side display behavior does not grant access: every request still meets unchanged server authorization. Neither access permissions nor action wire behavior changes.

`useSeat` is unchanged. The ordinary UI login path cannot start until initial whoami has resolved out; the tested login then triggers its existing refresh. No demonstrated dependent overlap required a new refresh ordering mechanism. This does not certify arbitrary direct concurrent refresh invocation, logout, expiry polling, cross-tab identity detection or session changes useSeat does not observe.

### Witness and validation results

New focused controls total **32 unittest-style Vitest cases**, split exactly:

- Five actual shell/router/form sign-in regressions, one per gated sibling; signed-in masthead plus reread, current content and removal of prior refusal. Each also checks all three open panel DOM nodes are real, remain identical, and have unchanged open-read request lists through sign-in; no freeze/stamp request.
- Five per-sibling settled-facts cases, each traversing observed loading, out and error and returning to the same identity with new reads.
- Five per-sibling cases where an old successful response arrives after a different operator's refusal.
- Five per-sibling cases where an old rejected request arrives after a different tenant's successful response.
- Five per-sibling cases clearing already displayed facts immediately on a changed handle while the next read remains pending.
- Three pending-dispatch cases, one each for loading/out/error, discarding an old success and refreshing when the same identity returns.
- Two card-context cases for Holds/Ledger, old reply discarded after selected-card refusal, return/read and immediate clearing of settled old-card facts.
- One equivalent-identity case preserving actual dispatch input-node identity and draft value while display_name changes, with no repeated fetch.
- One actual-shell case proving queue/notices/send-posture remain available before whoami resolves, with no gated sibling fetch during that unresolved context.

The first five were meaningful existing-source reds. After the source cure they passed (five passed/33 skipped); after added controls all32 passed/33 skipped. The complete final existing web suite runs all333 tests across11 files, with none removed or skipped: **333 passed**. This includes the existing ordinary mock action tests; new runtime/browser actions were not exercised. Existing jsdom scrollTo warnings remain in raw output and are not a browser-clean claim.

Other final-byte checks:

- `npm --prefix <W3>/web run build`: exit0; TypeScript + Vite8.2.0,117 modules,108ms Vite build. Assets index-rEseP39a.css15.28kB (gzip3.86kB), index-ZtrmBrha.js345.62kB (gzip102.42kB).
- `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest packages.spine.tests.test_console_lexicon packages.spine.tests.test_console_design packages.spine.tests.test_readability_floor`: exit0,41 tests (37 console design/lexicon +4 readability). Checker bytes unchanged; no new UI prose requiring a floor adjustment.
- `PYTHONDONTWRITEBYTECODE=1 python3 tools/archmap.py --check`: exit0, map byte-equal. No regeneration/write.
- `git diff --check ae19132 HEAD`: exit0, empty output.
- `PYTHONDONTWRITEBYTECODE=1 python3 evals/check_landing.py --base ac26388c7d8173a6d0942dbbfb351a58ace913b3 --head HEAD`: exit0, all five clean. Seven commits/nine paths is the cumulative PR-30 plus PR-34 source range, not nine paths authored in this correction. No sealed/never-open path touched; append-only standing files untouched; all seven commit trailers parsed; zero new digest claims; fictional-data check clean over965 added lines.

Pins observed before edits:

```text
CARD_SHA256 = "e6859954cfd6defc38cb2a1768b70a55060fa63f6e8075175727b415ed23923a"
512407f882187748aefa54ac0fb413b154f8800224cfa559200f72bf0179fd21  1_Vision.md
```

### Dependencies, cleanup, limits and handback

Dependency reuse checked source bytes, dependency checkout working bytes and that checkout's tracked HEAD bytes for both manifests before linking. SHA256 package.json `76a5b902b93edc8d79981a0d63c3bdd1825615fcf81a8c99b9605206dc5394ca`; package-lock.json `b30a76703eeea7bfed2cfbe86d07b469f69c5982fbf2c4df32f0d558372310ad`. Only the explicitly temporary W3 web/node_modules symlink was created, pointing to percard-sort-door's existing web/node_modules. Its exact ownership and target were asserted before unlinking after tests/build. Output: `OWNED_SYMLINK_REMOVED True TARGET_RETAINED True`. No install or manifest/lock edit.

No DB, server, browser or external resource was acquired by this task. No nested agent, global skill helper/sync/logger, forbidden source, retry of a rejected action or automatic approval rejection. Ordinary escalated local edits/test/cache/commit operations were approved. Exact branch and source status were checked after cleanup; clean. Generated ignored build output may remain for parent inspection. Preflight branch and all prior reports remain preserved.

Minor investigation command errors are not product failures: initial guessed Session.tsx, console.py and tools/architecture_map.py paths did not exist; exact file inventory then found useSeat inside ConsoleShell.tsx, api/console_api.py and tools/archmap.py. No affected validation was claimed from those unsuccessful reads.

Parent inspection recipe: same existing fixture and `/console?card=<fictional fixture card>` route, ordinary seeded sign-in form. Each of these five gated panels should reread after the masthead resolves. An unsealed fixture may truthfully return ledger404 rather than a fabricated record. Parent owns real browser/fixture runtime, independent source review and integration. No browser behavior, deployment, full backend oracle, CI, assistive-technology certification, capability/E* admission, logout/expiry/cross-tab behavior or founder scope decision is asserted here.

Durable local lesson: identity labels passed to a child do not invalidate that child's independent read effect. Scope read lifetimes to the actual observed context, preserving open panels and stable-context drafts. This is recorded here within the authorized evidence boundary, not synced externally.

Next step is armed by handback to root: inspect exact frozen tip and obtain independent nonmaker review. Explicit stop for this maker after report preservation; no further source edits without a new assignment.

### Exact final source diff and range counts

```diff
diff --git a/web/src/console/ConsoleShell.test.tsx b/web/src/console/ConsoleShell.test.tsx
index 1c12f128..451adabb 100644
--- a/web/src/console/ConsoleShell.test.tsx
+++ b/web/src/console/ConsoleShell.test.tsx
@@ -21,12 +21,18 @@
 // zero files; that guard now has something to hold. (The last two only
 // reached this directory when the door asked them to: they had been reading
 // the token sheet alone — the one file a builder never writes in.)
-import { fireEvent, render, screen, waitFor } from '@testing-library/react'
+import { act, fireEvent, render, screen, waitFor } from '@testing-library/react'
 import { RouterProvider, createMemoryHistory } from '@tanstack/react-router'
 import axe from 'axe-core'
 import { afterEach, describe, expect, it, vi } from 'vitest'
 
-import { FREEZE_HOLD_MS } from './ConsoleShell'
+import { FREEZE_HOLD_MS, SessionRead } from './ConsoleShell'
+import type { ComponentProps } from 'react'
+import { Dispatch } from './Dispatch'
+import { Escalations } from './Escalations'
+import { Holds } from './Holds'
+import { Ledger } from './Ledger'
+import { Quarantine } from './Quarantine'
 import { router } from '../router'
 
 // The masthead no longer renders a constant — it renders whatever
@@ -925,3 +931,228 @@ describe('W-1 — a LIST detail is no sentence, never "[object Object]"', () =>
       expect(said).not.toContain('[object Object]')
     }, 20000)
 })
+
+
+// PR-34 · 2026-09-28. Actual router and ordinary sign-in, no action controls.
+const READ_CARD = '11111111-2222-4333-8444-555555555555'
+const siblingReads = [
+  ['escalations', 'the last inch could not be read from this seat', 'No one is unreached'],
+  ['quarantine', 'what the machine destroyed could not be read from this seat', 'The machine has destroyed nothing'],
+  ['dispatch', 'the dispatch lane could not be read', 'Nothing waits on this lane'],
+  ['holds', 'what holds this card open could not be read', 'Nothing holds this card open'],
+  ['ledger', '✕ no ledger', 'Nothing is sealed under this card yet.'],
+] as const
+
+function siblingBody(name: string) {
+  if (name === 'escalations') return { escalations: [] }
+  if (name === 'quarantine') return { quarantined: [] }
+  if (name === 'dispatch') return { pages: [], assignments: [] }
+  if (name === 'holds') return { card_id: READ_CARD, overlay: 'none',
+    live_overlays: [], unserved: [], in_flight: [], open_tasks: [],
+    correction_holds: [], rest_holds: [] }
+  return { card_id: READ_CARD, entries: [], chain: { entries: 0, breaks: 0,
+    first_break: null, at: '2026-09-28T00:00:00Z', checked: ['canonical', 'chain'],
+    unchecked: ['merkle', 'timestamp', 'coverage'] } }
+}
+
+function openReadBody(url: string) {
+  if (url.endsWith('/queue')) return { rows: [], total: 0, assist_banner: null,
+    backlog: { waiting: 0, waiting_tripwire: 0, oldest_enqueued_at: null, waiting_deferred: 0 } }
+  if (url.endsWith('/notices')) return { card_id: READ_CARD, notices: [] }
+  return OPEN_POSTURE
+}
+
+describe('PR-34 existing gated reads follow ordinary sign-in', () => {
+  afterEach(() => window.history.replaceState({}, '', '/'))
+  it.each(siblingReads)('%s refreshes after the actual form resolves a seat', async (name, refused, current) => {
+    let signedIn = false
+    const calls: string[] = []
+    vi.spyOn(globalThis, 'fetch').mockImplementation((input) => {
+      const url = String(input)
+      calls.push(url)
+      if (url.endsWith('/session/login')) {
+        signedIn = true
+        return Promise.resolve(jsonResponse({}))
+      }
+      if (url.endsWith('/session/whoami')) return Promise.resolve(signedIn
+        ? jsonResponse(OPERATOR) : jsonResponse({}, 401))
+      const sibling = siblingReads.find(([leaf]) => url.endsWith('/' + leaf))
+      if (sibling) return Promise.resolve(signedIn
+        ? jsonResponse(siblingBody(sibling[0])) : jsonResponse({}, 401))
+      if (url.endsWith('/late-disposition')) return Promise.resolve(jsonResponse({}, 404))
+      return Promise.resolve(jsonResponse(openReadBody(url)))
+    })
+    window.history.replaceState({}, '', `/console?card=${READ_CARD}`)
+    const view = await at('/console')
+    await waitFor(() => expect(screen.getByText(refused)).toBeTruthy())
+    const before = calls.filter(url => url.endsWith('/' + name)).length
+    const openBefore = calls.filter(url => /\/(queue|notices|send-posture)$/.test(url))
+    const openNodes = ['.storm', '.caseroom', '.rail'].map(selector => view.container.querySelector(selector))
+    expect(openNodes.every(Boolean)).toBe(true)
+    fireEvent.change(screen.getByLabelText('Operator handle'), { target: { value: OPERATOR.handle } })
+    fireEvent.change(screen.getByLabelText('Password'), { target: { value: 'fictional-test-password' } })
+    fireEvent.click(screen.getByRole('button', { name: 'Sign in' }))
+    await waitFor(() => expect(screen.getByText(OPERATOR.seat)).toBeTruthy())
+    await waitFor(() => expect(calls.filter(url => url.endsWith('/' + name)).length).toBeGreaterThan(before))
+    await waitFor(() => expect(view.container.textContent).toContain(current))
+    expect(screen.queryByText(refused)).toBeNull()
+    expect(calls.filter(url => /\/(queue|notices|send-posture)$/.test(url))).toEqual(openBefore)
+    expect(['.storm', '.caseroom', '.rail'].map(selector => view.container.querySelector(selector))).toEqual(openNodes)
+    expect(calls.filter(url => url.includes('/freeze') || url.includes('/stamp'))).toEqual([])
+  })
+})
+
+
+type ReadSeat = ComponentProps<typeof SessionRead>['session']
+const READ_SEAT: ReadSeat = { at: 'in', who: OPERATOR }
+function siblingView(name: string, session: ReadSeat, cardId = READ_CARD) {
+  const seat = session.at === 'in' ? session.who : null
+  const child = name === 'escalations' ? <Escalations seat={seat} />
+    : name === 'quarantine' ? <Quarantine seat={seat} />
+    : name === 'dispatch' ? <Dispatch seat={seat} />
+    : name === 'holds' ? <Holds cardId={cardId} seat={seat} />
+    : <Ledger cardId={cardId} seat={seat} />
+  return <SessionRead session={session} cardId={name === 'holds' || name === 'ledger' ? cardId : undefined}>
+    {child}
+  </SessionRead>
+}
+function deferredRead() {
+  let resolve!: (r: Response) => void
+  let reject!: (e: Error) => void
+  const promise = new Promise<Response>((yes, no) => { resolve = yes; reject = no })
+  return { promise, resolve, reject }
+}
+
+describe('PR-34 gated read context lifetime', () => {
+  it.each(siblingReads)('%s clears resolved facts across loading, out and error; return refreshes', async (name, _refused, current) => {
+    const fetcher = vi.spyOn(globalThis, 'fetch')
+    let expectedReads = 0
+    const view = render(siblingView(name, { at: 'loading' }))
+    expect(fetcher).not.toHaveBeenCalled()
+    for (const state of ['loading', 'out', 'error'] as const) {
+      fetcher.mockResolvedValue(jsonResponse(siblingBody(name)))
+      view.rerender(siblingView(name, READ_SEAT))
+      await waitFor(() => expect(view.container.textContent).toContain(current))
+      expect(fetcher).toHaveBeenCalledTimes(++expectedReads)
+      fetcher.mockResolvedValue(jsonResponse({}, 401))
+      view.rerender(siblingView(name, { at: state }))
+      expect(view.container.textContent).not.toContain(current)
+      if (state === 'out') {
+        expectedReads++
+        await waitFor(() => expect(view.container.textContent).toContain(name === 'ledger' ? '✕ no ledger' : 'no operator is signed in'))
+      }
+      expect(fetcher).toHaveBeenCalledTimes(expectedReads)
+    }
+    fetcher.mockResolvedValue(jsonResponse(siblingBody(name)))
+    view.rerender(siblingView(name, READ_SEAT))
+    await waitFor(() => expect(view.container.textContent).toContain(current))
+    expect(fetcher).toHaveBeenCalledTimes(++expectedReads)
+  })
+
+  it.each(siblingReads)('%s ignores an old success after the next seat is refused', async (name, _refused, current) => {
+    const old = deferredRead()
+    const fetcher = vi.spyOn(globalThis, 'fetch').mockReturnValueOnce(old.promise)
+      .mockResolvedValueOnce(jsonResponse({ detail: 'current seat read refused' }, 403))
+    const view = render(siblingView(name, READ_SEAT))
+    view.rerender(siblingView(name, { at: 'in', who: { ...OPERATOR, operator_id: 'fictional-next' } }))
+    await waitFor(() => expect(view.container.textContent).toContain('current seat read refused'))
+    await act(async () => old.resolve(jsonResponse(siblingBody(name))))
+    expect(view.container.textContent).toContain('current seat read refused')
+    expect(view.container.textContent).not.toContain(current)
+    expect(fetcher).toHaveBeenCalledTimes(2)
+  })
+
+  it.each(siblingReads)('%s ignores an old rejection after the next seat succeeds', async (name, _refused, current) => {
+    const old = deferredRead()
+    vi.spyOn(globalThis, 'fetch').mockReturnValueOnce(old.promise)
+      .mockResolvedValueOnce(jsonResponse(siblingBody(name)))
+    const view = render(siblingView(name, READ_SEAT))
+    view.rerender(siblingView(name, { at: 'in', who: { ...OPERATOR, tenant_id: 'fictional-next-campus' } }))
+    await waitFor(() => expect(view.container.textContent).toContain(current))
+    await act(async () => old.reject(new Error('old seat read failed')))
+    expect(view.container.textContent).toContain(current)
+    expect(view.container.textContent).not.toContain('old seat read failed')
+  })
+
+  it.each(siblingReads)('%s clears settled facts before a different identity read resolves', async (name, _refused, current) => {
+    const next = deferredRead()
+    vi.spyOn(globalThis, 'fetch').mockResolvedValueOnce(jsonResponse(siblingBody(name)))
+      .mockReturnValueOnce(next.promise)
+    const view = render(siblingView(name, READ_SEAT))
+    await waitFor(() => expect(view.container.textContent).toContain(current))
+    view.rerender(siblingView(name, { at: 'in', who: { ...OPERATOR, handle: 'fictional-next-handle' } }))
+    expect(view.container.textContent).not.toContain(current)
+    await act(async () => next.resolve(jsonResponse({ detail: 'new read unavailable' }, 503)))
+    expect(view.container.textContent).toContain('new read unavailable')
+    expect(view.container.textContent).not.toContain(current)
+  })
+
+  it.each(['loading', 'out', 'error'] as const)('ignores a pending prior read in %s, then rereads the same identity', async (state) => {
+    const old = deferredRead()
+    const fetcher = vi.spyOn(globalThis, 'fetch').mockReturnValueOnce(old.promise)
+      .mockResolvedValue(jsonResponse({}, 401))
+    const view = render(siblingView('dispatch', READ_SEAT))
+    view.rerender(siblingView('dispatch', { at: state }))
+    await act(async () => old.resolve(jsonResponse(siblingBody('dispatch'))))
+    expect(view.container.textContent).not.toContain('Nothing waits on this lane')
+    fetcher.mockResolvedValue(jsonResponse(siblingBody('dispatch')))
+    view.rerender(siblingView('dispatch', READ_SEAT))
+    await waitFor(() => expect(view.container.textContent).toContain('Nothing waits on this lane'))
+    expect(fetcher).toHaveBeenCalledTimes(state === 'out' ? 3 : 2)
+  })
+
+  it.each(['holds', 'ledger'])('%s clears the previous card and discards its delayed reply', async (name) => {
+    const first = deferredRead()
+    const second = deferredRead()
+    const fetcher = vi.spyOn(globalThis, 'fetch').mockReturnValueOnce(first.promise)
+      .mockReturnValueOnce(second.promise)
+    const view = render(siblingView(name, READ_SEAT))
+    const nextCard = '22222222-2222-4333-8444-555555555555'
+    view.rerender(siblingView(name, READ_SEAT, nextCard))
+    expect(String(fetcher.mock.calls[1][0])).toContain(nextCard)
+    await act(async () => second.resolve(jsonResponse({ detail: 'selected card unavailable' }, 404)))
+    await act(async () => first.resolve(jsonResponse(siblingBody(name))))
+    expect(view.container.textContent).toContain('selected card unavailable')
+    expect(view.container.textContent).not.toContain(name === 'holds' ? 'Nothing holds this card open' : 'Nothing is sealed under this card yet.')
+    fetcher.mockResolvedValueOnce(jsonResponse(siblingBody(name)))
+    view.rerender(siblingView(name, READ_SEAT))
+    await waitFor(() => expect(view.container.textContent).toContain(name === 'holds' ? 'Nothing holds this card open' : 'Nothing is sealed under this card yet.'))
+    fetcher.mockReturnValueOnce(new Promise(() => {}))
+    view.rerender(siblingView(name, READ_SEAT, nextCard))
+    expect(view.container.textContent).toBe('')
+  })
+
+  it('preserves a dispatch draft and its DOM node across equivalent identity objects', async () => {
+    const fetcher = vi.spyOn(globalThis, 'fetch').mockResolvedValue(jsonResponse(siblingBody('dispatch')))
+    const view = render(siblingView('dispatch', READ_SEAT))
+    const input = await screen.findByLabelText('The seat that takes it') as HTMLInputElement
+    fireEvent.change(input, { target: { value: 'fictional-facilities-seat' } })
+    view.rerender(siblingView('dispatch', { at: 'in', who: { ...OPERATOR, display_name: 'Dean Rivera (desk)' } }))
+    expect(screen.getByLabelText('The seat that takes it')).toBe(input)
+    expect(input.value).toBe('fictional-facilities-seat')
+    expect(fetcher).toHaveBeenCalledTimes(1)
+  })
+
+  it('keeps open reads available while the shell seat is unresolved', async () => {
+    const seat = deferredRead()
+    const calls: string[] = []
+    vi.spyOn(globalThis, 'fetch').mockImplementation(input => {
+      const url = String(input)
+      calls.push(url)
+      if (url.endsWith('/session/whoami')) return seat.promise
+      return Promise.resolve(jsonResponse(openReadBody(url)))
+    })
+    window.history.replaceState({}, '', `/console?card=${READ_CARD}`)
+    const view = await at('/console')
+    await waitFor(() => expect(view.container.querySelector('.caseroom')).toBeTruthy())
+    for (const leaf of ['queue', 'notices', 'send-posture']) {
+      expect(calls.some(url => url.endsWith('/' + leaf))).toBe(true)
+    }
+    expect(calls.some(url => siblingReads.some(([leaf]) => url.endsWith('/' + leaf)))).toBe(false)
+    expect(view.container.querySelector('.storm')).toBeTruthy()
+    expect(view.container.querySelector('.rail')).toBeTruthy()
+    view.unmount()
+    await act(async () => seat.resolve(jsonResponse({}, 401)))
+    window.history.replaceState({}, '', '/')
+  })
+})
diff --git a/web/src/console/ConsoleShell.tsx b/web/src/console/ConsoleShell.tsx
index 756d823c..f251a70e 100644
--- a/web/src/console/ConsoleShell.tsx
+++ b/web/src/console/ConsoleShell.tsx
@@ -1,4 +1,4 @@
-import { useCallback, useEffect, useRef, useState } from 'react'
+import { Fragment, useCallback, useEffect, useRef, useState, type ReactNode } from 'react'
 
 import './console-tokens.css'
 import './console-shell.css'
@@ -63,6 +63,23 @@ type SeatState =
   | { at: 'out' }
   | { at: 'error' }
 
+// 2026-09-28 · PR-34: the five gated sibling reads must follow the seat
+// already observed by this shell. Retire only their own read/action context,
+// never the whole room or its open reads. Existing effect cleanup ignores
+// replies from the retired context. Equal identity fields preserve drafts;
+// loading/error unmount old facts, so a later return starts a fresh read.
+// Signed out still gets each route's existing refusal. This key conveys no
+// authority: the server resolves the cookie on every request.
+export function SessionRead({ session, cardId, children }: {
+  session: SeatState; cardId?: string; children: ReactNode
+}) {
+  if (session.at === 'loading' || session.at === 'error') return null
+  const identity = session.at === 'in'
+    ? [session.who.tenant_id, session.who.operator_id, session.who.handle]
+    : null
+  return <Fragment key={JSON.stringify([identity, cardId])}>{children}</Fragment>
+}
+
 // The masthead label for each state. LOADING renders nothing (§7.2 / §11-A5b:
 // materialize when it lands, never a spinner). SIGNED OUT says so plainly — a
 // seat with no one at it is a true state, not a blank. ERROR admits the read
@@ -800,7 +817,9 @@ export function ConsoleShell() {
               from this prop. (This read is itself gated (R3), so a signed-out
               browser meets the amber admission rather than a row; the prop
               still travels because the seat can go while the page is open.) */}
-          <Escalations seat={seat.at === 'in' ? seat.who : null} />
+          <SessionRead session={seat}>
+            <Escalations seat={seat.at === 'in' ? seat.who : null} />
+          </SessionRead>
           {/* WHAT THE MACHINE DESTROYED stands SECOND, and the order is a
               decision rather than a layout accident. Founder ruling C5-8 (the
               fifth council, 2026-08-14) put the quarantine here — *"§11-A42:
@@ -822,7 +841,9 @@ export function ConsoleShell() {
               overrules the machine, and a row offers no ceremony at all when
               nobody is signed in (DON'T 11). It is only a LABEL — the
               operator the server records comes from the signed cookie. */}
-          <Quarantine seat={seat.at === 'in' ? seat.who : null} />
+          <SessionRead session={seat}>
+            <Quarantine seat={seat.at === 'in' ? seat.who : null} />
+          </SessionRead>
           {/* SCREEN 2 · STORM — the operator queue, drawn whole (LOCKED by
               the founder 2026-08-11 "build it"; landed R-4, 2026-08-28:
               GET /api/console/queue, §10's read, BUILT server-side since
@@ -867,7 +888,9 @@ export function ConsoleShell() {
               offers no ceremony at all when nobody is signed in (DON'T 11).
               It is only a LABEL — the name the server records comes from
               the signed cookie, never from this prop. */}
-          <Dispatch seat={seat.at === 'in' ? seat.who : null} />
+          <SessionRead session={seat}>
+            <Dispatch seat={seat.at === 'in' ? seat.who : null} />
+          </SessionRead>
           {seat.at === 'out' && <SignIn onSignedIn={refresh} />}
           {/* THE SEAT TRAVELS INTO THE CASE-ROOM, because the act there names
               a human: the panel shows WHO will sign, and shows no signature
@@ -888,6 +911,10 @@ export function ConsoleShell() {
               the refusal under the proof's own filename — so the ledger
               withholds the link and says why. The READ above it stands
               regardless: the entries and the chain header are open. */}
+          {/* 2026-09-28 · PR-34 clarification: the preceding Ledger read
+              comment is historical. The current ledger GET requires an
+              operator (2026-08-27); its read now follows SessionRead too.
+              Queue, notice and send-posture GETs remain open. */}
           {/* THE HOLDS stand BETWEEN the case-room and the ledger, and the
               placement is a decision rather than a layout accident (THE
               LAST MILE · arc 1, his "close the loop before deploying it",
@@ -908,9 +935,13 @@ export function ConsoleShell() {
               prop. (This read is itself gated, born beside its two new
               acts, so a signed-out browser meets the amber admission
               rather than a row.) */}
-          {card && <Holds cardId={card} seat={seat.at === 'in' ? seat.who : null} />}
+          {card && <SessionRead session={seat} cardId={card}>
+            <Holds cardId={card} seat={seat.at === 'in' ? seat.who : null} />
+          </SessionRead>}
           {card && <LateDisposition cardId={card} session={seat} />}
-          {card && <Ledger cardId={card} seat={seat.at === 'in' ? seat.who : null} />}
+          {card && <SessionRead session={seat} cardId={card}>
+            <Ledger cardId={card} seat={seat.at === 'in' ? seat.who : null} />
+          </SessionRead>}
           {/* THE SEAT TRAVELS INTO THE RAIL SINCE R2, for the case-room's own
               reason: the `Sends` row now carries the FREEZE SWITCH, the act
               names the human who throws it, and a rail offers no ceremony at
```

```text
233	2	web/src/console/ConsoleShell.test.tsx
37	6	web/src/console/ConsoleShell.tsx

Cumulative range ac26388..HEAD:
20	3	ARCHITECTURE_MAP.md
16	0	packages/spine/api/console_api.py
177	0	packages/spine/console/disposition_read.py
194	0	packages/spine/tests/test_disposition_preflight.py
1	1	web/src/console/CaseRoom.tsx
233	2	web/src/console/ConsoleShell.test.tsx
39	6	web/src/console/ConsoleShell.tsx
165	0	web/src/console/LateDisposition.test.tsx
120	0	web/src/console/LateDisposition.tsx
```

### Full output: Initial existing-source RED

Command output preserved from `/private/tmp/console-session-red-4644.log`.

```text

> libration-member-web@0.1.0 test
> vitest run --reporter=verbose src/console/ConsoleShell.test.tsx -t PR-34


 RUN  v4.1.10 ~/.codex/worktrees/records-part14/Libration AI Platform/web

Not implemented: Window's scrollTo() method
 ↓ src/console/ConsoleShell.test.tsx > §6 — the two permanent strips > renders THE SANDBOX STRIP, which nothing rendered before
 ↓ src/console/ConsoleShell.test.tsx > §6 — the two permanent strips > keeps the STANDING SAFETY LINE above the console
 ↓ src/console/ConsoleShell.test.tsx > §6 — the masthead keeps the SESSION operator on screen (A14 closed) > renders the wordmark and the SESSION seat — never a constant
 ↓ src/console/ConsoleShell.test.tsx > §6 — the masthead keeps the SESSION operator on screen (A14 closed) > says NO OPERATOR SIGNED IN and offers sign-in when the session is absent
 ↓ src/console/ConsoleShell.test.tsx > §6 — the masthead keeps the SESSION operator on screen (A14 closed) > shows the RETIRED password door and the crossing that replaced it
 ↓ src/console/ConsoleShell.test.tsx > §6 — the masthead keeps the SESSION operator on screen (A14 closed) > admits it could not read the seat rather than showing a name
 ↓ src/console/ConsoleShell.test.tsx > §5.5 — the rail's `This seat` reads the send posture live > paints the card and materializes NOTHING while the read is in flight
 ↓ src/console/ConsoleShell.test.tsx > §5.5 — the rail's `This seat` reads the send posture live > renders the OPEN state in the seal register
 ↓ src/console/ConsoleShell.test.tsx > §5.5 — the rail's `This seat` reads the send posture live > renders a FROZEN switch with the named human and the reason
 ↓ src/console/ConsoleShell.test.tsx > §5.5 — the rail's `This seat` reads the send posture live > says NO EPISODE RECORDED rather than naming nobody
 ↓ src/console/ConsoleShell.test.tsx > §5.5 — the rail's `This seat` reads the send posture live > admits it could not read rather than claiming a state
 ↓ src/console/ConsoleShell.test.tsx > §5.5 — the rail's `This seat` reads the send posture live > admits it could not read when a 200 PARSES TO A FALSY BODY
 ↓ src/console/ConsoleShell.test.tsx > §5.5 — the rail's `This seat` reads the send posture live > REFUSES the four rows that have no read behind them
 ↓ src/console/ConsoleShell.test.tsx > §5.5 — the rail's `This seat` reads the send posture live > renders the LAST BEAT as an elapsed AGE, never a wall clock
 ↓ src/console/ConsoleShell.test.tsx > §5.5 — the rail's `This seat` reads the send posture live > says NO HEARTBEAT RECORDED when there is none — never amber, never blank
 ↓ src/console/ConsoleShell.test.tsx > axe — the necessary layer, never the sufficient one > finds no violation on /console, and REPORTS what it could not judge
 ↓ src/console/ConsoleShell.test.tsx > §5.8 — the freeze switch, built from the drawing > keeps the ACT BEHIND A COVER — nothing to hold until it is lifted
 ↓ src/console/ConsoleShell.test.tsx > §5.8 — the freeze switch, built from the drawing > states the CONSEQUENCE in his own words, and keeps it on screen
 ↓ src/console/ConsoleShell.test.tsx > §5.8 — the freeze switch, built from the drawing > refuses to arm without a typed reason
 ↓ src/console/ConsoleShell.test.tsx > §5.8 — the freeze switch, built from the drawing > commits NOTHING on an early release
 ↓ src/console/ConsoleShell.test.tsx > §5.8 — the freeze switch, built from the drawing > a full hold POSTS a reason and NOTHING that names a thrower
 ↓ src/console/ConsoleShell.test.tsx > §5.8 — the freeze switch, built from the drawing > never throws on Enter — pointer-hold or Space-hold only
 ↓ src/console/ConsoleShell.test.tsx > §5.8 — the freeze switch, built from the drawing > spends the DRAWN 3000ms and marks itself for reduced motion
 ↓ src/console/ConsoleShell.test.tsx > §5.8 — the freeze switch, built from the drawing > names the human the SERVER will record, on the button itself
 ↓ src/console/ConsoleShell.test.tsx > §5.8 — the freeze switch, built from the drawing > offers NO ACT AT ALL when nobody is at the seat
 ↓ src/console/ConsoleShell.test.tsx > §5.8 — the direction is the SWITCH's, never a toggle > offers only the LIFT on a frozen campus, and NOT in the alarm register
 ↓ src/console/ConsoleShell.test.tsx > §5.8 — the direction is the SWITCH's, never a toggle > offers the THROW under a PLATFORM freeze this seat does not own
 ↓ src/console/ConsoleShell.test.tsx > §5.8 — the direction is the SWITCH's, never a toggle > wears the ALARM REGISTER on the throw and only there
 ↓ src/console/ConsoleShell.test.tsx > §5.8 — the direction is the SWITCH's, never a toggle > flips the STANDING STRIP from the act's own answer
 ↓ src/console/ConsoleShell.test.tsx > §5.8 — the direction is the SWITCH's, never a toggle > shows the server's refusal quietly and leaves the switch WHERE IT WAS
 ↓ src/console/ConsoleShell.test.tsx > axe — the freeze switch > finds no violation on the throw face
 ↓ src/console/ConsoleShell.test.tsx > W-1 — a LIST detail is no sentence, never "[object Object]" > the freeze switch: a LIST detail earns the existing fallback
 ↓ src/console/ConsoleShell.test.tsx > W-1 — a LIST detail is no sentence, never "[object Object]" > the freeze switch: a STRING detail is still the server's own words
Not implemented: Window's scrollTo() method
 × src/console/ConsoleShell.test.tsx > PR-34 existing gated reads follow ordinary sign-in > escalations refreshes after the actual form resolves a seat 1121ms
   → expected 1 to be greater than 1

Ignored nodes: comments, script, style
[36m<html>[39m
  [36m<head />[39m
  [36m<body>[39m
    [36m<div>[39m
      [36m<header>[39m
        [36m<div[39m
          [33maria-label[39m=[32m"Emergency guidance"[39m
          [33mclass[39m=[32m"safety-line"[39m
          [33mrole[39m=[32m"note"[39m
        [36m>[39m
          [36m<strong>[39m
            [0mEmergency?[0m
          [36m</strong>[39m
          [0m Call [0m
          [36m<strong>[39m
            [0m911[0m
          [36m</strong>[39m
          [0m now, or Campus Safety at [0m
          [36m<strong>[39m
            [0m555-0199 (demo)[0m
          [36m</strong>[39m
          [0m. This page never waits on AI for an emergency.[0m
          [0m [0m
          [36m<a[39m
            [33mhref[39m=[32m"/emergency-help"[39m
          [36m>[39m
            [0mIs this an emergency?[0m
          [36m</a>[39m
        [36m</div>[39m
      [36m</header>[39m
      [36m<main[39m
        [33mclass[39m=[32m"console"[39m
      [36m>[39m
        [36m<div[39m
          [33mclass[39m=[32m"sandbox"[39m
        [36m>[39m
          [36m<b>[39m
            [0mSANDBOX[0m
          [36m</b>[39m
          [0m — non-production · every person and place is fictional · nothing here can reach a phone[0m
        [36m</div>[39m
        [36m<div[39m
          [33mclass[39m=[32m"surface"[39m
        [36m>[39m
          [36m<header[39m
            [33mclass[39m=[32m"mast"[39m
          [36m>[39m
            [36m<span[39m
              [33mclass[39m=[32m"wordmark"[39m
            [36m>[39m
              [0mLIBRATION[0m
            [36m</span>[39m
            [36m<span[39m
              [33mclass[39m=[32m"meta"[39m
            [36m>[39m
              [0mMeridian Ridge University (synthetic) · Dean Rivera[0m
            [36m</span>[39m
          [36m</header>[39m
          [36m<div[39m
            [33mclass[39m=[32m"room"[39m
          [36m>[39m
            [36m<section[39m
              [33maria-label[39m=[32m"Unreached — the last inch"[39m
              [33mclass[39m=[32m"escalations"[39m
            [36m>[39m
              [36m<p[39m
                [33mclass[39m=[32m"escrefused"[39m
                [33mrole[39m=[32m"status"[39m
              [36m>[39m
                [36m<b>[39m
                  [0mthe last inch could not be read from this seat[0m
                [36m</b>[39m
                [0m — no operator is signed in — the last inch names an unreached person, so it answers only to a witnessed seat[0m
              [36m</p>[39m
            [36m</section>[39m
            [36m<section[39m
              [33maria-label[39m=[32m"Destroyed — what the machine could not process"[39m
              [33mclass[39m=[32m"quarantine"[39m
            [36m>[39m
              [36m<p[39m
                [33mclass[39m=[32m"escrefused"[39m
                [33mrole[39m=[32m"status"[39m
              [36m>[39m
                [36m<b>[39m
                  [0mwhat the machine destroyed could not be read from this seat[0m
                [36m</b>[39m
                [0m — no operator is signed in — what a campus destroyed answers only to a witnessed seat[0m
              [36m</p>[39m
            [36m</section>[39m
            [36m<section[39m
              [33maria-label[39m=[32m"The queue — Screen 2, storm"[39m
              [33mclass[39m=[32m"storm"[39m
            [36m>[39m
              [36m<p[39m
                [33mclass[39m=[32m"esccalm"[39m
              [36m>[39m
                [0mno cards waiting[0m
              [36m</p>[39m
            [36m</section>[39m
            [36m<section[39m
              [33maria-label[39m=[32m"Dispatch — pages and assignments"[39m
              [33mclass[39m=[32m"dispatch"[39m
            [36m>[39m
              [36m<p[39m
                [33mclass[39m=[32m"escrefused"[39m
                [33mrole[39m=[32m"status"[39m
              [36m>[39m
                [36m<b>[39m
                  [0mthe dispatch lane could not be read[0m
                [36m</b>[39m
                [0m — no operator is signed in — pages and assignments answer only to a witnessed seat[0m
              [36m</p>[39m
            [36m</section>[39m
            [36m<section[39m
              [33mclass[39m=[32m"caseroom"[39m
            [36m>[39m
              [36m<p>[39m
                [0mNo notice has been drafted on this card yet.[0m
              [36m</p>[39m
            [36m</section>[39m
            [36m<section[39m
              [33maria-label[39m=[32m"What holds this card open"[39m
              [33mclass[39m=[32m"holds"[39m
            [36m>[39m
              [36m<p[39m
                [33mclass[39m=[32m"escrefused"[39m
                [33mrole[39m=[32m"status"[39m
              [36m>[39m
                [36m<b>[39m
                  [0mwhat holds this card open could not be read[0m
                [36m</b>[39m
                [0m — no operator is signed in — what holds a card open answers only to a witnessed seat[0m
              [36m</p>[39m
            [36m</section>[39m
            [36m<section[39m
              [33maria-label[39m=[32m"Late disposition facts"[39m
              [33mclass[39m=[32m"holds"[39m
            [36m>[39m
              [36m<p[39m
                [33mclass[39m=[32m"escrefused"[39m
                [33mrole[39m=[32m"status"[39m
              [36m>[39m
                [36m<b>[39m
                  [0mLate disposition facts could not be read[0m
                [36m</b>[39m
                [0m — [0m
                [0mRead unavailable (404).[0m
              [36m</p>[39m
            [36m</section>[39m
            [36m<section[39m
              [33mclass[39m=[32m"ledgrid"[39m
            [36m>[39m
              [36m<div[39m
                [33mclass[39m=[32m"who"[39m
              [36m>[39m
                [36m<b>[39m
                  [0m✕ no ledger[0m
                [36m</b>[39m
                [0m — the read failed (401)[0m
              [36m</div>[39m
            [36m</section>[39m
            [36m<aside[39m
              [33mclass[39m=[32m"rail"[39m
            [36m>[39m
              [36m<div[39m
                [33mclass[39m=[32m"card railcard"[39m
              [36m>[39m
                [36m<h4>[39m
                  [0mThis seat[0m
                [36m</h4>[39m
                [36m<div[39m
                  [33mclass[39m=[32m"kv"[39m
                [36m>[39m
                  [36m<span[39m
                    [33mclass[39m=[32m"k"[39m
                  [36m>[39m
                    [0mSends[0m
                  [36m</span>[39m
                  [36m<span[39m
                    [33mclass[39m=[32m"v seal"[39m
                  ...
Not implemented: Window's scrollTo() method
 × src/console/ConsoleShell.test.tsx > PR-34 existing gated reads follow ordinary sign-in > quarantine refreshes after the actual form resolves a seat 1030ms
   → expected 1 to be greater than 1

Ignored nodes: comments, script, style
[36m<html>[39m
  [36m<head />[39m
  [36m<body>[39m
    [36m<div>[39m
      [36m<header>[39m
        [36m<div[39m
          [33maria-label[39m=[32m"Emergency guidance"[39m
          [33mclass[39m=[32m"safety-line"[39m
          [33mrole[39m=[32m"note"[39m
        [36m>[39m
          [36m<strong>[39m
            [0mEmergency?[0m
          [36m</strong>[39m
          [0m Call [0m
          [36m<strong>[39m
            [0m911[0m
          [36m</strong>[39m
          [0m now, or Campus Safety at [0m
          [36m<strong>[39m
            [0m555-0199 (demo)[0m
          [36m</strong>[39m
          [0m. This page never waits on AI for an emergency.[0m
          [0m [0m
          [36m<a[39m
            [33mhref[39m=[32m"/emergency-help"[39m
          [36m>[39m
            [0mIs this an emergency?[0m
          [36m</a>[39m
        [36m</div>[39m
      [36m</header>[39m
      [36m<main[39m
        [33mclass[39m=[32m"console"[39m
      [36m>[39m
        [36m<div[39m
          [33mclass[39m=[32m"sandbox"[39m
        [36m>[39m
          [36m<b>[39m
            [0mSANDBOX[0m
          [36m</b>[39m
          [0m — non-production · every person and place is fictional · nothing here can reach a phone[0m
        [36m</div>[39m
        [36m<div[39m
          [33mclass[39m=[32m"surface"[39m
        [36m>[39m
          [36m<header[39m
            [33mclass[39m=[32m"mast"[39m
          [36m>[39m
            [36m<span[39m
              [33mclass[39m=[32m"wordmark"[39m
            [36m>[39m
              [0mLIBRATION[0m
            [36m</span>[39m
            [36m<span[39m
              [33mclass[39m=[32m"meta"[39m
            [36m>[39m
              [0mMeridian Ridge University (synthetic) · Dean Rivera[0m
            [36m</span>[39m
          [36m</header>[39m
          [36m<div[39m
            [33mclass[39m=[32m"room"[39m
          [36m>[39m
            [36m<section[39m
              [33maria-label[39m=[32m"Unreached — the last inch"[39m
              [33mclass[39m=[32m"escalations"[39m
            [36m>[39m
              [36m<p[39m
                [33mclass[39m=[32m"escrefused"[39m
                [33mrole[39m=[32m"status"[39m
              [36m>[39m
                [36m<b>[39m
                  [0mthe last inch could not be read from this seat[0m
                [36m</b>[39m
                [0m — no operator is signed in — the last inch names an unreached person, so it answers only to a witnessed seat[0m
              [36m</p>[39m
            [36m</section>[39m
            [36m<section[39m
              [33maria-label[39m=[32m"Destroyed — what the machine could not process"[39m
              [33mclass[39m=[32m"quarantine"[39m
            [36m>[39m
              [36m<p[39m
                [33mclass[39m=[32m"escrefused"[39m
                [33mrole[39m=[32m"status"[39m
              [36m>[39m
                [36m<b>[39m
                  [0mwhat the machine destroyed could not be read from this seat[0m
                [36m</b>[39m
                [0m — no operator is signed in — what a campus destroyed answers only to a witnessed seat[0m
              [36m</p>[39m
            [36m</section>[39m
            [36m<section[39m
              [33maria-label[39m=[32m"The queue — Screen 2, storm"[39m
              [33mclass[39m=[32m"storm"[39m
            [36m>[39m
              [36m<p[39m
                [33mclass[39m=[32m"esccalm"[39m
              [36m>[39m
                [0mno cards waiting[0m
              [36m</p>[39m
            [36m</section>[39m
            [36m<section[39m
              [33maria-label[39m=[32m"Dispatch — pages and assignments"[39m
              [33mclass[39m=[32m"dispatch"[39m
            [36m>[39m
              [36m<p[39m
                [33mclass[39m=[32m"escrefused"[39m
                [33mrole[39m=[32m"status"[39m
              [36m>[39m
                [36m<b>[39m
                  [0mthe dispatch lane could not be read[0m
                [36m</b>[39m
                [0m — no operator is signed in — pages and assignments answer only to a witnessed seat[0m
              [36m</p>[39m
            [36m</section>[39m
            [36m<section[39m
              [33mclass[39m=[32m"caseroom"[39m
            [36m>[39m
              [36m<p>[39m
                [0mNo notice has been drafted on this card yet.[0m
              [36m</p>[39m
            [36m</section>[39m
            [36m<section[39m
              [33maria-label[39m=[32m"What holds this card open"[39m
              [33mclass[39m=[32m"holds"[39m
            [36m>[39m
              [36m<p[39m
                [33mclass[39m=[32m"escrefused"[39m
                [33mrole[39m=[32m"status"[39m
              [36m>[39m
                [36m<b>[39m
                  [0mwhat holds this card open could not be read[0m
                [36m</b>[39m
                [0m — no operator is signed in — what holds a card open answers only to a witnessed seat[0m
              [36m</p>[39m
            [36m</section>[39m
            [36m<section[39m
              [33maria-label[39m=[32m"Late disposition facts"[39m
              [33mclass[39m=[32m"holds"[39m
            [36m>[39m
              [36m<p[39m
                [33mclass[39m=[32m"escrefused"[39m
                [33mrole[39m=[32m"status"[39m
              [36m>[39m
                [36m<b>[39m
                  [0mLate disposition facts could not be read[0m
                [36m</b>[39m
                [0m — [0m
                [0mRead unavailable (404).[0m
              [36m</p>[39m
            [36m</section>[39m
            [36m<section[39m
              [33mclass[39m=[32m"ledgrid"[39m
            [36m>[39m
              [36m<div[39m
                [33mclass[39m=[32m"who"[39m
              [36m>[39m
                [36m<b>[39m
                  [0m✕ no ledger[0m
                [36m</b>[39m
                [0m — the read failed (401)[0m
              [36m</div>[39m
            [36m</section>[39m
            [36m<aside[39m
              [33mclass[39m=[32m"rail"[39m
            [36m>[39m
              [36m<div[39m
                [33mclass[39m=[32m"card railcard"[39m
              [36m>[39m
                [36m<h4>[39m
                  [0mThis seat[0m
                [36m</h4>[39m
                [36m<div[39m
                  [33mclass[39m=[32m"kv"[39m
                [36m>[39m
                  [36m<span[39m
                    [33mclass[39m=[32m"k"[39m
                  [36m>[39m
                    [0mSends[0m
                  [36m</span>[39m
                  [36m<span[39m
                    [33mclass[39m=[32m"v seal"[39m
                  ...
Not implemented: Window's scrollTo() method
 × src/console/ConsoleShell.test.tsx > PR-34 existing gated reads follow ordinary sign-in > dispatch refreshes after the actual form resolves a seat 1030ms
   → expected 1 to be greater than 1

Ignored nodes: comments, script, style
[36m<html>[39m
  [36m<head />[39m
  [36m<body>[39m
    [36m<div>[39m
      [36m<header>[39m
        [36m<div[39m
          [33maria-label[39m=[32m"Emergency guidance"[39m
          [33mclass[39m=[32m"safety-line"[39m
          [33mrole[39m=[32m"note"[39m
        [36m>[39m
          [36m<strong>[39m
            [0mEmergency?[0m
          [36m</strong>[39m
          [0m Call [0m
          [36m<strong>[39m
            [0m911[0m
          [36m</strong>[39m
          [0m now, or Campus Safety at [0m
          [36m<strong>[39m
            [0m555-0199 (demo)[0m
          [36m</strong>[39m
          [0m. This page never waits on AI for an emergency.[0m
          [0m [0m
          [36m<a[39m
            [33mhref[39m=[32m"/emergency-help"[39m
          [36m>[39m
            [0mIs this an emergency?[0m
          [36m</a>[39m
        [36m</div>[39m
      [36m</header>[39m
      [36m<main[39m
        [33mclass[39m=[32m"console"[39m
      [36m>[39m
        [36m<div[39m
          [33mclass[39m=[32m"sandbox"[39m
        [36m>[39m
          [36m<b>[39m
            [0mSANDBOX[0m
          [36m</b>[39m
          [0m — non-production · every person and place is fictional · nothing here can reach a phone[0m
        [36m</div>[39m
        [36m<div[39m
          [33mclass[39m=[32m"surface"[39m
        [36m>[39m
          [36m<header[39m
            [33mclass[39m=[32m"mast"[39m
          [36m>[39m
            [36m<span[39m
              [33mclass[39m=[32m"wordmark"[39m
            [36m>[39m
              [0mLIBRATION[0m
            [36m</span>[39m
            [36m<span[39m
              [33mclass[39m=[32m"meta"[39m
            [36m>[39m
              [0mMeridian Ridge University (synthetic) · Dean Rivera[0m
            [36m</span>[39m
          [36m</header>[39m
          [36m<div[39m
            [33mclass[39m=[32m"room"[39m
          [36m>[39m
            [36m<section[39m
              [33maria-label[39m=[32m"Unreached — the last inch"[39m
              [33mclass[39m=[32m"escalations"[39m
            [36m>[39m
              [36m<p[39m
                [33mclass[39m=[32m"escrefused"[39m
                [33mrole[39m=[32m"status"[39m
              [36m>[39m
                [36m<b>[39m
                  [0mthe last inch could not be read from this seat[0m
                [36m</b>[39m
                [0m — no operator is signed in — the last inch names an unreached person, so it answers only to a witnessed seat[0m
              [36m</p>[39m
            [36m</section>[39m
            [36m<section[39m
              [33maria-label[39m=[32m"Destroyed — what the machine could not process"[39m
              [33mclass[39m=[32m"quarantine"[39m
            [36m>[39m
              [36m<p[39m
                [33mclass[39m=[32m"escrefused"[39m
                [33mrole[39m=[32m"status"[39m
              [36m>[39m
                [36m<b>[39m
                  [0mwhat the machine destroyed could not be read from this seat[0m
                [36m</b>[39m
                [0m — no operator is signed in — what a campus destroyed answers only to a witnessed seat[0m
              [36m</p>[39m
            [36m</section>[39m
            [36m<section[39m
              [33maria-label[39m=[32m"The queue — Screen 2, storm"[39m
              [33mclass[39m=[32m"storm"[39m
            [36m>[39m
              [36m<p[39m
                [33mclass[39m=[32m"esccalm"[39m
              [36m>[39m
                [0mno cards waiting[0m
              [36m</p>[39m
            [36m</section>[39m
            [36m<section[39m
              [33maria-label[39m=[32m"Dispatch — pages and assignments"[39m
              [33mclass[39m=[32m"dispatch"[39m
            [36m>[39m
              [36m<p[39m
                [33mclass[39m=[32m"escrefused"[39m
                [33mrole[39m=[32m"status"[39m
              [36m>[39m
                [36m<b>[39m
                  [0mthe dispatch lane could not be read[0m
                [36m</b>[39m
                [0m — no operator is signed in — pages and assignments answer only to a witnessed seat[0m
              [36m</p>[39m
            [36m</section>[39m
            [36m<section[39m
              [33mclass[39m=[32m"caseroom"[39m
            [36m>[39m
              [36m<p>[39m
                [0mNo notice has been drafted on this card yet.[0m
              [36m</p>[39m
            [36m</section>[39m
            [36m<section[39m
              [33maria-label[39m=[32m"What holds this card open"[39m
              [33mclass[39m=[32m"holds"[39m
            [36m>[39m
              [36m<p[39m
                [33mclass[39m=[32m"escrefused"[39m
                [33mrole[39m=[32m"status"[39m
              [36m>[39m
                [36m<b>[39m
                  [0mwhat holds this card open could not be read[0m
                [36m</b>[39m
                [0m — no operator is signed in — what holds a card open answers only to a witnessed seat[0m
              [36m</p>[39m
            [36m</section>[39m
            [36m<section[39m
              [33maria-label[39m=[32m"Late disposition facts"[39m
              [33mclass[39m=[32m"holds"[39m
            [36m>[39m
              [36m<p[39m
                [33mclass[39m=[32m"escrefused"[39m
                [33mrole[39m=[32m"status"[39m
              [36m>[39m
                [36m<b>[39m
                  [0mLate disposition facts could not be read[0m
                [36m</b>[39m
                [0m — [0m
                [0mRead unavailable (404).[0m
              [36m</p>[39m
            [36m</section>[39m
            [36m<section[39m
              [33mclass[39m=[32m"ledgrid"[39m
            [36m>[39m
              [36m<div[39m
                [33mclass[39m=[32m"who"[39m
              [36m>[39m
                [36m<b>[39m
                  [0m✕ no ledger[0m
                [36m</b>[39m
                [0m — the read failed (401)[0m
              [36m</div>[39m
            [36m</section>[39m
            [36m<aside[39m
              [33mclass[39m=[32m"rail"[39m
            [36m>[39m
              [36m<div[39m
                [33mclass[39m=[32m"card railcard"[39m
              [36m>[39m
                [36m<h4>[39m
                  [0mThis seat[0m
                [36m</h4>[39m
                [36m<div[39m
                  [33mclass[39m=[32m"kv"[39m
                [36m>[39m
                  [36m<span[39m
                    [33mclass[39m=[32m"k"[39m
                  [36m>[39m
                    [0mSends[0m
                  [36m</span>[39m
                  [36m<span[39m
                    [33mclass[39m=[32m"v seal"[39m
                  ...
Not implemented: Window's scrollTo() method
 × src/console/ConsoleShell.test.tsx > PR-34 existing gated reads follow ordinary sign-in > holds refreshes after the actual form resolves a seat 1028ms
   → expected 1 to be greater than 1

Ignored nodes: comments, script, style
[36m<html>[39m
  [36m<head />[39m
  [36m<body>[39m
    [36m<div>[39m
      [36m<header>[39m
        [36m<div[39m
          [33maria-label[39m=[32m"Emergency guidance"[39m
          [33mclass[39m=[32m"safety-line"[39m
          [33mrole[39m=[32m"note"[39m
        [36m>[39m
          [36m<strong>[39m
            [0mEmergency?[0m
          [36m</strong>[39m
          [0m Call [0m
          [36m<strong>[39m
            [0m911[0m
          [36m</strong>[39m
          [0m now, or Campus Safety at [0m
          [36m<strong>[39m
            [0m555-0199 (demo)[0m
          [36m</strong>[39m
          [0m. This page never waits on AI for an emergency.[0m
          [0m [0m
          [36m<a[39m
            [33mhref[39m=[32m"/emergency-help"[39m
          [36m>[39m
            [0mIs this an emergency?[0m
          [36m</a>[39m
        [36m</div>[39m
      [36m</header>[39m
      [36m<main[39m
        [33mclass[39m=[32m"console"[39m
      [36m>[39m
        [36m<div[39m
          [33mclass[39m=[32m"sandbox"[39m
        [36m>[39m
          [36m<b>[39m
            [0mSANDBOX[0m
          [36m</b>[39m
          [0m — non-production · every person and place is fictional · nothing here can reach a phone[0m
        [36m</div>[39m
        [36m<div[39m
          [33mclass[39m=[32m"surface"[39m
        [36m>[39m
          [36m<header[39m
            [33mclass[39m=[32m"mast"[39m
          [36m>[39m
            [36m<span[39m
              [33mclass[39m=[32m"wordmark"[39m
            [36m>[39m
              [0mLIBRATION[0m
            [36m</span>[39m
            [36m<span[39m
              [33mclass[39m=[32m"meta"[39m
            [36m>[39m
              [0mMeridian Ridge University (synthetic) · Dean Rivera[0m
            [36m</span>[39m
          [36m</header>[39m
          [36m<div[39m
            [33mclass[39m=[32m"room"[39m
          [36m>[39m
            [36m<section[39m
              [33maria-label[39m=[32m"Unreached — the last inch"[39m
              [33mclass[39m=[32m"escalations"[39m
            [36m>[39m
              [36m<p[39m
                [33mclass[39m=[32m"escrefused"[39m
                [33mrole[39m=[32m"status"[39m
              [36m>[39m
                [36m<b>[39m
                  [0mthe last inch could not be read from this seat[0m
                [36m</b>[39m
                [0m — no operator is signed in — the last inch names an unreached person, so it answers only to a witnessed seat[0m
              [36m</p>[39m
            [36m</section>[39m
            [36m<section[39m
              [33maria-label[39m=[32m"Destroyed — what the machine could not process"[39m
              [33mclass[39m=[32m"quarantine"[39m
            [36m>[39m
              [36m<p[39m
                [33mclass[39m=[32m"escrefused"[39m
                [33mrole[39m=[32m"status"[39m
              [36m>[39m
                [36m<b>[39m
                  [0mwhat the machine destroyed could not be read from this seat[0m
                [36m</b>[39m
                [0m — no operator is signed in — what a campus destroyed answers only to a witnessed seat[0m
              [36m</p>[39m
            [36m</section>[39m
            [36m<section[39m
              [33maria-label[39m=[32m"The queue — Screen 2, storm"[39m
              [33mclass[39m=[32m"storm"[39m
            [36m>[39m
              [36m<p[39m
                [33mclass[39m=[32m"esccalm"[39m
              [36m>[39m
                [0mno cards waiting[0m
              [36m</p>[39m
            [36m</section>[39m
            [36m<section[39m
              [33maria-label[39m=[32m"Dispatch — pages and assignments"[39m
              [33mclass[39m=[32m"dispatch"[39m
            [36m>[39m
              [36m<p[39m
                [33mclass[39m=[32m"escrefused"[39m
                [33mrole[39m=[32m"status"[39m
              [36m>[39m
                [36m<b>[39m
                  [0mthe dispatch lane could not be read[0m
                [36m</b>[39m
                [0m — no operator is signed in — pages and assignments answer only to a witnessed seat[0m
              [36m</p>[39m
            [36m</section>[39m
            [36m<section[39m
              [33mclass[39m=[32m"caseroom"[39m
            [36m>[39m
              [36m<p>[39m
                [0mNo notice has been drafted on this card yet.[0m
              [36m</p>[39m
            [36m</section>[39m
            [36m<section[39m
              [33maria-label[39m=[32m"What holds this card open"[39m
              [33mclass[39m=[32m"holds"[39m
            [36m>[39m
              [36m<p[39m
                [33mclass[39m=[32m"escrefused"[39m
                [33mrole[39m=[32m"status"[39m
              [36m>[39m
                [36m<b>[39m
                  [0mwhat holds this card open could not be read[0m
                [36m</b>[39m
                [0m — no operator is signed in — what holds a card open answers only to a witnessed seat[0m
              [36m</p>[39m
            [36m</section>[39m
            [36m<section[39m
              [33maria-label[39m=[32m"Late disposition facts"[39m
              [33mclass[39m=[32m"holds"[39m
            [36m>[39m
              [36m<p[39m
                [33mclass[39m=[32m"escrefused"[39m
                [33mrole[39m=[32m"status"[39m
              [36m>[39m
                [36m<b>[39m
                  [0mLate disposition facts could not be read[0m
                [36m</b>[39m
                [0m — [0m
                [0mRead unavailable (404).[0m
              [36m</p>[39m
            [36m</section>[39m
            [36m<section[39m
              [33mclass[39m=[32m"ledgrid"[39m
            [36m>[39m
              [36m<div[39m
                [33mclass[39m=[32m"who"[39m
              [36m>[39m
                [36m<b>[39m
                  [0m✕ no ledger[0m
                [36m</b>[39m
                [0m — the read failed (401)[0m
              [36m</div>[39m
            [36m</section>[39m
            [36m<aside[39m
              [33mclass[39m=[32m"rail"[39m
            [36m>[39m
              [36m<div[39m
                [33mclass[39m=[32m"card railcard"[39m
              [36m>[39m
                [36m<h4>[39m
                  [0mThis seat[0m
                [36m</h4>[39m
                [36m<div[39m
                  [33mclass[39m=[32m"kv"[39m
                [36m>[39m
                  [36m<span[39m
                    [33mclass[39m=[32m"k"[39m
                  [36m>[39m
                    [0mSends[0m
                  [36m</span>[39m
                  [36m<span[39m
                    [33mclass[39m=[32m"v seal"[39m
                  ...
 × src/console/ConsoleShell.test.tsx > PR-34 existing gated reads follow ordinary sign-in > ledger refreshes after the actual form resolves a seat 1026ms
   → expected 1 to be greater than 1

Ignored nodes: comments, script, style
[36m<html>[39m
  [36m<head />[39m
  [36m<body>[39m
    [36m<div>[39m
      [36m<header>[39m
        [36m<div[39m
          [33maria-label[39m=[32m"Emergency guidance"[39m
          [33mclass[39m=[32m"safety-line"[39m
          [33mrole[39m=[32m"note"[39m
        [36m>[39m
          [36m<strong>[39m
            [0mEmergency?[0m
          [36m</strong>[39m
          [0m Call [0m
          [36m<strong>[39m
            [0m911[0m
          [36m</strong>[39m
          [0m now, or Campus Safety at [0m
          [36m<strong>[39m
            [0m555-0199 (demo)[0m
          [36m</strong>[39m
          [0m. This page never waits on AI for an emergency.[0m
          [0m [0m
          [36m<a[39m
            [33mhref[39m=[32m"/emergency-help"[39m
          [36m>[39m
            [0mIs this an emergency?[0m
          [36m</a>[39m
        [36m</div>[39m
      [36m</header>[39m
      [36m<main[39m
        [33mclass[39m=[32m"console"[39m
      [36m>[39m
        [36m<div[39m
          [33mclass[39m=[32m"sandbox"[39m
        [36m>[39m
          [36m<b>[39m
            [0mSANDBOX[0m
          [36m</b>[39m
          [0m — non-production · every person and place is fictional · nothing here can reach a phone[0m
        [36m</div>[39m
        [36m<div[39m
          [33mclass[39m=[32m"surface"[39m
        [36m>[39m
          [36m<header[39m
            [33mclass[39m=[32m"mast"[39m
          [36m>[39m
            [36m<span[39m
              [33mclass[39m=[32m"wordmark"[39m
            [36m>[39m
              [0mLIBRATION[0m
            [36m</span>[39m
            [36m<span[39m
              [33mclass[39m=[32m"meta"[39m
            [36m>[39m
              [0mMeridian Ridge University (synthetic) · Dean Rivera[0m
            [36m</span>[39m
          [36m</header>[39m
          [36m<div[39m
            [33mclass[39m=[32m"room"[39m
          [36m>[39m
            [36m<section[39m
              [33maria-label[39m=[32m"Unreached — the last inch"[39m
              [33mclass[39m=[32m"escalations"[39m
            [36m>[39m
              [36m<p[39m
                [33mclass[39m=[32m"escrefused"[39m
                [33mrole[39m=[32m"status"[39m
              [36m>[39m
                [36m<b>[39m
                  [0mthe last inch could not be read from this seat[0m
                [36m</b>[39m
                [0m — no operator is signed in — the last inch names an unreached person, so it answers only to a witnessed seat[0m
              [36m</p>[39m
            [36m</section>[39m
            [36m<section[39m
              [33maria-label[39m=[32m"Destroyed — what the machine could not process"[39m
              [33mclass[39m=[32m"quarantine"[39m
            [36m>[39m
              [36m<p[39m
                [33mclass[39m=[32m"escrefused"[39m
                [33mrole[39m=[32m"status"[39m
              [36m>[39m
                [36m<b>[39m
                  [0mwhat the machine destroyed could not be read from this seat[0m
                [36m</b>[39m
                [0m — no operator is signed in — what a campus destroyed answers only to a witnessed seat[0m
              [36m</p>[39m
            [36m</section>[39m
            [36m<section[39m
              [33maria-label[39m=[32m"The queue — Screen 2, storm"[39m
              [33mclass[39m=[32m"storm"[39m
            [36m>[39m
              [36m<p[39m
                [33mclass[39m=[32m"esccalm"[39m
              [36m>[39m
                [0mno cards waiting[0m
              [36m</p>[39m
            [36m</section>[39m
            [36m<section[39m
              [33maria-label[39m=[32m"Dispatch — pages and assignments"[39m
              [33mclass[39m=[32m"dispatch"[39m
            [36m>[39m
              [36m<p[39m
                [33mclass[39m=[32m"escrefused"[39m
                [33mrole[39m=[32m"status"[39m
              [36m>[39m
                [36m<b>[39m
                  [0mthe dispatch lane could not be read[0m
                [36m</b>[39m
                [0m — no operator is signed in — pages and assignments answer only to a witnessed seat[0m
              [36m</p>[39m
            [36m</section>[39m
            [36m<section[39m
              [33mclass[39m=[32m"caseroom"[39m
            [36m>[39m
              [36m<p>[39m
                [0mNo notice has been drafted on this card yet.[0m
              [36m</p>[39m
            [36m</section>[39m
            [36m<section[39m
              [33maria-label[39m=[32m"What holds this card open"[39m
              [33mclass[39m=[32m"holds"[39m
            [36m>[39m
              [36m<p[39m
                [33mclass[39m=[32m"escrefused"[39m
                [33mrole[39m=[32m"status"[39m
              [36m>[39m
                [36m<b>[39m
                  [0mwhat holds this card open could not be read[0m
                [36m</b>[39m
                [0m — no operator is signed in — what holds a card open answers only to a witnessed seat[0m
              [36m</p>[39m
            [36m</section>[39m
            [36m<section[39m
              [33maria-label[39m=[32m"Late disposition facts"[39m
              [33mclass[39m=[32m"holds"[39m
            [36m>[39m
              [36m<p[39m
                [33mclass[39m=[32m"escrefused"[39m
                [33mrole[39m=[32m"status"[39m
              [36m>[39m
                [36m<b>[39m
                  [0mLate disposition facts could not be read[0m
                [36m</b>[39m
                [0m — [0m
                [0mRead unavailable (404).[0m
              [36m</p>[39m
            [36m</section>[39m
            [36m<section[39m
              [33mclass[39m=[32m"ledgrid"[39m
            [36m>[39m
              [36m<div[39m
                [33mclass[39m=[32m"who"[39m
              [36m>[39m
                [36m<b>[39m
                  [0m✕ no ledger[0m
                [36m</b>[39m
                [0m — the read failed (401)[0m
              [36m</div>[39m
            [36m</section>[39m
            [36m<aside[39m
              [33mclass[39m=[32m"rail"[39m
            [36m>[39m
              [36m<div[39m
                [33mclass[39m=[32m"card railcard"[39m
              [36m>[39m
                [36m<h4>[39m
                  [0mThis seat[0m
                [36m</h4>[39m
                [36m<div[39m
                  [33mclass[39m=[32m"kv"[39m
                [36m>[39m
                  [36m<span[39m
                    [33mclass[39m=[32m"k"[39m
                  [36m>[39m
                    [0mSends[0m
                  [36m</span>[39m
                  [36m<span[39m
                    [33mclass[39m=[32m"v seal"[39m
                  ...

⎯⎯⎯⎯⎯⎯⎯ Failed Tests 5 ⎯⎯⎯⎯⎯⎯⎯

 FAIL  src/console/ConsoleShell.test.tsx > PR-34 existing gated reads follow ordinary sign-in > escalations refreshes after the actual form resolves a seat
 FAIL  src/console/ConsoleShell.test.tsx > PR-34 existing gated reads follow ordinary sign-in > quarantine refreshes after the actual form resolves a seat
 FAIL  src/console/ConsoleShell.test.tsx > PR-34 existing gated reads follow ordinary sign-in > dispatch refreshes after the actual form resolves a seat
 FAIL  src/console/ConsoleShell.test.tsx > PR-34 existing gated reads follow ordinary sign-in > holds refreshes after the actual form resolves a seat
 FAIL  src/console/ConsoleShell.test.tsx > PR-34 existing gated reads follow ordinary sign-in > ledger refreshes after the actual form resolves a seat
AssertionError: expected 1 to be greater than 1

Ignored nodes: comments, script, style
[36m<html>[39m
  [36m<head />[39m
  [36m<body>[39m
    [36m<div>[39m
      [36m<header>[39m
        [36m<div[39m
          [33maria-label[39m=[32m"Emergency guidance"[39m
          [33mclass[39m=[32m"safety-line"[39m
          [33mrole[39m=[32m"note"[39m
        [36m>[39m
          [36m<strong>[39m
            [0mEmergency?[0m
          [36m</strong>[39m
          [0m Call [0m
          [36m<strong>[39m
            [0m911[0m
          [36m</strong>[39m
          [0m now, or Campus Safety at [0m
          [36m<strong>[39m
            [0m555-0199 (demo)[0m
          [36m</strong>[39m
          [0m. This page never waits on AI for an emergency.[0m
          [0m [0m
          [36m<a[39m
            [33mhref[39m=[32m"/emergency-help"[39m
          [36m>[39m
            [0mIs this an emergency?[0m
          [36m</a>[39m
        [36m</div>[39m
      [36m</header>[39m
      [36m<main[39m
        [33mclass[39m=[32m"console"[39m
      [36m>[39m
        [36m<div[39m
          [33mclass[39m=[32m"sandbox"[39m
        [36m>[39m
          [36m<b>[39m
            [0mSANDBOX[0m
          [36m</b>[39m
          [0m — non-production · every person and place is fictional · nothing here can reach a phone[0m
        [36m</div>[39m
        [36m<div[39m
          [33mclass[39m=[32m"surface"[39m
        [36m>[39m
          [36m<header[39m
            [33mclass[39m=[32m"mast"[39m
          [36m>[39m
            [36m<span[39m
              [33mclass[39m=[32m"wordmark"[39m
            [36m>[39m
              [0mLIBRATION[0m
            [36m</span>[39m
            [36m<span[39m
              [33mclass[39m=[32m"meta"[39m
            [36m>[39m
              [0mMeridian Ridge University (synthetic) · Dean Rivera[0m
            [36m</span>[39m
          [36m</header>[39m
          [36m<div[39m
            [33mclass[39m=[32m"room"[39m
          [36m>[39m
            [36m<section[39m
              [33maria-label[39m=[32m"Unreached — the last inch"[39m
              [33mclass[39m=[32m"escalations"[39m
            [36m>[39m
              [36m<p[39m
                [33mclass[39m=[32m"escrefused"[39m
                [33mrole[39m=[32m"status"[39m
              [36m>[39m
                [36m<b>[39m
                  [0mthe last inch could not be read from this seat[0m
                [36m</b>[39m
                [0m — no operator is signed in — the last inch names an unreached person, so it answers only to a witnessed seat[0m
              [36m</p>[39m
            [36m</section>[39m
            [36m<section[39m
              [33maria-label[39m=[32m"Destroyed — what the machine could not process"[39m
              [33mclass[39m=[32m"quarantine"[39m
            [36m>[39m
              [36m<p[39m
                [33mclass[39m=[32m"escrefused"[39m
                [33mrole[39m=[32m"status"[39m
              [36m>[39m
                [36m<b>[39m
                  [0mwhat the machine destroyed could not be read from this seat[0m
                [36m</b>[39m
                [0m — no operator is signed in — what a campus destroyed answers only to a witnessed seat[0m
              [36m</p>[39m
            [36m</section>[39m
            [36m<section[39m
              [33maria-label[39m=[32m"The queue — Screen 2, storm"[39m
              [33mclass[39m=[32m"storm"[39m
            [36m>[39m
              [36m<p[39m
                [33mclass[39m=[32m"esccalm"[39m
              [36m>[39m
                [0mno cards waiting[0m
              [36m</p>[39m
            [36m</section>[39m
            [36m<section[39m
              [33maria-label[39m=[32m"Dispatch — pages and assignments"[39m
              [33mclass[39m=[32m"dispatch"[39m
            [36m>[39m
              [36m<p[39m
                [33mclass[39m=[32m"escrefused"[39m
                [33mrole[39m=[32m"status"[39m
              [36m>[39m
                [36m<b>[39m
                  [0mthe dispatch lane could not be read[0m
                [36m</b>[39m
                [0m — no operator is signed in — pages and assignments answer only to a witnessed seat[0m
              [36m</p>[39m
            [36m</section>[39m
            [36m<section[39m
              [33mclass[39m=[32m"caseroom"[39m
            [36m>[39m
              [36m<p>[39m
                [0mNo notice has been drafted on this card yet.[0m
              [36m</p>[39m
            [36m</section>[39m
            [36m<section[39m
              [33maria-label[39m=[32m"What holds this card open"[39m
              [33mclass[39m=[32m"holds"[39m
            [36m>[39m
              [36m<p[39m
                [33mclass[39m=[32m"escrefused"[39m
                [33mrole[39m=[32m"status"[39m
              [36m>[39m
                [36m<b>[39m
                  [0mwhat holds this card open could not be read[0m
                [36m</b>[39m
                [0m — no operator is signed in — what holds a card open answers only to a witnessed seat[0m
              [36m</p>[39m
            [36m</section>[39m
            [36m<section[39m
              [33maria-label[39m=[32m"Late disposition facts"[39m
              [33mclass[39m=[32m"holds"[39m
            [36m>[39m
              [36m<p[39m
                [33mclass[39m=[32m"escrefused"[39m
                [33mrole[39m=[32m"status"[39m
              [36m>[39m
                [36m<b>[39m
                  [0mLate disposition facts could not be read[0m
                [36m</b>[39m
                [0m — [0m
                [0mRead unavailable (404).[0m
              [36m</p>[39m
            [36m</section>[39m
            [36m<section[39m
              [33mclass[39m=[32m"ledgrid"[39m
            [36m>[39m
              [36m<div[39m
                [33mclass[39m=[32m"who"[39m
              [36m>[39m
                [36m<b>[39m
                  [0m✕ no ledger[0m
                [36m</b>[39m
                [0m — the read failed (401)[0m
              [36m</div>[39m
            [36m</section>[39m
            [36m<aside[39m
              [33mclass[39m=[32m"rail"[39m
            [36m>[39m
              [36m<div[39m
                [33mclass[39m=[32m"card railcard"[39m
              [36m>[39m
                [36m<h4>[39m
                  [0mThis seat[0m
                [36m</h4>[39m
                [36m<div[39m
                  [33mclass[39m=[32m"kv"[39m
                [36m>[39m
                  [36m<span[39m
                    [33mclass[39m=[32m"k"[39m
                  [36m>[39m
                    [0mSends[0m
                  [36m</span>[39m
                  [36m<span[39m
                    [33mclass[39m=[32m"v seal"[39m
                  ...
 ❯ src/console/ConsoleShell.test.tsx:989:86
    987|     fireEvent.click(screen.getByRole('button', { name: 'Sign in' }))
    988|     await waitFor(() => expect(screen.getByText(OPERATOR.seat)).toBeTr…
    989|     await waitFor(() => expect(calls.filter(url => url.endsWith('/' + …
       |                                                                                      ^
    990|     await waitFor(() => expect(view.container.textContent).toContain(c…
    991|     expect(screen.queryByText(refused)).toBeNull()
 ❯ runWithExpensiveErrorDiagnosticsDisabled ../../../../../Work/Libration AI Platform/web/node_modules/@testing-library/dom/dist/config.js:47:12
 ❯ checkCallback ../../../../../Work/Libration AI Platform/web/node_modules/@testing-library/dom/dist/wait-for.js:124:77
 ❯ Timeout.checkRealTimersCallback ../../../../../Work/Libration AI Platform/web/node_modules/@testing-library/dom/dist/wait-for.js:118:16

⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯[1/5]⎯


 Test Files  1 failed (1)
      Tests  5 failed | 33 skipped (38)
   Start at  07:48:37
   Duration  6.59s (transform 202ms, setup 0ms, import 475ms, tests 5.24s, environment 708ms)


```

### Full output: First focused green

Command output preserved from `/private/tmp/console-session-first-green-4644.log`.

```text

> libration-member-web@0.1.0 test
> vitest run --reporter=verbose src/console/ConsoleShell.test.tsx -t PR-34


 RUN  v4.1.10 ~/.codex/worktrees/records-part14/Libration AI Platform/web

Not implemented: Window's scrollTo() method
 ↓ src/console/ConsoleShell.test.tsx > §6 — the two permanent strips > renders THE SANDBOX STRIP, which nothing rendered before
 ↓ src/console/ConsoleShell.test.tsx > §6 — the two permanent strips > keeps the STANDING SAFETY LINE above the console
 ↓ src/console/ConsoleShell.test.tsx > §6 — the masthead keeps the SESSION operator on screen (A14 closed) > renders the wordmark and the SESSION seat — never a constant
 ↓ src/console/ConsoleShell.test.tsx > §6 — the masthead keeps the SESSION operator on screen (A14 closed) > says NO OPERATOR SIGNED IN and offers sign-in when the session is absent
 ↓ src/console/ConsoleShell.test.tsx > §6 — the masthead keeps the SESSION operator on screen (A14 closed) > shows the RETIRED password door and the crossing that replaced it
 ↓ src/console/ConsoleShell.test.tsx > §6 — the masthead keeps the SESSION operator on screen (A14 closed) > admits it could not read the seat rather than showing a name
 ↓ src/console/ConsoleShell.test.tsx > §5.5 — the rail's `This seat` reads the send posture live > paints the card and materializes NOTHING while the read is in flight
 ↓ src/console/ConsoleShell.test.tsx > §5.5 — the rail's `This seat` reads the send posture live > renders the OPEN state in the seal register
 ↓ src/console/ConsoleShell.test.tsx > §5.5 — the rail's `This seat` reads the send posture live > renders a FROZEN switch with the named human and the reason
 ↓ src/console/ConsoleShell.test.tsx > §5.5 — the rail's `This seat` reads the send posture live > says NO EPISODE RECORDED rather than naming nobody
 ↓ src/console/ConsoleShell.test.tsx > §5.5 — the rail's `This seat` reads the send posture live > admits it could not read rather than claiming a state
 ↓ src/console/ConsoleShell.test.tsx > §5.5 — the rail's `This seat` reads the send posture live > admits it could not read when a 200 PARSES TO A FALSY BODY
 ↓ src/console/ConsoleShell.test.tsx > §5.5 — the rail's `This seat` reads the send posture live > REFUSES the four rows that have no read behind them
 ↓ src/console/ConsoleShell.test.tsx > §5.5 — the rail's `This seat` reads the send posture live > renders the LAST BEAT as an elapsed AGE, never a wall clock
 ↓ src/console/ConsoleShell.test.tsx > §5.5 — the rail's `This seat` reads the send posture live > says NO HEARTBEAT RECORDED when there is none — never amber, never blank
 ↓ src/console/ConsoleShell.test.tsx > axe — the necessary layer, never the sufficient one > finds no violation on /console, and REPORTS what it could not judge
 ↓ src/console/ConsoleShell.test.tsx > §5.8 — the freeze switch, built from the drawing > keeps the ACT BEHIND A COVER — nothing to hold until it is lifted
 ↓ src/console/ConsoleShell.test.tsx > §5.8 — the freeze switch, built from the drawing > states the CONSEQUENCE in his own words, and keeps it on screen
 ↓ src/console/ConsoleShell.test.tsx > §5.8 — the freeze switch, built from the drawing > refuses to arm without a typed reason
 ↓ src/console/ConsoleShell.test.tsx > §5.8 — the freeze switch, built from the drawing > commits NOTHING on an early release
 ↓ src/console/ConsoleShell.test.tsx > §5.8 — the freeze switch, built from the drawing > a full hold POSTS a reason and NOTHING that names a thrower
 ↓ src/console/ConsoleShell.test.tsx > §5.8 — the freeze switch, built from the drawing > never throws on Enter — pointer-hold or Space-hold only
 ↓ src/console/ConsoleShell.test.tsx > §5.8 — the freeze switch, built from the drawing > spends the DRAWN 3000ms and marks itself for reduced motion
 ↓ src/console/ConsoleShell.test.tsx > §5.8 — the freeze switch, built from the drawing > names the human the SERVER will record, on the button itself
 ↓ src/console/ConsoleShell.test.tsx > §5.8 — the freeze switch, built from the drawing > offers NO ACT AT ALL when nobody is at the seat
 ↓ src/console/ConsoleShell.test.tsx > §5.8 — the direction is the SWITCH's, never a toggle > offers only the LIFT on a frozen campus, and NOT in the alarm register
 ↓ src/console/ConsoleShell.test.tsx > §5.8 — the direction is the SWITCH's, never a toggle > offers the THROW under a PLATFORM freeze this seat does not own
 ↓ src/console/ConsoleShell.test.tsx > §5.8 — the direction is the SWITCH's, never a toggle > wears the ALARM REGISTER on the throw and only there
 ↓ src/console/ConsoleShell.test.tsx > §5.8 — the direction is the SWITCH's, never a toggle > flips the STANDING STRIP from the act's own answer
 ↓ src/console/ConsoleShell.test.tsx > §5.8 — the direction is the SWITCH's, never a toggle > shows the server's refusal quietly and leaves the switch WHERE IT WAS
 ↓ src/console/ConsoleShell.test.tsx > axe — the freeze switch > finds no violation on the throw face
 ↓ src/console/ConsoleShell.test.tsx > W-1 — a LIST detail is no sentence, never "[object Object]" > the freeze switch: a LIST detail earns the existing fallback
 ↓ src/console/ConsoleShell.test.tsx > W-1 — a LIST detail is no sentence, never "[object Object]" > the freeze switch: a STRING detail is still the server's own words
Not implemented: Window's scrollTo() method
Not implemented: Window's scrollTo() method
Not implemented: Window's scrollTo() method
 ✓ src/console/ConsoleShell.test.tsx > PR-34 existing gated reads follow ordinary sign-in > escalations refreshes after the actual form resolves a seat 123ms
 ✓ src/console/ConsoleShell.test.tsx > PR-34 existing gated reads follow ordinary sign-in > quarantine refreshes after the actual form resolves a seat 32ms
 ✓ src/console/ConsoleShell.test.tsx > PR-34 existing gated reads follow ordinary sign-in > dispatch refreshes after the actual form resolves a seat 33ms
Not implemented: Window's scrollTo() method
 ✓ src/console/ConsoleShell.test.tsx > PR-34 existing gated reads follow ordinary sign-in > holds refreshes after the actual form resolves a seat 29ms
 ✓ src/console/ConsoleShell.test.tsx > PR-34 existing gated reads follow ordinary sign-in > ledger refreshes after the actual form resolves a seat 29ms

 Test Files  1 passed (1)
      Tests  5 passed | 33 skipped (38)
   Start at  07:49:36
   Duration  1.38s (transform 167ms, setup 0ms, import 410ms, tests 248ms, environment 572ms)


```

### Full output: All focused controls

Command output preserved from `/private/tmp/console-session-controls-4644.log`.

```text

> libration-member-web@0.1.0 test
> vitest run --reporter=verbose src/console/ConsoleShell.test.tsx -t PR-34


 RUN  v4.1.10 ~/.codex/worktrees/records-part14/Libration AI Platform/web

Not implemented: Window's scrollTo() method
 ↓ src/console/ConsoleShell.test.tsx > §6 — the two permanent strips > renders THE SANDBOX STRIP, which nothing rendered before
 ↓ src/console/ConsoleShell.test.tsx > §6 — the two permanent strips > keeps the STANDING SAFETY LINE above the console
 ↓ src/console/ConsoleShell.test.tsx > §6 — the masthead keeps the SESSION operator on screen (A14 closed) > renders the wordmark and the SESSION seat — never a constant
 ↓ src/console/ConsoleShell.test.tsx > §6 — the masthead keeps the SESSION operator on screen (A14 closed) > says NO OPERATOR SIGNED IN and offers sign-in when the session is absent
 ↓ src/console/ConsoleShell.test.tsx > §6 — the masthead keeps the SESSION operator on screen (A14 closed) > shows the RETIRED password door and the crossing that replaced it
 ↓ src/console/ConsoleShell.test.tsx > §6 — the masthead keeps the SESSION operator on screen (A14 closed) > admits it could not read the seat rather than showing a name
 ↓ src/console/ConsoleShell.test.tsx > §5.5 — the rail's `This seat` reads the send posture live > paints the card and materializes NOTHING while the read is in flight
 ↓ src/console/ConsoleShell.test.tsx > §5.5 — the rail's `This seat` reads the send posture live > renders the OPEN state in the seal register
 ↓ src/console/ConsoleShell.test.tsx > §5.5 — the rail's `This seat` reads the send posture live > renders a FROZEN switch with the named human and the reason
 ↓ src/console/ConsoleShell.test.tsx > §5.5 — the rail's `This seat` reads the send posture live > says NO EPISODE RECORDED rather than naming nobody
 ↓ src/console/ConsoleShell.test.tsx > §5.5 — the rail's `This seat` reads the send posture live > admits it could not read rather than claiming a state
 ↓ src/console/ConsoleShell.test.tsx > §5.5 — the rail's `This seat` reads the send posture live > admits it could not read when a 200 PARSES TO A FALSY BODY
 ↓ src/console/ConsoleShell.test.tsx > §5.5 — the rail's `This seat` reads the send posture live > REFUSES the four rows that have no read behind them
 ↓ src/console/ConsoleShell.test.tsx > §5.5 — the rail's `This seat` reads the send posture live > renders the LAST BEAT as an elapsed AGE, never a wall clock
 ↓ src/console/ConsoleShell.test.tsx > §5.5 — the rail's `This seat` reads the send posture live > says NO HEARTBEAT RECORDED when there is none — never amber, never blank
 ↓ src/console/ConsoleShell.test.tsx > axe — the necessary layer, never the sufficient one > finds no violation on /console, and REPORTS what it could not judge
 ↓ src/console/ConsoleShell.test.tsx > §5.8 — the freeze switch, built from the drawing > keeps the ACT BEHIND A COVER — nothing to hold until it is lifted
 ↓ src/console/ConsoleShell.test.tsx > §5.8 — the freeze switch, built from the drawing > states the CONSEQUENCE in his own words, and keeps it on screen
 ↓ src/console/ConsoleShell.test.tsx > §5.8 — the freeze switch, built from the drawing > refuses to arm without a typed reason
 ↓ src/console/ConsoleShell.test.tsx > §5.8 — the freeze switch, built from the drawing > commits NOTHING on an early release
 ↓ src/console/ConsoleShell.test.tsx > §5.8 — the freeze switch, built from the drawing > a full hold POSTS a reason and NOTHING that names a thrower
 ↓ src/console/ConsoleShell.test.tsx > §5.8 — the freeze switch, built from the drawing > never throws on Enter — pointer-hold or Space-hold only
 ↓ src/console/ConsoleShell.test.tsx > §5.8 — the freeze switch, built from the drawing > spends the DRAWN 3000ms and marks itself for reduced motion
 ↓ src/console/ConsoleShell.test.tsx > §5.8 — the freeze switch, built from the drawing > names the human the SERVER will record, on the button itself
 ↓ src/console/ConsoleShell.test.tsx > §5.8 — the freeze switch, built from the drawing > offers NO ACT AT ALL when nobody is at the seat
 ↓ src/console/ConsoleShell.test.tsx > §5.8 — the direction is the SWITCH's, never a toggle > offers only the LIFT on a frozen campus, and NOT in the alarm register
 ↓ src/console/ConsoleShell.test.tsx > §5.8 — the direction is the SWITCH's, never a toggle > offers the THROW under a PLATFORM freeze this seat does not own
 ↓ src/console/ConsoleShell.test.tsx > §5.8 — the direction is the SWITCH's, never a toggle > wears the ALARM REGISTER on the throw and only there
 ↓ src/console/ConsoleShell.test.tsx > §5.8 — the direction is the SWITCH's, never a toggle > flips the STANDING STRIP from the act's own answer
 ↓ src/console/ConsoleShell.test.tsx > §5.8 — the direction is the SWITCH's, never a toggle > shows the server's refusal quietly and leaves the switch WHERE IT WAS
 ↓ src/console/ConsoleShell.test.tsx > axe — the freeze switch > finds no violation on the throw face
 ↓ src/console/ConsoleShell.test.tsx > W-1 — a LIST detail is no sentence, never "[object Object]" > the freeze switch: a LIST detail earns the existing fallback
 ↓ src/console/ConsoleShell.test.tsx > W-1 — a LIST detail is no sentence, never "[object Object]" > the freeze switch: a STRING detail is still the server's own words
Not implemented: Window's scrollTo() method
Not implemented: Window's scrollTo() method
Not implemented: Window's scrollTo() method
 ✓ src/console/ConsoleShell.test.tsx > PR-34 existing gated reads follow ordinary sign-in > escalations refreshes after the actual form resolves a seat 121ms
 ✓ src/console/ConsoleShell.test.tsx > PR-34 existing gated reads follow ordinary sign-in > quarantine refreshes after the actual form resolves a seat 32ms
 ✓ src/console/ConsoleShell.test.tsx > PR-34 existing gated reads follow ordinary sign-in > dispatch refreshes after the actual form resolves a seat 34ms
Not implemented: Window's scrollTo() method
 ✓ src/console/ConsoleShell.test.tsx > PR-34 existing gated reads follow ordinary sign-in > holds refreshes after the actual form resolves a seat 32ms
 ✓ src/console/ConsoleShell.test.tsx > PR-34 existing gated reads follow ordinary sign-in > ledger refreshes after the actual form resolves a seat 28ms
 ✓ src/console/ConsoleShell.test.tsx > PR-34 gated read context lifetime > escalations clears resolved facts across loading, out and error; return refreshes 11ms
 ✓ src/console/ConsoleShell.test.tsx > PR-34 gated read context lifetime > quarantine clears resolved facts across loading, out and error; return refreshes 10ms
 ✓ src/console/ConsoleShell.test.tsx > PR-34 gated read context lifetime > dispatch clears resolved facts across loading, out and error; return refreshes 13ms
 ✓ src/console/ConsoleShell.test.tsx > PR-34 gated read context lifetime > holds clears resolved facts across loading, out and error; return refreshes 10ms
 ✓ src/console/ConsoleShell.test.tsx > PR-34 gated read context lifetime > ledger clears resolved facts across loading, out and error; return refreshes 9ms
 ✓ src/console/ConsoleShell.test.tsx > PR-34 gated read context lifetime > escalations ignores an old success after the next seat is refused 3ms
 ✓ src/console/ConsoleShell.test.tsx > PR-34 gated read context lifetime > quarantine ignores an old success after the next seat is refused 2ms
 ✓ src/console/ConsoleShell.test.tsx > PR-34 gated read context lifetime > dispatch ignores an old success after the next seat is refused 2ms
 ✓ src/console/ConsoleShell.test.tsx > PR-34 gated read context lifetime > holds ignores an old success after the next seat is refused 2ms
 ✓ src/console/ConsoleShell.test.tsx > PR-34 gated read context lifetime > ledger ignores an old success after the next seat is refused 2ms
 ✓ src/console/ConsoleShell.test.tsx > PR-34 gated read context lifetime > escalations ignores an old rejection after the next seat succeeds 2ms
 ✓ src/console/ConsoleShell.test.tsx > PR-34 gated read context lifetime > quarantine ignores an old rejection after the next seat succeeds 3ms
Not implemented: Window's scrollTo() method
 ✓ src/console/ConsoleShell.test.tsx > PR-34 gated read context lifetime > dispatch ignores an old rejection after the next seat succeeds 3ms
 ✓ src/console/ConsoleShell.test.tsx > PR-34 gated read context lifetime > holds ignores an old rejection after the next seat succeeds 2ms
 ✓ src/console/ConsoleShell.test.tsx > PR-34 gated read context lifetime > ledger ignores an old rejection after the next seat succeeds 3ms
 ✓ src/console/ConsoleShell.test.tsx > PR-34 gated read context lifetime > escalations clears settled facts before a different identity read resolves 3ms
 ✓ src/console/ConsoleShell.test.tsx > PR-34 gated read context lifetime > quarantine clears settled facts before a different identity read resolves 3ms
 ✓ src/console/ConsoleShell.test.tsx > PR-34 gated read context lifetime > dispatch clears settled facts before a different identity read resolves 3ms
 ✓ src/console/ConsoleShell.test.tsx > PR-34 gated read context lifetime > holds clears settled facts before a different identity read resolves 3ms
 ✓ src/console/ConsoleShell.test.tsx > PR-34 gated read context lifetime > ledger clears settled facts before a different identity read resolves 3ms
 ✓ src/console/ConsoleShell.test.tsx > PR-34 gated read context lifetime > ignores a pending prior read in loading, then rereads the same identity 3ms
 ✓ src/console/ConsoleShell.test.tsx > PR-34 gated read context lifetime > ignores a pending prior read in out, then rereads the same identity 4ms
 ✓ src/console/ConsoleShell.test.tsx > PR-34 gated read context lifetime > ignores a pending prior read in error, then rereads the same identity 3ms
 ✓ src/console/ConsoleShell.test.tsx > PR-34 gated read context lifetime > holds clears the previous card and discards its delayed reply 3ms
 ✓ src/console/ConsoleShell.test.tsx > PR-34 gated read context lifetime > ledger clears the previous card and discards its delayed reply 3ms
 ✓ src/console/ConsoleShell.test.tsx > PR-34 gated read context lifetime > preserves a dispatch draft and its DOM node across equivalent identity objects 5ms
 ✓ src/console/ConsoleShell.test.tsx > PR-34 gated read context lifetime > keeps open reads available while the shell seat is unresolved 6ms

 Test Files  1 passed (1)
      Tests  32 passed | 33 skipped (65)
   Start at  07:51:32
   Duration  1.57s (transform 179ms, setup 0ms, import 439ms, tests 367ms, environment 610ms)


```

### Full output: Full web suite

Command output preserved from `/private/tmp/console-session-web-4644.log`.

```text

> libration-member-web@0.1.0 test
> vitest run --reporter=verbose


 RUN  v4.1.10 ~/.codex/worktrees/records-part14/Libration AI Platform/web

 ✓ src/console/Dispatch.test.tsx > §7.2 — loading materializes, it never spins > renders NOTHING while the read is in flight 21ms
 ✓ src/console/Dispatch.test.tsx > §7.3 — a FAILED read is an amber admission, NEVER the calm > admits the failure with the bold LEAD and the server sentence 9ms
 ✓ src/console/Dispatch.test.tsx > §7.3 — a FAILED read is an amber admission, NEVER the calm > admits a FALSY 200 body rather than sitting blank 4ms
 ✓ src/console/Dispatch.test.tsx > §7.3 — a FAILED read is an amber admission, NEVER the calm > admits a 200 missing half the contract (pages without assignments) 7ms
 ✓ src/console/Dispatch.test.tsx > §7.3 — a FAILED read is an amber admission, NEVER the calm > 401 admits the SEAT is needed, never the calm and never blank 6ms
 ✓ src/console/Dispatch.test.tsx > §7.1 — the calm speaks only on a wholly empty success > renders the calm sentence when BOTH lists are empty 9ms
 ✓ src/console/Dispatch.test.tsx > §7.1 — the calm speaks only on a wholly empty success > one open assignment forbids the calm even with zero pages 5ms
 ✓ src/console/Dispatch.test.tsx > the lane, drawn whole in the ceremony's grammar > renders both organs from the full contract — the page's subject in the mono voice, its card, its contact; the assignment's card and seat 15ms
 ✓ src/console/Dispatch.test.tsx > the lane, drawn whole in the ceremony's grammar > marks a STALE page loud — and ordinary rows stay quiet 6ms
 ✓ src/console/Dispatch.test.tsx > DON'T 11 / §5.9 — asking is free; acting signs your name > offers NO act at all when no one is at the seat — on all three 7ms
 ✓ src/console/Quarantine.test.tsx > §7.2 — loading materializes, it never spins > renders NOTHING while the read is in flight 21ms
 ✓ src/console/Quarantine.test.tsx > THE MACHINE-COMPOSED REASON stays in the MACHINE VOICE (§3.1) > renders the reason VERBATIM in the mono slot — never re-worded 14ms
 ✓ src/console/Quarantine.test.tsx > THE MACHINE-COMPOSED REASON stays in the MACHINE VOICE (§3.1) > renders an UNKNOWN reason exactly as well — the domain is unbounded 5ms
 ✓ src/console/Quarantine.test.tsx > a DESTROYED EMERGENCY lands LOUDLY (the amber attention register) > flags the tripwire-lane row with the amber classification 6ms
 ✓ src/console/Quarantine.test.tsx > a DESTROYED EMERGENCY lands LOUDLY (the amber attention register) > does NOT flag an ordinary destroyed row — loud is EARNED 10ms
 ✓ src/console/Quarantine.test.tsx > a DESTROYED EMERGENCY lands LOUDLY (the amber attention register) > NEVER takes the alarm register — §2.3 reserves it for breakage 10ms
 ✓ src/console/Quarantine.test.tsx > a DESTROYED EMERGENCY lands LOUDLY (the amber attention register) > shows the payload's CLAIMS as claims, and SAYS a missing one 8ms
 ✓ src/console/Quarantine.test.tsx > a DESTROYED EMERGENCY lands LOUDLY (the amber attention register) > renders the destruction as an ELAPSED AGE, never a wall clock 7ms
 ✓ src/console/Quarantine.test.tsx > §7.1 — an empty dead-letter is the calm best-state > renders a calm sentence, no card, no alarm 5ms
 ✓ src/console/Quarantine.test.tsx > §7.3 — a FAILED read is an amber admission, NEVER the calm > admits the failure and does NOT say the machine destroyed nothing 6ms
 ✓ src/console/Holds.test.tsx > §7.2 — loading materializes, it never spins > renders NOTHING while the read is in flight 20ms
 ✓ src/console/Holds.test.tsx > §7.1 / §7.3 — the calm is EARNED, the admission is AMBER > speaks the calm only when all four clauses are clear 14ms
 ✓ src/console/Holds.test.tsx > §7.1 / §7.3 — the calm is EARNED, the admission is AMBER > a card held at REST or at its RETURN is never read as calm (door 4613 A1) — the panel stays silent 15ms
 ✓ src/console/Holds.test.tsx > §7.1 / §7.3 — the calm is EARNED, the admission is AMBER > a FAILED read is an amber admission and never the calm 7ms
 ✓ src/console/Holds.test.tsx > §7.1 / §7.3 — the calm is EARNED, the admission is AMBER > the gated read's ORDINARY 401 rides the amber branch, and the sentence says what to do 7ms
 ✓ src/console/Holds.test.tsx > §7.1 / §7.3 — the calm is EARNED, the admission is AMBER > a 200 that is NOT the contract is admitted, never read as calm 5ms
 ✓ src/console/Holds.test.tsx > the four clauses, each named as its own standing card > renders every hold from the full contract 25ms
 ✓ src/console/Holds.test.tsx > the four clauses, each named as its own standing card > THE OVERLAY IS A HOLD ONLY WHEN THE READ SAYS SO — this surface keeps no copy of OVERLAY_LIVE 7ms
 ✓ src/console/Escalations.test.tsx > §7.2 — loading materializes, it never spins > renders NOTHING while the read is in flight 23ms
 ✓ src/console/Escalations.test.tsx > the unreached HIGH-NEED person lands LOUDLY (safety fork #2) > flags the high-need row with the amber attention register 12ms
 ✓ src/console/Escalations.test.tsx > the unreached HIGH-NEED person lands LOUDLY (safety fork #2) > does NOT flag an ordinary unreached row — loud is EARNED 7ms
 ✓ src/console/Escalations.test.tsx > the unreached HIGH-NEED person lands LOUDLY (safety fork #2) > NAMES the person — the §11-A26 departure, the machine voice 9ms
 ✓ src/console/Escalations.test.tsx > the unreached HIGH-NEED person lands LOUDLY (safety fork #2) > NEVER takes the alarm register — a person unreached is not breakage 7ms
 ✓ src/console/Escalations.test.tsx > the unreached HIGH-NEED person lands LOUDLY (safety fork #2) > carries the reason in words (DON'T 5) and the notice context 6ms
 ✓ src/console/Escalations.test.tsx > the unreached HIGH-NEED person lands LOUDLY (safety fork #2) > speaks the THIRD reason in HIS words — the bare token is gone (A35) 5ms
 ✓ src/console/Escalations.test.tsx > §7.1 — no one unreached is the calm best-state > renders a calm sentence, no card, no alarm 6ms
 ✓ src/console/Escalations.test.tsx > §7.3 — a FAILED read is an amber admission, never the calm > admits the failure and does NOT show "no one unreached" 3ms
 ✓ src/console/Escalations.test.tsx > §7.3 — a FAILED read is an amber admission, never the calm > admits a 200 that PARSES TO A FALSY BODY rather than sitting blank 5ms
 ✓ src/console/Escalations.test.tsx > §7.3 — a FAILED read is an amber admission, never the calm > R3 — a 401 admits the SEAT is needed, never the calm and never blank 6ms
 ✓ src/console/CaseRoom.test.tsx > §7.2 — loading materializes, it never spins > renders NOTHING while the read is in flight 28ms
 ✓ src/console/CaseRoom.test.tsx > §5.6 — the triad, and the named human (DON'T 11) > shows owner · the NAMED approver + reason + time · expiry 15ms
 ✓ src/console/CaseRoom.test.tsx > §5.6 — the triad, and the named human (DON'T 11) > a DRAFT says no human has signed — never an anonymous gravity 8ms
 ✓ src/console/CaseRoom.test.tsx > §5.6 — the triad, and the named human (DON'T 11) > never renders "valid until None" for a notice with no expiry 6ms
 ✓ src/console/CaseRoom.test.tsx > §5.6 — presumed ≠ confirmed, on the surface (DON'T 4) > renders a gateway_accepted rung with ALL THREE presumption signals 14ms
 ✓ src/console/CaseRoom.test.tsx > §5.6 — presumed ≠ confirmed, on the surface (DON'T 4) > a gateway_accepted rung NEVER claims a read; confirmed_read does 12ms
 ✓ src/console/CaseRoom.test.tsx > §5.6 — presumed ≠ confirmed, on the surface (DON'T 4) > renders the withheld variant — the audience's people, not shown 9ms
 ✓ src/console/Dispatch.test.tsx > DON'T 11 / §5.9 — asking is free; acting signs your name > names the human who will sign, on each button itself 11ms
 ✓ src/console/Holds.test.tsx > the four clauses, each named as its own standing card > an ENGAGED overlay says why there is no act, and offers none 8ms
 ✓ src/console/Holds.test.tsx > the four clauses, each named as its own standing card > an APPROVED notice says which act owns it, and offers none 6ms
 ✓ src/console/Holds.test.tsx > the four clauses, each named as its own standing card > the live notice row says its DISPATCH is live — never that a person is reading it 11ms
 ✓ src/console/Holds.test.tsx > the four clauses, each named as its own standing card > an audience whose slot carries a LIVE NOTICE offers NO discharge and points at the resolve 8ms
 ✓ src/console/Holds.test.tsx > the four clauses, each named as its own standing card > the audience row is PER-SLOT — a live notice on one slot says nothing about another 12ms
 ✓ src/console/Holds.test.tsx > the four clauses, each named as its own standing card > the clock act PROMISES NOTHING about the card closing 7ms
 ✓ src/console/Holds.test.tsx > the four clauses, each named as its own standing card > an ENGAGED overlay says the row will OFFER ITS ACT — never that it clears 38ms
 ✓ src/console/Holds.test.tsx > DON'T 11 — asking is free; acting signs your name > offers no ceremony at all when nobody is at the seat 6ms
 ✓ src/console/Quarantine.test.tsx > §7.3 — a FAILED read is an amber admission, NEVER the calm > admits a 200 that PARSES TO A FALSY BODY rather than sitting blank 10ms
 ✓ src/console/Quarantine.test.tsx > §7.3 — a FAILED read is an amber admission, NEVER the calm > a 401 admits the SEAT is needed, never the calm and never blank 6ms
 ✓ src/console/Quarantine.test.tsx > DON'T 11 / §5.9 — asking is free; acting signs your name > names the human who will be recorded, on the button itself 8ms
 ✓ src/console/Quarantine.test.tsx > DON'T 11 / §5.9 — asking is free; acting signs your name > offers NO act at all when no one is at the seat 9ms
 ✓ src/console/Quarantine.test.tsx > DON'T 11 / §5.9 — asking is free; acting signs your name > shows a row the act REFUSES, and offers no button on it 3ms
 ✓ src/console/Quarantine.test.tsx > §7.5 — the hold IS the ceremony, on this queue row too > refuses to arm without a typed reason 6ms
 ✓ src/console/Escalations.test.tsx > F4 — opened_at renders the ELAPSED AGE, never a wall clock > renders a days-old task as its age ("3d"), not a HH:MM time 15ms
 ✓ src/console/Escalations.test.tsx > DON'T 11 / §5.9 — asking is free; acting signs your name > names the human who will close it, on the button itself 9ms
 ✓ src/console/Escalations.test.tsx > DON'T 11 / §5.9 — asking is free; acting signs your name > offers NO act at all when no one is at the seat 4ms
 ✓ src/console/Escalations.test.tsx > §7.5 — the hold IS the ceremony, on the last inch too > refuses to arm without a typed reason 12ms
 ✓ src/console/CaseRoom.test.tsx > §7.3 — the fates that did not go carry their reason > shows a suppression (◦, held) and a failure (✕, gone), each with why 8ms
 ✓ src/console/CaseRoom.test.tsx > §7.3 — the fates that did not go carry their reason > renders a fate with NO sentence as the wire's own word, never prose 4ms
 ✓ src/console/CaseRoom.test.tsx > §5.3 — the kicker speaks his sentence for the state (R8) > reads "awaiting signature", not the column's word 8ms
 ✓ src/console/CaseRoom.test.tsx > §5.3 — the kicker speaks his sentence for the state (R8) > the ACT card asks the SAME home — one state, one sentence 44ms
 ✓ src/console/CaseRoom.test.tsx > §5.3 — the kicker speaks his sentence for the state (R8) > speaks his ratified sentence for draft 11ms
 ✓ src/console/CaseRoom.test.tsx > §5.3 — the kicker speaks his sentence for the state (R8) > speaks his ratified sentence for approved 3ms
 ✓ src/console/CaseRoom.test.tsx > §5.3 — the kicker speaks his sentence for the state (R8) > speaks his ratified sentence for dispatching 4ms
 ✓ src/console/CaseRoom.test.tsx > §5.3 — the kicker speaks his sentence for the state (R8) > speaks his ratified sentence for notice_active 7ms
 ✓ src/console/CaseRoom.test.tsx > §5.3 — the kicker speaks his sentence for the state (R8) > speaks his ratified sentence for notice_resolved 15ms
Not implemented: Window's scrollTo() method
 ✓ src/console/Holds.test.tsx > DON'T 11 — asking is free; acting signs your name > names the human who will sign, on each button itself 8ms
 ✓ src/console/Ledger.test.tsx > §7.2 — loading materializes, it never spins > renders NOTHING while the read is in flight 16ms
 ✓ src/console/Ledger.test.tsx > §5.7 — the header states the chain's condition > shows entries AND breaks, in the seal register, when clean 14ms
 ✓ src/console/Ledger.test.tsx > §5.7 — the header states the chain's condition > names WHAT IT DID NOT CHECK, so "verified" is not a soft claim 7ms
 ✓ src/console/Ledger.test.tsx > §2.3 — alarm-red is truth-of-breakage, and here it is true > renders a BREAK as breakage, and REFUSES the sealed mark 7ms
 ✓ src/console/Ledger.test.tsx > §5.7 — every entry is attributed, in the voice its kind earns > reads a human's act as `act of` and a machine's as `by` 13ms
 ✓ src/console/Ledger.test.tsx > §5.7 — every entry is attributed, in the voice its kind earns > carries the seal chip with the event id and its sealed time 18ms
 ✓ src/console/Ledger.test.tsx > §5.7 — every entry is attributed, in the voice its kind earns > renders a literal HE HAS NOT RULED ON as the machine wrote it, in mono 14ms
 ✓ src/console/CaseRoom.test.tsx > §5.3 — the kicker speaks his sentence for the state (R8) > speaks his ratified sentence for expired 5ms
 ✓ src/console/CaseRoom.test.tsx > §5.3 — the kicker speaks his sentence for the state (R8) > speaks his ratified sentence for withdrawn 10ms
 ✓ src/console/CaseRoom.test.tsx > §5.3 — the kicker speaks his sentence for the state (R8) > speaks his ratified sentence for rejected 12ms
 ✓ src/console/CaseRoom.test.tsx > §5.3 — the kicker speaks his sentence for the state (R8) > keeps the URGENCY raw — the axis he ruled, not a gap 10ms
 ✓ src/console/CaseRoom.test.tsx > §5.6/§5.7 — the confession linkage points back > names the corrected event and its same-audience reach 9ms
 ✓ src/console/CaseRoom.test.tsx > §5.6/§5.7 — the confession linkage points back > keeps a literal he never drew RAW, rather than inventing one 11ms
 ✓ src/console/CaseRoom.test.tsx > §5.6/§5.7 — the confession linkage points back > says so honestly when the corrected event is not readable 9ms
 ✓ src/console/CaseRoom.test.tsx > §7.3 — a refusal is quiet, and it carries its reason > shows the API's FLAT refusal without narrowing it 4ms
 ✓ src/console/CaseRoom.test.tsx > §7.3 — a refusal is quiet, and it carries its reason > admits a 200 that PARSES TO A FALSY BODY rather than sitting blank 1ms
 ✓ src/console/CaseRoom.test.tsx > §5.2 — the consequence is stated IN PEOPLE, beside the button > says how many phones will ring, from the WIRE's count 10ms
 ✓ src/console/CaseRoom.test.tsx > §5.2 — the consequence is stated IN PEOPLE, beside the button > follows the count the read carries — never a number of its own 9ms
 ✓ src/console/CaseRoom.test.tsx > §5.2 — the consequence is stated IN PEOPLE, beside the button > is a TO-BE-REACHED count and never claims a delivery (DON'T 4) 12ms
 ✓ src/console/LateDisposition.test.tsx > late disposition facts > empty observed holds never offer closure 29ms
 ✓ src/console/LateDisposition.test.tsx > late disposition facts > a 401 refuses without empty facts 3ms
 ✓ src/console/LateDisposition.test.tsx > late disposition facts > a 404 refuses without empty facts 13ms
 ✓ src/console/LateDisposition.test.tsx > late disposition facts > a 503 refuses without empty facts 7ms
 ✓ src/console/LateDisposition.test.tsx > late disposition facts > partial successful data remains unknown 10ms
 ✓ src/console/LateDisposition.test.tsx > late disposition facts > history and human claims do not turn into final-update receipts 10ms
 ✓ src/console/LateDisposition.test.tsx > late disposition facts > switching cards removes stale facts even when the next read fails 8ms
 ✓ src/console/LateDisposition.test.tsx > late disposition facts > nonactive scope is stated without a close control 3ms
Not implemented: Window's scrollTo() method
Not implemented: Window's scrollTo() method
Not implemented: Window's scrollTo() method
Not implemented: Window's scrollTo() method
 ✓ src/console/ConsoleShell.test.tsx > §6 — the two permanent strips > renders THE SANDBOX STRIP, which nothing rendered before 54ms
Not implemented: Window's scrollTo() method
Not implemented: Window's scrollTo() method
Not implemented: Window's scrollTo() method
stderr | src/a11y.test.tsx > AC-7's two NAMED failures > moves FOCUS to the status region when the async result lands
An update to ReportPage inside a test was not wrapped in act(...).

When testing, code that causes React state updates should be wrapped into act(...):

act(() => {
  /* fire events that update state */
});
/* assert on the output */

This ensures that you're testing the behavior the user would see in the browser. Learn more at https://react.dev/link/wrap-tests-with-act

Not implemented: Window's scrollTo() method
Not implemented: Window's scrollTo() method
 ✓ src/console/CaseRoom.test.tsx > §5.2 — the consequence is stated IN PEOPLE, beside the button > offers NO signature when the lineage has no assessed count 7ms
 ✓ src/console/CaseRoom.test.tsx > §5.6 — only a DRAFT is offered a signature > shows NO signature on a notice already in flight or ended 54ms
 ✓ src/console/CaseRoom.test.tsx > DON'T 11 / §5.9 — asking is free; acting signs your name > names the human who will sign, on the button itself 14ms
 ✓ src/console/CaseRoom.test.tsx > DON'T 11 / §5.9 — asking is free; acting signs your name > offers NO act at all when no one is at the seat 11ms
Not implemented: Window's scrollTo() method
stderr | src/a11y.test.tsx > AC-7's two NAMED failures > ANNOUNCES the async result in a live region whose text CHANGES
An update to ReportPage inside a test was not wrapped in act(...).

When testing, code that causes React state updates should be wrapped into act(...):

act(() => {
  /* fire events that update state */
});
/* assert on the output */

This ensures that you're testing the behavior the user would see in the browser. Learn more at https://react.dev/link/wrap-tests-with-act

 ✓ src/a11y.test.tsx > §5.1a leg (i) — the standing safety line > renders inside the BANNER landmark on a matched route 134ms
 ✓ src/a11y.test.tsx > §5.1a leg (i) — the standing safety line > reaches a MATCHED route, not only the failure paths 29ms
 ✓ src/a11y.test.tsx > AC-7's two NAMED failures > moves FOCUS to the status region when the async result lands 66ms
 ✓ src/console/LateDisposition.test.tsx > late disposition facts > the real console mounts the panel for its selected card 45ms
Not implemented: Window's scrollTo() method
 ✓ src/console/ConsoleShell.test.tsx > §6 — the two permanent strips > keeps the STANDING SAFETY LINE above the console 94ms
 ✓ src/console/ConsoleShell.test.tsx > §6 — the masthead keeps the SESSION operator on screen (A14 closed) > renders the wordmark and the SESSION seat — never a constant 23ms
 ✓ src/console/ConsoleShell.test.tsx > §6 — the masthead keeps the SESSION operator on screen (A14 closed) > says NO OPERATOR SIGNED IN and offers sign-in when the session is absent 36ms
Not implemented: Window's scrollTo() method
Not implemented: HTMLCanvasElement's getContext() method: without installing the canvas npm package
Not implemented: HTMLCanvasElement's getContext() method: without installing the canvas npm package
Not implemented: Window's scrollTo() method
Not implemented: Window's scrollTo() method
 ✓ src/console/Ledger.test.tsx > §5.7 — every entry is attributed, in the voice its kind earns > renders a RATIFIED headline in his words, and drops the machine voice 22ms
 ✓ src/console/Ledger.test.tsx > §5.7 — every entry is attributed, in the voice its kind earns > renders HIS SENTENCE where he drew one, and drops the machine voice 7ms
 ✓ src/console/Ledger.test.tsx > §7.3 — a refusal is quiet, and it carries its reason > shows the API’s FLAT refusal without narrowing it 4ms
 ✓ src/console/Ledger.test.tsx > §7.3 — a refusal is quiet, and it carries its reason > admits a 200 that PARSES TO A FALSY BODY rather than sitting blank 6ms
 ✓ src/console/Ledger.test.tsx > §5.7 — the export is the one act that is only asking > points at the export route and downloads a file 6ms
 ✓ src/console/Ledger.test.tsx > §5.7 — the export is the one act that is only asking > WITHHOLDS the link with a reason when nobody is signed in 6ms
 ✓ src/console/Ledger.test.tsx > the shell mounts it, and only when a card was asked for > renders no ledger on a bare /console 20ms
 ✓ src/console/Ledger.test.tsx > the shell mounts it, and only when a card was asked for > renders it when `?card=` names one 16ms
stdout | src/console/Ledger.test.tsx > axe — the necessary layer, never the sufficient one > finds no violation on the ledger, clean or broken
axe ledger: 1 rule(s) INCOMPLETE (not passes): color-contrast

Not implemented: Window's scrollTo() method
Not implemented: Window's scrollTo() method
stdout | src/a11y.test.tsx > axe — the necessary layer, never the sufficient one > finds no violation on /, and REPORTS what it could not judge
axe /: 1 rule(s) INCOMPLETE (not passes): color-contrast

Not implemented: Window's scrollTo() method
Not implemented: HTMLCanvasElement's getContext() method: without installing the canvas npm package
Not implemented: Window's scrollTo() method
 ✓ src/console/CaseRoom.test.tsx > §7.5 — the hold IS the ceremony > refuses to arm without a typed reason 27ms
Not implemented: Window's scrollTo() method
 ✓ src/console/LateDisposition.test.tsx > late disposition across ordinary console sign-in > reads the selected card after sign-in without reloading the page 150ms
 ✓ src/console/LateDisposition.test.tsx > preflight follows the resolved session > clears displayed facts while the seat is loading 7ms
 ✓ src/console/LateDisposition.test.tsx > preflight follows the resolved session > clears displayed facts while the seat is out 7ms
 ✓ src/console/LateDisposition.test.tsx > preflight follows the resolved session > clears displayed facts while the seat is error 11ms
 ✓ src/console/LateDisposition.test.tsx > preflight follows the resolved session > an old in-flight result cannot fill a loading seat 1ms
 ✓ src/console/LateDisposition.test.tsx > preflight follows the resolved session > an old in-flight result cannot fill a out seat 1ms
 ✓ src/console/LateDisposition.test.tsx > preflight follows the resolved session > an old in-flight result cannot fill a error seat 4ms
 ✓ src/console/LateDisposition.test.tsx > preflight follows the resolved session > changed operator_id clears old facts and ignores the old read 8ms
 ✓ src/console/LateDisposition.test.tsx > preflight follows the resolved session > changed tenant_id clears old facts and ignores the old read 5ms
 ✓ src/console/LateDisposition.test.tsx > preflight follows the resolved session > changed handle clears old facts and ignores the old read 9ms
Not implemented: Window's scrollTo() method
 ✓ src/console/LateDisposition.test.tsx > preflight follows the resolved session > clears already displayed facts on an identity change before the new read resolves 13ms
stdout | src/console/Ledger.test.tsx > axe — the necessary layer, never the sufficient one > finds no violation on the ledger, clean or broken
axe ledger: 1 rule(s) INCOMPLETE (not passes): color-contrast

 ✓ src/console/ConsoleShell.test.tsx > §6 — the masthead keeps the SESSION operator on screen (A14 closed) > shows the RETIRED password door and the crossing that replaced it 56ms
 ✓ src/console/ConsoleShell.test.tsx > §6 — the masthead keeps the SESSION operator on screen (A14 closed) > admits it could not read the seat rather than showing a name 12ms
 ✓ src/console/ConsoleShell.test.tsx > §5.5 — the rail's `This seat` reads the send posture live > paints the card and materializes NOTHING while the read is in flight 8ms
 ✓ src/console/ConsoleShell.test.tsx > §5.5 — the rail's `This seat` reads the send posture live > renders the OPEN state in the seal register 9ms
 ✓ src/console/ConsoleShell.test.tsx > §5.5 — the rail's `This seat` reads the send posture live > renders a FROZEN switch with the named human and the reason 10ms
 ✓ src/console/ConsoleShell.test.tsx > §5.5 — the rail's `This seat` reads the send posture live > says NO EPISODE RECORDED rather than naming nobody 12ms
 ✓ src/console/ConsoleShell.test.tsx > §5.5 — the rail's `This seat` reads the send posture live > admits it could not read rather than claiming a state 10ms
Not implemented: Window's scrollTo() method
Not implemented: HTMLCanvasElement's getContext() method: without installing the canvas npm package
Not implemented: Window's scrollTo() method
 ✓ src/a11y.test.tsx > AC-7's two NAMED failures > ANNOUNCES the async result in a live region whose text CHANGES 14ms
 ✓ src/a11y.test.tsx > axe — the necessary layer, never the sufficient one > scans EVERY route the router declares — the census, not a list 0ms
 ✓ src/a11y.test.tsx > axe — the necessary layer, never the sufficient one > reaches a GRANDCHILD route, which the retired census could not 1ms
 ✓ src/a11y.test.tsx > axe — the necessary layer, never the sufficient one > finds no violation on /, and REPORTS what it could not judge 74ms
stdout | src/a11y.test.tsx > axe — the necessary layer, never the sufficient one > finds no violation on /console, and REPORTS what it could not judge
axe /console: 2 rule(s) INCOMPLETE (not passes): color-contrast, heading-order

Not implemented: Window's scrollTo() method
Not implemented: Window's scrollTo() method
Not implemented: Window's scrollTo() method
 ✓ src/console/Ledger.test.tsx > axe — the necessary layer, never the sufficient one > finds no violation on the ledger, clean or broken 177ms
 ✓ src/console/Ledger.test.tsx > §5.7 — the VOICE moves with the answer, in the cascade > an UNMAPPED headline really renders mono, not merely asks to 8ms
 ✓ src/console/Ledger.test.tsx > §5.7 — the VOICE moves with the answer, in the cascade > a MAPPED headline really renders Switzer — the law's other half 15ms
 ✓ src/console/Ledger.test.tsx > the lexicon answers only what it holds > does not walk Object.prototype for a key the map never had 0ms
 ✓ src/console/Ledger.test.tsx > W-1 — a LIST detail is no sentence, never "[object Object]" > the ledger read: a LIST detail earns the existing fallback 4ms
 ✓ src/console/Ledger.test.tsx > W-1 — a LIST detail is no sentence, never "[object Object]" > the ledger read: a STRING detail is still the server's own words 5ms
Not implemented: Window's scrollTo() method
Not implemented: HTMLCanvasElement's getContext() method: without installing the canvas npm package
stdout | src/a11y.test.tsx > axe — the necessary layer, never the sufficient one > finds no violation on /emergency-help, and REPORTS what it could not judge
axe /emergency-help: 1 rule(s) INCOMPLETE (not passes): color-contrast

Not implemented: Window's scrollTo() method
Not implemented: Window's scrollTo() method
Not implemented: HTMLCanvasElement's getContext() method: without installing the canvas npm package
Not implemented: HTMLCanvasElement's getContext() method: without installing the canvas npm package
Not implemented: Window's scrollTo() method
stdout | src/console/ConsoleShell.test.tsx > axe — the necessary layer, never the sufficient one > finds no violation on /console, and REPORTS what it could not judge
axe /console: 1 rule(s) INCOMPLETE (not passes): color-contrast

Not implemented: Window's scrollTo() method
Not implemented: Window's scrollTo() method
Not implemented: Window's scrollTo() method
 ✓ src/a11y.test.tsx > axe — the necessary layer, never the sufficient one > finds no violation on /console, and REPORTS what it could not judge 62ms
 ✓ src/a11y.test.tsx > axe — the necessary layer, never the sufficient one > finds no violation on /emergency-help, and REPORTS what it could not judge 23ms
 ✓ src/a11y.test.tsx > axe — the necessary layer, never the sufficient one > scans the console DEGRADED state too, which is what it used to scan 36ms
 ✓ src/a11y.test.tsx > the FAILURE paths — never rendered by any test until now > the stranded page carries the line IN ITS OWN SUBTREE 7ms
 ✓ src/a11y.test.tsx > §5.1a leg (ii) — the affirmative emergency control > is a real LINK, reachable by keyboard 10ms
 ✓ src/a11y.test.tsx > what this harness CANNOT do > proves jsdom cannot measure layout, so REFLOW is owed 0ms
 ✓ src/a11y.test.tsx > what this harness CANNOT do > records the SCREEN-READER half as a HUMAN duty 0ms
Not implemented: Window's scrollTo() method
 ✓ src/console/ConsoleShell.test.tsx > §5.5 — the rail's `This seat` reads the send posture live > admits it could not read when a 200 PARSES TO A FALSY BODY 31ms
 ✓ src/console/ConsoleShell.test.tsx > §5.5 — the rail's `This seat` reads the send posture live > REFUSES the four rows that have no read behind them 11ms
 ✓ src/console/ConsoleShell.test.tsx > §5.5 — the rail's `This seat` reads the send posture live > renders the LAST BEAT as an elapsed AGE, never a wall clock 7ms
 ✓ src/console/ConsoleShell.test.tsx > §5.5 — the rail's `This seat` reads the send posture live > says NO HEARTBEAT RECORDED when there is none — never amber, never blank 10ms
 ✓ src/console/ConsoleShell.test.tsx > axe — the necessary layer, never the sufficient one > finds no violation on /console, and REPORTS what it could not judge 58ms
 ✓ src/console/ConsoleShell.test.tsx > §5.8 — the freeze switch, built from the drawing > keeps the ACT BEHIND A COVER — nothing to hold until it is lifted 8ms
Not implemented: Window's scrollTo() method
Not implemented: Window's scrollTo() method
 ✓ src/console/ConsoleShell.test.tsx > §5.8 — the freeze switch, built from the drawing > states the CONSEQUENCE in his own words, and keeps it on screen 7ms
 ✓ src/console/ConsoleShell.test.tsx > §5.8 — the freeze switch, built from the drawing > refuses to arm without a typed reason 8ms
 ✓ src/console/Dispatch.test.tsx > §7.5 — the hold IS the ceremony, on every act of this lane > a full hold on the page row POSTS to the page's own path with an EMPTY body naming nobody 921ms
 ✓ src/console/Holds.test.tsx > §7.5 — the hold IS the ceremony, on all four acts > a full hold on "confirm the handoff" POSTS to its own path with the reason and NOBODY'S NAME 919ms
 ✓ src/console/Escalations.test.tsx > §7.5 — the hold IS the ceremony, on the last inch too > commits NOTHING on an early release 1029ms
 ✓ src/console/reason.test.tsx > hasVisibleCharacter — the shared gate > refuses zero-width space U+200B 1ms
 ✓ src/console/reason.test.tsx > hasVisibleCharacter — the shared gate > refuses zero-width joiner U+200D 0ms
 ✓ src/console/reason.test.tsx > hasVisibleCharacter — the shared gate > refuses byte-order mark U+FEFF 0ms
 ✓ src/console/reason.test.tsx > hasVisibleCharacter — the shared gate > refuses ideographic space U+3000 0ms
 ✓ src/console/reason.test.tsx > hasVisibleCharacter — the shared gate > refuses two ASCII spaces 0ms
 ✓ src/console/reason.test.tsx > hasVisibleCharacter — the shared gate > refuses mixed invisibles 0ms
 ✓ src/console/reason.test.tsx > hasVisibleCharacter — the shared gate > refuses empty 0ms
 ✓ src/console/reason.test.tsx > hasVisibleCharacter — the shared gate > passes a real reason 0ms
 ✓ src/console/reason.test.tsx > hasVisibleCharacter — the shared gate > passes a real reason carrying an invisible, and never edits it 0ms
 ✓ src/console/reason.test.tsx > hasVisibleCharacter — the shared gate > pins what the old spelling would have done 0ms
 ✓ src/console/reason.test.tsx > the button cannot arm on a reason nobody can see > stays disabled for zero-width space U+200B 31ms
 ✓ src/console/reason.test.tsx > the button cannot arm on a reason nobody can see > stays disabled for zero-width joiner U+200D 5ms
 ✓ src/console/reason.test.tsx > the button cannot arm on a reason nobody can see > stays disabled for byte-order mark U+FEFF 5ms
 ✓ src/console/reason.test.tsx > the button cannot arm on a reason nobody can see > stays disabled for ideographic space U+3000 5ms
 ✓ src/console/reason.test.tsx > the button cannot arm on a reason nobody can see > stays disabled for two ASCII spaces 5ms
 ✓ src/console/reason.test.tsx > the button cannot arm on a reason nobody can see > stays disabled for mixed invisibles 6ms
 ✓ src/console/reason.test.tsx > the button cannot arm on a reason nobody can see > stays disabled for empty 4ms
 ✓ src/console/reason.test.tsx > the button cannot arm on a reason nobody can see > arms for a real reason — the cure shut no lawful door 4ms
 ✓ src/console/reason.test.tsx > the button cannot arm on a reason nobody can see > arms for a real reason carrying an invisible 5ms
 ✓ src/console/Storm.test.tsx > §7.3 — a FAILED read is an amber admission, NEVER the calm > admits the failure and does NOT say "no cards waiting" 64ms
 ✓ src/console/Storm.test.tsx > §7.3 — a FAILED read is an amber admission, NEVER the calm > admits a FALSY 200 body rather than a blank storm 6ms
 ✓ src/console/Storm.test.tsx > §7.3 — a FAILED read is an amber admission, NEVER the calm > admits a 200 missing the contract (rows without total/backlog) 5ms
 ✓ src/console/Storm.test.tsx > §7.3 — a FAILED read is an amber admission, NEVER the calm > LOADING IS NOTHING (§7.2, DON'T 10) — never a spinner sentence 1ms
 ✓ src/console/Storm.test.tsx > the queue, drawn whole in the ceremony's grammar > keeps the SERVED order (the ascending-rank re-sort would flip it) 8ms
 ✓ src/console/Storm.test.tsx > the queue, drawn whole in the ceremony's grammar > renders the three content states as DIFFERENT FACTS — and the member's own act outranks the shield 4ms
 ✓ src/console/Storm.test.tsx > the queue, drawn whole in the ceremony's grammar > says WHY the floor lifted a card (the warn kicker), the holds, and the pattern count 4ms
 ✓ src/console/Storm.test.tsx > the queue, drawn whole in the ceremony's grammar > the BANNER rides verbatim and the BRIEF tells the whole arithmetic — shown, total, and the backlog behind the page 4ms
 ✓ src/console/Storm.test.tsx > the queue, drawn whole in the ceremony's grammar > a non-empty BACKLOG forbids the calm even with zero rows 3ms
Not implemented: HTMLCanvasElement's getContext() method: without installing the canvas npm package
 ✓ src/console/Storm.test.tsx > the queue, drawn whole in the ceremony's grammar > the TRUE calm: only a successful, WHOLLY empty read says it 3ms
 ✓ src/console/Storm.test.tsx > the queue, drawn whole in the ceremony's grammar > has no serious axe violations 32ms
 ✓ src/console/Storm.test.tsx > W-1 — a LIST detail is no sentence, never "[object Object]" > the queue read: a LIST detail earns the existing fallback 5ms
 ✓ src/console/Storm.test.tsx > W-1 — a LIST detail is no sentence, never "[object Object]" > the queue read: a STRING detail is still the server's own words 4ms
 ✓ src/console/CaseRoom.test.tsx > §7.5 — the hold IS the ceremony > commits NOTHING on an early release 1030ms
 ✓ src/console/Dispatch.test.tsx > §7.5 — the hold IS the ceremony, on every act of this lane > a full hold on the assignment row POSTS to the assignment's own path — offered only to the assignee's OWN seat 911ms
 ✓ src/console/Dispatch.test.tsx > §7.5 — the hold IS the ceremony, on every act of this lane > a seat that is NOT the assignee gets the ON-BEHALF ceremony, never the plain ack — the lead clause still names whose act an ack is 6ms
 ✓ src/console/Quarantine.test.tsx > §7.5 — the hold IS the ceremony, on this queue row too > commits NOTHING on an early release 1028ms
 ✓ src/console/Holds.test.tsx > §7.5 — the hold IS the ceremony, on all four acts > a full hold on "discharge the obligation" POSTS to its own path with the reason and NOBODY'S NAME 909ms
 ✓ src/console/Escalations.test.tsx > §7.5 — the hold IS the ceremony, on the last inch too > a full hold POSTS a reason and NOTHING that names a resolver 909ms
 ✓ src/console/CaseRoom.test.tsx > §7.5 — the hold IS the ceremony > a full hold POSTS a reason and NOTHING that names an approver 912ms
 ✓ src/console/Dispatch.test.tsx > §7.5 — the hold IS the ceremony, on every act of this lane > the on-behalf hold arms only on a visible reason, POSTS it to its own path, and names nobody in the body 913ms
 ✓ src/console/Holds.test.tsx > §7.5 — the hold IS the ceremony, on all four acts > a full hold on "resolve the notice" POSTS to its own path with the reason and NOBODY'S NAME 911ms
 ✓ src/console/Quarantine.test.tsx > §7.5 — the hold IS the ceremony, on this queue row too > a full hold POSTS a reason and NOTHING that names an operator 910ms
 ✓ src/console/Escalations.test.tsx > §7.5 — the hold IS the ceremony, on the last inch too > never closes on Enter — pointer-hold or Space-hold only 1026ms
 ✓ src/console/Escalations.test.tsx > §7.5 — the hold IS the ceremony, on the last inch too > keeps its SAFETY DURATION and marks itself for reduced motion 5ms
 ✓ src/console/Quarantine.test.tsx > §7.5 — the hold IS the ceremony, on this queue row too > never commits on Enter — pointer-hold or Space-hold only 1028ms
 ✓ src/console/Quarantine.test.tsx > §7.5 — the hold IS the ceremony, on this queue row too > keeps its SAFETY DURATION and marks itself for reduced motion 6ms
 ✓ src/console/CaseRoom.test.tsx > §7.5 — the hold IS the ceremony > never signs on Enter — pointer-hold or Space-hold only 1031ms
 ✓ src/console/CaseRoom.test.tsx > §7.5 — the hold IS the ceremony > keeps its SAFETY DURATION and marks itself for reduced motion 5ms
 ✓ src/console/Dispatch.test.tsx > §7.5 — the hold IS the ceremony, on every act of this lane > the REASSIGN act renders on the row, arms on all three facts, and POSTS exactly them to its own path 913ms
Not implemented: Window's scrollTo() method
 ✓ src/console/Holds.test.tsx > §7.5 — the hold IS the ceremony, on all four acts > a full hold on "answer the clock" POSTS to its own path with the reason and NOBODY'S NAME 911ms
 ✓ src/console/ConsoleShell.test.tsx > §5.8 — the freeze switch, built from the drawing > commits NOTHING on an early release 3219ms
 ✓ src/console/Escalations.test.tsx > §7.5 — the hold IS the ceremony, on the last inch too > re-READS after a close — the queue is the record's answer 911ms
 ✓ src/console/Quarantine.test.tsx > §7.5 — the hold IS the ceremony, on this queue row too > re-READS after the act — the list is the record's answer 915ms
Not implemented: HTMLCanvasElement's getContext() method: without installing the canvas npm package
 ✓ src/console/CaseRoom.test.tsx > §7.5 — the hold IS the ceremony > shows the server's refusal, quietly, and stays unsigned 910ms
Not implemented: HTMLCanvasElement's getContext() method: without installing the canvas npm package
stdout | src/console/CaseRoom.test.tsx > axe — the necessary layer, never the sufficient one > finds no violation on the case-room
axe case-room: 1 rule(s) INCOMPLETE (not passes): color-contrast

 ✓ src/console/CaseRoom.test.tsx > axe — the necessary layer, never the sufficient one > finds no violation on the act panel 120ms
 ✓ src/console/CaseRoom.test.tsx > axe — the necessary layer, never the sufficient one > finds no violation on the case-room 24ms
 ✓ src/console/CaseRoom.test.tsx > D-078 — the refusal is offered only where the schema accepts it > offers the refusal on pending_approval 5ms
 ✓ src/console/CaseRoom.test.tsx > D-078 — the refusal is offered only where the schema accepts it > offers the refusal on a DRAFT — D-081, the state a beat really makes 5ms
 ✓ src/console/CaseRoom.test.tsx > D-078 — the refusal is offered only where the schema accepts it > offers NO refusal on any state the schema refuses — approved and after 14ms
 ✓ src/console/CaseRoom.test.tsx > D-078 — the refusal is offered only where the schema accepts it > offers the refusal even when the consequence CANNOT be counted 3ms
 ✓ src/console/CaseRoom.test.tsx > D-078 — refusal is signing's EQUAL (§7.5's ceremony, twice) > refuses to arm without a typed reason 4ms
 ✓ src/console/CaseRoom.test.tsx > D-078 — refusal is signing's EQUAL (§7.5's ceremony, twice) > keeps its own reason — the signature's words never become the NO's 4ms
 ✓ src/console/Dispatch.test.tsx > §7.5 — the hold IS the ceremony, on every act of this lane > the assign form refuses to arm until all three facts are typed, then POSTS exactly them 913ms
 ✓ src/console/Dispatch.test.tsx > §7.5 — the hold IS the ceremony, on every act of this lane > the ack clock MOUNTS at the ratified default and RETURNS to it after a successful assign 5ms
 ✓ src/console/Holds.test.tsx > §7.5 — the hold IS the ceremony, on all four acts > the reason travels AS TYPED — never a cleaned copy 912ms
Not implemented: HTMLCanvasElement's getContext() method: without installing the canvas npm package
Not implemented: HTMLCanvasElement's getContext() method: without installing the canvas npm package
 ✓ src/console/Escalations.test.tsx > §7.5 — the hold IS the ceremony, on the last inch too > shows the server's refusal quietly and leaves the person STANDING 910ms
 ✓ src/console/Escalations.test.tsx > axe — the necessary layer, never the sufficient one > finds no violation on the act on a queue row 88ms
stdout | src/console/Escalations.test.tsx > axe — the necessary layer, never the sufficient one > finds no violation on the last-inch surface
axe escalations: 1 rule(s) INCOMPLETE (not passes): color-contrast

 ✓ src/console/Quarantine.test.tsx > §7.5 — the hold IS the ceremony, on this queue row too > shows the server's refusal quietly and leaves the row STANDING 910ms
 ✓ src/console/Escalations.test.tsx > axe — the necessary layer, never the sufficient one > finds no violation on the last-inch surface 18ms
 ✓ src/console/Escalations.test.tsx > W-1 — a LIST detail is no sentence, never "[object Object]" > the last-inch read: a LIST detail earns the existing fallback 3ms
 ✓ src/console/Escalations.test.tsx > W-1 — a LIST detail is no sentence, never "[object Object]" > the last-inch read: a STRING detail is still the server's own words 2ms
 ✓ src/console/CaseRoom.test.tsx > D-078 — refusal is signing's EQUAL (§7.5's ceremony, twice) > commits NOTHING on an early release 1029ms
 ✓ src/console/Dispatch.test.tsx > §7.5 — the hold IS the ceremony, on every act of this lane > commits NOTHING on an early release 1028ms
 ✓ src/console/Holds.test.tsx > §7.5 — the hold IS the ceremony, on all four acts > a button with NO VISIBLE reason never arms — a ZWSP is not a reason 1033ms
 ✓ src/console/Quarantine.test.tsx > OVERFLOWED is not smoothed into success (§5.6a, one law over) > says the report went back into the QUEUE, not onto the desk 909ms
 ✓ src/console/Escalations.test.tsx > W-1 — a LIST detail is no sentence, never "[object Object]" > the close: a LIST detail earns the existing fallback 908ms
 ✓ src/console/CaseRoom.test.tsx > D-078 — refusal is signing's EQUAL (§7.5's ceremony, twice) > a full hold POSTS a reason and NOTHING that names a refuser 915ms
Not implemented: HTMLCanvasElement's getContext() method: without installing the canvas npm package
 ✓ src/console/Dispatch.test.tsx > §7.5 — the hold IS the ceremony, on every act of this lane > never commits on Enter — pointer-hold or Space-hold only 1035ms
 ✓ src/console/Dispatch.test.tsx > §7.5 — the hold IS the ceremony, on every act of this lane > keeps its SAFETY DURATION and marks itself for reduced motion 8ms
 ✓ src/console/Escalations.test.tsx > W-1 — a LIST detail is no sentence, never "[object Object]" > the close: a STRING detail is still the server's own words 909ms
Not implemented: HTMLCanvasElement's getContext() method: without installing the canvas npm package
 ✓ src/console/Quarantine.test.tsx > OVERFLOWED is not smoothed into success (§5.6a, one law over) > says NOTHING of the kind when the report ADMITTED 910ms
 ✓ src/console/Quarantine.test.tsx > axe — the necessary layer, never the sufficient one > finds no violation on the act on a destroyed row 92ms
stdout | src/console/Quarantine.test.tsx > axe — the necessary layer, never the sufficient one > finds no violation on the dead-letter surface
axe quarantine: 1 rule(s) INCOMPLETE (not passes): color-contrast

Not implemented: Window's scrollTo() method
 ✓ src/console/Holds.test.tsx > §7.5 — the hold IS the ceremony, on all four acts > an EARLY RELEASE commits nothing 1041ms
 ✓ src/console/Quarantine.test.tsx > axe — the necessary layer, never the sufficient one > finds no violation on the dead-letter surface 18ms
 ✓ src/console/Quarantine.test.tsx > W-1 — a LIST detail is no sentence, never "[object Object]" > the dead-letter read: a LIST detail earns the existing fallback 3ms
 ✓ src/console/Quarantine.test.tsx > W-1 — a LIST detail is no sentence, never "[object Object]" > the dead-letter read: a STRING detail is still the server's own words 2ms
 ✓ src/console/ConsoleShell.test.tsx > §5.8 — the freeze switch, built from the drawing > a full hold POSTS a reason and NOTHING that names a thrower 3017ms
 ✓ src/console/CaseRoom.test.tsx > D-078 — refusal is signing's EQUAL (§7.5's ceremony, twice) > never refuses on Enter — pointer-hold or Space-hold only 1028ms
 ✓ src/console/CaseRoom.test.tsx > D-078 — refusal is signing's EQUAL (§7.5's ceremony, twice) > carries the SAME safety ring and the SAME 900ms clock 4ms
 ✓ src/console/CaseRoom.test.tsx > D-078 — refusal is signing's EQUAL (§7.5's ceremony, twice) > names the human who will refuse, on the button itself 4ms
 ✓ src/console/CaseRoom.test.tsx > D-078 — refusal is signing's EQUAL (§7.5's ceremony, twice) > offers NO refusal at all when no one is at the seat 3ms
 ✓ src/console/CaseRoom.test.tsx > D-078 — refusal is signing's EQUAL (§7.5's ceremony, twice) > CLAIMS NO DELIVERY — the record carries the reason, not the drafter 4ms
 ✓ src/console/Dispatch.test.tsx > §7.5 — the hold IS the ceremony, on every act of this lane > re-READS after an act — the lane is the record's answer 922ms
Not implemented: HTMLCanvasElement's getContext() method: without installing the canvas npm package
 ✓ src/console/CaseRoom.test.tsx > D-078 — refusal is signing's EQUAL (§7.5's ceremony, twice) > shows the server's refusal, quietly, and the notice stays 909ms
 ✓ src/console/CaseRoom.test.tsx > D-078 — refusal is signing's EQUAL (§7.5's ceremony, twice) > gives the second act its OWN ids — one label, one input 5ms
 ✓ src/console/CaseRoom.test.tsx > D-078 — refusal is signing's EQUAL (§7.5's ceremony, twice) > finds no axe violation with BOTH exits on the panel 33ms
 ✓ src/console/CaseRoom.test.tsx > §5.3 — the draft well shows the words, and composes none of them > renders the notice's own body in `.well.draftwell`, in typographic quotes 4ms
 ✓ src/console/CaseRoom.test.tsx > §5.3 — the draft well shows the words, and composes none of them > shows whatever the WIRE says — nothing in this file is the body 4ms
 ✓ src/console/CaseRoom.test.tsx > §5.3 — the draft well shows the words, and composes none of them > sits in §5.3's fixed order — kicker → title → draft well → terms 4ms
 ✓ src/console/CaseRoom.test.tsx > §5.3 — the draft well shows the words, and composes none of them > carries the operator's typed line inside the words it shows 4ms
 ✓ src/console/CaseRoom.test.tsx > §5.3 — the draft well shows the words, and composes none of them > shows the SERVER's reason, never a blank well, when there are no lawful words 4ms
 ✓ src/console/CaseRoom.test.tsx > §5.3 — the draft well shows the words, and composes none of them > FLAGGED, NOT RULED — a SIGNED notice is shown no well at all 3ms
 ✓ src/console/CaseRoom.test.tsx > W-1 — a LIST detail is no sentence, never "[object Object]" > the case read: a LIST detail earns the existing fallback 2ms
 ✓ src/console/CaseRoom.test.tsx > W-1 — a LIST detail is no sentence, never "[object Object]" > the case read: a STRING detail is still the server's own words 2ms
Not implemented: HTMLCanvasElement's getContext() method: without installing the canvas npm package
 ✓ src/console/Quarantine.test.tsx > W-1 — a LIST detail is no sentence, never "[object Object]" > the re-admission: a LIST detail earns the existing fallback 907ms
 ✓ src/console/Quarantine.test.tsx > W-1 — a LIST detail is no sentence, never "[object Object]" > the re-admission: a STRING detail is still the server's own words 906ms
 ✓ src/console/Dispatch.test.tsx > §7.5 — the hold IS the ceremony, on every act of this lane > shows the server's refusal quietly and leaves the row STANDING 910ms
 ✓ src/console/Dispatch.test.tsx > axe — the necessary layer, never the sufficient one > finds no violation on the lane with every act armed 103ms
 ✓ src/console/Dispatch.test.tsx > W-1 — a LIST detail is no sentence, never "[object Object]" > the lane read: a LIST detail earns the existing fallback 3ms
 ✓ src/console/Dispatch.test.tsx > W-1 — a LIST detail is no sentence, never "[object Object]" > the lane read: a STRING detail is still the server's own words 2ms
 ✓ src/console/Holds.test.tsx > §7.5 — the hold IS the ceremony, on all four acts > ENTER never commits — only a pointer-hold or a Space-hold does 1932ms
 ✓ src/console/Holds.test.tsx > §7.5 — the hold IS the ceremony, on all four acts > the ring is EXEMPT from reduced motion — deliberation is not decoration 4ms
 ✓ src/console/CaseRoom.test.tsx > W-1 — a LIST detail is no sentence, never "[object Object]" > the signature: a LIST detail earns the existing fallback 909ms
Not implemented: HTMLCanvasElement's getContext() method: without installing the canvas npm package
 ✓ src/console/Holds.test.tsx > §7.3 — a refused act shows the SERVER's sentence and the hold STAYS > renders the refusal whole and leaves the row standing 909ms
 ✓ src/console/Holds.test.tsx > axe — the necessary layer, never the sufficient one > finds no violation on the lane with every act armed 105ms
 ✓ src/console/Holds.test.tsx > W-1 — a LIST detail is no sentence, never "[object Object]" > the holds read: a LIST detail earns the existing fallback 3ms
 ✓ src/console/Holds.test.tsx > W-1 — a LIST detail is no sentence, never "[object Object]" > the holds read: a STRING detail is still the server's own words 3ms
Not implemented: Window's scrollTo() method
Not implemented: Window's scrollTo() method
Not implemented: Window's scrollTo() method
Not implemented: Window's scrollTo() method
 ✓ src/console/ConsoleShell.test.tsx > §5.8 — the freeze switch, built from the drawing > never throws on Enter — pointer-hold or Space-hold only 3211ms
 ✓ src/console/ConsoleShell.test.tsx > §5.8 — the freeze switch, built from the drawing > spends the DRAWN 3000ms and marks itself for reduced motion 7ms
 ✓ src/console/ConsoleShell.test.tsx > §5.8 — the freeze switch, built from the drawing > names the human the SERVER will record, on the button itself 8ms
 ✓ src/console/ConsoleShell.test.tsx > §5.8 — the freeze switch, built from the drawing > offers NO ACT AT ALL when nobody is at the seat 7ms
 ✓ src/console/CaseRoom.test.tsx > W-1 — a LIST detail is no sentence, never "[object Object]" > the signature: a STRING detail is still the server's own words 908ms
 ✓ src/console/CaseRoom.test.tsx > W-1 — a LIST detail is no sentence, never "[object Object]" > the refusal: a LIST detail earns the existing fallback 908ms
 ✓ src/console/CaseRoom.test.tsx > W-1 — a LIST detail is no sentence, never "[object Object]" > the refusal: a STRING detail is still the server's own words 908ms
Not implemented: Window's scrollTo() method
 ✓ src/console/ConsoleShell.test.tsx > §5.8 — the direction is the SWITCH's, never a toggle > offers only the LIFT on a frozen campus, and NOT in the alarm register 3012ms
Not implemented: Window's scrollTo() method
Not implemented: Window's scrollTo() method
 ✓ src/console/ConsoleShell.test.tsx > §5.8 — the direction is the SWITCH's, never a toggle > offers the THROW under a PLATFORM freeze this seat does not own 3023ms
 ✓ src/console/ConsoleShell.test.tsx > §5.8 — the direction is the SWITCH's, never a toggle > wears the ALARM REGISTER on the throw and only there 13ms
Not implemented: Window's scrollTo() method
 ✓ src/console/ConsoleShell.test.tsx > §5.8 — the direction is the SWITCH's, never a toggle > flips the STANDING STRIP from the act's own answer 3018ms
Not implemented: Window's scrollTo() method
Not implemented: HTMLCanvasElement's getContext() method: without installing the canvas npm package
Not implemented: Window's scrollTo() method
 ✓ src/console/ConsoleShell.test.tsx > §5.8 — the direction is the SWITCH's, never a toggle > shows the server's refusal quietly and leaves the switch WHERE IT WAS 3015ms
 ✓ src/console/ConsoleShell.test.tsx > axe — the freeze switch > finds no violation on the throw face 46ms
Not implemented: Window's scrollTo() method
 ✓ src/console/ConsoleShell.test.tsx > W-1 — a LIST detail is no sentence, never "[object Object]" > the freeze switch: a LIST detail earns the existing fallback 3010ms
Not implemented: Window's scrollTo() method
Not implemented: Window's scrollTo() method
Not implemented: Window's scrollTo() method
Not implemented: Window's scrollTo() method
 ✓ src/console/ConsoleShell.test.tsx > W-1 — a LIST detail is no sentence, never "[object Object]" > the freeze switch: a STRING detail is still the server's own words 3010ms
 ✓ src/console/ConsoleShell.test.tsx > PR-34 existing gated reads follow ordinary sign-in > escalations refreshes after the actual form resolves a seat 33ms
 ✓ src/console/ConsoleShell.test.tsx > PR-34 existing gated reads follow ordinary sign-in > quarantine refreshes after the actual form resolves a seat 29ms
 ✓ src/console/ConsoleShell.test.tsx > PR-34 existing gated reads follow ordinary sign-in > dispatch refreshes after the actual form resolves a seat 26ms
Not implemented: Window's scrollTo() method
 ✓ src/console/ConsoleShell.test.tsx > PR-34 existing gated reads follow ordinary sign-in > holds refreshes after the actual form resolves a seat 26ms
 ✓ src/console/ConsoleShell.test.tsx > PR-34 existing gated reads follow ordinary sign-in > ledger refreshes after the actual form resolves a seat 26ms
 ✓ src/console/ConsoleShell.test.tsx > PR-34 gated read context lifetime > escalations clears resolved facts across loading, out and error; return refreshes 10ms
 ✓ src/console/ConsoleShell.test.tsx > PR-34 gated read context lifetime > quarantine clears resolved facts across loading, out and error; return refreshes 10ms
 ✓ src/console/ConsoleShell.test.tsx > PR-34 gated read context lifetime > dispatch clears resolved facts across loading, out and error; return refreshes 13ms
 ✓ src/console/ConsoleShell.test.tsx > PR-34 gated read context lifetime > holds clears resolved facts across loading, out and error; return refreshes 9ms
 ✓ src/console/ConsoleShell.test.tsx > PR-34 gated read context lifetime > ledger clears resolved facts across loading, out and error; return refreshes 11ms
 ✓ src/console/ConsoleShell.test.tsx > PR-34 gated read context lifetime > escalations ignores an old success after the next seat is refused 3ms
 ✓ src/console/ConsoleShell.test.tsx > PR-34 gated read context lifetime > quarantine ignores an old success after the next seat is refused 2ms
 ✓ src/console/ConsoleShell.test.tsx > PR-34 gated read context lifetime > dispatch ignores an old success after the next seat is refused 2ms
 ✓ src/console/ConsoleShell.test.tsx > PR-34 gated read context lifetime > holds ignores an old success after the next seat is refused 1ms
 ✓ src/console/ConsoleShell.test.tsx > PR-34 gated read context lifetime > ledger ignores an old success after the next seat is refused 2ms
 ✓ src/console/ConsoleShell.test.tsx > PR-34 gated read context lifetime > escalations ignores an old rejection after the next seat succeeds 2ms
Not implemented: Window's scrollTo() method
 ✓ src/console/ConsoleShell.test.tsx > PR-34 gated read context lifetime > quarantine ignores an old rejection after the next seat succeeds 2ms
 ✓ src/console/ConsoleShell.test.tsx > PR-34 gated read context lifetime > dispatch ignores an old rejection after the next seat succeeds 3ms
 ✓ src/console/ConsoleShell.test.tsx > PR-34 gated read context lifetime > holds ignores an old rejection after the next seat succeeds 2ms
 ✓ src/console/ConsoleShell.test.tsx > PR-34 gated read context lifetime > ledger ignores an old rejection after the next seat succeeds 2ms
 ✓ src/console/ConsoleShell.test.tsx > PR-34 gated read context lifetime > escalations clears settled facts before a different identity read resolves 3ms
 ✓ src/console/ConsoleShell.test.tsx > PR-34 gated read context lifetime > quarantine clears settled facts before a different identity read resolves 2ms
 ✓ src/console/ConsoleShell.test.tsx > PR-34 gated read context lifetime > dispatch clears settled facts before a different identity read resolves 3ms
 ✓ src/console/ConsoleShell.test.tsx > PR-34 gated read context lifetime > holds clears settled facts before a different identity read resolves 2ms
 ✓ src/console/ConsoleShell.test.tsx > PR-34 gated read context lifetime > ledger clears settled facts before a different identity read resolves 3ms
 ✓ src/console/ConsoleShell.test.tsx > PR-34 gated read context lifetime > ignores a pending prior read in loading, then rereads the same identity 3ms
 ✓ src/console/ConsoleShell.test.tsx > PR-34 gated read context lifetime > ignores a pending prior read in out, then rereads the same identity 3ms
 ✓ src/console/ConsoleShell.test.tsx > PR-34 gated read context lifetime > ignores a pending prior read in error, then rereads the same identity 3ms
 ✓ src/console/ConsoleShell.test.tsx > PR-34 gated read context lifetime > holds clears the previous card and discards its delayed reply 3ms
 ✓ src/console/ConsoleShell.test.tsx > PR-34 gated read context lifetime > ledger clears the previous card and discards its delayed reply 3ms
 ✓ src/console/ConsoleShell.test.tsx > PR-34 gated read context lifetime > preserves a dispatch draft and its DOM node across equivalent identity objects 4ms
 ✓ src/console/ConsoleShell.test.tsx > PR-34 gated read context lifetime > keeps open reads available while the shell seat is unresolved 10ms

 Test Files  11 passed (11)
      Tests  333 passed (333)
   Start at  07:52:12
   Duration  30.19s (transform 1.86s, setup 0ms, import 4.63s, tests 75.86s, environment 9.50s)


```

### Full output: Build

Command output preserved from `/private/tmp/console-session-build-4644.log`.

```text

> libration-member-web@0.1.0 build
> tsc -b && vite build

vite v8.2.0 building client environment for production...
[2K
transforming...✓ 117 modules transformed.
rendering chunks...
computing gzip size...
dist/index.html                   0.42 kB │ gzip:   0.28 kB
dist/assets/index-rEseP39a.css   15.28 kB │ gzip:   3.86 kB
dist/assets/index-ZtrmBrha.js   345.62 kB │ gzip: 102.42 kB

✓ built in 108ms

```

### Full output: Static console and readability checks

Command output preserved from `/private/tmp/console-session-static-4644.log`.

```text
.........................................
----------------------------------------------------------------------
Ran 41 tests in 0.516s

OK

```

### Full output: Map

Command output preserved from `/private/tmp/console-session-map-4644.log`.

```text
archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration

```

### Full output: All-five

Command output preserved from `/private/tmp/console-session-allfive-4644.log`.

```text
check_landing: base ac26388c7d81  head HEAD  7 commit(s)  9 path(s)
• sealed set: ✓ none of the 12 sealed paths touched, no never-open lane touched
• append-only: ✓ 2 path(s) checked; 2 standing, 0 declared by this landing's landing-append-only trailer
  · fix_plan.md untouched
  · session/HANDOFF_LOG.md untouched
• trailers: ✓ 7 commit(s), parsed by `git interpret-trailers --parse`
  · 10c831b declares: unattended · rulings 89 99 100 110 · exchange/RULINGS_2026-09-25.md · 
  · 4305a4e declares: unattended · rulings 89 99 100 110 · exchange/RULINGS_2026-09-25.md · 
  · ae19132 declares: unattended · rulings 89 99 100 110 · exchange/RULINGS_2026-09-25.md · 
  · 0fcf159 declares: unattended · rulings 89 99 100 110 · exchange/RULINGS_2026-09-25.md · 
  · 24c0c59 declares: unattended · rulings 89 99 100 110 · exchange/RULINGS_2026-09-25.md · 
  · cb37bcd declares: unattended · rulings 89 99 100 110 · exchange/RULINGS_2026-09-25.md · 
  · 761497f declares: unattended · rulings 89 99 100 110 · exchange/RULINGS_2026-09-25.md · 
• digests: ✓ 0 claim(s) added, 0 checkable against the tree
• person-data: ✓ clean over 965 added line(s) in 9 file(s) (packages/spine/pii.py; exemptions: 1 row(s) from packages/spine/tests/test_fictional_register.py)

check_landing: ✓ all five checks clean

```


## Standalone preparation requested — 2026-09-28

Root reports PR-34 real browser success at10c: five gated sibling rereads after login, four200 and truthful unsealed-ledger404, public reads unchanged. That is parent evidence, not my browser execution. Root also reports combined oracle c56 RED from inherited PR-30 `test_console_panel_sentences` failures: new LateDisposition copy lacks surface ratification. Do not erase that failure or claim PR-30 can land; no sheets, guard edit, hidden strings or self-ratification. Parent closed server/worker7002/task tab and released W3.

T2 near session/display truth boundaries, unchanged scope. Prepare a new standalone codex/console-session-reads-standalone branch at verified current origin/main ac26388c7d8173a6d0942dbbfb351a58ace913b3, preserving10c and ae branches/reports. Measured main-to-ae difference in the two PR-34 paths is exactly the LateDisposition import and JSX line in ConsoleShell; ConsoleShell.test is identical. Apply the already reviewed PR-34 semantic added/removed lines only. Final tests should be byte-identical to10c; final source should be byte-identical to10c after omitting exactly those two parent-only PR-30 lines, which are absent from main. Compare signed hunk lines before and after. This is new maker source, no amend/rebase or landing conflict resolution.

Repeat original five actual-router/form tests with unchanged main production source first, preserving original red as historical and recording this fresh red separately. Then apply reviewed source plus full32 controls, run full web/build, lexicon/design/readability and additionally test_console_panel_sentences, map/all-five and diff checks. Independent SAFE is still owed for new source. No external action, capability or admission.


## Standalone result and additive handback — 2026-09-28

**New local maker source ready for independent review; no maker SAFE or admission.** Final clean head `b2abf8b44cc3519be143d2609ed4fc9ba56fb5ca`, branch `codex/console-session-reads-standalone`, base/current origin/main `ac26388c7d8173a6d0942dbbfb351a58ace913b3`. Source frozen after this handback. The report's previous 166829 bytes are preserved exactly (SHA256 `9544a9553c3e3bec9b1ed31636c1265d4d3f3641b602716450f2bd431bf42fc7`), including the pre-code standalone account. The original165052-byte completed PR-34 report still verifies against its originally reported hash f6fa7826879fc05154a15b8ff369f12f879dca96b5ff64402c4a1f1fcdef1036.

Preserved branch tips measured after cleanup:

```text
codex/console-session-reads-standalone  b2abf8b44cc3519be143d2609ed4fc9ba56fb5ca
origin/main                           ac26388c7d8173a6d0942dbbfb351a58ace913b3
codex/console-session-reads            10c831b2fe4dadd0937f688d24eb10c58ea532d5
codex/late-disposition-preflight       ae19132e9342c684167a677b56b9b5387204d11e
```

### Exact transfer, fresh red and scope

The main-to-ae comparison for the two owned files proved the sole parent-only context was the LateDisposition import plus its JSX line. Main's ConsoleShell.test was identical to ae's. On the new branch I first copied **exactly** the old test-only4305a4e6 bytes, without changing main production. The fresh actual router/form run again produced **five expected regressions**, one for each gated sibling, at the missing reread assertion after the masthead successfully resolved. Exit1: five failed/33 skipped. New local red commit `d4b43a09` preserves this result; original4305 and its red output remain unchanged.

Then I applied the already reviewed test bytes from10c and source bytes from10c with exactly those two absent parent-only lines omitted. This is new maker preparation, not a landing-time merge conflict resolution, amend, rebase or reset. No main content was dropped. I did not edit copy, access rules, public read behavior, useSeat, CSS or any action. Only ConsoleShell.tsx and ConsoleShell.test.tsx differ from main.

The first equivalence script used an overly strict interleaved plus/minus sequence comparison and exited1 at `AssertionError: web/src/console/ConsoleShell.tsx`. That measurement is retained here rather than hidden: removing the parent-only JSX separates no longer the Holds/Ledger changes, so Git groups their two removals before their six additions in one hunk. There was no semantic line difference. I inspected both exact diffs, then checked **ordered added lines independently and ordered removed lines independently**, preserving multiplicity, plus full resulting source/test byte identities. Both files pass these checks after the final commit:

- Production: exactly37 added lines and6 removed lines, ordered by sign identical to reviewed ae..10c; current source byte-identical to10c after omitting precisely the two known parent-only lines.
- Tests: exactly233 added lines and2 removed lines, ordered by sign identical; current entire test file byte-identical to10c.
- Main-relative total: two paths, +270/-8, matching the reviewed PR-34 delta. All old main content remains except the exact previously reviewed replacement lines.

The verification scripts are `/private/tmp/console-session-standalone-cure-4644.py` (original overstrict comparison retained) and `/private/tmp/console-session-standalone-verify-4644.py` (read-only byte/ordered-line verification). Structured proof is preserved below from `/private/tmp/console-session-standalone-equivalence-4644.json`.

### Final standalone checks

- Full web suite: **313 passed across10 files**, zero failed/skipped. That count is main's281 plus the identical32 PR-34 controls. The earlier333 count included20 PR-30 preflight cases in one additional file; none of main's tests were removed or weakened here. All32 controls ran as part of the full final suite, so no duplicate focused rerun was needed.
- Build: exit0, TypeScript/Vite8.2.0;116 modules,100ms Vite build. Assets index-rEseP39a.css15.28kB (gzip3.86kB), index-Cv0aJdMy.js338.33kB (gzip100.38kB). Different module count reflects absent PR-30 source.
- Static suite: **56 passed**, comprising unchanged37 console lexicon/design,4 readability, and **15 test_console_panel_sentences** cases. Complete command and output below. No guard, sentence table, sheet, ratification or hidden-string change.
- Architecture map check: exit0, byte-equal without regeneration.
- Diff whitespace check main..HEAD: exit0, no output.
- All-five main..HEAD: exit0, **two commits/two paths**; no sealed/never-open paths; standing append-only files untouched; both commit trailers parsed; zero new digest claims; fictional-data scan clean over270 added lines.
- Final git status empty. Reviewed branches preserved, verified current origin/main remainsac26388c. No fetch/push/remote action.

Cure commit `b2abf8b44cc3519be143d2609ed4fc9ba56fb5ca` contains truthful contiguous Landing-Basis, session and attribution trailers. The source behaviors and test coverage remain as described in the original report; the reviewed minimum change was carried over, not expanded.

### Copy-ratification boundary and remaining work

Root's full combined-oracle c56 RED remains material: inherited PR-30 LateDisposition words lack surface ratification under test_console_panel_sentences. **This standalone source does not cure or ratify those words.** It starts from existing main without PR-30 and adds only independently bounded PR-34. The successful standalone sentence guard is evidence for this standalone tree only, never a retroactive green for10c/ae or c56. No sheets were opened or edited and no checker was changed. Original reports and branches preserve the failed combined context.

Parent's actual browser passed at10c with five post-login gated rereads (four200 and truthful ledger404), and public requests unchanged. That is parent-owned evidence on10c, not a browser execution on this new standalone head. Root owns whether the exact-delta continuity plus a new nonmaker review and combined oracle is sufficient for progression. This maker makes no standalone source SAFE, CI/full-oracle, deployment, AT, capability/E* or founder-scope admission claim.

The unchanged scope limits still apply: only observed useSeat states are handled, with no new logout/expiry/cross-tab mechanism. Public reads remain open and mounted; no authorization grant or action behavior change. New UI runtime work here was mock-based only; no DB/server/browser, provider or external resource was acquired.

### Cleanup and explicit stop

Before test execution, both manifests again matched dependency checkout working and tracked HEAD bytes, with the same hashes in the original account. Reused only an owned temporary W3 web/node_modules symlink to the existing percard-sort-door target; no install or lock/manifest change. After build/tests, exact link and target were asserted before unlink. `OWNED_SYMLINK_REMOVED True TARGET_RETAINED True`. Final source status is clean. No automatic approval rejection, rejected-action retry or nested agent. Ignored generated build outputs may remain for parent use.

Next step is armed with parent handback of exact standalone head and full evidence. **Explicit maker stop: no more source changes pending independent review or a new bounded assignment.**

### Standalone equivalence proof

```json
{
  "base": "ac26388c7d8173a6d0942dbbfb351a58ace913b3",
  "reviewed": "10c831b2fe4dadd0937f688d24eb10c58ea532d5",
  "omitted_parent_only_context": [
    "import { LateDisposition } from './LateDisposition'\n",
    "          {card && <LateDisposition cardId={card} session={seat} />}\n"
  ],
  "files": {
    "web/src/console/ConsoleShell.tsx": {
      "added_ordered_lines_identical": true,
      "added_line_count": 37,
      "removed_ordered_lines_identical": true,
      "removed_line_count": 6,
      "sha256": "e54e3d89ede031ef8c3aa387df6edfcdb98cb2c4b83a6c3d2faddaeb73c4ae91"
    },
    "web/src/console/ConsoleShell.test.tsx": {
      "added_ordered_lines_identical": true,
      "added_line_count": 233,
      "removed_ordered_lines_identical": true,
      "removed_line_count": 2,
      "sha256": "8d8a8de45f0ab0e6618a8f731e1b1a3349f4bd27a83d43c4e18cef9520a52fc3"
    }
  },
  "tests_byte_identical_to_reviewed": true,
  "source_byte_identical_except_two_parent_only_lines": true,
  "hunk_grouping_note": "Without the parent-only LateDisposition JSX between Holds and Ledger, git combines those adjacent changes into one hunk; the ordered added lines and ordered removed lines each remain identical."
}
```

### Exact main-relative diff

```diff
diff --git a/web/src/console/ConsoleShell.test.tsx b/web/src/console/ConsoleShell.test.tsx
index 1c12f128..451adabb 100644
--- a/web/src/console/ConsoleShell.test.tsx
+++ b/web/src/console/ConsoleShell.test.tsx
@@ -21,12 +21,18 @@
 // zero files; that guard now has something to hold. (The last two only
 // reached this directory when the door asked them to: they had been reading
 // the token sheet alone — the one file a builder never writes in.)
-import { fireEvent, render, screen, waitFor } from '@testing-library/react'
+import { act, fireEvent, render, screen, waitFor } from '@testing-library/react'
 import { RouterProvider, createMemoryHistory } from '@tanstack/react-router'
 import axe from 'axe-core'
 import { afterEach, describe, expect, it, vi } from 'vitest'
 
-import { FREEZE_HOLD_MS } from './ConsoleShell'
+import { FREEZE_HOLD_MS, SessionRead } from './ConsoleShell'
+import type { ComponentProps } from 'react'
+import { Dispatch } from './Dispatch'
+import { Escalations } from './Escalations'
+import { Holds } from './Holds'
+import { Ledger } from './Ledger'
+import { Quarantine } from './Quarantine'
 import { router } from '../router'
 
 // The masthead no longer renders a constant — it renders whatever
@@ -925,3 +931,228 @@ describe('W-1 — a LIST detail is no sentence, never "[object Object]"', () =>
       expect(said).not.toContain('[object Object]')
     }, 20000)
 })
+
+
+// PR-34 · 2026-09-28. Actual router and ordinary sign-in, no action controls.
+const READ_CARD = '11111111-2222-4333-8444-555555555555'
+const siblingReads = [
+  ['escalations', 'the last inch could not be read from this seat', 'No one is unreached'],
+  ['quarantine', 'what the machine destroyed could not be read from this seat', 'The machine has destroyed nothing'],
+  ['dispatch', 'the dispatch lane could not be read', 'Nothing waits on this lane'],
+  ['holds', 'what holds this card open could not be read', 'Nothing holds this card open'],
+  ['ledger', '✕ no ledger', 'Nothing is sealed under this card yet.'],
+] as const
+
+function siblingBody(name: string) {
+  if (name === 'escalations') return { escalations: [] }
+  if (name === 'quarantine') return { quarantined: [] }
+  if (name === 'dispatch') return { pages: [], assignments: [] }
+  if (name === 'holds') return { card_id: READ_CARD, overlay: 'none',
+    live_overlays: [], unserved: [], in_flight: [], open_tasks: [],
+    correction_holds: [], rest_holds: [] }
+  return { card_id: READ_CARD, entries: [], chain: { entries: 0, breaks: 0,
+    first_break: null, at: '2026-09-28T00:00:00Z', checked: ['canonical', 'chain'],
+    unchecked: ['merkle', 'timestamp', 'coverage'] } }
+}
+
+function openReadBody(url: string) {
+  if (url.endsWith('/queue')) return { rows: [], total: 0, assist_banner: null,
+    backlog: { waiting: 0, waiting_tripwire: 0, oldest_enqueued_at: null, waiting_deferred: 0 } }
+  if (url.endsWith('/notices')) return { card_id: READ_CARD, notices: [] }
+  return OPEN_POSTURE
+}
+
+describe('PR-34 existing gated reads follow ordinary sign-in', () => {
+  afterEach(() => window.history.replaceState({}, '', '/'))
+  it.each(siblingReads)('%s refreshes after the actual form resolves a seat', async (name, refused, current) => {
+    let signedIn = false
+    const calls: string[] = []
+    vi.spyOn(globalThis, 'fetch').mockImplementation((input) => {
+      const url = String(input)
+      calls.push(url)
+      if (url.endsWith('/session/login')) {
+        signedIn = true
+        return Promise.resolve(jsonResponse({}))
+      }
+      if (url.endsWith('/session/whoami')) return Promise.resolve(signedIn
+        ? jsonResponse(OPERATOR) : jsonResponse({}, 401))
+      const sibling = siblingReads.find(([leaf]) => url.endsWith('/' + leaf))
+      if (sibling) return Promise.resolve(signedIn
+        ? jsonResponse(siblingBody(sibling[0])) : jsonResponse({}, 401))
+      if (url.endsWith('/late-disposition')) return Promise.resolve(jsonResponse({}, 404))
+      return Promise.resolve(jsonResponse(openReadBody(url)))
+    })
+    window.history.replaceState({}, '', `/console?card=${READ_CARD}`)
+    const view = await at('/console')
+    await waitFor(() => expect(screen.getByText(refused)).toBeTruthy())
+    const before = calls.filter(url => url.endsWith('/' + name)).length
+    const openBefore = calls.filter(url => /\/(queue|notices|send-posture)$/.test(url))
+    const openNodes = ['.storm', '.caseroom', '.rail'].map(selector => view.container.querySelector(selector))
+    expect(openNodes.every(Boolean)).toBe(true)
+    fireEvent.change(screen.getByLabelText('Operator handle'), { target: { value: OPERATOR.handle } })
+    fireEvent.change(screen.getByLabelText('Password'), { target: { value: 'fictional-test-password' } })
+    fireEvent.click(screen.getByRole('button', { name: 'Sign in' }))
+    await waitFor(() => expect(screen.getByText(OPERATOR.seat)).toBeTruthy())
+    await waitFor(() => expect(calls.filter(url => url.endsWith('/' + name)).length).toBeGreaterThan(before))
+    await waitFor(() => expect(view.container.textContent).toContain(current))
+    expect(screen.queryByText(refused)).toBeNull()
+    expect(calls.filter(url => /\/(queue|notices|send-posture)$/.test(url))).toEqual(openBefore)
+    expect(['.storm', '.caseroom', '.rail'].map(selector => view.container.querySelector(selector))).toEqual(openNodes)
+    expect(calls.filter(url => url.includes('/freeze') || url.includes('/stamp'))).toEqual([])
+  })
+})
+
+
+type ReadSeat = ComponentProps<typeof SessionRead>['session']
+const READ_SEAT: ReadSeat = { at: 'in', who: OPERATOR }
+function siblingView(name: string, session: ReadSeat, cardId = READ_CARD) {
+  const seat = session.at === 'in' ? session.who : null
+  const child = name === 'escalations' ? <Escalations seat={seat} />
+    : name === 'quarantine' ? <Quarantine seat={seat} />
+    : name === 'dispatch' ? <Dispatch seat={seat} />
+    : name === 'holds' ? <Holds cardId={cardId} seat={seat} />
+    : <Ledger cardId={cardId} seat={seat} />
+  return <SessionRead session={session} cardId={name === 'holds' || name === 'ledger' ? cardId : undefined}>
+    {child}
+  </SessionRead>
+}
+function deferredRead() {
+  let resolve!: (r: Response) => void
+  let reject!: (e: Error) => void
+  const promise = new Promise<Response>((yes, no) => { resolve = yes; reject = no })
+  return { promise, resolve, reject }
+}
+
+describe('PR-34 gated read context lifetime', () => {
+  it.each(siblingReads)('%s clears resolved facts across loading, out and error; return refreshes', async (name, _refused, current) => {
+    const fetcher = vi.spyOn(globalThis, 'fetch')
+    let expectedReads = 0
+    const view = render(siblingView(name, { at: 'loading' }))
+    expect(fetcher).not.toHaveBeenCalled()
+    for (const state of ['loading', 'out', 'error'] as const) {
+      fetcher.mockResolvedValue(jsonResponse(siblingBody(name)))
+      view.rerender(siblingView(name, READ_SEAT))
+      await waitFor(() => expect(view.container.textContent).toContain(current))
+      expect(fetcher).toHaveBeenCalledTimes(++expectedReads)
+      fetcher.mockResolvedValue(jsonResponse({}, 401))
+      view.rerender(siblingView(name, { at: state }))
+      expect(view.container.textContent).not.toContain(current)
+      if (state === 'out') {
+        expectedReads++
+        await waitFor(() => expect(view.container.textContent).toContain(name === 'ledger' ? '✕ no ledger' : 'no operator is signed in'))
+      }
+      expect(fetcher).toHaveBeenCalledTimes(expectedReads)
+    }
+    fetcher.mockResolvedValue(jsonResponse(siblingBody(name)))
+    view.rerender(siblingView(name, READ_SEAT))
+    await waitFor(() => expect(view.container.textContent).toContain(current))
+    expect(fetcher).toHaveBeenCalledTimes(++expectedReads)
+  })
+
+  it.each(siblingReads)('%s ignores an old success after the next seat is refused', async (name, _refused, current) => {
+    const old = deferredRead()
+    const fetcher = vi.spyOn(globalThis, 'fetch').mockReturnValueOnce(old.promise)
+      .mockResolvedValueOnce(jsonResponse({ detail: 'current seat read refused' }, 403))
+    const view = render(siblingView(name, READ_SEAT))
+    view.rerender(siblingView(name, { at: 'in', who: { ...OPERATOR, operator_id: 'fictional-next' } }))
+    await waitFor(() => expect(view.container.textContent).toContain('current seat read refused'))
+    await act(async () => old.resolve(jsonResponse(siblingBody(name))))
+    expect(view.container.textContent).toContain('current seat read refused')
+    expect(view.container.textContent).not.toContain(current)
+    expect(fetcher).toHaveBeenCalledTimes(2)
+  })
+
+  it.each(siblingReads)('%s ignores an old rejection after the next seat succeeds', async (name, _refused, current) => {
+    const old = deferredRead()
+    vi.spyOn(globalThis, 'fetch').mockReturnValueOnce(old.promise)
+      .mockResolvedValueOnce(jsonResponse(siblingBody(name)))
+    const view = render(siblingView(name, READ_SEAT))
+    view.rerender(siblingView(name, { at: 'in', who: { ...OPERATOR, tenant_id: 'fictional-next-campus' } }))
+    await waitFor(() => expect(view.container.textContent).toContain(current))
+    await act(async () => old.reject(new Error('old seat read failed')))
+    expect(view.container.textContent).toContain(current)
+    expect(view.container.textContent).not.toContain('old seat read failed')
+  })
+
+  it.each(siblingReads)('%s clears settled facts before a different identity read resolves', async (name, _refused, current) => {
+    const next = deferredRead()
+    vi.spyOn(globalThis, 'fetch').mockResolvedValueOnce(jsonResponse(siblingBody(name)))
+      .mockReturnValueOnce(next.promise)
+    const view = render(siblingView(name, READ_SEAT))
+    await waitFor(() => expect(view.container.textContent).toContain(current))
+    view.rerender(siblingView(name, { at: 'in', who: { ...OPERATOR, handle: 'fictional-next-handle' } }))
+    expect(view.container.textContent).not.toContain(current)
+    await act(async () => next.resolve(jsonResponse({ detail: 'new read unavailable' }, 503)))
+    expect(view.container.textContent).toContain('new read unavailable')
+    expect(view.container.textContent).not.toContain(current)
+  })
+
+  it.each(['loading', 'out', 'error'] as const)('ignores a pending prior read in %s, then rereads the same identity', async (state) => {
+    const old = deferredRead()
+    const fetcher = vi.spyOn(globalThis, 'fetch').mockReturnValueOnce(old.promise)
+      .mockResolvedValue(jsonResponse({}, 401))
+    const view = render(siblingView('dispatch', READ_SEAT))
+    view.rerender(siblingView('dispatch', { at: state }))
+    await act(async () => old.resolve(jsonResponse(siblingBody('dispatch'))))
+    expect(view.container.textContent).not.toContain('Nothing waits on this lane')
+    fetcher.mockResolvedValue(jsonResponse(siblingBody('dispatch')))
+    view.rerender(siblingView('dispatch', READ_SEAT))
+    await waitFor(() => expect(view.container.textContent).toContain('Nothing waits on this lane'))
+    expect(fetcher).toHaveBeenCalledTimes(state === 'out' ? 3 : 2)
+  })
+
+  it.each(['holds', 'ledger'])('%s clears the previous card and discards its delayed reply', async (name) => {
+    const first = deferredRead()
+    const second = deferredRead()
+    const fetcher = vi.spyOn(globalThis, 'fetch').mockReturnValueOnce(first.promise)
+      .mockReturnValueOnce(second.promise)
+    const view = render(siblingView(name, READ_SEAT))
+    const nextCard = '22222222-2222-4333-8444-555555555555'
+    view.rerender(siblingView(name, READ_SEAT, nextCard))
+    expect(String(fetcher.mock.calls[1][0])).toContain(nextCard)
+    await act(async () => second.resolve(jsonResponse({ detail: 'selected card unavailable' }, 404)))
+    await act(async () => first.resolve(jsonResponse(siblingBody(name))))
+    expect(view.container.textContent).toContain('selected card unavailable')
+    expect(view.container.textContent).not.toContain(name === 'holds' ? 'Nothing holds this card open' : 'Nothing is sealed under this card yet.')
+    fetcher.mockResolvedValueOnce(jsonResponse(siblingBody(name)))
+    view.rerender(siblingView(name, READ_SEAT))
+    await waitFor(() => expect(view.container.textContent).toContain(name === 'holds' ? 'Nothing holds this card open' : 'Nothing is sealed under this card yet.'))
+    fetcher.mockReturnValueOnce(new Promise(() => {}))
+    view.rerender(siblingView(name, READ_SEAT, nextCard))
+    expect(view.container.textContent).toBe('')
+  })
+
+  it('preserves a dispatch draft and its DOM node across equivalent identity objects', async () => {
+    const fetcher = vi.spyOn(globalThis, 'fetch').mockResolvedValue(jsonResponse(siblingBody('dispatch')))
+    const view = render(siblingView('dispatch', READ_SEAT))
+    const input = await screen.findByLabelText('The seat that takes it') as HTMLInputElement
+    fireEvent.change(input, { target: { value: 'fictional-facilities-seat' } })
+    view.rerender(siblingView('dispatch', { at: 'in', who: { ...OPERATOR, display_name: 'Dean Rivera (desk)' } }))
+    expect(screen.getByLabelText('The seat that takes it')).toBe(input)
+    expect(input.value).toBe('fictional-facilities-seat')
+    expect(fetcher).toHaveBeenCalledTimes(1)
+  })
+
+  it('keeps open reads available while the shell seat is unresolved', async () => {
+    const seat = deferredRead()
+    const calls: string[] = []
+    vi.spyOn(globalThis, 'fetch').mockImplementation(input => {
+      const url = String(input)
+      calls.push(url)
+      if (url.endsWith('/session/whoami')) return seat.promise
+      return Promise.resolve(jsonResponse(openReadBody(url)))
+    })
+    window.history.replaceState({}, '', `/console?card=${READ_CARD}`)
+    const view = await at('/console')
+    await waitFor(() => expect(view.container.querySelector('.caseroom')).toBeTruthy())
+    for (const leaf of ['queue', 'notices', 'send-posture']) {
+      expect(calls.some(url => url.endsWith('/' + leaf))).toBe(true)
+    }
+    expect(calls.some(url => siblingReads.some(([leaf]) => url.endsWith('/' + leaf)))).toBe(false)
+    expect(view.container.querySelector('.storm')).toBeTruthy()
+    expect(view.container.querySelector('.rail')).toBeTruthy()
+    view.unmount()
+    await act(async () => seat.resolve(jsonResponse({}, 401)))
+    window.history.replaceState({}, '', '/')
+  })
+})
diff --git a/web/src/console/ConsoleShell.tsx b/web/src/console/ConsoleShell.tsx
index 516abca9..69dd616f 100644
--- a/web/src/console/ConsoleShell.tsx
+++ b/web/src/console/ConsoleShell.tsx
@@ -1,4 +1,4 @@
-import { useCallback, useEffect, useRef, useState } from 'react'
+import { Fragment, useCallback, useEffect, useRef, useState, type ReactNode } from 'react'
 
 import './console-tokens.css'
 import './console-shell.css'
@@ -62,6 +62,23 @@ type SeatState =
   | { at: 'out' }
   | { at: 'error' }
 
+// 2026-09-28 · PR-34: the five gated sibling reads must follow the seat
+// already observed by this shell. Retire only their own read/action context,
+// never the whole room or its open reads. Existing effect cleanup ignores
+// replies from the retired context. Equal identity fields preserve drafts;
+// loading/error unmount old facts, so a later return starts a fresh read.
+// Signed out still gets each route's existing refusal. This key conveys no
+// authority: the server resolves the cookie on every request.
+export function SessionRead({ session, cardId, children }: {
+  session: SeatState; cardId?: string; children: ReactNode
+}) {
+  if (session.at === 'loading' || session.at === 'error') return null
+  const identity = session.at === 'in'
+    ? [session.who.tenant_id, session.who.operator_id, session.who.handle]
+    : null
+  return <Fragment key={JSON.stringify([identity, cardId])}>{children}</Fragment>
+}
+
 // The masthead label for each state. LOADING renders nothing (§7.2 / §11-A5b:
 // materialize when it lands, never a spinner). SIGNED OUT says so plainly — a
 // seat with no one at it is a true state, not a blank. ERROR admits the read
@@ -799,7 +816,9 @@ export function ConsoleShell() {
               from this prop. (This read is itself gated (R3), so a signed-out
               browser meets the amber admission rather than a row; the prop
               still travels because the seat can go while the page is open.) */}
-          <Escalations seat={seat.at === 'in' ? seat.who : null} />
+          <SessionRead session={seat}>
+            <Escalations seat={seat.at === 'in' ? seat.who : null} />
+          </SessionRead>
           {/* WHAT THE MACHINE DESTROYED stands SECOND, and the order is a
               decision rather than a layout accident. Founder ruling C5-8 (the
               fifth council, 2026-08-14) put the quarantine here — *"§11-A42:
@@ -821,7 +840,9 @@ export function ConsoleShell() {
               overrules the machine, and a row offers no ceremony at all when
               nobody is signed in (DON'T 11). It is only a LABEL — the
               operator the server records comes from the signed cookie. */}
-          <Quarantine seat={seat.at === 'in' ? seat.who : null} />
+          <SessionRead session={seat}>
+            <Quarantine seat={seat.at === 'in' ? seat.who : null} />
+          </SessionRead>
           {/* SCREEN 2 · STORM — the operator queue, drawn whole (LOCKED by
               the founder 2026-08-11 "build it"; landed R-4, 2026-08-28:
               GET /api/console/queue, §10's read, BUILT server-side since
@@ -866,7 +887,9 @@ export function ConsoleShell() {
               offers no ceremony at all when nobody is signed in (DON'T 11).
               It is only a LABEL — the name the server records comes from
               the signed cookie, never from this prop. */}
-          <Dispatch seat={seat.at === 'in' ? seat.who : null} />
+          <SessionRead session={seat}>
+            <Dispatch seat={seat.at === 'in' ? seat.who : null} />
+          </SessionRead>
           {seat.at === 'out' && <SignIn onSignedIn={refresh} />}
           {/* THE SEAT TRAVELS INTO THE CASE-ROOM, because the act there names
               a human: the panel shows WHO will sign, and shows no signature
@@ -887,6 +910,10 @@ export function ConsoleShell() {
               the refusal under the proof's own filename — so the ledger
               withholds the link and says why. The READ above it stands
               regardless: the entries and the chain header are open. */}
+          {/* 2026-09-28 · PR-34 clarification: the preceding Ledger read
+              comment is historical. The current ledger GET requires an
+              operator (2026-08-27); its read now follows SessionRead too.
+              Queue, notice and send-posture GETs remain open. */}
           {/* THE HOLDS stand BETWEEN the case-room and the ledger, and the
               placement is a decision rather than a layout accident (THE
               LAST MILE · arc 1, his "close the loop before deploying it",
@@ -907,8 +934,12 @@ export function ConsoleShell() {
               prop. (This read is itself gated, born beside its two new
               acts, so a signed-out browser meets the amber admission
               rather than a row.) */}
-          {card && <Holds cardId={card} seat={seat.at === 'in' ? seat.who : null} />}
-          {card && <Ledger cardId={card} seat={seat.at === 'in' ? seat.who : null} />}
+          {card && <SessionRead session={seat} cardId={card}>
+            <Holds cardId={card} seat={seat.at === 'in' ? seat.who : null} />
+          </SessionRead>}
+          {card && <SessionRead session={seat} cardId={card}>
+            <Ledger cardId={card} seat={seat.at === 'in' ? seat.who : null} />
+          </SessionRead>}
           {/* THE SEAT TRAVELS INTO THE RAIL SINCE R2, for the case-room's own
               reason: the `Sends` row now carries the FREEZE SWITCH, the act
               names the human who throws it, and a rail offers no ceremony at
```

```text
233	2	web/src/console/ConsoleShell.test.tsx
37	6	web/src/console/ConsoleShell.tsx
```

### Complete standalone output: Fresh unchanged-main RED

Preserved raw output from `/private/tmp/console-session-standalone-red-4644.log`.

```text

> libration-member-web@0.1.0 test
> vitest run --reporter=verbose src/console/ConsoleShell.test.tsx -t PR-34


 RUN  v4.1.10 ~/.codex/worktrees/records-part14/Libration AI Platform/web

Not implemented: Window's scrollTo() method
 ↓ src/console/ConsoleShell.test.tsx > §6 — the two permanent strips > renders THE SANDBOX STRIP, which nothing rendered before
 ↓ src/console/ConsoleShell.test.tsx > §6 — the two permanent strips > keeps the STANDING SAFETY LINE above the console
 ↓ src/console/ConsoleShell.test.tsx > §6 — the masthead keeps the SESSION operator on screen (A14 closed) > renders the wordmark and the SESSION seat — never a constant
 ↓ src/console/ConsoleShell.test.tsx > §6 — the masthead keeps the SESSION operator on screen (A14 closed) > says NO OPERATOR SIGNED IN and offers sign-in when the session is absent
 ↓ src/console/ConsoleShell.test.tsx > §6 — the masthead keeps the SESSION operator on screen (A14 closed) > shows the RETIRED password door and the crossing that replaced it
 ↓ src/console/ConsoleShell.test.tsx > §6 — the masthead keeps the SESSION operator on screen (A14 closed) > admits it could not read the seat rather than showing a name
 ↓ src/console/ConsoleShell.test.tsx > §5.5 — the rail's `This seat` reads the send posture live > paints the card and materializes NOTHING while the read is in flight
 ↓ src/console/ConsoleShell.test.tsx > §5.5 — the rail's `This seat` reads the send posture live > renders the OPEN state in the seal register
 ↓ src/console/ConsoleShell.test.tsx > §5.5 — the rail's `This seat` reads the send posture live > renders a FROZEN switch with the named human and the reason
 ↓ src/console/ConsoleShell.test.tsx > §5.5 — the rail's `This seat` reads the send posture live > says NO EPISODE RECORDED rather than naming nobody
 ↓ src/console/ConsoleShell.test.tsx > §5.5 — the rail's `This seat` reads the send posture live > admits it could not read rather than claiming a state
 ↓ src/console/ConsoleShell.test.tsx > §5.5 — the rail's `This seat` reads the send posture live > admits it could not read when a 200 PARSES TO A FALSY BODY
 ↓ src/console/ConsoleShell.test.tsx > §5.5 — the rail's `This seat` reads the send posture live > REFUSES the four rows that have no read behind them
 ↓ src/console/ConsoleShell.test.tsx > §5.5 — the rail's `This seat` reads the send posture live > renders the LAST BEAT as an elapsed AGE, never a wall clock
 ↓ src/console/ConsoleShell.test.tsx > §5.5 — the rail's `This seat` reads the send posture live > says NO HEARTBEAT RECORDED when there is none — never amber, never blank
 ↓ src/console/ConsoleShell.test.tsx > axe — the necessary layer, never the sufficient one > finds no violation on /console, and REPORTS what it could not judge
 ↓ src/console/ConsoleShell.test.tsx > §5.8 — the freeze switch, built from the drawing > keeps the ACT BEHIND A COVER — nothing to hold until it is lifted
 ↓ src/console/ConsoleShell.test.tsx > §5.8 — the freeze switch, built from the drawing > states the CONSEQUENCE in his own words, and keeps it on screen
 ↓ src/console/ConsoleShell.test.tsx > §5.8 — the freeze switch, built from the drawing > refuses to arm without a typed reason
 ↓ src/console/ConsoleShell.test.tsx > §5.8 — the freeze switch, built from the drawing > commits NOTHING on an early release
 ↓ src/console/ConsoleShell.test.tsx > §5.8 — the freeze switch, built from the drawing > a full hold POSTS a reason and NOTHING that names a thrower
 ↓ src/console/ConsoleShell.test.tsx > §5.8 — the freeze switch, built from the drawing > never throws on Enter — pointer-hold or Space-hold only
 ↓ src/console/ConsoleShell.test.tsx > §5.8 — the freeze switch, built from the drawing > spends the DRAWN 3000ms and marks itself for reduced motion
 ↓ src/console/ConsoleShell.test.tsx > §5.8 — the freeze switch, built from the drawing > names the human the SERVER will record, on the button itself
 ↓ src/console/ConsoleShell.test.tsx > §5.8 — the freeze switch, built from the drawing > offers NO ACT AT ALL when nobody is at the seat
 ↓ src/console/ConsoleShell.test.tsx > §5.8 — the direction is the SWITCH's, never a toggle > offers only the LIFT on a frozen campus, and NOT in the alarm register
 ↓ src/console/ConsoleShell.test.tsx > §5.8 — the direction is the SWITCH's, never a toggle > offers the THROW under a PLATFORM freeze this seat does not own
 ↓ src/console/ConsoleShell.test.tsx > §5.8 — the direction is the SWITCH's, never a toggle > wears the ALARM REGISTER on the throw and only there
 ↓ src/console/ConsoleShell.test.tsx > §5.8 — the direction is the SWITCH's, never a toggle > flips the STANDING STRIP from the act's own answer
 ↓ src/console/ConsoleShell.test.tsx > §5.8 — the direction is the SWITCH's, never a toggle > shows the server's refusal quietly and leaves the switch WHERE IT WAS
 ↓ src/console/ConsoleShell.test.tsx > axe — the freeze switch > finds no violation on the throw face
 ↓ src/console/ConsoleShell.test.tsx > W-1 — a LIST detail is no sentence, never "[object Object]" > the freeze switch: a LIST detail earns the existing fallback
 ↓ src/console/ConsoleShell.test.tsx > W-1 — a LIST detail is no sentence, never "[object Object]" > the freeze switch: a STRING detail is still the server's own words
Not implemented: Window's scrollTo() method
 × src/console/ConsoleShell.test.tsx > PR-34 existing gated reads follow ordinary sign-in > escalations refreshes after the actual form resolves a seat 1112ms
   → expected 1 to be greater than 1

Ignored nodes: comments, script, style
[36m<html>[39m
  [36m<head />[39m
  [36m<body>[39m
    [36m<div>[39m
      [36m<header>[39m
        [36m<div[39m
          [33maria-label[39m=[32m"Emergency guidance"[39m
          [33mclass[39m=[32m"safety-line"[39m
          [33mrole[39m=[32m"note"[39m
        [36m>[39m
          [36m<strong>[39m
            [0mEmergency?[0m
          [36m</strong>[39m
          [0m Call [0m
          [36m<strong>[39m
            [0m911[0m
          [36m</strong>[39m
          [0m now, or Campus Safety at [0m
          [36m<strong>[39m
            [0m555-0199 (demo)[0m
          [36m</strong>[39m
          [0m. This page never waits on AI for an emergency.[0m
          [0m [0m
          [36m<a[39m
            [33mhref[39m=[32m"/emergency-help"[39m
          [36m>[39m
            [0mIs this an emergency?[0m
          [36m</a>[39m
        [36m</div>[39m
      [36m</header>[39m
      [36m<main[39m
        [33mclass[39m=[32m"console"[39m
      [36m>[39m
        [36m<div[39m
          [33mclass[39m=[32m"sandbox"[39m
        [36m>[39m
          [36m<b>[39m
            [0mSANDBOX[0m
          [36m</b>[39m
          [0m — non-production · every person and place is fictional · nothing here can reach a phone[0m
        [36m</div>[39m
        [36m<div[39m
          [33mclass[39m=[32m"surface"[39m
        [36m>[39m
          [36m<header[39m
            [33mclass[39m=[32m"mast"[39m
          [36m>[39m
            [36m<span[39m
              [33mclass[39m=[32m"wordmark"[39m
            [36m>[39m
              [0mLIBRATION[0m
            [36m</span>[39m
            [36m<span[39m
              [33mclass[39m=[32m"meta"[39m
            [36m>[39m
              [0mMeridian Ridge University (synthetic) · Dean Rivera[0m
            [36m</span>[39m
          [36m</header>[39m
          [36m<div[39m
            [33mclass[39m=[32m"room"[39m
          [36m>[39m
            [36m<section[39m
              [33maria-label[39m=[32m"Unreached — the last inch"[39m
              [33mclass[39m=[32m"escalations"[39m
            [36m>[39m
              [36m<p[39m
                [33mclass[39m=[32m"escrefused"[39m
                [33mrole[39m=[32m"status"[39m
              [36m>[39m
                [36m<b>[39m
                  [0mthe last inch could not be read from this seat[0m
                [36m</b>[39m
                [0m — no operator is signed in — the last inch names an unreached person, so it answers only to a witnessed seat[0m
              [36m</p>[39m
            [36m</section>[39m
            [36m<section[39m
              [33maria-label[39m=[32m"Destroyed — what the machine could not process"[39m
              [33mclass[39m=[32m"quarantine"[39m
            [36m>[39m
              [36m<p[39m
                [33mclass[39m=[32m"escrefused"[39m
                [33mrole[39m=[32m"status"[39m
              [36m>[39m
                [36m<b>[39m
                  [0mwhat the machine destroyed could not be read from this seat[0m
                [36m</b>[39m
                [0m — no operator is signed in — what a campus destroyed answers only to a witnessed seat[0m
              [36m</p>[39m
            [36m</section>[39m
            [36m<section[39m
              [33maria-label[39m=[32m"The queue — Screen 2, storm"[39m
              [33mclass[39m=[32m"storm"[39m
            [36m>[39m
              [36m<p[39m
                [33mclass[39m=[32m"esccalm"[39m
              [36m>[39m
                [0mno cards waiting[0m
              [36m</p>[39m
            [36m</section>[39m
            [36m<section[39m
              [33maria-label[39m=[32m"Dispatch — pages and assignments"[39m
              [33mclass[39m=[32m"dispatch"[39m
            [36m>[39m
              [36m<p[39m
                [33mclass[39m=[32m"escrefused"[39m
                [33mrole[39m=[32m"status"[39m
              [36m>[39m
                [36m<b>[39m
                  [0mthe dispatch lane could not be read[0m
                [36m</b>[39m
                [0m — no operator is signed in — pages and assignments answer only to a witnessed seat[0m
              [36m</p>[39m
            [36m</section>[39m
            [36m<section[39m
              [33mclass[39m=[32m"caseroom"[39m
            [36m>[39m
              [36m<p>[39m
                [0mNo notice has been drafted on this card yet.[0m
              [36m</p>[39m
            [36m</section>[39m
            [36m<section[39m
              [33maria-label[39m=[32m"What holds this card open"[39m
              [33mclass[39m=[32m"holds"[39m
            [36m>[39m
              [36m<p[39m
                [33mclass[39m=[32m"escrefused"[39m
                [33mrole[39m=[32m"status"[39m
              [36m>[39m
                [36m<b>[39m
                  [0mwhat holds this card open could not be read[0m
                [36m</b>[39m
                [0m — no operator is signed in — what holds a card open answers only to a witnessed seat[0m
              [36m</p>[39m
            [36m</section>[39m
            [36m<section[39m
              [33mclass[39m=[32m"ledgrid"[39m
            [36m>[39m
              [36m<div[39m
                [33mclass[39m=[32m"who"[39m
              [36m>[39m
                [36m<b>[39m
                  [0m✕ no ledger[0m
                [36m</b>[39m
                [0m — the read failed (401)[0m
              [36m</div>[39m
            [36m</section>[39m
            [36m<aside[39m
              [33mclass[39m=[32m"rail"[39m
            [36m>[39m
              [36m<div[39m
                [33mclass[39m=[32m"card railcard"[39m
              [36m>[39m
                [36m<h4>[39m
                  [0mThis seat[0m
                [36m</h4>[39m
                [36m<div[39m
                  [33mclass[39m=[32m"kv"[39m
                [36m>[39m
                  [36m<span[39m
                    [33mclass[39m=[32m"k"[39m
                  [36m>[39m
                    [0mSends[0m
                  [36m</span>[39m
                  [36m<span[39m
                    [33mclass[39m=[32m"v seal"[39m
                  [36m>[39m
                    [0mopen[0m
                  [36m</span>[39m
                [36m</div>[39m
                [36m<div[39m
                  [33mclass[39m=[32m"kv"[39m
                [36m>[39m
                  [36m<span[39m
                    [33mclass[39m=[32m"k"[39m
                  [36m>[39m
                    [0mLast beat[0m
                  [36m</span>[39m
                  [36m<span[39m
                    [33mclass[39m=[32m"v"[39m
                  [36m>[39m
                    [0mno heartbeat recorded[0m
                  [36m...
Not implemented: Window's scrollTo() method
 × src/console/ConsoleShell.test.tsx > PR-34 existing gated reads follow ordinary sign-in > quarantine refreshes after the actual form resolves a seat 1041ms
   → expected 1 to be greater than 1

Ignored nodes: comments, script, style
[36m<html>[39m
  [36m<head />[39m
  [36m<body>[39m
    [36m<div>[39m
      [36m<header>[39m
        [36m<div[39m
          [33maria-label[39m=[32m"Emergency guidance"[39m
          [33mclass[39m=[32m"safety-line"[39m
          [33mrole[39m=[32m"note"[39m
        [36m>[39m
          [36m<strong>[39m
            [0mEmergency?[0m
          [36m</strong>[39m
          [0m Call [0m
          [36m<strong>[39m
            [0m911[0m
          [36m</strong>[39m
          [0m now, or Campus Safety at [0m
          [36m<strong>[39m
            [0m555-0199 (demo)[0m
          [36m</strong>[39m
          [0m. This page never waits on AI for an emergency.[0m
          [0m [0m
          [36m<a[39m
            [33mhref[39m=[32m"/emergency-help"[39m
          [36m>[39m
            [0mIs this an emergency?[0m
          [36m</a>[39m
        [36m</div>[39m
      [36m</header>[39m
      [36m<main[39m
        [33mclass[39m=[32m"console"[39m
      [36m>[39m
        [36m<div[39m
          [33mclass[39m=[32m"sandbox"[39m
        [36m>[39m
          [36m<b>[39m
            [0mSANDBOX[0m
          [36m</b>[39m
          [0m — non-production · every person and place is fictional · nothing here can reach a phone[0m
        [36m</div>[39m
        [36m<div[39m
          [33mclass[39m=[32m"surface"[39m
        [36m>[39m
          [36m<header[39m
            [33mclass[39m=[32m"mast"[39m
          [36m>[39m
            [36m<span[39m
              [33mclass[39m=[32m"wordmark"[39m
            [36m>[39m
              [0mLIBRATION[0m
            [36m</span>[39m
            [36m<span[39m
              [33mclass[39m=[32m"meta"[39m
            [36m>[39m
              [0mMeridian Ridge University (synthetic) · Dean Rivera[0m
            [36m</span>[39m
          [36m</header>[39m
          [36m<div[39m
            [33mclass[39m=[32m"room"[39m
          [36m>[39m
            [36m<section[39m
              [33maria-label[39m=[32m"Unreached — the last inch"[39m
              [33mclass[39m=[32m"escalations"[39m
            [36m>[39m
              [36m<p[39m
                [33mclass[39m=[32m"escrefused"[39m
                [33mrole[39m=[32m"status"[39m
              [36m>[39m
                [36m<b>[39m
                  [0mthe last inch could not be read from this seat[0m
                [36m</b>[39m
                [0m — no operator is signed in — the last inch names an unreached person, so it answers only to a witnessed seat[0m
              [36m</p>[39m
            [36m</section>[39m
            [36m<section[39m
              [33maria-label[39m=[32m"Destroyed — what the machine could not process"[39m
              [33mclass[39m=[32m"quarantine"[39m
            [36m>[39m
              [36m<p[39m
                [33mclass[39m=[32m"escrefused"[39m
                [33mrole[39m=[32m"status"[39m
              [36m>[39m
                [36m<b>[39m
                  [0mwhat the machine destroyed could not be read from this seat[0m
                [36m</b>[39m
                [0m — no operator is signed in — what a campus destroyed answers only to a witnessed seat[0m
              [36m</p>[39m
            [36m</section>[39m
            [36m<section[39m
              [33maria-label[39m=[32m"The queue — Screen 2, storm"[39m
              [33mclass[39m=[32m"storm"[39m
            [36m>[39m
              [36m<p[39m
                [33mclass[39m=[32m"esccalm"[39m
              [36m>[39m
                [0mno cards waiting[0m
              [36m</p>[39m
            [36m</section>[39m
            [36m<section[39m
              [33maria-label[39m=[32m"Dispatch — pages and assignments"[39m
              [33mclass[39m=[32m"dispatch"[39m
            [36m>[39m
              [36m<p[39m
                [33mclass[39m=[32m"escrefused"[39m
                [33mrole[39m=[32m"status"[39m
              [36m>[39m
                [36m<b>[39m
                  [0mthe dispatch lane could not be read[0m
                [36m</b>[39m
                [0m — no operator is signed in — pages and assignments answer only to a witnessed seat[0m
              [36m</p>[39m
            [36m</section>[39m
            [36m<section[39m
              [33mclass[39m=[32m"caseroom"[39m
            [36m>[39m
              [36m<p>[39m
                [0mNo notice has been drafted on this card yet.[0m
              [36m</p>[39m
            [36m</section>[39m
            [36m<section[39m
              [33maria-label[39m=[32m"What holds this card open"[39m
              [33mclass[39m=[32m"holds"[39m
            [36m>[39m
              [36m<p[39m
                [33mclass[39m=[32m"escrefused"[39m
                [33mrole[39m=[32m"status"[39m
              [36m>[39m
                [36m<b>[39m
                  [0mwhat holds this card open could not be read[0m
                [36m</b>[39m
                [0m — no operator is signed in — what holds a card open answers only to a witnessed seat[0m
              [36m</p>[39m
            [36m</section>[39m
            [36m<section[39m
              [33mclass[39m=[32m"ledgrid"[39m
            [36m>[39m
              [36m<div[39m
                [33mclass[39m=[32m"who"[39m
              [36m>[39m
                [36m<b>[39m
                  [0m✕ no ledger[0m
                [36m</b>[39m
                [0m — the read failed (401)[0m
              [36m</div>[39m
            [36m</section>[39m
            [36m<aside[39m
              [33mclass[39m=[32m"rail"[39m
            [36m>[39m
              [36m<div[39m
                [33mclass[39m=[32m"card railcard"[39m
              [36m>[39m
                [36m<h4>[39m
                  [0mThis seat[0m
                [36m</h4>[39m
                [36m<div[39m
                  [33mclass[39m=[32m"kv"[39m
                [36m>[39m
                  [36m<span[39m
                    [33mclass[39m=[32m"k"[39m
                  [36m>[39m
                    [0mSends[0m
                  [36m</span>[39m
                  [36m<span[39m
                    [33mclass[39m=[32m"v seal"[39m
                  [36m>[39m
                    [0mopen[0m
                  [36m</span>[39m
                [36m</div>[39m
                [36m<div[39m
                  [33mclass[39m=[32m"kv"[39m
                [36m>[39m
                  [36m<span[39m
                    [33mclass[39m=[32m"k"[39m
                  [36m>[39m
                    [0mLast beat[0m
                  [36m</span>[39m
                  [36m<span[39m
                    [33mclass[39m=[32m"v"[39m
                  [36m>[39m
                    [0mno heartbeat recorded[0m
                  [36m...
Not implemented: Window's scrollTo() method
 × src/console/ConsoleShell.test.tsx > PR-34 existing gated reads follow ordinary sign-in > dispatch refreshes after the actual form resolves a seat 1048ms
   → expected 1 to be greater than 1

Ignored nodes: comments, script, style
[36m<html>[39m
  [36m<head />[39m
  [36m<body>[39m
    [36m<div>[39m
      [36m<header>[39m
        [36m<div[39m
          [33maria-label[39m=[32m"Emergency guidance"[39m
          [33mclass[39m=[32m"safety-line"[39m
          [33mrole[39m=[32m"note"[39m
        [36m>[39m
          [36m<strong>[39m
            [0mEmergency?[0m
          [36m</strong>[39m
          [0m Call [0m
          [36m<strong>[39m
            [0m911[0m
          [36m</strong>[39m
          [0m now, or Campus Safety at [0m
          [36m<strong>[39m
            [0m555-0199 (demo)[0m
          [36m</strong>[39m
          [0m. This page never waits on AI for an emergency.[0m
          [0m [0m
          [36m<a[39m
            [33mhref[39m=[32m"/emergency-help"[39m
          [36m>[39m
            [0mIs this an emergency?[0m
          [36m</a>[39m
        [36m</div>[39m
      [36m</header>[39m
      [36m<main[39m
        [33mclass[39m=[32m"console"[39m
      [36m>[39m
        [36m<div[39m
          [33mclass[39m=[32m"sandbox"[39m
        [36m>[39m
          [36m<b>[39m
            [0mSANDBOX[0m
          [36m</b>[39m
          [0m — non-production · every person and place is fictional · nothing here can reach a phone[0m
        [36m</div>[39m
        [36m<div[39m
          [33mclass[39m=[32m"surface"[39m
        [36m>[39m
          [36m<header[39m
            [33mclass[39m=[32m"mast"[39m
          [36m>[39m
            [36m<span[39m
              [33mclass[39m=[32m"wordmark"[39m
            [36m>[39m
              [0mLIBRATION[0m
            [36m</span>[39m
            [36m<span[39m
              [33mclass[39m=[32m"meta"[39m
            [36m>[39m
              [0mMeridian Ridge University (synthetic) · Dean Rivera[0m
            [36m</span>[39m
          [36m</header>[39m
          [36m<div[39m
            [33mclass[39m=[32m"room"[39m
          [36m>[39m
            [36m<section[39m
              [33maria-label[39m=[32m"Unreached — the last inch"[39m
              [33mclass[39m=[32m"escalations"[39m
            [36m>[39m
              [36m<p[39m
                [33mclass[39m=[32m"escrefused"[39m
                [33mrole[39m=[32m"status"[39m
              [36m>[39m
                [36m<b>[39m
                  [0mthe last inch could not be read from this seat[0m
                [36m</b>[39m
                [0m — no operator is signed in — the last inch names an unreached person, so it answers only to a witnessed seat[0m
              [36m</p>[39m
            [36m</section>[39m
            [36m<section[39m
              [33maria-label[39m=[32m"Destroyed — what the machine could not process"[39m
              [33mclass[39m=[32m"quarantine"[39m
            [36m>[39m
              [36m<p[39m
                [33mclass[39m=[32m"escrefused"[39m
                [33mrole[39m=[32m"status"[39m
              [36m>[39m
                [36m<b>[39m
                  [0mwhat the machine destroyed could not be read from this seat[0m
                [36m</b>[39m
                [0m — no operator is signed in — what a campus destroyed answers only to a witnessed seat[0m
              [36m</p>[39m
            [36m</section>[39m
            [36m<section[39m
              [33maria-label[39m=[32m"The queue — Screen 2, storm"[39m
              [33mclass[39m=[32m"storm"[39m
            [36m>[39m
              [36m<p[39m
                [33mclass[39m=[32m"esccalm"[39m
              [36m>[39m
                [0mno cards waiting[0m
              [36m</p>[39m
            [36m</section>[39m
            [36m<section[39m
              [33maria-label[39m=[32m"Dispatch — pages and assignments"[39m
              [33mclass[39m=[32m"dispatch"[39m
            [36m>[39m
              [36m<p[39m
                [33mclass[39m=[32m"escrefused"[39m
                [33mrole[39m=[32m"status"[39m
              [36m>[39m
                [36m<b>[39m
                  [0mthe dispatch lane could not be read[0m
                [36m</b>[39m
                [0m — no operator is signed in — pages and assignments answer only to a witnessed seat[0m
              [36m</p>[39m
            [36m</section>[39m
            [36m<section[39m
              [33mclass[39m=[32m"caseroom"[39m
            [36m>[39m
              [36m<p>[39m
                [0mNo notice has been drafted on this card yet.[0m
              [36m</p>[39m
            [36m</section>[39m
            [36m<section[39m
              [33maria-label[39m=[32m"What holds this card open"[39m
              [33mclass[39m=[32m"holds"[39m
            [36m>[39m
              [36m<p[39m
                [33mclass[39m=[32m"escrefused"[39m
                [33mrole[39m=[32m"status"[39m
              [36m>[39m
                [36m<b>[39m
                  [0mwhat holds this card open could not be read[0m
                [36m</b>[39m
                [0m — no operator is signed in — what holds a card open answers only to a witnessed seat[0m
              [36m</p>[39m
            [36m</section>[39m
            [36m<section[39m
              [33mclass[39m=[32m"ledgrid"[39m
            [36m>[39m
              [36m<div[39m
                [33mclass[39m=[32m"who"[39m
              [36m>[39m
                [36m<b>[39m
                  [0m✕ no ledger[0m
                [36m</b>[39m
                [0m — the read failed (401)[0m
              [36m</div>[39m
            [36m</section>[39m
            [36m<aside[39m
              [33mclass[39m=[32m"rail"[39m
            [36m>[39m
              [36m<div[39m
                [33mclass[39m=[32m"card railcard"[39m
              [36m>[39m
                [36m<h4>[39m
                  [0mThis seat[0m
                [36m</h4>[39m
                [36m<div[39m
                  [33mclass[39m=[32m"kv"[39m
                [36m>[39m
                  [36m<span[39m
                    [33mclass[39m=[32m"k"[39m
                  [36m>[39m
                    [0mSends[0m
                  [36m</span>[39m
                  [36m<span[39m
                    [33mclass[39m=[32m"v seal"[39m
                  [36m>[39m
                    [0mopen[0m
                  [36m</span>[39m
                [36m</div>[39m
                [36m<div[39m
                  [33mclass[39m=[32m"kv"[39m
                [36m>[39m
                  [36m<span[39m
                    [33mclass[39m=[32m"k"[39m
                  [36m>[39m
                    [0mLast beat[0m
                  [36m</span>[39m
                  [36m<span[39m
                    [33mclass[39m=[32m"v"[39m
                  [36m>[39m
                    [0mno heartbeat recorded[0m
                  [36m...
Not implemented: Window's scrollTo() method
 × src/console/ConsoleShell.test.tsx > PR-34 existing gated reads follow ordinary sign-in > holds refreshes after the actual form resolves a seat 1048ms
   → expected 1 to be greater than 1

Ignored nodes: comments, script, style
[36m<html>[39m
  [36m<head />[39m
  [36m<body>[39m
    [36m<div>[39m
      [36m<header>[39m
        [36m<div[39m
          [33maria-label[39m=[32m"Emergency guidance"[39m
          [33mclass[39m=[32m"safety-line"[39m
          [33mrole[39m=[32m"note"[39m
        [36m>[39m
          [36m<strong>[39m
            [0mEmergency?[0m
          [36m</strong>[39m
          [0m Call [0m
          [36m<strong>[39m
            [0m911[0m
          [36m</strong>[39m
          [0m now, or Campus Safety at [0m
          [36m<strong>[39m
            [0m555-0199 (demo)[0m
          [36m</strong>[39m
          [0m. This page never waits on AI for an emergency.[0m
          [0m [0m
          [36m<a[39m
            [33mhref[39m=[32m"/emergency-help"[39m
          [36m>[39m
            [0mIs this an emergency?[0m
          [36m</a>[39m
        [36m</div>[39m
      [36m</header>[39m
      [36m<main[39m
        [33mclass[39m=[32m"console"[39m
      [36m>[39m
        [36m<div[39m
          [33mclass[39m=[32m"sandbox"[39m
        [36m>[39m
          [36m<b>[39m
            [0mSANDBOX[0m
          [36m</b>[39m
          [0m — non-production · every person and place is fictional · nothing here can reach a phone[0m
        [36m</div>[39m
        [36m<div[39m
          [33mclass[39m=[32m"surface"[39m
        [36m>[39m
          [36m<header[39m
            [33mclass[39m=[32m"mast"[39m
          [36m>[39m
            [36m<span[39m
              [33mclass[39m=[32m"wordmark"[39m
            [36m>[39m
              [0mLIBRATION[0m
            [36m</span>[39m
            [36m<span[39m
              [33mclass[39m=[32m"meta"[39m
            [36m>[39m
              [0mMeridian Ridge University (synthetic) · Dean Rivera[0m
            [36m</span>[39m
          [36m</header>[39m
          [36m<div[39m
            [33mclass[39m=[32m"room"[39m
          [36m>[39m
            [36m<section[39m
              [33maria-label[39m=[32m"Unreached — the last inch"[39m
              [33mclass[39m=[32m"escalations"[39m
            [36m>[39m
              [36m<p[39m
                [33mclass[39m=[32m"escrefused"[39m
                [33mrole[39m=[32m"status"[39m
              [36m>[39m
                [36m<b>[39m
                  [0mthe last inch could not be read from this seat[0m
                [36m</b>[39m
                [0m — no operator is signed in — the last inch names an unreached person, so it answers only to a witnessed seat[0m
              [36m</p>[39m
            [36m</section>[39m
            [36m<section[39m
              [33maria-label[39m=[32m"Destroyed — what the machine could not process"[39m
              [33mclass[39m=[32m"quarantine"[39m
            [36m>[39m
              [36m<p[39m
                [33mclass[39m=[32m"escrefused"[39m
                [33mrole[39m=[32m"status"[39m
              [36m>[39m
                [36m<b>[39m
                  [0mwhat the machine destroyed could not be read from this seat[0m
                [36m</b>[39m
                [0m — no operator is signed in — what a campus destroyed answers only to a witnessed seat[0m
              [36m</p>[39m
            [36m</section>[39m
            [36m<section[39m
              [33maria-label[39m=[32m"The queue — Screen 2, storm"[39m
              [33mclass[39m=[32m"storm"[39m
            [36m>[39m
              [36m<p[39m
                [33mclass[39m=[32m"esccalm"[39m
              [36m>[39m
                [0mno cards waiting[0m
              [36m</p>[39m
            [36m</section>[39m
            [36m<section[39m
              [33maria-label[39m=[32m"Dispatch — pages and assignments"[39m
              [33mclass[39m=[32m"dispatch"[39m
            [36m>[39m
              [36m<p[39m
                [33mclass[39m=[32m"escrefused"[39m
                [33mrole[39m=[32m"status"[39m
              [36m>[39m
                [36m<b>[39m
                  [0mthe dispatch lane could not be read[0m
                [36m</b>[39m
                [0m — no operator is signed in — pages and assignments answer only to a witnessed seat[0m
              [36m</p>[39m
            [36m</section>[39m
            [36m<section[39m
              [33mclass[39m=[32m"caseroom"[39m
            [36m>[39m
              [36m<p>[39m
                [0mNo notice has been drafted on this card yet.[0m
              [36m</p>[39m
            [36m</section>[39m
            [36m<section[39m
              [33maria-label[39m=[32m"What holds this card open"[39m
              [33mclass[39m=[32m"holds"[39m
            [36m>[39m
              [36m<p[39m
                [33mclass[39m=[32m"escrefused"[39m
                [33mrole[39m=[32m"status"[39m
              [36m>[39m
                [36m<b>[39m
                  [0mwhat holds this card open could not be read[0m
                [36m</b>[39m
                [0m — no operator is signed in — what holds a card open answers only to a witnessed seat[0m
              [36m</p>[39m
            [36m</section>[39m
            [36m<section[39m
              [33mclass[39m=[32m"ledgrid"[39m
            [36m>[39m
              [36m<div[39m
                [33mclass[39m=[32m"who"[39m
              [36m>[39m
                [36m<b>[39m
                  [0m✕ no ledger[0m
                [36m</b>[39m
                [0m — the read failed (401)[0m
              [36m</div>[39m
            [36m</section>[39m
            [36m<aside[39m
              [33mclass[39m=[32m"rail"[39m
            [36m>[39m
              [36m<div[39m
                [33mclass[39m=[32m"card railcard"[39m
              [36m>[39m
                [36m<h4>[39m
                  [0mThis seat[0m
                [36m</h4>[39m
                [36m<div[39m
                  [33mclass[39m=[32m"kv"[39m
                [36m>[39m
                  [36m<span[39m
                    [33mclass[39m=[32m"k"[39m
                  [36m>[39m
                    [0mSends[0m
                  [36m</span>[39m
                  [36m<span[39m
                    [33mclass[39m=[32m"v seal"[39m
                  [36m>[39m
                    [0mopen[0m
                  [36m</span>[39m
                [36m</div>[39m
                [36m<div[39m
                  [33mclass[39m=[32m"kv"[39m
                [36m>[39m
                  [36m<span[39m
                    [33mclass[39m=[32m"k"[39m
                  [36m>[39m
                    [0mLast beat[0m
                  [36m</span>[39m
                  [36m<span[39m
                    [33mclass[39m=[32m"v"[39m
                  [36m>[39m
                    [0mno heartbeat recorded[0m
                  [36m...
 × src/console/ConsoleShell.test.tsx > PR-34 existing gated reads follow ordinary sign-in > ledger refreshes after the actual form resolves a seat 1047ms
   → expected 1 to be greater than 1

Ignored nodes: comments, script, style
[36m<html>[39m
  [36m<head />[39m
  [36m<body>[39m
    [36m<div>[39m
      [36m<header>[39m
        [36m<div[39m
          [33maria-label[39m=[32m"Emergency guidance"[39m
          [33mclass[39m=[32m"safety-line"[39m
          [33mrole[39m=[32m"note"[39m
        [36m>[39m
          [36m<strong>[39m
            [0mEmergency?[0m
          [36m</strong>[39m
          [0m Call [0m
          [36m<strong>[39m
            [0m911[0m
          [36m</strong>[39m
          [0m now, or Campus Safety at [0m
          [36m<strong>[39m
            [0m555-0199 (demo)[0m
          [36m</strong>[39m
          [0m. This page never waits on AI for an emergency.[0m
          [0m [0m
          [36m<a[39m
            [33mhref[39m=[32m"/emergency-help"[39m
          [36m>[39m
            [0mIs this an emergency?[0m
          [36m</a>[39m
        [36m</div>[39m
      [36m</header>[39m
      [36m<main[39m
        [33mclass[39m=[32m"console"[39m
      [36m>[39m
        [36m<div[39m
          [33mclass[39m=[32m"sandbox"[39m
        [36m>[39m
          [36m<b>[39m
            [0mSANDBOX[0m
          [36m</b>[39m
          [0m — non-production · every person and place is fictional · nothing here can reach a phone[0m
        [36m</div>[39m
        [36m<div[39m
          [33mclass[39m=[32m"surface"[39m
        [36m>[39m
          [36m<header[39m
            [33mclass[39m=[32m"mast"[39m
          [36m>[39m
            [36m<span[39m
              [33mclass[39m=[32m"wordmark"[39m
            [36m>[39m
              [0mLIBRATION[0m
            [36m</span>[39m
            [36m<span[39m
              [33mclass[39m=[32m"meta"[39m
            [36m>[39m
              [0mMeridian Ridge University (synthetic) · Dean Rivera[0m
            [36m</span>[39m
          [36m</header>[39m
          [36m<div[39m
            [33mclass[39m=[32m"room"[39m
          [36m>[39m
            [36m<section[39m
              [33maria-label[39m=[32m"Unreached — the last inch"[39m
              [33mclass[39m=[32m"escalations"[39m
            [36m>[39m
              [36m<p[39m
                [33mclass[39m=[32m"escrefused"[39m
                [33mrole[39m=[32m"status"[39m
              [36m>[39m
                [36m<b>[39m
                  [0mthe last inch could not be read from this seat[0m
                [36m</b>[39m
                [0m — no operator is signed in — the last inch names an unreached person, so it answers only to a witnessed seat[0m
              [36m</p>[39m
            [36m</section>[39m
            [36m<section[39m
              [33maria-label[39m=[32m"Destroyed — what the machine could not process"[39m
              [33mclass[39m=[32m"quarantine"[39m
            [36m>[39m
              [36m<p[39m
                [33mclass[39m=[32m"escrefused"[39m
                [33mrole[39m=[32m"status"[39m
              [36m>[39m
                [36m<b>[39m
                  [0mwhat the machine destroyed could not be read from this seat[0m
                [36m</b>[39m
                [0m — no operator is signed in — what a campus destroyed answers only to a witnessed seat[0m
              [36m</p>[39m
            [36m</section>[39m
            [36m<section[39m
              [33maria-label[39m=[32m"The queue — Screen 2, storm"[39m
              [33mclass[39m=[32m"storm"[39m
            [36m>[39m
              [36m<p[39m
                [33mclass[39m=[32m"esccalm"[39m
              [36m>[39m
                [0mno cards waiting[0m
              [36m</p>[39m
            [36m</section>[39m
            [36m<section[39m
              [33maria-label[39m=[32m"Dispatch — pages and assignments"[39m
              [33mclass[39m=[32m"dispatch"[39m
            [36m>[39m
              [36m<p[39m
                [33mclass[39m=[32m"escrefused"[39m
                [33mrole[39m=[32m"status"[39m
              [36m>[39m
                [36m<b>[39m
                  [0mthe dispatch lane could not be read[0m
                [36m</b>[39m
                [0m — no operator is signed in — pages and assignments answer only to a witnessed seat[0m
              [36m</p>[39m
            [36m</section>[39m
            [36m<section[39m
              [33mclass[39m=[32m"caseroom"[39m
            [36m>[39m
              [36m<p>[39m
                [0mNo notice has been drafted on this card yet.[0m
              [36m</p>[39m
            [36m</section>[39m
            [36m<section[39m
              [33maria-label[39m=[32m"What holds this card open"[39m
              [33mclass[39m=[32m"holds"[39m
            [36m>[39m
              [36m<p[39m
                [33mclass[39m=[32m"escrefused"[39m
                [33mrole[39m=[32m"status"[39m
              [36m>[39m
                [36m<b>[39m
                  [0mwhat holds this card open could not be read[0m
                [36m</b>[39m
                [0m — no operator is signed in — what holds a card open answers only to a witnessed seat[0m
              [36m</p>[39m
            [36m</section>[39m
            [36m<section[39m
              [33mclass[39m=[32m"ledgrid"[39m
            [36m>[39m
              [36m<div[39m
                [33mclass[39m=[32m"who"[39m
              [36m>[39m
                [36m<b>[39m
                  [0m✕ no ledger[0m
                [36m</b>[39m
                [0m — the read failed (401)[0m
              [36m</div>[39m
            [36m</section>[39m
            [36m<aside[39m
              [33mclass[39m=[32m"rail"[39m
            [36m>[39m
              [36m<div[39m
                [33mclass[39m=[32m"card railcard"[39m
              [36m>[39m
                [36m<h4>[39m
                  [0mThis seat[0m
                [36m</h4>[39m
                [36m<div[39m
                  [33mclass[39m=[32m"kv"[39m
                [36m>[39m
                  [36m<span[39m
                    [33mclass[39m=[32m"k"[39m
                  [36m>[39m
                    [0mSends[0m
                  [36m</span>[39m
                  [36m<span[39m
                    [33mclass[39m=[32m"v seal"[39m
                  [36m>[39m
                    [0mopen[0m
                  [36m</span>[39m
                [36m</div>[39m
                [36m<div[39m
                  [33mclass[39m=[32m"kv"[39m
                [36m>[39m
                  [36m<span[39m
                    [33mclass[39m=[32m"k"[39m
                  [36m>[39m
                    [0mLast beat[0m
                  [36m</span>[39m
                  [36m<span[39m
                    [33mclass[39m=[32m"v"[39m
                  [36m>[39m
                    [0mno heartbeat recorded[0m
                  [36m...

⎯⎯⎯⎯⎯⎯⎯ Failed Tests 5 ⎯⎯⎯⎯⎯⎯⎯

 FAIL  src/console/ConsoleShell.test.tsx > PR-34 existing gated reads follow ordinary sign-in > escalations refreshes after the actual form resolves a seat
 FAIL  src/console/ConsoleShell.test.tsx > PR-34 existing gated reads follow ordinary sign-in > quarantine refreshes after the actual form resolves a seat
 FAIL  src/console/ConsoleShell.test.tsx > PR-34 existing gated reads follow ordinary sign-in > dispatch refreshes after the actual form resolves a seat
 FAIL  src/console/ConsoleShell.test.tsx > PR-34 existing gated reads follow ordinary sign-in > holds refreshes after the actual form resolves a seat
 FAIL  src/console/ConsoleShell.test.tsx > PR-34 existing gated reads follow ordinary sign-in > ledger refreshes after the actual form resolves a seat
AssertionError: expected 1 to be greater than 1

Ignored nodes: comments, script, style
[36m<html>[39m
  [36m<head />[39m
  [36m<body>[39m
    [36m<div>[39m
      [36m<header>[39m
        [36m<div[39m
          [33maria-label[39m=[32m"Emergency guidance"[39m
          [33mclass[39m=[32m"safety-line"[39m
          [33mrole[39m=[32m"note"[39m
        [36m>[39m
          [36m<strong>[39m
            [0mEmergency?[0m
          [36m</strong>[39m
          [0m Call [0m
          [36m<strong>[39m
            [0m911[0m
          [36m</strong>[39m
          [0m now, or Campus Safety at [0m
          [36m<strong>[39m
            [0m555-0199 (demo)[0m
          [36m</strong>[39m
          [0m. This page never waits on AI for an emergency.[0m
          [0m [0m
          [36m<a[39m
            [33mhref[39m=[32m"/emergency-help"[39m
          [36m>[39m
            [0mIs this an emergency?[0m
          [36m</a>[39m
        [36m</div>[39m
      [36m</header>[39m
      [36m<main[39m
        [33mclass[39m=[32m"console"[39m
      [36m>[39m
        [36m<div[39m
          [33mclass[39m=[32m"sandbox"[39m
        [36m>[39m
          [36m<b>[39m
            [0mSANDBOX[0m
          [36m</b>[39m
          [0m — non-production · every person and place is fictional · nothing here can reach a phone[0m
        [36m</div>[39m
        [36m<div[39m
          [33mclass[39m=[32m"surface"[39m
        [36m>[39m
          [36m<header[39m
            [33mclass[39m=[32m"mast"[39m
          [36m>[39m
            [36m<span[39m
              [33mclass[39m=[32m"wordmark"[39m
            [36m>[39m
              [0mLIBRATION[0m
            [36m</span>[39m
            [36m<span[39m
              [33mclass[39m=[32m"meta"[39m
            [36m>[39m
              [0mMeridian Ridge University (synthetic) · Dean Rivera[0m
            [36m</span>[39m
          [36m</header>[39m
          [36m<div[39m
            [33mclass[39m=[32m"room"[39m
          [36m>[39m
            [36m<section[39m
              [33maria-label[39m=[32m"Unreached — the last inch"[39m
              [33mclass[39m=[32m"escalations"[39m
            [36m>[39m
              [36m<p[39m
                [33mclass[39m=[32m"escrefused"[39m
                [33mrole[39m=[32m"status"[39m
              [36m>[39m
                [36m<b>[39m
                  [0mthe last inch could not be read from this seat[0m
                [36m</b>[39m
                [0m — no operator is signed in — the last inch names an unreached person, so it answers only to a witnessed seat[0m
              [36m</p>[39m
            [36m</section>[39m
            [36m<section[39m
              [33maria-label[39m=[32m"Destroyed — what the machine could not process"[39m
              [33mclass[39m=[32m"quarantine"[39m
            [36m>[39m
              [36m<p[39m
                [33mclass[39m=[32m"escrefused"[39m
                [33mrole[39m=[32m"status"[39m
              [36m>[39m
                [36m<b>[39m
                  [0mwhat the machine destroyed could not be read from this seat[0m
                [36m</b>[39m
                [0m — no operator is signed in — what a campus destroyed answers only to a witnessed seat[0m
              [36m</p>[39m
            [36m</section>[39m
            [36m<section[39m
              [33maria-label[39m=[32m"The queue — Screen 2, storm"[39m
              [33mclass[39m=[32m"storm"[39m
            [36m>[39m
              [36m<p[39m
                [33mclass[39m=[32m"esccalm"[39m
              [36m>[39m
                [0mno cards waiting[0m
              [36m</p>[39m
            [36m</section>[39m
            [36m<section[39m
              [33maria-label[39m=[32m"Dispatch — pages and assignments"[39m
              [33mclass[39m=[32m"dispatch"[39m
            [36m>[39m
              [36m<p[39m
                [33mclass[39m=[32m"escrefused"[39m
                [33mrole[39m=[32m"status"[39m
              [36m>[39m
                [36m<b>[39m
                  [0mthe dispatch lane could not be read[0m
                [36m</b>[39m
                [0m — no operator is signed in — pages and assignments answer only to a witnessed seat[0m
              [36m</p>[39m
            [36m</section>[39m
            [36m<section[39m
              [33mclass[39m=[32m"caseroom"[39m
            [36m>[39m
              [36m<p>[39m
                [0mNo notice has been drafted on this card yet.[0m
              [36m</p>[39m
            [36m</section>[39m
            [36m<section[39m
              [33maria-label[39m=[32m"What holds this card open"[39m
              [33mclass[39m=[32m"holds"[39m
            [36m>[39m
              [36m<p[39m
                [33mclass[39m=[32m"escrefused"[39m
                [33mrole[39m=[32m"status"[39m
              [36m>[39m
                [36m<b>[39m
                  [0mwhat holds this card open could not be read[0m
                [36m</b>[39m
                [0m — no operator is signed in — what holds a card open answers only to a witnessed seat[0m
              [36m</p>[39m
            [36m</section>[39m
            [36m<section[39m
              [33mclass[39m=[32m"ledgrid"[39m
            [36m>[39m
              [36m<div[39m
                [33mclass[39m=[32m"who"[39m
              [36m>[39m
                [36m<b>[39m
                  [0m✕ no ledger[0m
                [36m</b>[39m
                [0m — the read failed (401)[0m
              [36m</div>[39m
            [36m</section>[39m
            [36m<aside[39m
              [33mclass[39m=[32m"rail"[39m
            [36m>[39m
              [36m<div[39m
                [33mclass[39m=[32m"card railcard"[39m
              [36m>[39m
                [36m<h4>[39m
                  [0mThis seat[0m
                [36m</h4>[39m
                [36m<div[39m
                  [33mclass[39m=[32m"kv"[39m
                [36m>[39m
                  [36m<span[39m
                    [33mclass[39m=[32m"k"[39m
                  [36m>[39m
                    [0mSends[0m
                  [36m</span>[39m
                  [36m<span[39m
                    [33mclass[39m=[32m"v seal"[39m
                  [36m>[39m
                    [0mopen[0m
                  [36m</span>[39m
                [36m</div>[39m
                [36m<div[39m
                  [33mclass[39m=[32m"kv"[39m
                [36m>[39m
                  [36m<span[39m
                    [33mclass[39m=[32m"k"[39m
                  [36m>[39m
                    [0mLast beat[0m
                  [36m</span>[39m
                  [36m<span[39m
                    [33mclass[39m=[32m"v"[39m
                  [36m>[39m
                    [0mno heartbeat recorded[0m
                  [36m...
 ❯ src/console/ConsoleShell.test.tsx:989:86
    987|     fireEvent.click(screen.getByRole('button', { name: 'Sign in' }))
    988|     await waitFor(() => expect(screen.getByText(OPERATOR.seat)).toBeTr…
    989|     await waitFor(() => expect(calls.filter(url => url.endsWith('/' + …
       |                                                                                      ^
    990|     await waitFor(() => expect(view.container.textContent).toContain(c…
    991|     expect(screen.queryByText(refused)).toBeNull()
 ❯ runWithExpensiveErrorDiagnosticsDisabled ../../../../../Work/Libration AI Platform/web/node_modules/@testing-library/dom/dist/config.js:47:12
 ❯ checkCallback ../../../../../Work/Libration AI Platform/web/node_modules/@testing-library/dom/dist/wait-for.js:124:77
 ❯ Timeout.checkRealTimersCallback ../../../../../Work/Libration AI Platform/web/node_modules/@testing-library/dom/dist/wait-for.js:118:16

⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯[1/5]⎯


 Test Files  1 failed (1)
      Tests  5 failed | 33 skipped (38)
   Start at  08:01:16
   Duration  6.38s (transform 151ms, setup 0ms, import 380ms, tests 5.30s, environment 556ms)


```

### Complete standalone output: Final full web suite

Preserved raw output from `/private/tmp/console-session-standalone-web-4644.log`.

```text

> libration-member-web@0.1.0 test
> vitest run --reporter=verbose


 RUN  v4.1.10 ~/.codex/worktrees/records-part14/Libration AI Platform/web

 ✓ src/console/Storm.test.tsx > §7.3 — a FAILED read is an amber admission, NEVER the calm > admits the failure and does NOT say "no cards waiting" 93ms
 ✓ src/console/Quarantine.test.tsx > §7.2 — loading materializes, it never spins > renders NOTHING while the read is in flight 17ms
 ✓ src/console/Quarantine.test.tsx > THE MACHINE-COMPOSED REASON stays in the MACHINE VOICE (§3.1) > renders the reason VERBATIM in the mono slot — never re-worded 15ms
 ✓ src/console/Quarantine.test.tsx > THE MACHINE-COMPOSED REASON stays in the MACHINE VOICE (§3.1) > renders an UNKNOWN reason exactly as well — the domain is unbounded 5ms
 ✓ src/console/Quarantine.test.tsx > a DESTROYED EMERGENCY lands LOUDLY (the amber attention register) > flags the tripwire-lane row with the amber classification 15ms
 ✓ src/console/Quarantine.test.tsx > a DESTROYED EMERGENCY lands LOUDLY (the amber attention register) > does NOT flag an ordinary destroyed row — loud is EARNED 17ms
 ✓ src/console/Quarantine.test.tsx > a DESTROYED EMERGENCY lands LOUDLY (the amber attention register) > NEVER takes the alarm register — §2.3 reserves it for breakage 6ms
 ✓ src/console/Quarantine.test.tsx > a DESTROYED EMERGENCY lands LOUDLY (the amber attention register) > shows the payload's CLAIMS as claims, and SAYS a missing one 8ms
 ✓ src/console/Quarantine.test.tsx > a DESTROYED EMERGENCY lands LOUDLY (the amber attention register) > renders the destruction as an ELAPSED AGE, never a wall clock 11ms
 ✓ src/console/Dispatch.test.tsx > §7.2 — loading materializes, it never spins > renders NOTHING while the read is in flight 15ms
 ✓ src/console/Dispatch.test.tsx > §7.3 — a FAILED read is an amber admission, NEVER the calm > admits the failure with the bold LEAD and the server sentence 16ms
 ✓ src/console/Dispatch.test.tsx > §7.3 — a FAILED read is an amber admission, NEVER the calm > admits a FALSY 200 body rather than sitting blank 11ms
 ✓ src/console/Dispatch.test.tsx > §7.3 — a FAILED read is an amber admission, NEVER the calm > admits a 200 missing half the contract (pages without assignments) 6ms
 ✓ src/console/Dispatch.test.tsx > §7.3 — a FAILED read is an amber admission, NEVER the calm > 401 admits the SEAT is needed, never the calm and never blank 14ms
 ✓ src/console/Dispatch.test.tsx > §7.1 — the calm speaks only on a wholly empty success > renders the calm sentence when BOTH lists are empty 5ms
 ✓ src/console/Dispatch.test.tsx > §7.1 — the calm speaks only on a wholly empty success > one open assignment forbids the calm even with zero pages 8ms
 ✓ src/console/Dispatch.test.tsx > the lane, drawn whole in the ceremony's grammar > renders both organs from the full contract — the page's subject in the mono voice, its card, its contact; the assignment's card and seat 14ms
 ✓ src/console/Dispatch.test.tsx > the lane, drawn whole in the ceremony's grammar > marks a STALE page loud — and ordinary rows stay quiet 8ms
 ✓ src/console/Holds.test.tsx > §7.2 — loading materializes, it never spins > renders NOTHING while the read is in flight 15ms
 ✓ src/console/Holds.test.tsx > §7.1 / §7.3 — the calm is EARNED, the admission is AMBER > speaks the calm only when all four clauses are clear 12ms
 ✓ src/console/Holds.test.tsx > §7.1 / §7.3 — the calm is EARNED, the admission is AMBER > a card held at REST or at its RETURN is never read as calm (door 4613 A1) — the panel stays silent 22ms
 ✓ src/console/Holds.test.tsx > §7.1 / §7.3 — the calm is EARNED, the admission is AMBER > a FAILED read is an amber admission and never the calm 17ms
 ✓ src/console/Holds.test.tsx > §7.1 / §7.3 — the calm is EARNED, the admission is AMBER > the gated read's ORDINARY 401 rides the amber branch, and the sentence says what to do 4ms
 ✓ src/console/CaseRoom.test.tsx > §7.2 — loading materializes, it never spins > renders NOTHING while the read is in flight 23ms
 ✓ src/console/CaseRoom.test.tsx > §5.6 — the triad, and the named human (DON'T 11) > shows owner · the NAMED approver + reason + time · expiry 13ms
 ✓ src/console/CaseRoom.test.tsx > §5.6 — the triad, and the named human (DON'T 11) > a DRAFT says no human has signed — never an anonymous gravity 15ms
 ✓ src/console/CaseRoom.test.tsx > §5.6 — the triad, and the named human (DON'T 11) > never renders "valid until None" for a notice with no expiry 6ms
 ✓ src/console/CaseRoom.test.tsx > §5.6 — presumed ≠ confirmed, on the surface (DON'T 4) > renders a gateway_accepted rung with ALL THREE presumption signals 8ms
 ✓ src/console/CaseRoom.test.tsx > §5.6 — presumed ≠ confirmed, on the surface (DON'T 4) > a gateway_accepted rung NEVER claims a read; confirmed_read does 4ms
 ✓ src/console/CaseRoom.test.tsx > §5.6 — presumed ≠ confirmed, on the surface (DON'T 4) > renders the withheld variant — the audience's people, not shown 7ms
 ✓ src/console/CaseRoom.test.tsx > §7.3 — the fates that did not go carry their reason > shows a suppression (◦, held) and a failure (✕, gone), each with why 7ms
 ✓ src/console/CaseRoom.test.tsx > §7.3 — the fates that did not go carry their reason > renders a fate with NO sentence as the wire's own word, never prose 6ms
 ✓ src/console/Escalations.test.tsx > §7.2 — loading materializes, it never spins > renders NOTHING while the read is in flight 19ms
 ✓ src/console/Escalations.test.tsx > the unreached HIGH-NEED person lands LOUDLY (safety fork #2) > flags the high-need row with the amber attention register 12ms
 ✓ src/console/Escalations.test.tsx > the unreached HIGH-NEED person lands LOUDLY (safety fork #2) > does NOT flag an ordinary unreached row — loud is EARNED 11ms
 ✓ src/console/Escalations.test.tsx > the unreached HIGH-NEED person lands LOUDLY (safety fork #2) > NAMES the person — the §11-A26 departure, the machine voice 6ms
 ✓ src/console/Escalations.test.tsx > the unreached HIGH-NEED person lands LOUDLY (safety fork #2) > NEVER takes the alarm register — a person unreached is not breakage 5ms
 ✓ src/console/Escalations.test.tsx > the unreached HIGH-NEED person lands LOUDLY (safety fork #2) > carries the reason in words (DON'T 5) and the notice context 8ms
 ✓ src/console/Escalations.test.tsx > the unreached HIGH-NEED person lands LOUDLY (safety fork #2) > speaks the THIRD reason in HIS words — the bare token is gone (A35) 5ms
 ✓ src/console/Escalations.test.tsx > §7.1 — no one unreached is the calm best-state > renders a calm sentence, no card, no alarm 6ms
 ✓ src/console/Escalations.test.tsx > §7.3 — a FAILED read is an amber admission, never the calm > admits the failure and does NOT show "no one unreached" 8ms
 ✓ src/console/Escalations.test.tsx > §7.3 — a FAILED read is an amber admission, never the calm > admits a 200 that PARSES TO A FALSY BODY rather than sitting blank 4ms
 ✓ src/console/Escalations.test.tsx > §7.3 — a FAILED read is an amber admission, never the calm > R3 — a 401 admits the SEAT is needed, never the calm and never blank 5ms
 ✓ src/console/Escalations.test.tsx > F4 — opened_at renders the ELAPSED AGE, never a wall clock > renders a days-old task as its age ("3d"), not a HH:MM time 6ms
Not implemented: HTMLCanvasElement's getContext() method: without installing the canvas npm package
 ✓ src/console/Storm.test.tsx > §7.3 — a FAILED read is an amber admission, NEVER the calm > admits a FALSY 200 body rather than a blank storm 10ms
 ✓ src/console/Storm.test.tsx > §7.3 — a FAILED read is an amber admission, NEVER the calm > admits a 200 missing the contract (rows without total/backlog) 6ms
 ✓ src/console/Storm.test.tsx > §7.3 — a FAILED read is an amber admission, NEVER the calm > LOADING IS NOTHING (§7.2, DON'T 10) — never a spinner sentence 1ms
 ✓ src/console/Storm.test.tsx > the queue, drawn whole in the ceremony's grammar > keeps the SERVED order (the ascending-rank re-sort would flip it) 12ms
 ✓ src/console/Storm.test.tsx > the queue, drawn whole in the ceremony's grammar > renders the three content states as DIFFERENT FACTS — and the member's own act outranks the shield 9ms
 ✓ src/console/Storm.test.tsx > the queue, drawn whole in the ceremony's grammar > says WHY the floor lifted a card (the warn kicker), the holds, and the pattern count 8ms
 ✓ src/console/Storm.test.tsx > the queue, drawn whole in the ceremony's grammar > the BANNER rides verbatim and the BRIEF tells the whole arithmetic — shown, total, and the backlog behind the page 7ms
 ✓ src/console/Storm.test.tsx > the queue, drawn whole in the ceremony's grammar > a non-empty BACKLOG forbids the calm even with zero rows 14ms
 ✓ src/console/Storm.test.tsx > the queue, drawn whole in the ceremony's grammar > the TRUE calm: only a successful, WHOLLY empty read says it 5ms
 ✓ src/console/Quarantine.test.tsx > §7.1 — an empty dead-letter is the calm best-state > renders a calm sentence, no card, no alarm 6ms
 ✓ src/console/Quarantine.test.tsx > §7.3 — a FAILED read is an amber admission, NEVER the calm > admits the failure and does NOT say the machine destroyed nothing 5ms
 ✓ src/console/Quarantine.test.tsx > §7.3 — a FAILED read is an amber admission, NEVER the calm > admits a 200 that PARSES TO A FALSY BODY rather than sitting blank 3ms
 ✓ src/console/Quarantine.test.tsx > §7.3 — a FAILED read is an amber admission, NEVER the calm > a 401 admits the SEAT is needed, never the calm and never blank 4ms
 ✓ src/console/Quarantine.test.tsx > DON'T 11 / §5.9 — asking is free; acting signs your name > names the human who will be recorded, on the button itself 11ms
 ✓ src/console/Quarantine.test.tsx > DON'T 11 / §5.9 — asking is free; acting signs your name > offers NO act at all when no one is at the seat 6ms
 ✓ src/console/Quarantine.test.tsx > DON'T 11 / §5.9 — asking is free; acting signs your name > shows a row the act REFUSES, and offers no button on it 7ms
 ✓ src/console/Quarantine.test.tsx > §7.5 — the hold IS the ceremony, on this queue row too > refuses to arm without a typed reason 8ms
Not implemented: Window's scrollTo() method
 ✓ src/console/Holds.test.tsx > §7.1 / §7.3 — the calm is EARNED, the admission is AMBER > a 200 that is NOT the contract is admitted, never read as calm 37ms
 ✓ src/console/Holds.test.tsx > the four clauses, each named as its own standing card > renders every hold from the full contract 11ms
 ✓ src/console/Holds.test.tsx > the four clauses, each named as its own standing card > THE OVERLAY IS A HOLD ONLY WHEN THE READ SAYS SO — this surface keeps no copy of OVERLAY_LIVE 8ms
 ✓ src/console/Holds.test.tsx > the four clauses, each named as its own standing card > an ENGAGED overlay says why there is no act, and offers none 10ms
 ✓ src/console/Holds.test.tsx > the four clauses, each named as its own standing card > an APPROVED notice says which act owns it, and offers none 6ms
 ✓ src/console/Holds.test.tsx > the four clauses, each named as its own standing card > the live notice row says its DISPATCH is live — never that a person is reading it 11ms
 ✓ src/console/Holds.test.tsx > the four clauses, each named as its own standing card > an audience whose slot carries a LIVE NOTICE offers NO discharge and points at the resolve 7ms
 ✓ src/console/Holds.test.tsx > the four clauses, each named as its own standing card > the audience row is PER-SLOT — a live notice on one slot says nothing about another 6ms
 ✓ src/console/Holds.test.tsx > the four clauses, each named as its own standing card > the clock act PROMISES NOTHING about the card closing 6ms
 ✓ src/console/Holds.test.tsx > the four clauses, each named as its own standing card > an ENGAGED overlay says the row will OFFER ITS ACT — never that it clears 5ms
 ✓ src/console/Holds.test.tsx > DON'T 11 — asking is free; acting signs your name > offers no ceremony at all when nobody is at the seat 12ms
 ✓ src/console/Holds.test.tsx > DON'T 11 — asking is free; acting signs your name > names the human who will sign, on each button itself 8ms
 ✓ src/console/Dispatch.test.tsx > DON'T 11 / §5.9 — asking is free; acting signs your name > offers NO act at all when no one is at the seat — on all three 6ms
 ✓ src/console/Dispatch.test.tsx > DON'T 11 / §5.9 — asking is free; acting signs your name > names the human who will sign, on each button itself 12ms
 ✓ src/console/Storm.test.tsx > the queue, drawn whole in the ceremony's grammar > has no serious axe violations 39ms
 ✓ src/console/Storm.test.tsx > W-1 — a LIST detail is no sentence, never "[object Object]" > the queue read: a LIST detail earns the existing fallback 7ms
 ✓ src/console/Storm.test.tsx > W-1 — a LIST detail is no sentence, never "[object Object]" > the queue read: a STRING detail is still the server's own words 14ms
 ✓ src/console/CaseRoom.test.tsx > §5.3 — the kicker speaks his sentence for the state (R8) > reads "awaiting signature", not the column's word 8ms
 ✓ src/console/CaseRoom.test.tsx > §5.3 — the kicker speaks his sentence for the state (R8) > the ACT card asks the SAME home — one state, one sentence 9ms
 ✓ src/console/CaseRoom.test.tsx > §5.3 — the kicker speaks his sentence for the state (R8) > speaks his ratified sentence for draft 7ms
 ✓ src/console/CaseRoom.test.tsx > §5.3 — the kicker speaks his sentence for the state (R8) > speaks his ratified sentence for approved 5ms
 ✓ src/console/CaseRoom.test.tsx > §5.3 — the kicker speaks his sentence for the state (R8) > speaks his ratified sentence for dispatching 8ms
 ✓ src/console/CaseRoom.test.tsx > §5.3 — the kicker speaks his sentence for the state (R8) > speaks his ratified sentence for notice_active 4ms
 ✓ src/console/CaseRoom.test.tsx > §5.3 — the kicker speaks his sentence for the state (R8) > speaks his ratified sentence for notice_resolved 4ms
 ✓ src/console/CaseRoom.test.tsx > §5.3 — the kicker speaks his sentence for the state (R8) > speaks his ratified sentence for expired 5ms
 ✓ src/console/CaseRoom.test.tsx > §5.3 — the kicker speaks his sentence for the state (R8) > speaks his ratified sentence for withdrawn 5ms
 ✓ src/console/CaseRoom.test.tsx > §5.3 — the kicker speaks his sentence for the state (R8) > speaks his ratified sentence for rejected 3ms
 ✓ src/console/CaseRoom.test.tsx > §5.3 — the kicker speaks his sentence for the state (R8) > keeps the URGENCY raw — the axis he ruled, not a gap 6ms
 ✓ src/console/CaseRoom.test.tsx > §5.6/§5.7 — the confession linkage points back > names the corrected event and its same-audience reach 4ms
 ✓ src/console/CaseRoom.test.tsx > §5.6/§5.7 — the confession linkage points back > keeps a literal he never drew RAW, rather than inventing one 6ms
 ✓ src/console/CaseRoom.test.tsx > §5.6/§5.7 — the confession linkage points back > says so honestly when the corrected event is not readable 5ms
 ✓ src/console/CaseRoom.test.tsx > §7.3 — a refusal is quiet, and it carries its reason > shows the API's FLAT refusal without narrowing it 3ms
 ✓ src/console/CaseRoom.test.tsx > §7.3 — a refusal is quiet, and it carries its reason > admits a 200 that PARSES TO A FALSY BODY rather than sitting blank 2ms
 ✓ src/console/CaseRoom.test.tsx > §5.2 — the consequence is stated IN PEOPLE, beside the button > says how many phones will ring, from the WIRE's count 6ms
 ✓ src/console/CaseRoom.test.tsx > §5.2 — the consequence is stated IN PEOPLE, beside the button > follows the count the read carries — never a number of its own 4ms
 ✓ src/console/CaseRoom.test.tsx > §5.2 — the consequence is stated IN PEOPLE, beside the button > is a TO-BE-REACHED count and never claims a delivery (DON'T 4) 5ms
 ✓ src/console/CaseRoom.test.tsx > §5.2 — the consequence is stated IN PEOPLE, beside the button > offers NO signature when the lineage has no assessed count 6ms
 ✓ src/console/Escalations.test.tsx > DON'T 11 / §5.9 — asking is free; acting signs your name > names the human who will close it, on the button itself 9ms
 ✓ src/console/Escalations.test.tsx > DON'T 11 / §5.9 — asking is free; acting signs your name > offers NO act at all when no one is at the seat 4ms
 ✓ src/console/Escalations.test.tsx > §7.5 — the hold IS the ceremony, on the last inch too > refuses to arm without a typed reason 9ms
Not implemented: Window's scrollTo() method
Not implemented: Window's scrollTo() method
Not implemented: Window's scrollTo() method
 ✓ src/console/ConsoleShell.test.tsx > §6 — the two permanent strips > renders THE SANDBOX STRIP, which nothing rendered before 34ms
 ✓ src/console/ConsoleShell.test.tsx > §6 — the two permanent strips > keeps the STANDING SAFETY LINE above the console 45ms
 ✓ src/console/ConsoleShell.test.tsx > §6 — the masthead keeps the SESSION operator on screen (A14 closed) > renders the wordmark and the SESSION seat — never a constant 16ms
Not implemented: Window's scrollTo() method
Not implemented: Window's scrollTo() method
Not implemented: Window's scrollTo() method
stderr | src/a11y.test.tsx > AC-7's two NAMED failures > moves FOCUS to the status region when the async result lands
An update to ReportPage inside a test was not wrapped in act(...).

When testing, code that causes React state updates should be wrapped into act(...):

act(() => {
  /* fire events that update state */
});
/* assert on the output */

This ensures that you're testing the behavior the user would see in the browser. Learn more at https://react.dev/link/wrap-tests-with-act

Not implemented: Window's scrollTo() method
 ✓ src/a11y.test.tsx > §5.1a leg (i) — the standing safety line > renders inside the BANNER landmark on a matched route 78ms
 ✓ src/a11y.test.tsx > §5.1a leg (i) — the standing safety line > reaches a MATCHED route, not only the failure paths 12ms
 ✓ src/console/Ledger.test.tsx > §7.2 — loading materializes, it never spins > renders NOTHING while the read is in flight 11ms
 ✓ src/console/Ledger.test.tsx > §5.7 — the header states the chain's condition > shows entries AND breaks, in the seal register, when clean 15ms
 ✓ src/console/Ledger.test.tsx > §5.7 — the header states the chain's condition > names WHAT IT DID NOT CHECK, so "verified" is not a soft claim 7ms
 ✓ src/console/Ledger.test.tsx > §2.3 — alarm-red is truth-of-breakage, and here it is true > renders a BREAK as breakage, and REFUSES the sealed mark 5ms
 ✓ src/console/Ledger.test.tsx > §5.7 — every entry is attributed, in the voice its kind earns > reads a human's act as `act of` and a machine's as `by` 5ms
 ✓ src/console/Ledger.test.tsx > §5.7 — every entry is attributed, in the voice its kind earns > carries the seal chip with the event id and its sealed time 5ms
 ✓ src/console/Ledger.test.tsx > §5.7 — every entry is attributed, in the voice its kind earns > renders a literal HE HAS NOT RULED ON as the machine wrote it, in mono 7ms
 ✓ src/console/Ledger.test.tsx > §5.7 — every entry is attributed, in the voice its kind earns > renders a RATIFIED headline in his words, and drops the machine voice 7ms
 ✓ src/console/Ledger.test.tsx > §5.7 — every entry is attributed, in the voice its kind earns > renders HIS SENTENCE where he drew one, and drops the machine voice 6ms
 ✓ src/console/Ledger.test.tsx > §7.3 — a refusal is quiet, and it carries its reason > shows the API’s FLAT refusal without narrowing it 3ms
 ✓ src/console/Ledger.test.tsx > §7.3 — a refusal is quiet, and it carries its reason > admits a 200 that PARSES TO A FALSY BODY rather than sitting blank 4ms
 ✓ src/console/Ledger.test.tsx > §5.7 — the export is the one act that is only asking > points at the export route and downloads a file 9ms
 ✓ src/console/Ledger.test.tsx > §5.7 — the export is the one act that is only asking > WITHHOLDS the link with a reason when nobody is signed in 7ms
Not implemented: Window's scrollTo() method
Not implemented: Window's scrollTo() method
Not implemented: Window's scrollTo() method
Not implemented: Window's scrollTo() method
Not implemented: Window's scrollTo() method
stderr | src/a11y.test.tsx > AC-7's two NAMED failures > ANNOUNCES the async result in a live region whose text CHANGES
An update to ReportPage inside a test was not wrapped in act(...).

When testing, code that causes React state updates should be wrapped into act(...):

act(() => {
  /* fire events that update state */
});
/* assert on the output */

This ensures that you're testing the behavior the user would see in the browser. Learn more at https://react.dev/link/wrap-tests-with-act

Not implemented: Window's scrollTo() method
Not implemented: Window's scrollTo() method
 ✓ src/console/CaseRoom.test.tsx > §5.6 — only a DRAFT is offered a signature > shows NO signature on a notice already in flight or ended 19ms
 ✓ src/console/CaseRoom.test.tsx > DON'T 11 / §5.9 — asking is free; acting signs your name > names the human who will sign, on the button itself 7ms
 ✓ src/console/CaseRoom.test.tsx > DON'T 11 / §5.9 — asking is free; acting signs your name > offers NO act at all when no one is at the seat 5ms
 ✓ src/console/CaseRoom.test.tsx > §7.5 — the hold IS the ceremony > refuses to arm without a typed reason 9ms
Not implemented: Window's scrollTo() method
 ✓ src/console/ConsoleShell.test.tsx > §6 — the masthead keeps the SESSION operator on screen (A14 closed) > says NO OPERATOR SIGNED IN and offers sign-in when the session is absent 24ms
 ✓ src/console/ConsoleShell.test.tsx > §6 — the masthead keeps the SESSION operator on screen (A14 closed) > shows the RETIRED password door and the crossing that replaced it 41ms
 ✓ src/console/ConsoleShell.test.tsx > §6 — the masthead keeps the SESSION operator on screen (A14 closed) > admits it could not read the seat rather than showing a name 10ms
 ✓ src/console/ConsoleShell.test.tsx > §5.5 — the rail's `This seat` reads the send posture live > paints the card and materializes NOTHING while the read is in flight 6ms
 ✓ src/console/ConsoleShell.test.tsx > §5.5 — the rail's `This seat` reads the send posture live > renders the OPEN state in the seal register 8ms
 ✓ src/console/ConsoleShell.test.tsx > §5.5 — the rail's `This seat` reads the send posture live > renders a FROZEN switch with the named human and the reason 10ms
Not implemented: HTMLCanvasElement's getContext() method: without installing the canvas npm package
Not implemented: Window's scrollTo() method
Not implemented: HTMLCanvasElement's getContext() method: without installing the canvas npm package
Not implemented: Window's scrollTo() method
Not implemented: Window's scrollTo() method
stdout | src/console/Ledger.test.tsx > axe — the necessary layer, never the sufficient one > finds no violation on the ledger, clean or broken
axe ledger: 1 rule(s) INCOMPLETE (not passes): color-contrast

Not implemented: Window's scrollTo() method
stdout | src/a11y.test.tsx > axe — the necessary layer, never the sufficient one > finds no violation on /, and REPORTS what it could not judge
axe /: 1 rule(s) INCOMPLETE (not passes): color-contrast

 ✓ src/a11y.test.tsx > AC-7's two NAMED failures > moves FOCUS to the status region when the async result lands 64ms
 ✓ src/a11y.test.tsx > AC-7's two NAMED failures > ANNOUNCES the async result in a live region whose text CHANGES 12ms
 ✓ src/a11y.test.tsx > axe — the necessary layer, never the sufficient one > scans EVERY route the router declares — the census, not a list 0ms
 ✓ src/a11y.test.tsx > axe — the necessary layer, never the sufficient one > reaches a GRANDCHILD route, which the retired census could not 1ms
Not implemented: Window's scrollTo() method
Not implemented: Window's scrollTo() method
Not implemented: HTMLCanvasElement's getContext() method: without installing the canvas npm package
Not implemented: Window's scrollTo() method
 ✓ src/console/Ledger.test.tsx > the shell mounts it, and only when a card was asked for > renders no ledger on a bare /console 19ms
 ✓ src/console/Ledger.test.tsx > the shell mounts it, and only when a card was asked for > renders it when `?card=` names one 15ms
Not implemented: Window's scrollTo() method
stdout | src/console/Ledger.test.tsx > axe — the necessary layer, never the sufficient one > finds no violation on the ledger, clean or broken
axe ledger: 1 rule(s) INCOMPLETE (not passes): color-contrast

Not implemented: HTMLCanvasElement's getContext() method: without installing the canvas npm package
stdout | src/a11y.test.tsx > axe — the necessary layer, never the sufficient one > finds no violation on /console, and REPORTS what it could not judge
axe /console: 2 rule(s) INCOMPLETE (not passes): color-contrast, heading-order

Not implemented: Window's scrollTo() method
Not implemented: HTMLCanvasElement's getContext() method: without installing the canvas npm package
Not implemented: Window's scrollTo() method
 ✓ src/console/Ledger.test.tsx > axe — the necessary layer, never the sufficient one > finds no violation on the ledger, clean or broken 119ms
 ✓ src/console/Ledger.test.tsx > §5.7 — the VOICE moves with the answer, in the cascade > an UNMAPPED headline really renders mono, not merely asks to 6ms
 ✓ src/console/Ledger.test.tsx > §5.7 — the VOICE moves with the answer, in the cascade > a MAPPED headline really renders Switzer — the law's other half 13ms
 ✓ src/console/Ledger.test.tsx > the lexicon answers only what it holds > does not walk Object.prototype for a key the map never had 0ms
 ✓ src/console/Ledger.test.tsx > W-1 — a LIST detail is no sentence, never "[object Object]" > the ledger read: a LIST detail earns the existing fallback 3ms
 ✓ src/console/Ledger.test.tsx > W-1 — a LIST detail is no sentence, never "[object Object]" > the ledger read: a STRING detail is still the server's own words 5ms
Not implemented: HTMLCanvasElement's getContext() method: without installing the canvas npm package
stdout | src/a11y.test.tsx > axe — the necessary layer, never the sufficient one > finds no violation on /emergency-help, and REPORTS what it could not judge
axe /emergency-help: 1 rule(s) INCOMPLETE (not passes): color-contrast

Not implemented: Window's scrollTo() method
stdout | src/console/ConsoleShell.test.tsx > axe — the necessary layer, never the sufficient one > finds no violation on /console, and REPORTS what it could not judge
axe /console: 2 rule(s) INCOMPLETE (not passes): color-contrast, heading-order

 ✓ src/console/ConsoleShell.test.tsx > §5.5 — the rail's `This seat` reads the send posture live > says NO EPISODE RECORDED rather than naming nobody 13ms
 ✓ src/console/ConsoleShell.test.tsx > §5.5 — the rail's `This seat` reads the send posture live > admits it could not read rather than claiming a state 6ms
 ✓ src/console/ConsoleShell.test.tsx > §5.5 — the rail's `This seat` reads the send posture live > admits it could not read when a 200 PARSES TO A FALSY BODY 6ms
 ✓ src/console/ConsoleShell.test.tsx > §5.5 — the rail's `This seat` reads the send posture live > REFUSES the four rows that have no read behind them 9ms
 ✓ src/console/ConsoleShell.test.tsx > §5.5 — the rail's `This seat` reads the send posture live > renders the LAST BEAT as an elapsed AGE, never a wall clock 9ms
 ✓ src/console/ConsoleShell.test.tsx > §5.5 — the rail's `This seat` reads the send posture live > says NO HEARTBEAT RECORDED when there is none — never amber, never blank 9ms
Not implemented: Window's scrollTo() method
Not implemented: Window's scrollTo() method
Not implemented: Window's scrollTo() method
Not implemented: HTMLCanvasElement's getContext() method: without installing the canvas npm package
Not implemented: Window's scrollTo() method
Not implemented: Window's scrollTo() method
Not implemented: Window's scrollTo() method
 ✓ src/a11y.test.tsx > axe — the necessary layer, never the sufficient one > finds no violation on /, and REPORTS what it could not judge 49ms
 ✓ src/a11y.test.tsx > axe — the necessary layer, never the sufficient one > finds no violation on /console, and REPORTS what it could not judge 46ms
 ✓ src/a11y.test.tsx > axe — the necessary layer, never the sufficient one > finds no violation on /emergency-help, and REPORTS what it could not judge 26ms
 ✓ src/a11y.test.tsx > axe — the necessary layer, never the sufficient one > scans the console DEGRADED state too, which is what it used to scan 24ms
Not implemented: Window's scrollTo() method
Not implemented: Window's scrollTo() method
 ✓ src/a11y.test.tsx > the FAILURE paths — never rendered by any test until now > the stranded page carries the line IN ITS OWN SUBTREE 7ms
 ✓ src/a11y.test.tsx > §5.1a leg (ii) — the affirmative emergency control > is a real LINK, reachable by keyboard 8ms
 ✓ src/a11y.test.tsx > what this harness CANNOT do > proves jsdom cannot measure layout, so REFLOW is owed 1ms
 ✓ src/a11y.test.tsx > what this harness CANNOT do > records the SCREEN-READER half as a HUMAN duty 0ms
 ✓ src/console/ConsoleShell.test.tsx > axe — the necessary layer, never the sufficient one > finds no violation on /console, and REPORTS what it could not judge 66ms
 ✓ src/console/ConsoleShell.test.tsx > §5.8 — the freeze switch, built from the drawing > keeps the ACT BEHIND A COVER — nothing to hold until it is lifted 8ms
 ✓ src/console/ConsoleShell.test.tsx > §5.8 — the freeze switch, built from the drawing > states the CONSEQUENCE in his own words, and keeps it on screen 7ms
 ✓ src/console/ConsoleShell.test.tsx > §5.8 — the freeze switch, built from the drawing > refuses to arm without a typed reason 7ms
 ✓ src/console/reason.test.tsx > hasVisibleCharacter — the shared gate > refuses zero-width space U+200B 1ms
 ✓ src/console/reason.test.tsx > hasVisibleCharacter — the shared gate > refuses zero-width joiner U+200D 0ms
 ✓ src/console/reason.test.tsx > hasVisibleCharacter — the shared gate > refuses byte-order mark U+FEFF 0ms
 ✓ src/console/reason.test.tsx > hasVisibleCharacter — the shared gate > refuses ideographic space U+3000 0ms
 ✓ src/console/reason.test.tsx > hasVisibleCharacter — the shared gate > refuses two ASCII spaces 0ms
 ✓ src/console/reason.test.tsx > hasVisibleCharacter — the shared gate > refuses mixed invisibles 0ms
 ✓ src/console/reason.test.tsx > hasVisibleCharacter — the shared gate > refuses empty 0ms
 ✓ src/console/reason.test.tsx > hasVisibleCharacter — the shared gate > passes a real reason 0ms
 ✓ src/console/reason.test.tsx > hasVisibleCharacter — the shared gate > passes a real reason carrying an invisible, and never edits it 0ms
 ✓ src/console/reason.test.tsx > hasVisibleCharacter — the shared gate > pins what the old spelling would have done 0ms
 ✓ src/console/reason.test.tsx > the button cannot arm on a reason nobody can see > stays disabled for zero-width space U+200B 27ms
 ✓ src/console/reason.test.tsx > the button cannot arm on a reason nobody can see > stays disabled for zero-width joiner U+200D 5ms
 ✓ src/console/reason.test.tsx > the button cannot arm on a reason nobody can see > stays disabled for byte-order mark U+FEFF 5ms
 ✓ src/console/reason.test.tsx > the button cannot arm on a reason nobody can see > stays disabled for ideographic space U+3000 4ms
 ✓ src/console/reason.test.tsx > the button cannot arm on a reason nobody can see > stays disabled for two ASCII spaces 4ms
 ✓ src/console/reason.test.tsx > the button cannot arm on a reason nobody can see > stays disabled for mixed invisibles 4ms
 ✓ src/console/reason.test.tsx > the button cannot arm on a reason nobody can see > stays disabled for empty 4ms
 ✓ src/console/reason.test.tsx > the button cannot arm on a reason nobody can see > arms for a real reason — the cure shut no lawful door 4ms
 ✓ src/console/reason.test.tsx > the button cannot arm on a reason nobody can see > arms for a real reason carrying an invisible 4ms
 ✓ src/console/Dispatch.test.tsx > §7.5 — the hold IS the ceremony, on every act of this lane > a full hold on the page row POSTS to the page's own path with an EMPTY body naming nobody 920ms
 ✓ src/console/Holds.test.tsx > §7.5 — the hold IS the ceremony, on all four acts > a full hold on "confirm the handoff" POSTS to its own path with the reason and NOBODY'S NAME 914ms
 ✓ src/console/Escalations.test.tsx > §7.5 — the hold IS the ceremony, on the last inch too > commits NOTHING on an early release 1028ms
 ✓ src/console/Quarantine.test.tsx > §7.5 — the hold IS the ceremony, on this queue row too > commits NOTHING on an early release 1034ms
 ✓ src/console/CaseRoom.test.tsx > §7.5 — the hold IS the ceremony > commits NOTHING on an early release 1029ms
 ✓ src/console/Dispatch.test.tsx > §7.5 — the hold IS the ceremony, on every act of this lane > a full hold on the assignment row POSTS to the assignment's own path — offered only to the assignee's OWN seat 918ms
 ✓ src/console/Dispatch.test.tsx > §7.5 — the hold IS the ceremony, on every act of this lane > a seat that is NOT the assignee gets the ON-BEHALF ceremony, never the plain ack — the lead clause still names whose act an ack is 13ms
 ✓ src/console/Holds.test.tsx > §7.5 — the hold IS the ceremony, on all four acts > a full hold on "discharge the obligation" POSTS to its own path with the reason and NOBODY'S NAME 911ms
 ✓ src/console/Escalations.test.tsx > §7.5 — the hold IS the ceremony, on the last inch too > a full hold POSTS a reason and NOTHING that names a resolver 909ms
 ✓ src/console/Quarantine.test.tsx > §7.5 — the hold IS the ceremony, on this queue row too > a full hold POSTS a reason and NOTHING that names an operator 909ms
 ✓ src/console/CaseRoom.test.tsx > §7.5 — the hold IS the ceremony > a full hold POSTS a reason and NOTHING that names an approver 912ms
 ✓ src/console/Dispatch.test.tsx > §7.5 — the hold IS the ceremony, on every act of this lane > the on-behalf hold arms only on a visible reason, POSTS it to its own path, and names nobody in the body 923ms
 ✓ src/console/Holds.test.tsx > §7.5 — the hold IS the ceremony, on all four acts > a full hold on "resolve the notice" POSTS to its own path with the reason and NOBODY'S NAME 919ms
 ✓ src/console/Escalations.test.tsx > §7.5 — the hold IS the ceremony, on the last inch too > never closes on Enter — pointer-hold or Space-hold only 1034ms
 ✓ src/console/Escalations.test.tsx > §7.5 — the hold IS the ceremony, on the last inch too > keeps its SAFETY DURATION and marks itself for reduced motion 9ms
 ✓ src/console/Quarantine.test.tsx > §7.5 — the hold IS the ceremony, on this queue row too > never commits on Enter — pointer-hold or Space-hold only 1031ms
 ✓ src/console/Quarantine.test.tsx > §7.5 — the hold IS the ceremony, on this queue row too > keeps its SAFETY DURATION and marks itself for reduced motion 7ms
 ✓ src/console/CaseRoom.test.tsx > §7.5 — the hold IS the ceremony > never signs on Enter — pointer-hold or Space-hold only 1030ms
 ✓ src/console/CaseRoom.test.tsx > §7.5 — the hold IS the ceremony > keeps its SAFETY DURATION and marks itself for reduced motion 10ms
Not implemented: Window's scrollTo() method
 ✓ src/console/ConsoleShell.test.tsx > §5.8 — the freeze switch, built from the drawing > commits NOTHING on an early release 3211ms
 ✓ src/console/Dispatch.test.tsx > §7.5 — the hold IS the ceremony, on every act of this lane > the REASSIGN act renders on the row, arms on all three facts, and POSTS exactly them to its own path 924ms
 ✓ src/console/Holds.test.tsx > §7.5 — the hold IS the ceremony, on all four acts > a full hold on "answer the clock" POSTS to its own path with the reason and NOBODY'S NAME 917ms
 ✓ src/console/Escalations.test.tsx > §7.5 — the hold IS the ceremony, on the last inch too > re-READS after a close — the queue is the record's answer 917ms
 ✓ src/console/Quarantine.test.tsx > §7.5 — the hold IS the ceremony, on this queue row too > re-READS after the act — the list is the record's answer 915ms
Not implemented: HTMLCanvasElement's getContext() method: without installing the canvas npm package
 ✓ src/console/CaseRoom.test.tsx > §7.5 — the hold IS the ceremony > shows the server's refusal, quietly, and stays unsigned 917ms
Not implemented: HTMLCanvasElement's getContext() method: without installing the canvas npm package
stdout | src/console/CaseRoom.test.tsx > axe — the necessary layer, never the sufficient one > finds no violation on the case-room
axe case-room: 1 rule(s) INCOMPLETE (not passes): color-contrast

 ✓ src/console/CaseRoom.test.tsx > axe — the necessary layer, never the sufficient one > finds no violation on the act panel 107ms
 ✓ src/console/CaseRoom.test.tsx > axe — the necessary layer, never the sufficient one > finds no violation on the case-room 22ms
 ✓ src/console/CaseRoom.test.tsx > D-078 — the refusal is offered only where the schema accepts it > offers the refusal on pending_approval 5ms
 ✓ src/console/CaseRoom.test.tsx > D-078 — the refusal is offered only where the schema accepts it > offers the refusal on a DRAFT — D-081, the state a beat really makes 4ms
 ✓ src/console/CaseRoom.test.tsx > D-078 — the refusal is offered only where the schema accepts it > offers NO refusal on any state the schema refuses — approved and after 15ms
 ✓ src/console/CaseRoom.test.tsx > D-078 — the refusal is offered only where the schema accepts it > offers the refusal even when the consequence CANNOT be counted 3ms
 ✓ src/console/CaseRoom.test.tsx > D-078 — refusal is signing's EQUAL (§7.5's ceremony, twice) > refuses to arm without a typed reason 4ms
 ✓ src/console/CaseRoom.test.tsx > D-078 — refusal is signing's EQUAL (§7.5's ceremony, twice) > keeps its own reason — the signature's words never become the NO's 4ms
 ✓ src/console/Dispatch.test.tsx > §7.5 — the hold IS the ceremony, on every act of this lane > the assign form refuses to arm until all three facts are typed, then POSTS exactly them 922ms
 ✓ src/console/Dispatch.test.tsx > §7.5 — the hold IS the ceremony, on every act of this lane > the ack clock MOUNTS at the ratified default and RETURNS to it after a successful assign 6ms
 ✓ src/console/Holds.test.tsx > §7.5 — the hold IS the ceremony, on all four acts > the reason travels AS TYPED — never a cleaned copy 915ms
Not implemented: HTMLCanvasElement's getContext() method: without installing the canvas npm package
Not implemented: HTMLCanvasElement's getContext() method: without installing the canvas npm package
 ✓ src/console/Quarantine.test.tsx > §7.5 — the hold IS the ceremony, on this queue row too > shows the server's refusal quietly and leaves the row STANDING 914ms
 ✓ src/console/Escalations.test.tsx > §7.5 — the hold IS the ceremony, on the last inch too > shows the server's refusal quietly and leaves the person STANDING 914ms
 ✓ src/console/Escalations.test.tsx > axe — the necessary layer, never the sufficient one > finds no violation on the act on a queue row 96ms
stdout | src/console/Escalations.test.tsx > axe — the necessary layer, never the sufficient one > finds no violation on the last-inch surface
axe escalations: 1 rule(s) INCOMPLETE (not passes): color-contrast

 ✓ src/console/Escalations.test.tsx > axe — the necessary layer, never the sufficient one > finds no violation on the last-inch surface 19ms
 ✓ src/console/Escalations.test.tsx > W-1 — a LIST detail is no sentence, never "[object Object]" > the last-inch read: a LIST detail earns the existing fallback 3ms
 ✓ src/console/Escalations.test.tsx > W-1 — a LIST detail is no sentence, never "[object Object]" > the last-inch read: a STRING detail is still the server's own words 2ms
 ✓ src/console/CaseRoom.test.tsx > D-078 — refusal is signing's EQUAL (§7.5's ceremony, twice) > commits NOTHING on an early release 1029ms
 ✓ src/console/Dispatch.test.tsx > §7.5 — the hold IS the ceremony, on every act of this lane > commits NOTHING on an early release 1035ms
 ✓ src/console/Holds.test.tsx > §7.5 — the hold IS the ceremony, on all four acts > a button with NO VISIBLE reason never arms — a ZWSP is not a reason 1033ms
 ✓ src/console/Quarantine.test.tsx > OVERFLOWED is not smoothed into success (§5.6a, one law over) > says the report went back into the QUEUE, not onto the desk 912ms
 ✓ src/console/Escalations.test.tsx > W-1 — a LIST detail is no sentence, never "[object Object]" > the close: a LIST detail earns the existing fallback 907ms
 ✓ src/console/CaseRoom.test.tsx > D-078 — refusal is signing's EQUAL (§7.5's ceremony, twice) > a full hold POSTS a reason and NOTHING that names a refuser 917ms
Not implemented: Window's scrollTo() method
 ✓ src/console/ConsoleShell.test.tsx > §5.8 — the freeze switch, built from the drawing > a full hold POSTS a reason and NOTHING that names a thrower 3021ms
Not implemented: HTMLCanvasElement's getContext() method: without installing the canvas npm package
Not implemented: HTMLCanvasElement's getContext() method: without installing the canvas npm package
 ✓ src/console/Escalations.test.tsx > W-1 — a LIST detail is no sentence, never "[object Object]" > the close: a STRING detail is still the server's own words 911ms
 ✓ src/console/Quarantine.test.tsx > OVERFLOWED is not smoothed into success (§5.6a, one law over) > says NOTHING of the kind when the report ADMITTED 914ms
 ✓ src/console/Quarantine.test.tsx > axe — the necessary layer, never the sufficient one > finds no violation on the act on a destroyed row 94ms
stdout | src/console/Quarantine.test.tsx > axe — the necessary layer, never the sufficient one > finds no violation on the dead-letter surface
axe quarantine: 1 rule(s) INCOMPLETE (not passes): color-contrast

 ✓ src/console/Dispatch.test.tsx > §7.5 — the hold IS the ceremony, on every act of this lane > never commits on Enter — pointer-hold or Space-hold only 1034ms
 ✓ src/console/Dispatch.test.tsx > §7.5 — the hold IS the ceremony, on every act of this lane > keeps its SAFETY DURATION and marks itself for reduced motion 5ms
 ✓ src/console/Quarantine.test.tsx > axe — the necessary layer, never the sufficient one > finds no violation on the dead-letter surface 18ms
 ✓ src/console/Quarantine.test.tsx > W-1 — a LIST detail is no sentence, never "[object Object]" > the dead-letter read: a LIST detail earns the existing fallback 3ms
 ✓ src/console/Quarantine.test.tsx > W-1 — a LIST detail is no sentence, never "[object Object]" > the dead-letter read: a STRING detail is still the server's own words 2ms
 ✓ src/console/CaseRoom.test.tsx > D-078 — refusal is signing's EQUAL (§7.5's ceremony, twice) > never refuses on Enter — pointer-hold or Space-hold only 1033ms
 ✓ src/console/CaseRoom.test.tsx > D-078 — refusal is signing's EQUAL (§7.5's ceremony, twice) > carries the SAME safety ring and the SAME 900ms clock 7ms
 ✓ src/console/CaseRoom.test.tsx > D-078 — refusal is signing's EQUAL (§7.5's ceremony, twice) > names the human who will refuse, on the button itself 6ms
 ✓ src/console/CaseRoom.test.tsx > D-078 — refusal is signing's EQUAL (§7.5's ceremony, twice) > offers NO refusal at all when no one is at the seat 6ms
 ✓ src/console/CaseRoom.test.tsx > D-078 — refusal is signing's EQUAL (§7.5's ceremony, twice) > CLAIMS NO DELIVERY — the record carries the reason, not the drafter 6ms
 ✓ src/console/Dispatch.test.tsx > §7.5 — the hold IS the ceremony, on every act of this lane > re-READS after an act — the lane is the record's answer 938ms
 ✓ src/console/Quarantine.test.tsx > W-1 — a LIST detail is no sentence, never "[object Object]" > the re-admission: a LIST detail earns the existing fallback 908ms
Not implemented: HTMLCanvasElement's getContext() method: without installing the canvas npm package
 ✓ src/console/CaseRoom.test.tsx > D-078 — refusal is signing's EQUAL (§7.5's ceremony, twice) > shows the server's refusal, quietly, and the notice stays 914ms
 ✓ src/console/CaseRoom.test.tsx > D-078 — refusal is signing's EQUAL (§7.5's ceremony, twice) > gives the second act its OWN ids — one label, one input 10ms
 ✓ src/console/CaseRoom.test.tsx > D-078 — refusal is signing's EQUAL (§7.5's ceremony, twice) > finds no axe violation with BOTH exits on the panel 42ms
 ✓ src/console/CaseRoom.test.tsx > §5.3 — the draft well shows the words, and composes none of them > renders the notice's own body in `.well.draftwell`, in typographic quotes 5ms
 ✓ src/console/CaseRoom.test.tsx > §5.3 — the draft well shows the words, and composes none of them > shows whatever the WIRE says — nothing in this file is the body 4ms
 ✓ src/console/CaseRoom.test.tsx > §5.3 — the draft well shows the words, and composes none of them > sits in §5.3's fixed order — kicker → title → draft well → terms 4ms
 ✓ src/console/CaseRoom.test.tsx > §5.3 — the draft well shows the words, and composes none of them > carries the operator's typed line inside the words it shows 4ms
 ✓ src/console/CaseRoom.test.tsx > §5.3 — the draft well shows the words, and composes none of them > shows the SERVER's reason, never a blank well, when there are no lawful words 4ms
 ✓ src/console/CaseRoom.test.tsx > §5.3 — the draft well shows the words, and composes none of them > FLAGGED, NOT RULED — a SIGNED notice is shown no well at all 3ms
 ✓ src/console/CaseRoom.test.tsx > W-1 — a LIST detail is no sentence, never "[object Object]" > the case read: a LIST detail earns the existing fallback 2ms
 ✓ src/console/CaseRoom.test.tsx > W-1 — a LIST detail is no sentence, never "[object Object]" > the case read: a STRING detail is still the server's own words 2ms
 ✓ src/console/Quarantine.test.tsx > W-1 — a LIST detail is no sentence, never "[object Object]" > the re-admission: a STRING detail is still the server's own words 909ms
Not implemented: HTMLCanvasElement's getContext() method: without installing the canvas npm package
 ✓ src/console/Holds.test.tsx > §7.5 — the hold IS the ceremony, on all four acts > an EARLY RELEASE commits nothing 1037ms
 ✓ src/console/Dispatch.test.tsx > §7.5 — the hold IS the ceremony, on every act of this lane > shows the server's refusal quietly and leaves the row STANDING 918ms
 ✓ src/console/Dispatch.test.tsx > axe — the necessary layer, never the sufficient one > finds no violation on the lane with every act armed 124ms
 ✓ src/console/Dispatch.test.tsx > W-1 — a LIST detail is no sentence, never "[object Object]" > the lane read: a LIST detail earns the existing fallback 3ms
 ✓ src/console/Dispatch.test.tsx > W-1 — a LIST detail is no sentence, never "[object Object]" > the lane read: a STRING detail is still the server's own words 2ms
 ✓ src/console/Holds.test.tsx > §7.5 — the hold IS the ceremony, on all four acts > ENTER never commits — only a pointer-hold or a Space-hold does 1936ms
 ✓ src/console/Holds.test.tsx > §7.5 — the hold IS the ceremony, on all four acts > the ring is EXEMPT from reduced motion — deliberation is not decoration 5ms
 ✓ src/console/CaseRoom.test.tsx > W-1 — a LIST detail is no sentence, never "[object Object]" > the signature: a LIST detail earns the existing fallback 914ms
Not implemented: HTMLCanvasElement's getContext() method: without installing the canvas npm package
 ✓ src/console/Holds.test.tsx > §7.3 — a refused act shows the SERVER's sentence and the hold STAYS > renders the refusal whole and leaves the row standing 917ms
 ✓ src/console/Holds.test.tsx > axe — the necessary layer, never the sufficient one > finds no violation on the lane with every act armed 120ms
 ✓ src/console/Holds.test.tsx > W-1 — a LIST detail is no sentence, never "[object Object]" > the holds read: a LIST detail earns the existing fallback 3ms
 ✓ src/console/Holds.test.tsx > W-1 — a LIST detail is no sentence, never "[object Object]" > the holds read: a STRING detail is still the server's own words 2ms
Not implemented: Window's scrollTo() method
Not implemented: Window's scrollTo() method
Not implemented: Window's scrollTo() method
Not implemented: Window's scrollTo() method
 ✓ src/console/ConsoleShell.test.tsx > §5.8 — the freeze switch, built from the drawing > never throws on Enter — pointer-hold or Space-hold only 3218ms
 ✓ src/console/ConsoleShell.test.tsx > §5.8 — the freeze switch, built from the drawing > spends the DRAWN 3000ms and marks itself for reduced motion 9ms
 ✓ src/console/ConsoleShell.test.tsx > §5.8 — the freeze switch, built from the drawing > names the human the SERVER will record, on the button itself 6ms
 ✓ src/console/ConsoleShell.test.tsx > §5.8 — the freeze switch, built from the drawing > offers NO ACT AT ALL when nobody is at the seat 7ms
 ✓ src/console/CaseRoom.test.tsx > W-1 — a LIST detail is no sentence, never "[object Object]" > the signature: a STRING detail is still the server's own words 918ms
 ✓ src/console/CaseRoom.test.tsx > W-1 — a LIST detail is no sentence, never "[object Object]" > the refusal: a LIST detail earns the existing fallback 919ms
 ✓ src/console/CaseRoom.test.tsx > W-1 — a LIST detail is no sentence, never "[object Object]" > the refusal: a STRING detail is still the server's own words 919ms
Not implemented: Window's scrollTo() method
 ✓ src/console/ConsoleShell.test.tsx > §5.8 — the direction is the SWITCH's, never a toggle > offers only the LIFT on a frozen campus, and NOT in the alarm register 3014ms
Not implemented: Window's scrollTo() method
Not implemented: Window's scrollTo() method
 ✓ src/console/ConsoleShell.test.tsx > §5.8 — the direction is the SWITCH's, never a toggle > offers the THROW under a PLATFORM freeze this seat does not own 3030ms
 ✓ src/console/ConsoleShell.test.tsx > §5.8 — the direction is the SWITCH's, never a toggle > wears the ALARM REGISTER on the throw and only there 15ms
Not implemented: Window's scrollTo() method
 ✓ src/console/ConsoleShell.test.tsx > §5.8 — the direction is the SWITCH's, never a toggle > flips the STANDING STRIP from the act's own answer 3020ms
Not implemented: Window's scrollTo() method
Not implemented: HTMLCanvasElement's getContext() method: without installing the canvas npm package
Not implemented: Window's scrollTo() method
 ✓ src/console/ConsoleShell.test.tsx > §5.8 — the direction is the SWITCH's, never a toggle > shows the server's refusal quietly and leaves the switch WHERE IT WAS 3022ms
 ✓ src/console/ConsoleShell.test.tsx > axe — the freeze switch > finds no violation on the throw face 56ms
Not implemented: Window's scrollTo() method
 ✓ src/console/ConsoleShell.test.tsx > W-1 — a LIST detail is no sentence, never "[object Object]" > the freeze switch: a LIST detail earns the existing fallback 3020ms
Not implemented: Window's scrollTo() method
Not implemented: Window's scrollTo() method
Not implemented: Window's scrollTo() method
 ✓ src/console/ConsoleShell.test.tsx > W-1 — a LIST detail is no sentence, never "[object Object]" > the freeze switch: a STRING detail is still the server's own words 3019ms
 ✓ src/console/ConsoleShell.test.tsx > PR-34 existing gated reads follow ordinary sign-in > escalations refreshes after the actual form resolves a seat 49ms
 ✓ src/console/ConsoleShell.test.tsx > PR-34 existing gated reads follow ordinary sign-in > quarantine refreshes after the actual form resolves a seat 29ms
Not implemented: Window's scrollTo() method
Not implemented: Window's scrollTo() method
 ✓ src/console/ConsoleShell.test.tsx > PR-34 existing gated reads follow ordinary sign-in > dispatch refreshes after the actual form resolves a seat 26ms
 ✓ src/console/ConsoleShell.test.tsx > PR-34 existing gated reads follow ordinary sign-in > holds refreshes after the actual form resolves a seat 23ms
 ✓ src/console/ConsoleShell.test.tsx > PR-34 existing gated reads follow ordinary sign-in > ledger refreshes after the actual form resolves a seat 26ms
 ✓ src/console/ConsoleShell.test.tsx > PR-34 gated read context lifetime > escalations clears resolved facts across loading, out and error; return refreshes 10ms
 ✓ src/console/ConsoleShell.test.tsx > PR-34 gated read context lifetime > quarantine clears resolved facts across loading, out and error; return refreshes 7ms
 ✓ src/console/ConsoleShell.test.tsx > PR-34 gated read context lifetime > dispatch clears resolved facts across loading, out and error; return refreshes 11ms
 ✓ src/console/ConsoleShell.test.tsx > PR-34 gated read context lifetime > holds clears resolved facts across loading, out and error; return refreshes 9ms
 ✓ src/console/ConsoleShell.test.tsx > PR-34 gated read context lifetime > ledger clears resolved facts across loading, out and error; return refreshes 10ms
Not implemented: Window's scrollTo() method
 ✓ src/console/ConsoleShell.test.tsx > PR-34 gated read context lifetime > escalations ignores an old success after the next seat is refused 3ms
 ✓ src/console/ConsoleShell.test.tsx > PR-34 gated read context lifetime > quarantine ignores an old success after the next seat is refused 2ms
 ✓ src/console/ConsoleShell.test.tsx > PR-34 gated read context lifetime > dispatch ignores an old success after the next seat is refused 2ms
 ✓ src/console/ConsoleShell.test.tsx > PR-34 gated read context lifetime > holds ignores an old success after the next seat is refused 2ms
 ✓ src/console/ConsoleShell.test.tsx > PR-34 gated read context lifetime > ledger ignores an old success after the next seat is refused 2ms
 ✓ src/console/ConsoleShell.test.tsx > PR-34 gated read context lifetime > escalations ignores an old rejection after the next seat succeeds 2ms
 ✓ src/console/ConsoleShell.test.tsx > PR-34 gated read context lifetime > quarantine ignores an old rejection after the next seat succeeds 2ms
 ✓ src/console/ConsoleShell.test.tsx > PR-34 gated read context lifetime > dispatch ignores an old rejection after the next seat succeeds 3ms
 ✓ src/console/ConsoleShell.test.tsx > PR-34 gated read context lifetime > holds ignores an old rejection after the next seat succeeds 2ms
 ✓ src/console/ConsoleShell.test.tsx > PR-34 gated read context lifetime > ledger ignores an old rejection after the next seat succeeds 2ms
 ✓ src/console/ConsoleShell.test.tsx > PR-34 gated read context lifetime > escalations clears settled facts before a different identity read resolves 2ms
 ✓ src/console/ConsoleShell.test.tsx > PR-34 gated read context lifetime > quarantine clears settled facts before a different identity read resolves 2ms
 ✓ src/console/ConsoleShell.test.tsx > PR-34 gated read context lifetime > dispatch clears settled facts before a different identity read resolves 3ms
 ✓ src/console/ConsoleShell.test.tsx > PR-34 gated read context lifetime > holds clears settled facts before a different identity read resolves 2ms
 ✓ src/console/ConsoleShell.test.tsx > PR-34 gated read context lifetime > ledger clears settled facts before a different identity read resolves 1ms
 ✓ src/console/ConsoleShell.test.tsx > PR-34 gated read context lifetime > ignores a pending prior read in loading, then rereads the same identity 3ms
 ✓ src/console/ConsoleShell.test.tsx > PR-34 gated read context lifetime > ignores a pending prior read in out, then rereads the same identity 3ms
 ✓ src/console/ConsoleShell.test.tsx > PR-34 gated read context lifetime > ignores a pending prior read in error, then rereads the same identity 1ms
 ✓ src/console/ConsoleShell.test.tsx > PR-34 gated read context lifetime > holds clears the previous card and discards its delayed reply 4ms
 ✓ src/console/ConsoleShell.test.tsx > PR-34 gated read context lifetime > ledger clears the previous card and discards its delayed reply 2ms
 ✓ src/console/ConsoleShell.test.tsx > PR-34 gated read context lifetime > preserves a dispatch draft and its DOM node across equivalent identity objects 4ms
 ✓ src/console/ConsoleShell.test.tsx > PR-34 gated read context lifetime > keeps open reads available while the shell seat is unresolved 9ms

 Test Files  10 passed (10)
      Tests  313 passed (313)
   Start at  08:03:07
   Duration  30.04s (transform 1.46s, setup 0ms, import 4.20s, tests 75.35s, environment 9.21s)


```

### Complete standalone output: Final build

Preserved raw output from `/private/tmp/console-session-standalone-build-4644.log`.

```text

> libration-member-web@0.1.0 build
> tsc -b && vite build

vite v8.2.0 building client environment for production...
[2K
transforming...✓ 116 modules transformed.
rendering chunks...
computing gzip size...
dist/index.html                   0.42 kB │ gzip:   0.29 kB
dist/assets/index-rEseP39a.css   15.28 kB │ gzip:   3.86 kB
dist/assets/index-Cv0aJdMy.js   338.33 kB │ gzip: 100.38 kB

✓ built in 100ms

```

### Complete standalone output: Final static guards including panel sentences

Preserved raw output from `/private/tmp/console-session-standalone-static-4644.log`.

```text
........................................................
----------------------------------------------------------------------
Ran 56 tests in 0.565s

OK

```

### Complete standalone output: Final map

Preserved raw output from `/private/tmp/console-session-standalone-map-4644.log`.

```text
archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration

```

### Complete standalone output: Final all-five

Preserved raw output from `/private/tmp/console-session-standalone-allfive-4644.log`.

```text
check_landing: base ac26388c7d81  head HEAD  2 commit(s)  2 path(s)
• sealed set: ✓ none of the 12 sealed paths touched, no never-open lane touched
• append-only: ✓ 2 path(s) checked; 2 standing, 0 declared by this landing's landing-append-only trailer
  · fix_plan.md untouched
  · session/HANDOFF_LOG.md untouched
• trailers: ✓ 2 commit(s), parsed by `git interpret-trailers --parse`
  · b2abf8b declares: unattended · rulings 89 99 100 110 · exchange/RULINGS_2026-09-25.md · 
  · d4b43a0 declares: unattended · rulings 89 99 100 110 · exchange/RULINGS_2026-09-25.md · 
• digests: ✓ 0 claim(s) added, 0 checkable against the tree
• person-data: ✓ clean over 270 added line(s) in 2 file(s) (packages/spine/pii.py; exemptions: 1 row(s) from packages/spine/tests/test_fictional_register.py)

check_landing: ✓ all five checks clean

```


### Standalone command disclosure

The static raw log above does not itself echo its invocation. The exact command was `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest packages.spine.tests.test_console_lexicon packages.spine.tests.test_console_design packages.spine.tests.test_readability_floor packages.spine.tests.test_console_panel_sentences`, executed with W3 as the tool's working directory. Map was `PYTHONDONTWRITEBYTECODE=1 python3 tools/archmap.py --check`; all-five was `PYTHONDONTWRITEBYTECODE=1 python3 evals/check_landing.py --base ac26388c7d8173a6d0942dbbfb351a58ace913b3 --head HEAD`, both with the same working directory. No shell `cd` was used. Full web/build used absolute `npm --prefix '~/.codex/worktrees/records-part14/Libration AI Platform/web' test` and `run build`. Fresh red added `-- src/console/ConsoleShell.test.tsx -t 'PR-34'` to that test invocation. Their complete redirected output files are embedded above.
