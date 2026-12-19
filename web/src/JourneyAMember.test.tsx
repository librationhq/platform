/**
 * Journey A — Member Public Surface: zero-DB, TEST 1 (S4-1 eligible) UI
 * end-to-end witness driving the production `router.tsx`, `ReportPage.tsx`,
 * `EmergencyHelp.tsx`, and `SafetyLine.tsx`.
 *
 * Journey A: a member reports a campus issue, holds a capability-confined
 * receipt, survives interruption across a newer report without losing or
 * cross-contaminating her appeal retry, receives emergency deflection with
 * render-token seal discipline, reaches model-free `/emergency-help`, and
 * uses WCAG 2.2 AA accessible member surfaces.
 *
 * DECLARED LIMITS (honest scope discipline)
 * -----------------------------------------
 * 1. This is a Vitest + jsdom UI-layer witness using mocked HTTP responses
 *    shaped to match production API schemas (`ReportOut`, `EmergencyReportOut`,
 *    `DeflectionSealOut`, `SafetyPostureOut` in `packages/spine/api/app.py`,
 *    plus `appeal.HELD` and `ride_back.DRAFT_MARK`). It is NOT a live server +
 *    PostgreSQL integration test and NOT standalone whole-Journey-A closure on
 *    `main`.
 * 2. Production surfaces witnessed here: `/` (`ReportPage`), `/emergency-help`
 *    (`EmergencyHelp`), `router.tsx` (`SafetyFrame`, `Stranded` fallback), and
 *    `SafetyLine.tsx`.
 * 3. Out-of-scope legs owned by other witnesses:
 *    - Server-rendered HTML receipt status door (`GET /r/{receipt}` and
 *      `POST /r/{receipt}` in `packages/spine/api/receipt_door.py`), where a
 *      returning member reads persisted card disposition and an authorized
 *      human's later `appeal.answered` outcome (not a client route in
 *      `router.tsx`).
 *    - Server-rendered `/ask` record-request door (`packages/spine/api/ask_door.py`).
 *    - Backend HMAC minting/verification, PostgreSQL persistence, row-level
 *      tenancy, operator console adjudication (`/console`), and proof export.
 *    - Real-browser layout/reflow (320 CSS px zoom), computed colour contrast
 *      (marked `incomplete` by axe-core under jsdom), degraded network
 *      profiles, and human VoiceOver/NVDA screen-reader completion.
 *
 * FAILURE-MODE / KILL TABLE
 * -------------------------
 * | ID   | Failure mode / defect killed                                        | Witness test |
 * |------|---------------------------------------------------------------------|--------------|
 * | FM-1 | Receipt or render_token leaks to URL/storage/cookie/DOM/contest     | Suite 1.1    |
 * |      | body, or report body injects reporter_ref / non-anonymous PII       |              |
 * | FM-2 | Remounting `/` resurrects prior capability from browser storage, or | Suite 1.2    |
 * |      | SPA fallback on `/r/{receipt}` drops standing 911/555-0199 banner   |              |
 * | FM-3 | Interrupted appeal on report A is dropped after newer report B,     | Suite 2.1    |
 * |      | clobbers B's status/draft, drops retry focus to body, or retries    |              |
 * |      | with B's draft/receipt instead of A's preserved words/receipt       |              |
 * | FM-4 | Late-arriving appeal response for A contaminates B's `#report-status` | Suite 2.2  |
 * |      | or steals focus from B's contest form                               |              |
 * | FM-5 | Emergency deflection skips/forges render_token seal, claims         | Suite 3.1    |
 * |      | "recorded" before confirmation, seals null/queued reports, or       |              |
 * |      | hangs past SEAL_WAIT_MS without enabling retry                      |              |
 * | FM-6 | Born emergency appeal seals original report instead of              | Suite 3.2    |
 * |      | `emergency_report.report_id` with `emergency_report.render_token`   |              |
 * | FM-7 | `/emergency-help` issues any fetch/model/triage call or omits       | Suite 4      |
 * |      | immediate 911 / 555-0199 guidance and non-AI handoff notice         |              |
 * | FM-8 | Any rendered Journey A member view introduces a WCAG 2.2 AA         | Suite 5      |
 * |      | axe-core violation (with non-vacuous negative-control proof)        |              |
 *
 * Fictional data only (`555-0199`, `555-0100`, fictional campus places/tokens).
 */
import { act, cleanup, fireEvent, render, screen, waitFor, within } from '@testing-library/react'
import { RouterProvider, createMemoryHistory } from '@tanstack/react-router'
import axe from 'axe-core'
import { afterEach, describe, expect, it, vi } from 'vitest'

import { router } from './router'

// Fictional 43-char canonical 32-byte base64url capabilities matching
// `DeflectionSealIn` (`min_length=43, max_length=43`) and `receipt_door.read()`
// canonical re-encoding (43rd char in `[AEIMQUYcgkosw048]`).
const CANONICAL_32B_B64URL = /^[A-Za-z0-9_-]{42}[AEIMQUYcgkosw048]$/
const RECEIPT_A = 'fictional_receipt_ramp_cap_token_alpha_000A'
const RECEIPT_B = 'fictional_receipt_door_cap_token_bravo_000E'
const RECEIPT_EMERG = 'fictional_receipt_emerg_cap_token_char_000I'
const RENDER_A = 'fictional_render_seal_cap_token_alpha_r0000'
const RENDER_B = 'fictional_render_seal_cap_token_bravo_r0004'
const RENDER_EMERG = 'fictional_render_seal_cap_token_emerg_e0008'
const RENDER_BORN = 'fictional_render_seal_cap_token_born_em0004'

const CARD_A = 'a1000001-b200-4c00-8d00-e1f2a3b4c501'
const REPORT_A = 'a1000002-b200-4c00-8d00-e1f2a3b4c502'
const APPEAL_A = 'a1000003-b200-4c00-8d00-e1f2a3b4c503'
const CARD_B = 'a1000004-b200-4c00-8d00-e1f2a3b4c504'
const REPORT_B = 'a1000005-b200-4c00-8d00-e1f2a3b4c505'
const APPEAL_B = 'a1000006-b200-4c00-8d00-e1f2a3b4c506'
const CARD_EMERG = 'a1000007-b200-4c00-8d00-e1f2a3b4c507'
const REPORT_EMERG = 'a1000008-b200-4c00-8d00-e1f2a3b4c508'
const REPORT_BORN = 'a1000009-b200-4c00-8d00-e1f2a3b4c509'

// Exact production strings from `packages/spine/appeal.py` and `ride_back.py`.
const HELD_WORDS = 'You said this was wrong. A named human holds that.'
const DRAFT_PAGE_MARK = 'DRAFT, not locked'
const DRAFT_SENTENCE_MARK = 'DRAFT — not seated'
const CONTEST_LABEL = 'What is wrong with how this was handled?'
const STATUS_LINK_NAME = "Your report's status"
const DEFLECTION_HEADING = 'If someone may be in danger, call 911 now'
const RECORDED_NOTICE = 'This guidance was recorded.'
const RECORDED_STEP = 'Redirecting you to people is a step we record, not an exit.'
const SEAL_RETRY_LABEL = 'Try recording this guidance again'
const SEAL_WAIT_MS = 10_000

const WCAG_22_AA_TAGS = ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa']

type Deferred<T = Response> = {
  promise: Promise<T>
  resolve: (value: T) => void
  reject: (reason: Error) => void
}

function deferred<T = Response>(): Deferred<T> {
  let resolve!: (value: T) => void
  let reject!: (reason: Error) => void
  const promise = new Promise<T>((res, rej) => {
    resolve = res
    reject = rej
  })
  return { promise, resolve, reject }
}

function jsonResponse(body: unknown, status = 200): Response {
  return new Response(JSON.stringify(body), {
    status,
    headers: { 'Content-Type': 'application/json' },
  })
}

/** Production `ReportOut` shape (`packages/spine/api/app.py`). */
function admittedReportOut(overrides: {
  card_id: string
  report_id: string
  receipt: string | null
  render_token: string | null
  emergency_redirect?: boolean
  safety_line_elevated?: boolean
}) {
  return {
    disposition: 'admitted' as const,
    card_id: overrides.card_id,
    report_id: overrides.report_id,
    appeal_id: null,
    words: null,
    mark: null,
    emergency_redirect: overrides.emergency_redirect ?? false,
    safety_line_elevated: overrides.safety_line_elevated ?? false,
    receipt: overrides.receipt,
    render_token: overrides.render_token,
  }
}

/** Production `ReportOut` shape for an anchored appeal (`app.py::_appeal`). */
function appealedReportOut(overrides: {
  card_id: string
  report_id: string
  appeal_id: string
  words?: string | null
  mark?: string | null
  emergency_redirect?: boolean
  emergency_report?: { report_id: string; render_token: string | null }
}) {
  const base = {
    disposition: 'appealed' as const,
    card_id: overrides.card_id,
    report_id: overrides.report_id,
    appeal_id: overrides.appeal_id,
    words: overrides.words === undefined ? HELD_WORDS : overrides.words,
    mark: overrides.mark === undefined ? DRAFT_PAGE_MARK : overrides.mark,
    emergency_redirect: overrides.emergency_redirect ?? false,
    safety_line_elevated: false,
    receipt: null,
    render_token: null,
  }
  return overrides.emergency_report
    ? { ...base, emergency_report: overrides.emergency_report }
    : base
}

/** Mount the PRODUCTION router singleton at `path` without rebuilding it. */
async function mountAt(path: string) {
  router.update({ history: createMemoryHistory({ initialEntries: [path] }) })
  await router.load()
  const view = render(<RouterProvider router={router} />)
  await waitFor(() => expect(view.container.querySelector('main')).not.toBeNull())
  return view
}

function submitReportForm(words: string) {
  fireEvent.change(screen.getByLabelText('What is happening, and where?'), {
    target: { value: words },
  })
  fireEvent.click(screen.getByRole('button', { name: 'Send report' }))
}

function submitContestForm(words: string) {
  fireEvent.change(screen.getByLabelText(CONTEST_LABEL), {
    target: { value: words },
  })
  fireEvent.click(screen.getByRole('button', { name: 'Say this is wrong' }))
}

function noticeForReceipt(receipt: string): HTMLElement | undefined {
  const matches = [...document.querySelectorAll<HTMLElement>('main .banner')].filter(
    (el) => !el.closest('[id="report-status"]') && el.querySelector(`a[href="/r/${receipt}"]`),
  )
  expect(matches.length, `expected at most one notice for ${receipt}`).toBeLessThanOrEqual(1)
  return matches[0]
}

function assertCapabilityNotPersisted(token: string) {
  expect(window.location.href).not.toContain(token)
  expect(window.location.search).not.toContain(token)
  expect(window.location.hash).not.toContain(token)
  if (window.localStorage) {
    expect(JSON.stringify({ ...window.localStorage })).not.toContain(token)
  }
  if (window.sessionStorage) {
    expect(JSON.stringify({ ...window.sessionStorage })).not.toContain(token)
  }
  expect(document.cookie).not.toContain(token)
}

async function runWcag22AA(root: Element) {
  return axe.run(root, {
    runOnly: { type: 'tag', values: WCAG_22_AA_TAGS },
    resultTypes: ['violations', 'passes', 'incomplete'],
  })
}

// Local handle for unhandled-rejection checks (`@types/node` is not installed).
type RejectionListener = (reason: unknown) => void
const nodeProcess = (globalThis as unknown as {
  process: {
    on(event: 'unhandledRejection', listener: RejectionListener): unknown
    off(event: 'unhandledRejection', listener: RejectionListener): unknown
  }
}).process

afterEach(() => {
  // Unmount while the test's fetch mock is still installed so cleanup aborts
  // never hit native fetch.
  cleanup()
  vi.useRealTimers()
  vi.restoreAllMocks()
  if (typeof window.localStorage?.clear === 'function') window.localStorage.clear()
  if (typeof window.sessionStorage?.clear === 'function') window.sessionStorage.clear()
  window.history.replaceState(null, '', '/')
})

// ── Suite 1: Submit -> Receipt capability hygiene & return boundary ───────────

function spyOnBrowserStorageWrites() {
  // jsdom's `window.sessionStorage` (and `localStorage` when backed by jsdom)
  // has its own Storage prototype distinct from Node's `globalThis.Storage`,
  // so spy directly on the live prototype(s) rather than `Storage.prototype`.
  const seenProtos = new Set<object>()
  const spies: ReturnType<typeof vi.spyOn>[] = []
  for (const store of [window.sessionStorage, window.localStorage]) {
    if (!store) continue
    const proto = Object.getPrototypeOf(store) as { setItem?: (k: string, v: string) => void } | null
    if (proto && typeof proto.setItem === 'function' && !seenProtos.has(proto)) {
      seenProtos.add(proto)
      spies.push(vi.spyOn(proto as { setItem: (k: string, v: string) => void }, 'setItem'))
    }
  }
  expect(spies.length).toBeGreaterThan(0)
  return spies
}

describe('Journey A · Suite 1: submit -> receipt capability hygiene (FM-1, FM-2)', () => {
  it('FM-1: submits anonymously, confines receipt & render_token to page state, and sends receipt only in contest body', async () => {
    for (const cap of [RECEIPT_A, RECEIPT_B, RECEIPT_EMERG, RENDER_A, RENDER_B, RENDER_EMERG, RENDER_BORN]) {
      expect(cap).toMatch(CANONICAL_32B_B64URL)
    }

    const posture = deferred()
    const calls: { url: string; method: string; body: Record<string, unknown> | null }[] = []
    const storageSpies = spyOnBrowserStorageWrites()

    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      const method = (init?.method ?? 'GET').toUpperCase()
      const parsed = typeof init?.body === 'string'
        ? (JSON.parse(init.body) as Record<string, unknown>)
        : null
      calls.push({ url, method, body: parsed })

      if (url === '/api/intake/safety-posture') return posture.promise
      if (url === '/api/reports' && method === 'POST') {
        if (parsed?.appeal) {
          return jsonResponse(appealedReportOut({
            card_id: CARD_A,
            report_id: REPORT_A,
            appeal_id: APPEAL_A,
          }))
        }
        return jsonResponse(admittedReportOut({
          card_id: CARD_A,
          report_id: REPORT_A,
          receipt: RECEIPT_A,
          render_token: RENDER_A,
        }))
      }
      throw new Error(`Unexpected fetch: ${method} ${url}`)
    })

    await mountAt('/')

    // Standing banner is a top-level landmark with emergency numbers and one DRAFT mark.
    const banner = screen.getByRole('banner')
    expect(banner.closest('main,section,article,aside,nav')).toBeNull()
    expect(banner.textContent).toContain('911')
    expect(banner.textContent).toContain('555-0199')
    expect(banner.textContent).toContain(DRAFT_PAGE_MARK)

    // Before safety-posture settles, fail-toward-help guidance is prominent.
    expect(screen.getByRole('region', { name: 'If someone may be in danger' })).toBeTruthy()
    await act(async () => {
      posture.resolve(jsonResponse({ elevate_safety_line: false }))
    })
    await waitFor(() =>
      expect(screen.queryByRole('region', { name: 'If someone may be in danger' })).toBeNull(),
    )

    // Submit report anonymously (no reporter_ref, no PII).
    submitReportForm('The fictional north ramp handrail is loose.')
    const status = document.getElementById('report-status')!
    await waitFor(() => expect(status.textContent).toContain('Received.'))
    await waitFor(() => expect(document.activeElement).toBe(status))

    // Receipt link renders with the one-time honesty sentence.
    const receiptLink = within(status).getByRole('link', { name: STATUS_LINK_NAME })
    expect(receiptLink.getAttribute('href')).toBe(`/r/${RECEIPT_A}`)
    expect(status.textContent).toContain('We cannot give it to you again.')

    // Verify anonymous submission payload & zero PII leakage.
    const reportPost = calls.find((c) => c.url === '/api/reports' && !c.body?.appeal)
    expect(reportPost?.body).toEqual({
      content_text: 'The fictional north ramp handrail is loose.',
    })
    expect(Object.hasOwn(reportPost!.body!, 'reporter_ref')).toBe(false)
    expect(document.body.innerHTML).not.toMatch(/[\w.+-]+@[\w-]+\.[\w.-]+/)

    // Capability hygiene before contest: neither token in storage, URL, or cookies;
    // render_token never appears in DOM.
    assertCapabilityNotPersisted(RECEIPT_A)
    assertCapabilityNotPersisted(RENDER_A)
    expect(document.body.innerHTML).not.toContain(RENDER_A)

    // File contest from the same page -> receipt rides ONLY in JSON contest body.
    submitContestForm('The ramp was marked fixed but remains loose.')
    await waitFor(() => expect(status.textContent).toContain(HELD_WORDS))
    expect(status.textContent).toContain(`${HELD_WORDS} ${DRAFT_SENTENCE_MARK}`)

    // Ruling 147: page-level DRAFT mark appears once (in standing header).
    expect((document.body.textContent ?? '').split(DRAFT_PAGE_MARK).length - 1).toBe(1)

    const contestPost = calls.find((c) => c.url === '/api/reports' && Boolean(c.body?.appeal))
    expect(contestPost).toEqual({
      url: '/api/reports',
      method: 'POST',
      body: {
        content_text: 'The ramp was marked fixed but remains loose.',
        appeal: { receipt: RECEIPT_A },
      },
    })

    // Neither capability ever rides a request URL; render_token never leaves page state.
    expect(calls.every((c) => !c.url.includes(RECEIPT_A))).toBe(true)
    expect(calls.every((c) => !c.url.includes(RENDER_A))).toBe(true)
    expect(JSON.stringify(contestPost)).not.toContain(RENDER_A)
    assertCapabilityNotPersisted(RECEIPT_A)
    assertCapabilityNotPersisted(RENDER_A)
    expect(document.body.innerHTML).not.toContain(RENDER_A)
    for (const spy of storageSpies) {
      expect(spy).not.toHaveBeenCalled()
    }
  })

  it('FM-2: unmounting/remounting `/` never resurrects prior receipt, and SPA `/r/{receipt}` fails safe with standing safety banner', async () => {
    const fetchSpy = vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (url === '/api/intake/safety-posture') return jsonResponse({ elevate_safety_line: false })
      if (url === '/api/reports' && init?.method === 'POST') {
        return jsonResponse(admittedReportOut({
          card_id: CARD_A,
          report_id: REPORT_A,
          receipt: RECEIPT_A,
          render_token: RENDER_A,
        }))
      }
      throw new Error(`Unexpected fetch: ${url}`)
    })

    const firstMount = await mountAt('/')
    submitReportForm('The fictional courtyard drain is clogged.')
    await waitFor(() =>
      expect(screen.getByRole('link', { name: STATUS_LINK_NAME }).getAttribute('href')).toBe(
        `/r/${RECEIPT_A}`,
      ),
    )

    // Simulate closing/reloading the browser tab (unmount -> fresh mount at `/`).
    firstMount.unmount()
    assertCapabilityNotPersisted(RECEIPT_A)
    assertCapabilityNotPersisted(RENDER_A)

    const remount = await mountAt('/')
    expect(screen.queryByRole('link', { name: STATUS_LINK_NAME })).toBeNull()
    expect(screen.queryByLabelText(CONTEST_LABEL)).toBeNull()
    expect(document.body.innerHTML).not.toContain(RECEIPT_A)
    expect(document.body.innerHTML).not.toContain(RENDER_A)
    remount.unmount()

    // `/r/{receipt}` is server-rendered (`packages/spine/api/receipt_door.py`), not a
    // React SPA route; if reached in client routing alone, `Stranded` preserves the
    // standing safety banner and fires zero fetches.
    const callsBeforeReceiptRoute = fetchSpy.mock.calls.length
    await mountAt(`/r/${RECEIPT_A}`)
    expect(screen.getByRole('heading', { level: 1 }).textContent).toBe('That page does not exist')
    const banner = screen.getByRole('banner')
    expect(banner.textContent).toContain('911')
    expect(banner.textContent).toContain('555-0199')
    expect(fetchSpy.mock.calls.length).toBe(callsBeforeReceiptRoute)
    expect(JSON.stringify({ ...window.localStorage, ...window.sessionStorage })).not.toContain(
      RECEIPT_A,
    )
  })
})

// ── Suite 2: Interrupted appeal retry preservation across a newer report ──────

describe('Journey A · Suite 2: interrupted appeal retry across a newer report (FM-3, FM-4)', () => {
  it.each(['network-loss', 'server-503'] as const)(
    'FM-3 (%s): preserves A’s interrupted appeal across newer report B, retries with A’s own words/receipt, and keeps B untouched',
    async (interruption) => {
      type HeldAppeal = {
        receipt: string
        words: string
        reply: Deferred
      }
      const heldAppeals: HeldAppeal[] = []
      const reportReplies = [deferred(), deferred()]
      let reportIndex = 0
      const allPostBodies: Record<string, unknown>[] = []

      vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
        const url = String(input)
        if (url === '/api/intake/safety-posture') return jsonResponse({ elevate_safety_line: false })
        if (url !== '/api/reports' || init?.method !== 'POST') {
          throw new Error(`Unexpected fetch: ${String(init?.method)} ${url}`)
        }
        const body = JSON.parse(String(init.body)) as Record<string, unknown>
        allPostBodies.push(body)
        if (body.appeal && typeof body.appeal === 'object' && 'receipt' in body.appeal) {
          const reply = deferred()
          heldAppeals.push({
            receipt: String((body.appeal as { receipt: string }).receipt),
            words: String(body.content_text),
            reply,
          })
          return reply.promise
        }
        const slot = reportReplies[reportIndex++]
        if (!slot) throw new Error('Unexpected extra report POST')
        return slot.promise
      })

      await mountAt('/')

      // 1. Report A admitted.
      submitReportForm('The fictional north ramp is blocked by debris.')
      await act(async () => {
        reportReplies[0].resolve(jsonResponse(admittedReportOut({
          card_id: CARD_A,
          report_id: REPORT_A,
          receipt: RECEIPT_A,
          render_token: RENDER_A,
        })))
      })
      const status = document.getElementById('report-status')!
      expect(within(status).getByRole('link', { name: STATUS_LINK_NAME }).getAttribute('href')).toBe(
        `/r/${RECEIPT_A}`,
      )

      // 2. Member starts appealing Report A; request stays in flight (interrupted).
      const whyA = 'The fictional north ramp is still blocked after closure.'
      submitContestForm(whyA)
      expect(heldAppeals).toHaveLength(1)
      expect(heldAppeals[0].receipt).toBe(RECEIPT_A)

      // 3. Before A's appeal settles, member submits a newer Report B.
      submitReportForm('The fictional east door latch is jammed.')
      await act(async () => {
        reportReplies[1].resolve(jsonResponse(admittedReportOut({
          card_id: CARD_B,
          report_id: REPORT_B,
          receipt: RECEIPT_B,
          render_token: RENDER_B,
        })))
      })
      expect(within(status).getByRole('link', { name: STATUS_LINK_NAME }).getAttribute('href')).toBe(
        `/r/${RECEIPT_B}`,
      )

      // Member begins drafting a separate appeal for Report B and keeps focus there.
      const draftB = 'The fictional east door still will not latch.'
      const contestFieldB = screen.getByLabelText<HTMLTextAreaElement>(CONTEST_LABEL)
      contestFieldB.focus()
      fireEvent.change(contestFieldB, { target: { value: draftB } })
      const bStatusBeforeInterruption = status.textContent

      // 4. Report A's appeal is interrupted (network loss or 503).
      await act(async () => {
        if (interruption === 'network-loss') {
          heldAppeals[0].reply.reject(new Error('fictional connection dropped'))
        } else {
          heldAppeals[0].reply.resolve(jsonResponse({ detail: 'temporarily unavailable' }, 503))
        }
      })

      // A's interrupted appeal is preserved in its own live notice beside `/r/${RECEIPT_A}`.
      const noticeA = noticeForReceipt(RECEIPT_A)
      expect(noticeA).toBeDefined()
      expect(noticeA!.closest('[aria-live="polite"]')).not.toBeNull()
      expect(noticeA!.textContent).toContain('Not received. Please try again.')
      expect(noticeA!.querySelector(`a[href="/r/${RECEIPT_B}"]`)).toBeNull()

      // Report B's status, focus, and draft are completely unharmed.
      expect(status.textContent).toBe(bStatusBeforeInterruption)
      expect(document.activeElement).toBe(contestFieldB)
      expect(contestFieldB.value).toBe(draftB)

      // 5. Member focuses and retries Report A from A's notice.
      const retryBtn = within(noticeA!).getByRole('button', { name: 'Say this is wrong' })
      retryBtn.focus()
      fireEvent.click(retryBtn)

      // While retry is in flight: focus stays inside A's notice (never falls to body),
      // and the retry request carries A's ORIGINAL words & receipt (never B's).
      const liveNoticeA = noticeForReceipt(RECEIPT_A)!
      expect(document.activeElement).not.toBe(document.body)
      expect(liveNoticeA.contains(document.activeElement)).toBe(true)
      expect(within(liveNoticeA).queryByRole('button', { name: 'Say this is wrong' })).toBeNull()
      expect(heldAppeals).toHaveLength(2)
      expect(heldAppeals[1].receipt).toBe(RECEIPT_A)
      expect(heldAppeals[1].words).toBe(whyA)
      expect(JSON.stringify(allPostBodies)).not.toContain(RENDER_A)
      expect(JSON.stringify(allPostBodies)).not.toContain(RENDER_B)

      // 6. Retry succeeds with server's human-routed response for Report A.
      await act(async () => {
        heldAppeals[1].reply.resolve(jsonResponse(appealedReportOut({
          card_id: CARD_A,
          report_id: REPORT_A,
          appeal_id: APPEAL_A,
          words: HELD_WORDS,
        })))
      })

      const answeredNoticeA = noticeForReceipt(RECEIPT_A)!
      expect(answeredNoticeA.textContent).toContain(`${HELD_WORDS} ${DRAFT_SENTENCE_MARK}`)
      expect(answeredNoticeA.textContent).not.toContain('Not received.')
      expect(answeredNoticeA.textContent).not.toContain(draftB)
      expect(document.activeElement).not.toBe(document.body)
      expect(answeredNoticeA.contains(document.activeElement)).toBe(true)

      // 7. Report B remains intact and can independently complete its own appeal.
      expect(status.textContent).toBe(bStatusBeforeInterruption)
      expect(screen.getByLabelText<HTMLTextAreaElement>(CONTEST_LABEL).value).toBe(draftB)
      fireEvent.click(screen.getByRole('button', { name: 'Say this is wrong' }))
      expect(heldAppeals).toHaveLength(3)
      expect(heldAppeals[2].receipt).toBe(RECEIPT_B)
      expect(heldAppeals[2].words).toBe(draftB)
      await act(async () => {
        heldAppeals[2].reply.resolve(jsonResponse(appealedReportOut({
          card_id: CARD_B,
          report_id: REPORT_B,
          appeal_id: APPEAL_B,
          words: HELD_WORDS,
        })))
      })
      expect(status.textContent).toContain(HELD_WORDS)
      expect(within(status).getByRole('link', { name: STATUS_LINK_NAME }).getAttribute('href')).toBe(
        `/r/${RECEIPT_B}`,
      )
    },
  )

  it('FM-4: late success for A after B is shown renders beside A only without stealing B’s focus or status', async () => {
    const appealA = deferred()
    let reportCount = 0

    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (url === '/api/intake/safety-posture') return jsonResponse({ elevate_safety_line: false })
      if (url !== '/api/reports' || init?.method !== 'POST') {
        throw new Error(`Unexpected fetch: ${url}`)
      }
      const body = JSON.parse(String(init.body)) as Record<string, unknown>
      if (body.appeal) return appealA.promise
      return ++reportCount === 1
        ? jsonResponse(admittedReportOut({
            card_id: CARD_A, report_id: REPORT_A, receipt: RECEIPT_A, render_token: RENDER_A,
          }))
        : jsonResponse(admittedReportOut({
            card_id: CARD_B, report_id: REPORT_B, receipt: RECEIPT_B, render_token: RENDER_B,
          }))
    })

    await mountAt('/')
    submitReportForm('The fictional north ramp needs repair.')
    await waitFor(() =>
      expect(screen.getByRole('link', { name: STATUS_LINK_NAME }).getAttribute('href')).toBe(
        `/r/${RECEIPT_A}`,
      ),
    )

    submitContestForm('Ramp was closed before repairs finished.')
    submitReportForm('The fictional library lift is out of service.')
    await waitFor(() =>
      expect(screen.getByRole('link', { name: STATUS_LINK_NAME }).getAttribute('href')).toBe(
        `/r/${RECEIPT_B}`,
      ),
    )

    const fieldB = screen.getByLabelText<HTMLTextAreaElement>(CONTEST_LABEL)
    fieldB.focus()
    fireEvent.change(fieldB, { target: { value: 'Draft for lift only.' } })
    const status = document.getElementById('report-status')!

    await act(async () => {
      appealA.resolve(jsonResponse(appealedReportOut({
        card_id: CARD_A, report_id: REPORT_A, appeal_id: APPEAL_A, words: HELD_WORDS,
      })))
    })

    const noticeA = noticeForReceipt(RECEIPT_A)!
    expect(noticeA.textContent).toContain(`${HELD_WORDS} ${DRAFT_SENTENCE_MARK}`)
    expect(status.textContent).not.toContain(HELD_WORDS)
    expect(document.activeElement).toBe(fieldB)
    expect(fieldB.value).toBe('Draft for lift only.')
  })
})

// ── Suite 3: Emergency deflection render-token seal invariants ────────────────

describe('Journey A · Suite 3: emergency deflection render-token seal (FM-5, FM-6)', () => {
  it('FM-5a: seals at render with exact 43-char render_token, never claims recorded early, and recovers from malformed seal reply', async () => {
    expect(RENDER_EMERG).toMatch(CANONICAL_32B_B64URL)
    const sealCalls: { url: string; body: Record<string, unknown> }[] = []
    const firstSeal = deferred()
    const retrySeal = deferred()

    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (url === '/api/intake/safety-posture') return jsonResponse({ elevate_safety_line: false })
      if (url === '/api/reports' && init?.method === 'POST') {
        return jsonResponse(admittedReportOut({
          card_id: CARD_EMERG,
          report_id: REPORT_EMERG,
          receipt: RECEIPT_EMERG,
          render_token: RENDER_EMERG,
          emergency_redirect: true,
        }))
      }
      if (url === `/api/reports/${REPORT_EMERG}/deflection-rendered` && init?.method === 'POST') {
        sealCalls.push({ url, body: JSON.parse(String(init.body)) as Record<string, unknown> })
        return sealCalls.length === 1 ? firstSeal.promise : retrySeal.promise
      }
      throw new Error(`Unexpected fetch: ${String(init?.method)} ${url}`)
    })

    await mountAt('/')
    submitReportForm('Smoke is filling the fictional science stair.')

    // Deflection renders immediately with life-safety numbers and receipt link.
    await screen.findByRole('heading', { name: DEFLECTION_HEADING })
    const main = screen.getByRole('main')
    expect(main.classList.contains('deflection')).toBe(true)
    expect(within(main).getAllByRole('link', { name: '911' }).map((a) => a.getAttribute('href'))).toEqual([
      'tel:911',
      'tel:911',
    ])
    expect(within(main).getByRole('link', { name: /555-0199/ }).getAttribute('href')).toBe(
      'tel:555-0199',
    )
    expect(within(main).getByRole('link', { name: STATUS_LINK_NAME }).getAttribute('href')).toBe(
      `/r/${RECEIPT_EMERG}`,
    )

    // Render effect fired exactly one seal with the dedicated render_token (never receipt).
    await waitFor(() => expect(sealCalls).toHaveLength(1))
    expect(sealCalls[0]).toEqual({
      url: `/api/reports/${REPORT_EMERG}/deflection-rendered`,
      body: { render_token: RENDER_EMERG },
    })
    expect(document.body.innerHTML).not.toContain(RENDER_EMERG)
    assertCapabilityNotPersisted(RENDER_EMERG)

    // Before seal confirmation, the page MUST NOT claim the guidance was recorded.
    expect(screen.queryByText(RECORDED_NOTICE)).toBeNull()
    expect(main.textContent).not.toContain(RECORDED_STEP)

    // Malformed reply (`already_sealed` not boolean) is treated as unconfirmed -> retry offered.
    await act(async () => {
      firstSeal.resolve(jsonResponse({ sealed: true, already_sealed: 'yes' }))
    })
    await screen.findByText(/We could not confirm that this guidance was recorded/i)
    expect(screen.queryByText(RECORDED_NOTICE)).toBeNull()
    expect(within(main).getAllByRole('link', { name: '911' }).length).toBeGreaterThan(0)

    // Retrying sends the same render_token and confirms upon valid DeflectionSealOut.
    fireEvent.click(screen.getByRole('button', { name: SEAL_RETRY_LABEL }))
    await waitFor(() => expect(sealCalls).toHaveLength(2))
    expect(sealCalls[1].body).toEqual({ render_token: RENDER_EMERG })
    await act(async () => {
      retrySeal.resolve(jsonResponse({ sealed: true, already_sealed: false }))
    })
    await screen.findByText(RECORDED_NOTICE)
    expect(main.textContent).toContain(RECORDED_STEP)
  })

  it.each([
    {
      name: 'missing render_token (mint failure)',
      reply: admittedReportOut({
        card_id: CARD_EMERG,
        report_id: REPORT_EMERG,
        receipt: RECEIPT_EMERG,
        render_token: null,
        emergency_redirect: true,
      }),
    },
    {
      name: 'queued overflow (null report_id)',
      reply: {
        disposition: 'queued' as const,
        card_id: null,
        report_id: null,
        appeal_id: null,
        words: null,
        mark: null,
        emergency_redirect: true,
        safety_line_elevated: false,
        receipt: null,
        render_token: null,
      },
    },
  ])(
    'FM-5b: renders 911 guidance but sends zero seals on $name',
    async ({ reply }) => {
      const sealCalls: string[] = []
      vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
        const url = String(input)
        if (url === '/api/intake/safety-posture') return jsonResponse({ elevate_safety_line: false })
        if (url.endsWith('/deflection-rendered')) {
          sealCalls.push(url)
          return jsonResponse({ sealed: true, already_sealed: false })
        }
        if (url === '/api/reports' && init?.method === 'POST') return jsonResponse(reply)
        throw new Error(`Unexpected fetch: ${url}`)
      })

      await mountAt('/')
      submitReportForm('Smoke is filling the fictional basement corridor.')
      await screen.findByRole('heading', { name: DEFLECTION_HEADING })
      await act(async () => {
        await Promise.resolve()
      })

      expect(sealCalls).toEqual([])
      expect(screen.getByRole('main').textContent).toContain('Call 911')
      expect(screen.getByRole('main').textContent).toContain('555-0199')
      expect(screen.queryByText(RECORDED_NOTICE)).toBeNull()
      expect(screen.queryByRole('button', { name: SEAL_RETRY_LABEL })).toBeNull()
    },
  )

  it('FM-5c: bounds a hung deflection seal on fake clock (pending at bound-1ms, aborts to retry at SEAL_WAIT_MS)', async () => {
    const rejections: unknown[] = []
    const onRejection: RejectionListener = (reason) => {
      rejections.push(reason)
    }
    nodeProcess.on('unhandledRejection', onRejection)

    vi.useFakeTimers({ toFake: ['setTimeout', 'clearTimeout'] })
    const abortEvents: boolean[] = []

    try {
      vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
        const url = String(input)
        if (url === '/api/intake/safety-posture') return jsonResponse({ elevate_safety_line: false })
        if (url === '/api/reports' && init?.method === 'POST') {
          return jsonResponse(admittedReportOut({
            card_id: CARD_EMERG,
            report_id: REPORT_EMERG,
            receipt: RECEIPT_EMERG,
            render_token: RENDER_EMERG,
            emergency_redirect: true,
          }))
        }
        if (url === `/api/reports/${REPORT_EMERG}/deflection-rendered`) {
          return new Promise<Response>((_resolve, reject) => {
            init?.signal?.addEventListener(
              'abort',
              () => {
                abortEvents.push(true)
                reject(init.signal!.reason)
              },
              { once: true },
            )
          })
        }
        throw new Error(`Unexpected fetch: ${url}`)
      })

      router.update({ history: createMemoryHistory({ initialEntries: ['/'] }) })
      await router.load()
      render(<RouterProvider router={router} />)
      await act(async () => {
        await Promise.resolve()
      })

      submitReportForm('Chemical spill in the fictional lab hall.')
      await act(async () => {
        await Promise.resolve()
        await Promise.resolve()
      })
      expect(screen.getByRole('heading', { name: DEFLECTION_HEADING })).toBeTruthy()

      // At SEAL_WAIT_MS - 1, seal is still in flight (no abort, no retry button yet).
      await act(async () => {
        await vi.advanceTimersByTimeAsync(SEAL_WAIT_MS - 1)
      })
      expect(abortEvents).toEqual([])
      expect(screen.queryByRole('button', { name: SEAL_RETRY_LABEL })).toBeNull()
      expect(screen.queryByText(RECORDED_NOTICE)).toBeNull()

      // At SEAL_WAIT_MS, AbortController fires cleanly -> unconfirmed notice + enabled retry.
      await act(async () => {
        await vi.advanceTimersByTimeAsync(1)
      })
      expect(abortEvents).toEqual([true])
      const retry = screen.getByRole('button', { name: SEAL_RETRY_LABEL }) as HTMLButtonElement
      expect(retry.disabled).toBe(false)
      expect(screen.queryByText(RECORDED_NOTICE)).toBeNull()
      expect(rejections).toEqual([])
    } finally {
      nodeProcess.off('unhandledRejection', onRejection)
    }
  })

  it('FM-6: emergency-worded appeal born on a new card seals on emergency_report.report_id with its own render_token', async () => {
    expect(RENDER_BORN).toMatch(CANONICAL_32B_B64URL)
    const sealCalls: { url: string; body: Record<string, unknown> }[] = []

    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (url === '/api/intake/safety-posture') return jsonResponse({ elevate_safety_line: false })
      if (url.endsWith('/deflection-rendered') && init?.method === 'POST') {
        sealCalls.push({ url, body: JSON.parse(String(init.body)) as Record<string, unknown> })
        return jsonResponse({ sealed: true, already_sealed: false })
      }
      if (url === '/api/reports' && init?.method === 'POST') {
        const body = JSON.parse(String(init.body)) as Record<string, unknown>
        if (body.appeal) {
          return jsonResponse(appealedReportOut({
            card_id: CARD_A,
            report_id: REPORT_A,
            appeal_id: APPEAL_A,
            emergency_redirect: true,
            emergency_report: {
              report_id: REPORT_BORN,
              render_token: RENDER_BORN,
            },
          }))
        }
        return jsonResponse(admittedReportOut({
          card_id: CARD_A,
          report_id: REPORT_A,
          receipt: RECEIPT_A,
          render_token: RENDER_A,
        }))
      }
      throw new Error(`Unexpected fetch: ${url}`)
    })

    await mountAt('/')
    submitReportForm('The fictional north ramp light is out.')
    await waitFor(() =>
      expect(screen.getByRole('link', { name: STATUS_LINK_NAME }).getAttribute('href')).toBe(
        `/r/${RECEIPT_A}`,
      ),
    )

    submitContestForm('Someone just fell and is unconscious on the ramp.')
    await screen.findByRole('heading', { name: DEFLECTION_HEADING })
    await screen.findByText(RECORDED_NOTICE)

    // Seal targeted the born emergency report with its own capability — never REPORT_A or RENDER_A.
    expect(sealCalls).toEqual([
      {
        url: `/api/reports/${REPORT_BORN}/deflection-rendered`,
        body: { render_token: RENDER_BORN },
      },
    ])
    expect(document.body.innerHTML).not.toContain(RENDER_BORN)
    expect(document.body.innerHTML).not.toContain(RENDER_A)
    expect(screen.getByRole('link', { name: STATUS_LINK_NAME }).getAttribute('href')).toBe(
      `/r/${RECEIPT_A}`,
    )
  })
})

// ── Suite 4: Model-free `/emergency-help` via real `router.tsx` ───────────────

describe('Journey A · Suite 4: model-free `/emergency-help` (FM-7)', () => {
  it('FM-7a: direct navigation to `/emergency-help` renders immediate guidance with ZERO fetch/model calls', async () => {
    const fetchSpy = vi.spyOn(globalThis, 'fetch').mockImplementation(async (input) => {
      throw new Error(`Model-free /emergency-help must not call fetch: ${String(input)}`)
    })

    await mountAt('/emergency-help')

    const main = document.querySelector<HTMLElement>('main[data-emergency-help]')
    expect(main).not.toBeNull()
    expect(screen.getByRole('heading', { level: 1 }).textContent).toBe('If someone may be in danger')
    expect(within(main!).getByRole('link', { name: '911' }).getAttribute('href')).toBe('tel:911')
    expect(within(main!).getByRole('link', { name: /555-0199/ }).getAttribute('href')).toBe(
      'tel:555-0199',
    )
    expect(main!.textContent).toContain('Nothing on this page — and no AI — stands between you and them.')
    expect(screen.getByRole('banner').textContent).toContain('911')
    expect(
      within(main!)
        .getByRole('link', { name: 'Back to reporting a non-emergency campus issue' })
        .getAttribute('href'),
    ).toBe('/')

    // Strictly zero network/model/triage calls on mount.
    expect(fetchSpy).toHaveBeenCalledTimes(0)
  })

  it('FM-7b: navigating from `/` to `/emergency-help` via router link issues zero additional fetches and returns cleanly', async () => {
    const urls: string[] = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input) => {
      const url = String(input)
      urls.push(url)
      if (url === '/api/intake/safety-posture') return jsonResponse({ elevate_safety_line: true })
      throw new Error(`Unexpected fetch: ${url}`)
    })

    await mountAt('/')
    const guidance = screen.getByRole('region', { name: 'If someone may be in danger' })
    const callsBeforeEmergencyNav = urls.length

    // In-page elevated SafetyLine uses TanStack `<Link to="/emergency-help">`.
    fireEvent.click(within(guidance).getByRole('link', { name: 'Is this an emergency?' }))
    await waitFor(() =>
      expect(document.querySelector('main[data-emergency-help]')).not.toBeNull(),
    )

    // Arriving on `/emergency-help` issued zero additional network or model calls.
    expect(urls.length).toBe(callsBeforeEmergencyNav)
    expect(urls.every((u) => !/triage|llm|model|understand|ai/i.test(u))).toBe(true)

    // Returning via the back link mounts `ReportPage` again.
    fireEvent.click(
      screen.getByRole('link', { name: 'Back to reporting a non-emergency campus issue' }),
    )
    await waitFor(() =>
      expect(screen.getByRole('heading', { level: 1 }).textContent).toBe('Report a campus issue'),
    )
  })
})

// ── Suite 5: Accessibility (`axe-core` WCAG 2.2 AA) across member views ───────

describe('Journey A · Suite 5: axe-core WCAG 2.2 AA across Journey A views (FM-8)', () => {
  it('FM-8a: `/` intake view has zero WCAG 2.2 AA violations (elevated and calm postures)', async () => {
    const posture = deferred()
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input) => {
      if (String(input) === '/api/intake/safety-posture') return posture.promise
      throw new Error(`Unexpected fetch: ${String(input)}`)
    })

    const { container } = await mountAt('/')
    const elevated = await runWcag22AA(container)
    expect(elevated.passes.length).toBeGreaterThan(0)
    expect(elevated.violations.map((v) => `${v.id}: ${v.help}`)).toEqual([])

    await act(async () => {
      posture.resolve(jsonResponse({ elevate_safety_line: false }))
    })
    await waitFor(() =>
      expect(screen.queryByRole('region', { name: 'If someone may be in danger' })).toBeNull(),
    )
    const calm = await runWcag22AA(container)
    expect(calm.passes.length).toBeGreaterThan(0)
    expect(calm.violations.map((v) => `${v.id}: ${v.help}`)).toEqual([])
  })

  it('FM-8b: `/` admitted report + contest form + preserved interrupted appeal notice has zero WCAG 2.2 AA violations', async () => {
    const appealA = deferred()
    let reports = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (url === '/api/intake/safety-posture') return jsonResponse({ elevate_safety_line: false })
      if (url === '/api/reports' && init?.method === 'POST') {
        const body = JSON.parse(String(init.body)) as Record<string, unknown>
        if (body.appeal) return appealA.promise
        return ++reports === 1
          ? jsonResponse(admittedReportOut({
              card_id: CARD_A, report_id: REPORT_A, receipt: RECEIPT_A, render_token: RENDER_A,
            }))
          : jsonResponse(admittedReportOut({
              card_id: CARD_B, report_id: REPORT_B, receipt: RECEIPT_B, render_token: RENDER_B,
            }))
      }
      throw new Error(`Unexpected fetch: ${url}`)
    })

    const { container } = await mountAt('/')
    submitReportForm('The fictional ramp railing is loose.')
    await waitFor(() =>
      expect(screen.getByRole('link', { name: STATUS_LINK_NAME }).getAttribute('href')).toBe(
        `/r/${RECEIPT_A}`,
      ),
    )
    submitContestForm('Ramp railing is still loose.')
    submitReportForm('The fictional side door is stuck.')
    await waitFor(() =>
      expect(screen.getByRole('link', { name: STATUS_LINK_NAME }).getAttribute('href')).toBe(
        `/r/${RECEIPT_B}`,
      ),
    )
    await act(async () => {
      appealA.reject(new Error('fictional drop'))
    })
    expect(noticeForReceipt(RECEIPT_A)).toBeDefined()

    const result = await runWcag22AA(container)
    expect(result.passes.length).toBeGreaterThan(0)
    expect(result.violations.map((v) => `${v.id}: ${v.help}`)).toEqual([])
  })

  it('FM-8c: `/` emergency deflection view (failed-retry and confirmed states) has zero WCAG 2.2 AA violations', async () => {
    let sealAttempt = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (url === '/api/intake/safety-posture') return jsonResponse({ elevate_safety_line: false })
      if (url === '/api/reports' && init?.method === 'POST') {
        return jsonResponse(admittedReportOut({
          card_id: CARD_EMERG,
          report_id: REPORT_EMERG,
          receipt: RECEIPT_EMERG,
          render_token: RENDER_EMERG,
          emergency_redirect: true,
        }))
      }
      if (url === `/api/reports/${REPORT_EMERG}/deflection-rendered`) {
        return ++sealAttempt === 1
          ? Promise.reject(new Error('fictional offline'))
          : jsonResponse({ sealed: true, already_sealed: false })
      }
      throw new Error(`Unexpected fetch: ${url}`)
    })

    const { container } = await mountAt('/')
    submitReportForm('Smoke in the fictional hall.')
    await screen.findByRole('button', { name: SEAL_RETRY_LABEL })

    const unconfirmed = await runWcag22AA(container)
    expect(unconfirmed.passes.length).toBeGreaterThan(0)
    expect(unconfirmed.violations.map((v) => `${v.id}: ${v.help}`)).toEqual([])

    fireEvent.click(screen.getByRole('button', { name: SEAL_RETRY_LABEL }))
    await screen.findByText(RECORDED_NOTICE)

    const confirmed = await runWcag22AA(container)
    expect(confirmed.passes.length).toBeGreaterThan(0)
    expect(confirmed.violations.map((v) => `${v.id}: ${v.help}`)).toEqual([])
  })

  it('FM-8d: `/emergency-help` has zero WCAG 2.2 AA violations', async () => {
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input) => {
      throw new Error(`Unexpected fetch on /emergency-help: ${String(input)}`)
    })

    const { container } = await mountAt('/emergency-help')
    const result = await runWcag22AA(container)
    expect(result.passes.length).toBeGreaterThan(0)
    expect(result.violations.map((v) => `${v.id}: ${v.help}`)).toEqual([])
  })

  it('FM-8 control: WCAG 2.2 AA harness is non-vacuous and catches deliberate accessibility defects', async () => {
    const { container } = render(
      <main>
        <h1>Control fixture</h1>
        <input type="text" />
        <button type="button" />
      </main>,
    )
    const result = await runWcag22AA(container)
    const ids = result.violations.map((v) => v.id)
    expect(ids).toContain('label')
    expect(ids).toContain('button-name')
  })
})
