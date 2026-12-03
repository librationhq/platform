// The member's own contest, from the receipt the page holds (ruling 252;
// door 5049's A9). ~~The web door returns an opaque receipt token ONCE, in
// the admitted reply; the page keeps it in its own state — never a URL,
// never storage — and sends it, with the report id, when the member says
// the handling was wrong.~~ Round 5b: the contest is proved by MB-1's
// receipt (ruling 144), the one capability her report has; the page keeps
// it in its own state — never storage, never a cookie, never the address
// the page is at — and sends it, alone, when the member says the handling
// was wrong. Fictional data only.
import { StrictMode } from 'react'
import { act, cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react'
import { RouterProvider, createMemoryHistory, createRouter } from '@tanstack/react-router'
import { afterEach, describe, expect, it, vi } from 'vitest'

import { router } from './router'

// ~~const TOKEN = 'fictional-receipt-token-for-the-test-only-x'~~
const RECEIPT = 'fictional-receipt-for-the-test-only-xxxxxxx'
const RENDER_TOKEN = 'fictional-render-capability-kept-in-page-only'
const HELD = 'You said this was wrong. A named human holds that.'
// A locally typed handle: the build typechecks tests, and @types/node is not
// a dependency. While a test's listener is on, vitest reports no unhandled rejection; the test asserts on what it caught.
type RejectionListener = (reason: unknown) => void
const proc = (globalThis as unknown as { process: {
  on(event: 'unhandledRejection', listener: RejectionListener): unknown
  off(event: 'unhandledRejection', listener: RejectionListener): unknown
} }).process
const macrotask = () => new Promise<void>((done) => { setTimeout(done, 0) })

afterEach(() => vi.restoreAllMocks())

describe('the receipt offers the contest', () => {
  it('shows the seated request-for-review words after a lost reply and keeps the receipt and retry', async () => {
    const contest = 'The fictional ramp is still blocked.'
    const received: unknown[] = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (url, init) => {
      if (url === '/api/intake/safety-posture') {
        return Response.json({ elevate_safety_line: false })
      }
      expect(url).toBe('/api/reports')
      const body = JSON.parse(String(init?.body))
      if (!body.appeal) return Response.json({
        disposition: 'admitted', card_id: 'c-1', report_id: 'r-1',
        receipt: RECEIPT, emergency_redirect: false,
      })
      received.push(body)
      if (received.length === 1) {
        throw new TypeError('Fictional connection closed before the review reply')
      }
      return Response.json({ words: HELD, mark: 'DRAFT, not locked',
        emergency_redirect: false })
    })

    const testRouter = createRouter({ routeTree: router.routeTree,
      history: createMemoryHistory({ initialEntries: ['/'] }) })
    render(<RouterProvider router={testRouter} />)
    fireEvent.change(await screen.findByLabelText('What is happening, and where?'),
      { target: { value: 'The fictional ramp is blocked.' } })
    fireEvent.click(screen.getByRole('button', { name: 'Send report' }))
    const link = await screen.findByRole('link', { name: "Your report's status" })
    expect(link.getAttribute('href')).toBe(`/r/${RECEIPT}`)

    fireEvent.change(screen.getByLabelText('What is wrong with how this was handled?'),
      { target: { value: contest } })
    fireEvent.click(screen.getByRole('button', { name: 'Say this is wrong' }))
    const status = screen.getByRole('status')
    await waitFor(() => {
      // Founder seating on issue #445, 21 November 2026, for the lost reply.
      const failure = status.querySelector('.banner--pending')
      expect(failure?.textContent?.replace(/\s+/g, ' ').trim()).toBe(
        'We could not confirm that we received your request for review. Please try again.',
      )
    })
    expect(status.textContent).toContain('Received. Your report is on the record.')
    expect(status.textContent).not.toContain(HELD)
    expect(screen.getByRole('link', { name: "Your report's status" })).toBe(link)
    expect((screen.getByLabelText('What is wrong with how this was handled?') as HTMLTextAreaElement)
      .value).toBe(contest)

    const request = { content_text: contest, appeal: { receipt: RECEIPT } }
    expect(received).toEqual([request])
    fireEvent.click(screen.getByRole('button', { name: 'Say this is wrong' }))
    await screen.findByText(HELD, { exact: false })
    expect(status.textContent).toContain(`${HELD} DRAFT — not seated`)
    expect(status.querySelector('.banner--pending')).toBeNull()
    expect(screen.getByRole('link', { name: "Your report's status" })).toBe(link)
    expect(received).toEqual([request, request])
  })

  it('keeps the receipt in state and sends it only in the contest body', async () => {
    const calls: { url: string; body: unknown }[] = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      const body = init?.body ? JSON.parse(String(init.body)) : null
      calls.push({ url, body })
      const reply = url === '/api/intake/safety-posture'
        ? { elevate_safety_line: false }
        : body?.appeal
          ? { disposition: 'appealed', card_id: 'c-1', report_id: 'r-1',
              appeal_id: 'a-1', words: HELD, mark: 'DRAFT, not locked',
              emergency_redirect: false }
          : { disposition: 'admitted', card_id: 'c-1', report_id: 'r-1',
              receipt: RECEIPT, render_token: RENDER_TOKEN, emergency_redirect: false }
      return new Response(JSON.stringify(reply), {
        status: 200, headers: { 'Content-Type': 'application/json' } })
    })
    router.update({ history: createMemoryHistory({ initialEntries: ['/'] }) })
    render(<RouterProvider router={router} />)
    fireEvent.change(await screen.findByRole('textbox'),
      { target: { value: 'The fictional north ramp is blocked.' } })
    fireEvent.click(screen.getByRole('button', { name: 'Send report' }))
    await waitFor(() =>
      expect(screen.getByRole('status').textContent).toContain('Received'))

    fireEvent.change(screen.getByLabelText(/what is wrong/i),
      { target: { value: 'Nobody came to clear the ramp.' } })
    fireEvent.click(screen.getByRole('button', { name: 'Say this is wrong' }))
    await waitFor(() =>
      expect(screen.getByRole('status').textContent).toContain(HELD))
    expect(screen.getByRole('banner').textContent).toContain('DRAFT, not locked')
    // MB-1's W1, ruling 147: the page carries its mark ONCE — the standing
    // header's (FD-1) — and the contest's words their ruling-69 mark
    expect((document.body.textContent ?? '').split('DRAFT, not locked')
      .length - 1).toBe(1)
    expect(screen.getByRole('status').textContent)
      .toContain(`${HELD} DRAFT — not seated`)

    const contest = calls.find((c) => (c.body as { appeal?: unknown })?.appeal)
    expect(contest).toEqual({
      url: '/api/reports',
      body: { content_text: 'Nobody came to clear the ramp.',
              appeal: { receipt: RECEIPT } },
    })
    // the receipt rides no request URL, and the page stores it nowhere
    // durable (its status link is MB-1's, by design)
    expect(calls.every((c) => !c.url.includes(RECEIPT))).toBe(true)
    expect(window.location.href).not.toContain(RECEIPT)
    expect(JSON.stringify({ ...window.localStorage })).not.toContain(RECEIPT)
    expect(JSON.stringify({ ...window.sessionStorage })).not.toContain(RECEIPT)
    // door 5064's M7d: a cookie is storage too, and a year-long one passed
    expect(document.cookie).toBe('')
    expect(document.body.innerHTML).not.toContain(RENDER_TOKEN)
    expect(calls.every((c) => !c.url.includes(RENDER_TOKEN))).toBe(true)
    expect(JSON.stringify(contest)).not.toContain(RENDER_TOKEN)
    expect(JSON.stringify({ ...window.localStorage, ...window.sessionStorage })).not.toContain(RENDER_TOKEN)
  })

  // Issue #504, slice D: no session exists, so the page claims nobody. It
  // once filed every report under one fictional address, which sealed every
  // web report on a campus as one "person" and linked them all; and it told
  // her "Reporting as …", which was untrue. Driven through the page as she
  // uses it: the help first, the report, her receipt's contest.
  it('claims nobody: no reference in the report body, no address on the page, help still first', async () => {
    const calls: { url: string; raw: string | null }[] = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      const raw = init?.body ? String(init.body) : null
      calls.push({ url, raw })
      const body = raw ? JSON.parse(raw) : null
      // the posture read gives no explicit `false`, so the help stays up
      const reply = url === '/api/intake/safety-posture'
        ? {}
        : body?.appeal
          ? { disposition: 'appealed', card_id: 'c-1', report_id: 'r-1',
              appeal_id: 'a-1', words: HELD, mark: 'DRAFT, not locked',
              emergency_redirect: false }
          : { disposition: 'admitted', card_id: 'c-1', report_id: 'r-1',
              receipt: RECEIPT, render_token: RENDER_TOKEN, emergency_redirect: false }
      return new Response(JSON.stringify(reply), {
        status: 200, headers: { 'Content-Type': 'application/json' } })
    })
    router.update({ history: createMemoryHistory({ initialEntries: ['/'] }) })
    const { container } = render(<RouterProvider router={router} />)
    const field = await screen.findByLabelText('What is happening, and where?')
    const main = container.querySelector('main')!
    const help = () => screen.getByRole('region', { name: 'If someone may be in danger' })
    // the emergency guidance comes first: the standing line before the page,
    // and the page's own help before the form she types into
    const standing = screen.getByRole('banner')
    expect(standing.querySelector('.safety-line')).not.toBeNull()
    expect(standing.compareDocumentPosition(main)
      & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy()
    expect(help().compareDocumentPosition(container.querySelector('form')!)
      & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy()
    // the false line is gone, and no address stands in for her
    expect(document.body.textContent).not.toContain('Reporting as')
    expect(document.body.textContent).not.toContain('member-demo@example.edu')
    expect(document.body.innerHTML).not.toMatch(/[\w.+-]+@[\w-]+\.[\w.-]+/)

    fireEvent.change(field, { target: { value: 'The fictional north ramp is blocked.' } })
    fireEvent.click(screen.getByRole('button', { name: 'Send report' }))
    await waitFor(() =>
      expect(screen.getByRole('status').textContent).toContain('Received'))
    const report = calls.find((c) => c.url === '/api/reports')!
    const sent = JSON.parse(report.raw ?? 'null') as Record<string, unknown>
    // the key itself is absent: not an empty string, not null
    expect(Object.hasOwn(sent, 'reporter_ref')).toBe(false)
    expect(sent).toEqual({ content_text: 'The fictional north ramp is blocked.' })
    expect(document.body.textContent).not.toContain('Reporting as')
    expect(help().compareDocumentPosition(screen.getByText('Received.'))
      & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy()

    fireEvent.change(screen.getByLabelText(/what is wrong/i),
      { target: { value: 'Nobody came to clear the ramp.' } })
    fireEvent.click(screen.getByRole('button', { name: 'Say this is wrong' }))
    await waitFor(() =>
      expect(screen.getByRole('status').textContent).toContain(HELD))
    // her contest is unchanged: her words and her receipt, naming nobody
    const contest = calls.find((c) => c.raw?.includes('"appeal"'))!
    expect(JSON.parse(contest.raw ?? 'null')).toEqual({
      content_text: 'Nobody came to clear the ramp.', appeal: { receipt: RECEIPT } })
    // nothing the page sent, at any step, carries an address
    expect(calls.every((c) => !/@/.test(c.url + (c.raw ?? '')))).toBe(true)
    expect(document.body.innerHTML).not.toMatch(/[\w.+-]+@[\w-]+\.[\w.-]+/)
  })

  it('renders the 911 deflection when the contest names an emergency', async () => {
    // doors 5063 and 5064, B2: the contest's own `emergency_redirect` was
    // dropped — no §5.8 deflection, no render seal, a hold no sweep takes
    const calls: { url: string; body: unknown }[] = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      const body = init?.body ? JSON.parse(String(init.body)) : null
      calls.push({ url, body })
      const reply = url === '/api/intake/safety-posture'
        ? { elevate_safety_line: false }
        : url.endsWith('/deflection-rendered')
          ? { sealed: true, already_sealed: false }
          : body?.appeal
            ? { disposition: 'appealed', card_id: 'c-1', report_id: 'r-1',
                appeal_id: 'a-1', words: HELD, mark: 'DRAFT, not locked',
                emergency_redirect: true }
            : { disposition: 'admitted', card_id: 'c-1', report_id: 'r-1',
                receipt: RECEIPT, render_token: RENDER_TOKEN, emergency_redirect: false }
      return new Response(JSON.stringify(reply), {
        status: 200, headers: { 'Content-Type': 'application/json' } })
    })
    router.update({ history: createMemoryHistory({ initialEntries: ['/'] }) })
    render(<RouterProvider router={router} />)
    fireEvent.change(await screen.findByRole('textbox'),
      { target: { value: 'The fictional lounge lights are out.' } })
    fireEvent.click(screen.getByRole('button', { name: 'Send report' }))
    await waitFor(() =>
      expect(screen.getByRole('status').textContent).toContain('Received'))
    fireEvent.change(screen.getByLabelText(/what is wrong/i),
      { target: { value: 'There is smoke in the lounge now.' } })
    fireEvent.click(screen.getByRole('button', { name: 'Say this is wrong' }))
    expect(await screen.findByRole('heading', {
      name: 'If someone may be in danger, call 911 now' })).toBeTruthy()
    await waitFor(() => expect(calls.map((c) => c.url))
      .toContain('/api/reports/r-1/deflection-rendered'))
    expect(calls.find((c) => c.url.endsWith('/deflection-rendered'))).toEqual({
      url: '/api/reports/r-1/deflection-rendered', body: { render_token: RENDER_TOKEN },
    })
  })
})

describe('the rendered emergency guidance confirmation', () => {
  const retryName = 'Try recording this guidance again'
  const unconfirmed = 'We could not confirm that this guidance was recorded.'
  const json = (value: unknown, status = 200) =>
    new Response(JSON.stringify(value), { status })

  async function send(seal: (init?: RequestInit) => Promise<Response>, queued = false,
                      receipt: string | null = RECEIPT, reportId = 'r-fictional',
                      renderToken: string | null = RENDER_TOKEN) {
    const sealPath = `/api/reports/${reportId}/deflection-rendered`
    const read = vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      if (input === '/api/intake/safety-posture') return json({ elevate_safety_line: false })
      if (input === sealPath) return seal(init)
      if (input !== '/api/reports') throw new Error(`Unexpected request: ${input}`)
      return json({ disposition: queued ? 'queued' : 'admitted',
        report_id: queued ? null : reportId, card_id: queued ? null : 'c-fictional',
        emergency_redirect: true, receipt: queued ? null : receipt,
        render_token: queued ? null : renderToken })
    })
    const testRouter = createRouter({ routeTree: router.routeTree,
      history: createMemoryHistory({ initialEntries: ['/'] }) })
    const surface = <StrictMode><RouterProvider router={testRouter} /></StrictMode>
    const view = render(surface)
    fireEvent.change(await screen.findByLabelText('What is happening, and where?'),
      { target: { value: 'Smoke in the fictional lounge.' } })
    fireEvent.click(screen.getByRole('button', { name: 'Send report' }))
    await screen.findByRole('heading', { name: 'If someone may be in danger, call 911 now' })
    return { ...view, read, renderAgain: () => view.rerender(surface),
      seals: () => read.mock.calls.filter(([input]) => input === sealPath) }
  }

  it.each([
    ['network rejection', () => Promise.reject(new Error('offline'))],
    ['HTTP refusal', () => Promise.resolve(json({ detail: 'no live deflection' }, 409))],
    ['server failure', () => Promise.resolve(json({}, 503))],
    ['invalid JSON', () => Promise.resolve(new Response('{'))],
    ['unconfirmed body', () => Promise.resolve(json({ sealed: false }))],
    ['missing dedup acknowledgment', () => Promise.resolve(json({ sealed: true }))],
  ])('keeps help and an honest recovery after %s', async (_name, failure) => {
    let resolveRetry!: (response: Response) => void
    const seal = vi.fn().mockImplementationOnce(failure)
      .mockImplementationOnce(() => new Promise<Response>((resolve) => { resolveRetry = resolve }))
    const view = await send(seal)
    const unconfirmedMessage = await screen.findByText(unconfirmed, { exact: false })
    expect(unconfirmedMessage.textContent?.replace(/\s+/g, ' ').trim()).toBe(
      'We could not confirm that this guidance was recorded. Do not wait for confirmation — call the numbers above.',
    )
    const guidanceStatus = unconfirmedMessage.closest('[role="status"]')!
    expect(guidanceStatus.textContent).not.toContain('DRAFT — not seated')
    expect(guidanceStatus.querySelector('button')?.textContent).toBe(retryName)
    expect(screen.getByRole('main').textContent).toContain('Call 911')
    expect(screen.getByRole('main').textContent).toContain('555-0199')
    expect(screen.queryByText('This guidance was recorded.')).toBeNull()
    expect(view.seals()).toHaveLength(1)
    fireEvent.click(screen.getByRole('button', { name: retryName }))
    fireEvent.click(screen.getByRole('button', { name: retryName }))
    expect((screen.getByRole('button', { name: retryName }) as HTMLButtonElement).disabled).toBe(true)
    expect(view.seals()).toHaveLength(2)
    await act(async () => { resolveRetry(json({ sealed: true, already_sealed: true })) })
    const confirmed = await screen.findByText('This guidance was recorded.')
    expect(confirmed.closest('[role="status"]')?.textContent).toBe('This guidance was recorded.')
    expect(screen.queryByText(unconfirmed, { exact: false })).toBeNull()
    expect(screen.queryByRole('button', { name: retryName })).toBeNull()
    view.renderAgain()
    expect(view.seals()).toHaveLength(2)
  })

  it('sends once for an admitted render and never seals a queued null report', async () => {
    const seal = vi.fn().mockResolvedValue(json({ sealed: true, already_sealed: false }))
    const admitted = await send(seal)
    await screen.findByText('This guidance was recorded.')
    expect(admitted.seals()).toHaveLength(1)
    expect(admitted.seals()[0][1]).toEqual({
      method: 'POST', signal: expect.any(AbortSignal),
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ render_token: RENDER_TOKEN }),
    })
    admitted.unmount()
    vi.restoreAllMocks()
    const queued = await send(seal, true)
    await act(async () => { await Promise.resolve() })
    expect(queued.seals()).toHaveLength(0)
    expect(screen.getByRole('main').textContent).toContain('saved but still waiting in line')
    expect(screen.queryByRole('button', { name: retryName })).toBeNull()
    expect(screen.queryByText('This guidance was recorded.')).toBeNull()
  })

  it.each([null, ''])('withholds the new unseated words without a nonempty fictional-campus receipt: %s', async (receipt) => {
    const view = await send(() => Promise.reject(new Error('offline')), false, receipt)
    await act(async () => { await Promise.resolve() })
    await waitFor(() => expect(view.seals()).toHaveLength(1))
    expect(screen.getByRole('main').textContent).toContain('Call 911')
    expect(screen.queryByText(unconfirmed, { exact: false })).toBeNull()
    expect(screen.queryByRole('button', { name: retryName })).toBeNull()
    expect(screen.queryByText('This guidance was recorded.')).toBeNull()
  })

  it.each([null, ''])('keeps help but sends no seal without its own render capability: %s', async (token) => {
    const seal = vi.fn().mockResolvedValue(json({ sealed: true, already_sealed: false }))
    const view = await send(seal, false, RECEIPT, 'r-fictional', token)
    await act(async () => { await Promise.resolve() })
    expect(view.seals()).toHaveLength(0)
    expect(screen.getByRole('main').textContent).toContain('Call 911')
    expect(screen.queryByText('This guidance was recorded.')).toBeNull()
    expect(screen.queryByRole('button', { name: retryName })).toBeNull()
  })

  it.each(['resolve', 'reject'])('ignores an unmounted render confirmation that later %ss', async (outcome) => {
    let resolve!: (response: Response) => void
    let reject!: (reason: Error) => void
    const old = await send(() => new Promise<Response>((done, fail) => {
      resolve = done; reject = fail
    }))
    await waitFor(() => expect(old.seals()).toHaveLength(1))
    old.unmount()
    vi.restoreAllMocks()
    const current = await send(() => Promise.resolve(json({ sealed: true, already_sealed: true })),
      false, RECEIPT, 'next-report-fictional')
    await screen.findByText('This guidance was recorded.')
    const before = screen.getByRole('main').innerHTML
    await act(async () => {
      if (outcome === 'resolve') resolve(json({ sealed: true, already_sealed: false }))
      else reject(new Error('late offline'))
    })
    expect(screen.getByRole('main').innerHTML).toBe(before)
    expect(current.seals()).toHaveLength(1)
  })

  // Door 5199's [P1]: the seal's native failure (a relative URL handed to
  // Node's fetch) escaped as an unhandled rejection, and main's page still
  // said the step was recorded. The fetch here is a plain function, not a
  // vi spy: a spy attaches its own handlers to every promise it returns
  // (@vitest/spy's settled results), so a spied rejection is never unhandled.
  it('contains the native seal failure: no unhandled rejection, help stays, nothing claims a record', async () => {
    const sealPath = '/api/reports/r-fictional/deflection-rendered'
    const inputs: string[] = []
    const rejections: unknown[] = []
    const observe: RejectionListener = (reason) => { rejections.push(reason) }
    const original = globalThis.fetch
    globalThis.fetch = (async (input: RequestInfo | URL) => {
      inputs.push(String(input))
      if (input === '/api/intake/safety-posture') return json({ elevate_safety_line: false })
      if (input === sealPath) throw new TypeError(`Failed to parse URL from ${sealPath}`)
      if (input !== '/api/reports') throw new Error(`Unexpected request: ${String(input)}`)
      return json({ disposition: 'admitted', report_id: 'r-fictional', card_id: 'c-fictional',
        emergency_redirect: true, receipt: RECEIPT, render_token: RENDER_TOKEN })
    }) as typeof fetch
    proc.on('unhandledRejection', observe)
    try {
      render(<StrictMode><RouterProvider router={createRouter({ routeTree: router.routeTree,
        history: createMemoryHistory({ initialEntries: ['/'] }) })} /></StrictMode>)
      fireEvent.change(await screen.findByLabelText('What is happening, and where?'),
        { target: { value: 'Smoke in the fictional lounge.' } })
      fireEvent.click(screen.getByRole('button', { name: 'Send report' }))
      await screen.findByRole('heading', { name: 'If someone may be in danger, call 911 now' })
      await waitFor(() => expect(inputs).toContain(sealPath))
      await act(async () => { await macrotask(); await macrotask() })
      expect(rejections).toEqual([])
      expect(screen.getByRole('main').textContent).toContain('Call 911')
      expect(screen.getByRole('main').textContent)
        .not.toContain('Redirecting you to people is a step we record, not an exit.')
      expect(screen.queryByText('This guidance was recorded.')).toBeNull()
      expect(inputs.every((input) => input.startsWith('/'))).toBe(true)
      cleanup() // unmount while this stub still answers, as a11y.test.tsx now does
    } finally {
      globalThis.fetch = original
      proc.off('unhandledRejection', observe)
    }
  })

  it('returns the failure words and an enabled retry after a failed retry, then records on the third', async () => {
    const seal = vi.fn()
      .mockImplementationOnce(() => Promise.reject(new Error('offline')))
      .mockImplementationOnce(() => Promise.reject(new Error('still offline')))
      .mockImplementationOnce(() => Promise.resolve(json({ sealed: true, already_sealed: false })))
    const view = await send(seal)
    await screen.findByText(unconfirmed, { exact: false })
    fireEvent.click(screen.getByRole('button', { name: retryName }))
    expect(view.seals()).toHaveLength(2)
    await waitFor(() => expect((screen.getByRole('button', { name: retryName }) as
      HTMLButtonElement).disabled).toBe(false))
    expect(screen.getByText(unconfirmed, { exact: false })).toBeTruthy()
    expect(screen.queryByText('This guidance was recorded.')).toBeNull()
    fireEvent.click(screen.getByRole('button', { name: retryName }))
    await screen.findByText('This guidance was recorded.')
    expect(view.seals()).toHaveLength(3)
  })

  // Kills the `typeof body.already_sealed !== 'boolean'` branch. Rows for
  // `null` and a JSON string were measured and dropped: with the `=== null`
  // or `typeof` check removed, the `in` operator throws inside the same try,
  // so the page shows the same failure state and neither row can turn red.
  it('treats a non-boolean dedup acknowledgment as unconfirmed', async () => {
    const view = await send(() => Promise.resolve(json({ sealed: true, already_sealed: 'yes' })))
    await screen.findByText(unconfirmed, { exact: false })
    expect(screen.queryByText('This guidance was recorded.')).toBeNull()
    expect(view.seals()).toHaveLength(1)
  })

  // The bound on each seal attempt: the provisional setting SEAL_WAIT_MS,
  // registered in exchange/PROVISIONAL_SETTINGS.md. Only setTimeout and
  // clearTimeout are faked. Testing Library drains each async query with a
  // setTimeout(0), and advances fake time itself only when a `jest` global
  // exists, so a test-local one stands in while the fake clock runs; it is
  // removed with the fake clock; until then, each failed findBy check advances the fake clock 50 ms.
  const BOUND_MS = 10_000
  const recorded = 'This guidance was recorded.'
  const recordStep = 'Redirecting you to people is a step we record, not an exit.'
  // A request that never answers, as a browser's fetch does: it settles only
  // when its signal aborts, and then rejects with the signal's reason.
  const hang = (init?: RequestInit) => new Promise<never>((_resolve, reject) => {
    const signal = init?.signal
    signal?.addEventListener('abort', () => { reject(signal.reason) }, { once: true })
  })
  const shim = globalThis as { jest?: { advanceTimersByTime(ms: number): void } }
  const fakeTimeouts = () => {
    vi.useFakeTimers({ toFake: ['setTimeout', 'clearTimeout'] })
    shim.jest = { advanceTimersByTime: (ms) => { vi.advanceTimersByTime(ms) } }
  }
  const realTimeouts = () => { vi.useRealTimers(); delete shim.jest }
  const elapse = (ms: number) => act(async () => { await vi.advanceTimersByTimeAsync(ms) })
  const signalOf = (call: [unknown, RequestInit?]) => call[1]?.signal ?? undefined
  const retryButton = () => screen.getByRole('button', { name: retryName }) as HTMLButtonElement

  it('bounds a seal that never answers: nothing at the bound less 1 ms, the failure words and a retry at it', async () => {
    const rejections: unknown[] = []
    const observe: RejectionListener = (reason) => { rejections.push(reason) }
    proc.on('unhandledRejection', observe)
    fakeTimeouts()
    try {
      const seal = vi.fn()
        .mockImplementationOnce(hang)
        .mockImplementationOnce(() => Promise.resolve(json({ sealed: true, already_sealed: true })))
      const view = await send(seal)
      await elapse(BOUND_MS - 1)
      expect(screen.queryByText(unconfirmed, { exact: false })).toBeNull()
      expect(screen.queryByRole('button', { name: retryName })).toBeNull()
      expect(view.seals()).toHaveLength(1)
      const first = signalOf(view.seals()[0])
      expect(first?.aborted).not.toBe(true)
      await elapse(1)
      expect(screen.queryByText(unconfirmed, { exact: false })).not.toBeNull()
      expect(first).toBeInstanceOf(AbortSignal)
      expect(first?.aborted).toBe(true)
      expect(retryButton().disabled).toBe(false)
      expect(screen.getByText(unconfirmed, { exact: false }).closest('[role="status"]')
        ?.textContent).not.toContain('DRAFT — not seated')
      expect(screen.queryByText(recorded)).toBeNull()
      expect(screen.getByRole('main').textContent).not.toContain(recordStep)
      realTimeouts()
      await act(async () => { await macrotask(); await macrotask() })
      fireEvent.click(retryButton())
      await screen.findByText(recorded)
      expect(view.seals()).toHaveLength(2)
      const second = signalOf(view.seals()[1])
      expect(second).toBeInstanceOf(AbortSignal)
      expect(second).not.toBe(first)
      expect(second?.aborted).toBe(false)
      expect(rejections).toEqual([])
    } finally {
      realTimeouts()
      proc.off('unhandledRejection', observe)
    }
  })

  it('bounds a body that never arrives after its headers', async () => {
    fakeTimeouts()
    try {
      const view = await send((init) => Promise.resolve(
        { ok: true, status: 200, json: () => hang(init) } as unknown as Response))
      await elapse(BOUND_MS - 1)
      expect(screen.queryByText(unconfirmed, { exact: false })).toBeNull()
      await elapse(1)
      expect(screen.queryByText(unconfirmed, { exact: false })).not.toBeNull()
      expect(retryButton().disabled).toBe(false)
      expect(screen.queryByText(recorded)).toBeNull()
      expect(view.seals()).toHaveLength(1)
    } finally {
      realTimeouts()
    }
  })

  it('bounds the retry the same way: its own bound returns the failure words and an enabled retry', async () => {
    fakeTimeouts()
    try {
      const seal = vi.fn()
        .mockImplementationOnce(() => Promise.reject(new Error('offline')))
        .mockImplementationOnce(hang)
      const view = await send(seal)
      await screen.findByText(unconfirmed, { exact: false })
      fireEvent.click(retryButton())
      expect(view.seals()).toHaveLength(2)
      await elapse(BOUND_MS - 1)
      expect(retryButton().disabled).toBe(true)
      await elapse(1)
      expect(retryButton().disabled).toBe(false)
      expect(screen.getByText(unconfirmed, { exact: false })).toBeTruthy()
      expect(screen.queryByText(recorded)).toBeNull()
      expect(signalOf(view.seals()[1])?.aborted).toBe(true)
    } finally {
      realTimeouts()
    }
  })

  it.each(['confirmed', 'rejected'])('leaves no live bound after a %s attempt', async (outcome) => {
    fakeTimeouts()
    try {
      const view = await send(outcome === 'confirmed'
        ? () => Promise.resolve(json({ sealed: true, already_sealed: false }))
        : () => Promise.reject(new Error('offline')))
      await screen.findByText(outcome === 'confirmed' ? recorded : unconfirmed, { exact: false })
      const before = screen.getByRole('main').innerHTML
      await elapse(BOUND_MS)
      expect(signalOf(view.seals()[0])?.aborted).toBe(false)
      expect(screen.getByRole('main').innerHTML).toBe(before)
      expect(view.seals()).toHaveLength(1)
    } finally {
      realTimeouts()
    }
  })

  it('does not abort a hanging seal on unmount; under StrictMode the first attempt runs on', async () => {
    fakeTimeouts()
    try {
      const view = await send(hang)
      await elapse(BOUND_MS - 1)
      expect(screen.queryByText(unconfirmed, { exact: false })).toBeNull()
      expect(view.seals()).toHaveLength(1)
      const signal = signalOf(view.seals()[0])
      expect(signal?.aborted).toBe(false)
      view.unmount()
      expect(signal?.aborted).toBe(false)
      await elapse(1)
      expect(signal?.aborted).toBe(true)
    } finally {
      realTimeouts()
    }
  })
})
