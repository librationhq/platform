// Wave L — Issues 3671 & 563: RecordRequests console action-safety witnesses.
// Covers:
//   1. First fresh tap after a refused Pass/Answer hold (Order A: release before
//      409/422/network refusal; Order B: release after fast 409 arrives).
//   2. 450ms cancel drain after aborted/cancelled holds (pointerleave,
//      pointercancel, blur, contextmenu, early release, Space early release)
//      while fresh deliberate activation always works on the first tap.
//   3. Mutual exclusion of competing acts on the same request row (Answer <->
//      Pass, plus Flood close <-> bulk answer) including Cancel-to-Pass reflow
//      touch safety, without blocking sibling rows.
//   4. Refusal reachability & focus handoff (never stranded on document.body,
//      offscreen status banner scrolled into view respecting reduced motion and
//      jsdom undefined scrollIntoView, stale refusals cleared immediately on
//      new attempt or edit).
//   5. Issues 3095 / 3731 HoldToSign parity (non-primary pointer, contextmenu,
//      modifier keys, draftKey change cancellation, mid-flight sibling disarm,
//      unmount cleanup).
// Fictional data only.
import { act, cleanup, fireEvent, render, screen, within } from '@testing-library/react'
import { afterEach, describe, expect, it, vi } from 'vitest'
import { HOLD_MS, RecordRequests } from './RecordRequests'

const SEAT = { handle: 'shield-officer' }
const REQ_1_ID = 'aaaaaaaa-0000-4000-8000-000000000001'
const REQ_2_ID = 'bbbbbbbb-0000-4000-8000-000000000002'
const FLOOD_ID = 'ffffffff-0000-4000-8000-000000000001'

const makeRequest = (over: Record<string, unknown> = {}) => ({
  request_id: REQ_1_ID,
  reference: 'aaaaaaaa',
  created_at: '2026-11-25T09:00:00+00:00',
  age_minutes: 30,
  state: 'waiting',
  routed_to: 'shield_officer',
  escalated: false,
  passed_by: null,
  pass_reason: null,
  interim_class: null,
  interim_by: null,
  final_class: null,
  final_by: null,
  words: 'Fictional record request from Loop Hall.',
  words_removed: false,
  tripwire: false,
  flood: null,
  folded_count: 0,
  folded: [],
  ...over,
})

const makeListing = (requests = [makeRequest()], floods: unknown[] = []) => ({
  requests,
  floods,
  second_seat: true,
  reference_is: 'a reference for finding the request, never proof of identity',
})

const jsonReply = (body: unknown, status = 200) =>
  new Response(JSON.stringify(body), {
    status,
    headers: { 'Content-Type': 'application/json' },
  })

function deferred<T>() {
  let resolve!: (value: T) => void
  let reject!: (reason?: unknown) => void
  const promise = new Promise<T>((res, rej) => {
    resolve = res
    reject = rej
  })
  return { promise, resolve, reject }
}

const settle = () => act(async () => { await vi.advanceTimersByTimeAsync(0) })

const freshTap = async (btn: HTMLElement, pressMs = 40) => {
  fireEvent.pointerDown(btn, { button: 0, isPrimary: true })
  await act(async () => { await vi.advanceTimersByTimeAsync(pressMs) })
  fireEvent.pointerUp(btn, { button: 0, isPrimary: true })
  fireEvent.click(btn)
}

afterEach(() => {
  cleanup()
  vi.useRealTimers()
  vi.restoreAllMocks()
})

describe('issue 563 Defect 1 — first fresh tap after refused hold (Order A & Order B)', () => {
  it('Order A (release before slow 1.8s 409): first fresh tap on Pass opens confirmation immediately', async () => {
    const pending = deferred<Response>()
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (_input, init) => {
      if (init?.method === 'POST') return pending.promise
      return jsonReply(makeListing())
    })

    render(<RecordRequests seat={SEAT} />)
    const article = await screen.findByRole('article')
    fireEvent.change(within(article).getByLabelText('Reason to pass'), {
      target: { value: 'conflict_of_interest' },
    })

    vi.useFakeTimers()
    const passBtn = within(article).getByRole('button', { name: /Hold to pass to the backup/ }) as HTMLButtonElement

    // Hold 900ms until POST leaves and button disables.
    fireEvent.pointerDown(passBtn, { button: 0, isPrimary: true })
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS) })
    expect(passBtn.disabled).toBe(true)

    // Operator lifts finger while POST is in flight (disabled control emits no click).
    await act(async () => { await vi.advanceTimersByTimeAsync(50) })
    fireEvent.pointerUp(passBtn, { button: 0, isPrimary: true })

    // Server returns 409 1.8s later; button re-enables.
    await act(async () => { await vi.advanceTimersByTimeAsync(1800) })
    await act(async () => {
      pending.resolve(jsonReply({ detail: 'only the officer may pass' }, 409))
      await vi.advanceTimersByTimeAsync(0)
    })
    expect(passBtn.disabled).toBe(false)
    expect(screen.getByRole('status').textContent).toContain('Refused:')

    // Very first fresh deliberate tap must open confirmation step (never swallowed).
    await freshTap(passBtn)
    expect(screen.getByRole('group', { name: /Confirm: pass to the backup/ })).toBeTruthy()
  })

  it('Order A (release before fast 50ms 409, bare AT click & Answer 422): first activation opens confirmation', async () => {
    let pending = deferred<Response>()
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (_input, init) => {
      if (init?.method === 'POST') return pending.promise
      return jsonReply(makeListing())
    })

    render(<RecordRequests seat={SEAT} />)
    const article = await screen.findByRole('article')
    fireEvent.change(within(article).getByLabelText('Answer'), {
      target: { value: 'not_proved' },
    })

    vi.useFakeTimers()
    const answerBtn = within(article).getByRole('button', { name: /Hold to record this answer/ }) as HTMLButtonElement

    // Hold 900ms -> release at +20ms while disabled -> 422 arrives at +50ms.
    fireEvent.pointerDown(answerBtn, { button: 0, isPrimary: true })
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS) })
    expect(answerBtn.disabled).toBe(true)
    await act(async () => { await vi.advanceTimersByTimeAsync(20) })
    fireEvent.pointerUp(window, { button: 0, isPrimary: true })
    await act(async () => { await vi.advanceTimersByTimeAsync(30) })
    await act(async () => {
      pending.resolve(jsonReply({ detail: 'invalid' }, 422))
      await vi.advanceTimersByTimeAsync(0)
    })
    expect(answerBtn.disabled).toBe(false)
    expect(screen.getByRole('status').textContent).toContain('422')

    // Even a bare AT/switch click 20ms later (well inside 450ms) works on the first activation!
    await act(async () => { await vi.advanceTimersByTimeAsync(20) })
    fireEvent.click(answerBtn)
    expect(screen.getByRole('group', { name: /Confirm: record this answer/ })).toBeTruthy()
    fireEvent.click(screen.getByRole('button', { name: 'Cancel' }))

    // Also verify network failure refusal clears any latch on re-enable.
    pending = deferred<Response>()
    fireEvent.pointerDown(answerBtn, { button: 0, isPrimary: true })
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS) })
    await act(async () => {
      pending.reject(new TypeError('offline'))
      await vi.advanceTimersByTimeAsync(0)
    })
    expect(answerBtn.disabled).toBe(false)
    expect(screen.getByRole('status').textContent).toContain('could not be sent')
    await freshTap(answerBtn)
    expect(screen.getByRole('group', { name: /Confirm: record this answer/ })).toBeTruthy()
  })

  it('Order B (release AFTER fast 409 arrives): completing compat click is suppressed, then first fresh tap opens confirmation', async () => {
    const pending = deferred<Response>()
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (_input, init) => {
      if (init?.method === 'POST') return pending.promise
      return jsonReply(makeListing())
    })

    render(<RecordRequests seat={SEAT} />)
    const article = await screen.findByRole('article')
    fireEvent.change(within(article).getByLabelText('Reason to pass'), {
      target: { value: 'may_concern_me' },
    })

    vi.useFakeTimers()
    const passBtn = within(article).getByRole('button', { name: /Hold to pass to the backup/ }) as HTMLButtonElement

    // Hold 900ms -> POST leaves.
    fireEvent.pointerDown(passBtn, { button: 0, isPrimary: true })
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS) })
    expect(passBtn.disabled).toBe(true)

    // Fast 409 returns BEFORE operator releases finger -> button re-enables while finger is still down.
    await act(async () => { await vi.advanceTimersByTimeAsync(50) })
    await act(async () => {
      pending.resolve(jsonReply({ detail: 'conflict' }, 409))
      await vi.advanceTimersByTimeAsync(0)
    })
    expect(passBtn.disabled).toBe(false)

    // Operator now lifts the completing finger: pointerUp + follow-up compat click MUST be suppressed.
    await act(async () => { await vi.advanceTimersByTimeAsync(50) })
    fireEvent.pointerUp(passBtn, { button: 0, isPrimary: true })
    fireEvent.click(passBtn)
    expect(screen.queryByRole('group', { name: /Confirm:/ })).toBeNull()

    // Immediately afterward (20ms later), a fresh deliberate tap MUST open confirmation on the FIRST tap!
    await act(async () => { await vi.advanceTimersByTimeAsync(20) })
    await freshTap(passBtn)
    expect(screen.getByRole('group', { name: /Confirm: pass to the backup/ })).toBeTruthy()
    fireEvent.click(screen.getByRole('button', { name: 'Cancel' }))

    // Also verify Order B when pointer drags off (pointerLeave) after fast 409 with no compat click:
    // the next bare click MUST still open confirmation immediately on the first try.
    const pending2 = deferred<Response>()
    vi.mocked(globalThis.fetch).mockImplementation(async (_input, init) => {
      if (init?.method === 'POST') return pending2.promise
      return jsonReply(makeListing())
    })
    fireEvent.pointerDown(passBtn, { button: 0, isPrimary: true })
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS) })
    await act(async () => {
      pending2.resolve(jsonReply({ detail: 'conflict' }, 409))
      await vi.advanceTimersByTimeAsync(0)
    })
    fireEvent.pointerLeave(passBtn)
    fireEvent.click(passBtn)
    expect(screen.getByRole('group', { name: /Confirm: pass to the backup/ })).toBeTruthy()
  })
})

describe('issue 563 Defect 1 — 450ms cancel drain after aborted/cancelled holds', () => {
  const cancelVectors: Array<{
    name: string
    start: (btn: HTMLElement) => void
    holdMs: number
    cancel: (btn: HTMLElement) => void
  }> = [
    {
      name: 'pointerLeave during active hold',
      start: (b) => fireEvent.pointerDown(b, { button: 0, isPrimary: true }),
      holdMs: 120,
      cancel: (b) => fireEvent.pointerLeave(b),
    },
    {
      name: 'pointerCancel during active hold',
      start: (b) => fireEvent.pointerDown(b, { button: 0, isPrimary: true }),
      holdMs: 120,
      cancel: (b) => fireEvent.pointerCancel(b),
    },
    {
      name: 'blur during active hold',
      start: (b) => { b.focus(); fireEvent.pointerDown(b, { button: 0, isPrimary: true }) },
      holdMs: 120,
      cancel: (b) => fireEvent.blur(b),
    },
    {
      name: 'contextMenu during active hold',
      start: (b) => fireEvent.pointerDown(b, { button: 0, isPrimary: true }),
      holdMs: 120,
      cancel: (b) => fireEvent.contextMenu(b),
    },
    {
      name: 'early pointerUp release after visible hold intent',
      start: (b) => fireEvent.pointerDown(b, { button: 0, isPrimary: true }),
      holdMs: 450,
      cancel: (b) => fireEvent.pointerUp(b, { button: 0, isPrimary: true }),
    },
    {
      name: 'early Space keyUp release',
      start: (b) => { b.focus(); fireEvent.keyDown(b, { key: ' ' }) },
      holdMs: 450,
      cancel: (b) => fireEvent.keyUp(b, { key: ' ' }),
    },
  ]

  for (const vec of cancelVectors) {
    it(`${vec.name}: drains stray compat clicks for 450ms, while fresh tap/Enter works immediately`, async () => {
      const posts: string[] = []
      vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
        if (init?.method === 'POST') posts.push(String(input))
        return jsonReply(makeListing())
      })

      render(<RecordRequests seat={SEAT} />)
      const article = await screen.findByRole('article')
      fireEvent.change(within(article).getByLabelText('Reason to pass'), {
        target: { value: 'cannot_answer_in_time' },
      })

      vi.useFakeTimers()
      const passBtn = within(article).getByRole('button', { name: /Hold to pass to the backup/ })

      // Start hold, advance partway, then cancel.
      vec.start(passBtn)
      await act(async () => { await vi.advanceTimersByTimeAsync(vec.holdMs) })
      vec.cancel(passBtn)

      // Stray compat click right away and at +449ms MUST be suppressed.
      fireEvent.click(passBtn)
      expect(screen.queryByRole('group', { name: /Confirm:/ })).toBeNull()
      await act(async () => { await vi.advanceTimersByTimeAsync(449) })
      fireEvent.click(passBtn)
      expect(screen.queryByRole('group', { name: /Confirm:/ })).toBeNull()

      // At +450ms drain expires: even a bare AT click now opens confirmation.
      await act(async () => { await vi.advanceTimersByTimeAsync(1) })
      fireEvent.click(passBtn)
      expect(screen.getByRole('group', { name: /Confirm: pass to the backup/ })).toBeTruthy()
      fireEvent.click(screen.getByRole('button', { name: 'Cancel' }))

      // Repeat cancel, then verify fresh deliberate tap works IMMEDIATELY inside the 450ms window!
      vec.start(passBtn)
      await act(async () => { await vi.advanceTimersByTimeAsync(vec.holdMs) })
      vec.cancel(passBtn)
      await act(async () => { await vi.advanceTimersByTimeAsync(30) })
      await freshTap(passBtn)
      expect(screen.getByRole('group', { name: /Confirm: pass to the backup/ })).toBeTruthy()
      fireEvent.click(screen.getByRole('button', { name: 'Cancel' }))

      // Repeat cancel, then verify keyboard Enter works IMMEDIATELY inside the 450ms window!
      vec.start(passBtn)
      await act(async () => { await vi.advanceTimersByTimeAsync(vec.holdMs) })
      vec.cancel(passBtn)
      await act(async () => { await vi.advanceTimersByTimeAsync(30) })
      fireEvent.keyDown(passBtn, { key: 'Enter' })
      expect(screen.getByRole('group', { name: /Confirm: pass to the backup/ })).toBeTruthy()

      // Ensure cancelled holds never fired a POST.
      await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS * 2) })
      expect(posts).toEqual([])
    })
  }
})

describe('issue 563 Defect 2A — mutual exclusion of competing acts on the same row', () => {
  it('disarms Pass while Answer confirmation is open (preventing reflow Cancel-to-Pass contact), and re-arms on Cancel/Escape', async () => {
    const posts: string[] = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      if (init?.method === 'POST') posts.push(String(input))
      return jsonReply(makeListing())
    })

    render(<RecordRequests seat={SEAT} />)
    const article = await screen.findByRole('article')
    fireEvent.change(within(article).getByLabelText('Answer'), { target: { value: 'not_proved' } })
    fireEvent.change(within(article).getByLabelText('Reason to pass'), { target: { value: 'conflict_of_interest' } })

    vi.useFakeTimers()
    const answerBtn = within(article).getByRole('button', { name: /Hold to record this answer/ }) as HTMLButtonElement
    const passBtn = within(article).getByRole('button', { name: /Hold to pass to the backup/ }) as HTMLButtonElement
    expect(answerBtn.disabled).toBe(false)
    expect(passBtn.disabled).toBe(false)

    // Open Answer confirmation step -> Pass MUST immediately disarm/disable!
    fireEvent.click(answerBtn)
    const answerStep = screen.getByRole('group', { name: /Confirm: record this answer/ })
    expect(passBtn.disabled).toBe(true)

    // Simulated reflow touch onto Pass while Answer confirmation holds focus:
    // pointerdown lands on disabled Pass, blurs Answer step, then stray click arrives on Pass.
    fireEvent.pointerDown(passBtn, { button: 0, isPrimary: true })
    fireEvent.blur(answerStep, { relatedTarget: null })
    fireEvent.pointerUp(passBtn, { button: 0, isPrimary: true })
    fireEvent.click(passBtn)
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS + 50) })
    expect(posts).toEqual([])
    expect(screen.queryByRole('group', { name: /Confirm: pass to the backup/ })).toBeNull()

    // Re-open Answer confirmation, dismiss via Cancel -> Pass re-arms immediately for BOTH routes.
    await freshTap(answerBtn)
    expect(passBtn.disabled).toBe(true)
    fireEvent.click(screen.getByRole('button', { name: 'Cancel' }))
    expect(passBtn.disabled).toBe(false)

    // Symmetric: open Pass confirmation -> Answer MUST immediately disarm/disable!
    fireEvent.click(passBtn)
    expect(screen.getByRole('group', { name: /Confirm: pass to the backup/ })).toBeTruthy()
    expect(answerBtn.disabled).toBe(true)

    // Dismiss Pass via Escape -> Answer re-arms immediately.
    fireEvent.keyDown(screen.getByRole('group', { name: /Confirm: pass to the backup/ }), { key: 'Escape' })
    expect(answerBtn.disabled).toBe(false)

    // Both Pass (two-step) and Answer (900ms hold) still commit when uncontested.
    fireEvent.keyDown(passBtn, { key: 'Enter' })
    fireEvent.click(within(screen.getByRole('group')).getByRole('button', { name: /Confirm: pass/ }))
    await settle()
    expect(posts).toEqual([`/api/console/record-requests/${REQ_1_ID}/pass`])
  })

  it('disarms sibling act during active hold and in-flight POST on request rows and flood cards, without blocking other rows', async () => {
    const pendingAnswer = deferred<Response>()
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      if (init?.method === 'POST' && String(input).endsWith('/answer')) return pendingAnswer.promise
      return jsonReply(
        makeListing(
          [
            makeRequest({ request_id: REQ_1_ID, reference: 'aaaaaaaa' }),
            makeRequest({ request_id: REQ_2_ID, reference: 'bbbbbbbb' }),
          ],
          [{
            flood_id: FLOOD_ID,
            reference: 'ffffffff',
            opened_at: '2026-11-25T02:00:00+00:00',
            marked: 2,
            unanswered: 2,
          }],
        ),
      )
    })

    render(<RecordRequests seat={SEAT} />)
    const row1 = await screen.findByRole('article', { name: 'Request aaaaaaaa' })
    const row2 = screen.getByRole('article', { name: 'Request bbbbbbbb' })

    fireEvent.change(within(row1).getByLabelText('Answer'), { target: { value: 'not_proved' } })
    fireEvent.change(within(row1).getByLabelText('Reason to pass'), { target: { value: 'may_concern_me' } })
    fireEvent.change(within(row2).getByLabelText('Reason to pass'), { target: { value: 'may_concern_me' } })

    vi.useFakeTimers()
    const row1Answer = within(row1).getByRole('button', { name: /Hold to record this answer/ }) as HTMLButtonElement
    const row1Pass = within(row1).getByRole('button', { name: /Hold to pass to the backup/ }) as HTMLButtonElement
    const row2Pass = within(row2).getByRole('button', { name: /Hold to pass to the backup/ }) as HTMLButtonElement

    // Active hold on row1 Answer disarms row1 Pass, but NOT row2 Pass!
    fireEvent.pointerDown(row1Answer, { button: 0, isPrimary: true })
    await act(async () => { await vi.advanceTimersByTimeAsync(300) })
    expect(row1Pass.disabled).toBe(true)
    expect(row2Pass.disabled).toBe(false)

    // Complete row1 Answer hold -> while POST is in flight, row1 Pass stays disabled!
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS - 300) })
    expect(row1Answer.disabled).toBe(true)
    expect(row1Pass.disabled).toBe(true)
    expect(row2Pass.disabled).toBe(false)

    // Refusal settles -> both row1 Answer and row1 Pass re-enable!
    await act(async () => {
      pendingAnswer.resolve(jsonReply({ detail: 'conflict' }, 409))
      await vi.advanceTimersByTimeAsync(0)
    })
    expect(row1Answer.disabled).toBe(false)
    expect(row1Pass.disabled).toBe(false)

    // Flood card: opening Close confirmation disarms Bulk answer, and vice versa.
    const floodClose = screen.getByRole('button', {
      name: /Hold to close the flood(?! and)/,
    }) as HTMLButtonElement
    const floodBulk = screen.getByRole('button', {
      name: /Hold to close the flood and answer/,
    }) as HTMLButtonElement
    fireEvent.click(floodClose)
    expect(floodBulk.disabled).toBe(true)
    fireEvent.click(screen.getByRole('button', { name: 'Cancel' }))
    expect(floodBulk.disabled).toBe(false)
    fireEvent.click(floodBulk)
    expect(floodClose.disabled).toBe(true)
  })
})

describe('issue 563 Defect 2B — refusal reachability, focus handoff & stale refusal clearing', () => {
  it('restores focus (never stranded on document.body), reveals offscreen refusal banner respecting reduced motion, and clears stale refusal on new attempt', async () => {
    let pending = deferred<Response>()
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (_input, init) => {
      if (init?.method === 'POST') return pending.promise
      return jsonReply(makeListing())
    })

    const reducedMotion = { matches: false }
    Object.defineProperty(window, 'matchMedia', {
      configurable: true,
      writable: true,
      value: vi.fn().mockImplementation((query: string) => ({
        matches: query.includes('prefers-reduced-motion') ? reducedMotion.matches : false,
        media: query,
        addEventListener: vi.fn(),
        removeEventListener: vi.fn(),
      })),
    })

    render(<RecordRequests seat={SEAT} />)
    const article = await screen.findByRole('article')
    fireEvent.change(within(article).getByLabelText('Reason to pass'), {
      target: { value: 'conflict_of_interest' },
    })

    const status = screen.getByRole('status')
    const scrollSpy = vi.fn()
    status.scrollIntoView = scrollSpy
    vi.spyOn(status, 'getBoundingClientRect').mockReturnValue({
      x: 0,
      y: -240,
      top: -240,
      bottom: -216,
      left: 0,
      right: 400,
      width: 400,
      height: 24,
      toJSON: () => ({}),
    })

    vi.useFakeTimers()
    const passBtn = within(article).getByRole('button', { name: /Hold to pass to the backup/ }) as HTMLButtonElement
    act(() => { passBtn.focus() })

    // 1. 900ms hold completes -> button disables -> real browser drops focus to document.body.
    // Simulate browser blur-on-disable (jsdom ignores .blur() once disabled=true).
    fireEvent.pointerDown(passBtn, { button: 0, isPrimary: true })
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS) })
    expect(passBtn.disabled).toBe(true)
    act(() => { status.focus(); status.blur() })
    expect(document.activeElement).toBe(document.body)

    // 409 arrives -> focus MUST NOT stay stranded on document.body, AND offscreen banner scrolled smoothly!
    await act(async () => {
      pending.resolve(jsonReply({ detail: 'conflict' }, 409))
      await vi.advanceTimersByTimeAsync(0)
    })
    expect(document.activeElement).not.toBe(document.body)
    expect(document.activeElement).toBe(passBtn)
    expect(status.textContent).toContain('Refused:')
    expect(status.tabIndex).toBe(-1)
    expect(scrollSpy).toHaveBeenCalledWith({ block: 'nearest', behavior: 'smooth' })

    // 2. Opening confirm step keeps prior refusal banner stable in place (no
    //    67px layout jump above Answer/Pass — issue 563); editing <select>
    //    clears stale refusal immediately.
    scrollSpy.mockClear()
    await freshTap(passBtn)
    expect(screen.getByRole('group', { name: /Confirm: pass to the backup/ })).toBeTruthy()
    expect(status.textContent).toContain('Refused:')
    fireEvent.click(screen.getByRole('button', { name: 'Cancel' }))
    fireEvent.change(within(article).getByLabelText('Reason to pass'), { target: { value: 'may_concern_me' } })
    expect(status.textContent).toBe('')

    // 3. With prefers-reduced-motion: reduce, offscreen refusal uses behavior: 'auto'.
    reducedMotion.matches = true
    pending = deferred<Response>()
    fireEvent.pointerDown(passBtn, { button: 0, isPrimary: true })
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS) })
    await act(async () => {
      pending.resolve(jsonReply({ detail: 'conflict' }, 409))
      await vi.advanceTimersByTimeAsync(0)
    })
    expect(scrollSpy).toHaveBeenCalledWith({ block: 'nearest', behavior: 'auto' })

    // 4. Hazard 3 / issue 563 guard: starting pointerDown MUST NOT clear the
    //    refusal banner mid-press (clearing on pointerDown shrinks layout above
    //    the button and shifts Reason to pass / Pass under the tap); stale
    //    refusal stays stable until a new response settles or an input is edited.
    fireEvent.pointerDown(passBtn, { button: 0, isPrimary: true })
    expect(status.textContent).toContain('Refused:')
    fireEvent.pointerCancel(passBtn)

    // 5. When banner is already onscreen, scrollIntoView is NOT called.
    scrollSpy.mockClear()
    vi.spyOn(status, 'getBoundingClientRect').mockReturnValue({
      x: 0,
      y: 48,
      top: 48,
      bottom: 72,
      left: 0,
      right: 400,
      width: 400,
      height: 24,
      toJSON: () => ({}),
    })
    pending = deferred<Response>()
    fireEvent.keyDown(passBtn, { key: 'Enter' })
    fireEvent.click(within(screen.getByRole('group')).getByRole('button', { name: /Confirm:/ }))
    await act(async () => {
      pending.resolve(jsonReply({ detail: 'conflict' }, 409))
      await vi.advanceTimersByTimeAsync(0)
    })
    expect(scrollSpy).not.toHaveBeenCalled()
    expect(document.activeElement).toBe(passBtn)
  })

  it('handles missing scrollIntoView safely in jsdom without throwing', async () => {
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (_input, init) => {
      if (init?.method === 'POST') return jsonReply({ detail: 'conflict' }, 409)
      return jsonReply(makeListing())
    })
    render(<RecordRequests seat={SEAT} />)
    const article = await screen.findByRole('article')
    const status = screen.getByRole('status')
    Object.defineProperty(status, 'scrollIntoView', { configurable: true, value: undefined })
    fireEvent.change(within(article).getByLabelText('Answer'), { target: { value: 'not_proved' } })
    vi.useFakeTimers()
    const btn = within(article).getByRole('button', { name: /Hold to record this answer/ })
    fireEvent.pointerDown(btn, { button: 0, isPrimary: true })
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS) })
    await settle()
    expect(status.textContent).toContain('Refused:')
    expect(document.activeElement).not.toBe(document.body)
  })
})

describe('issues 3095 / 3731 parity — RecordRequests HoldToSign hardening', () => {
  it('ignores non-primary pointer buttons, secondary touches, and modifier-key chords', async () => {
    const posts: string[] = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      if (init?.method === 'POST') posts.push(String(input))
      return jsonReply(makeListing())
    })

    render(<RecordRequests seat={SEAT} />)
    const article = await screen.findByRole('article')
    fireEvent.change(within(article).getByLabelText('Answer'), { target: { value: 'not_proved' } })
    const btn = within(article).getByRole('button', { name: /Hold to record this answer/ })

    vi.useFakeTimers()
    fireEvent.pointerDown(btn, { button: 2, pointerType: 'mouse', isPrimary: true })
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS + 50) })
    fireEvent.pointerDown(btn, { button: 0, pointerType: 'touch', isPrimary: false })
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS + 50) })

    for (const mod of [{ ctrlKey: true }, { altKey: true }, { metaKey: true }, { shiftKey: true }]) {
      fireEvent.keyDown(btn, { key: ' ', ...mod })
      await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS + 50) })
      fireEvent.keyUp(btn, { key: ' ' })
      fireEvent.keyDown(btn, { key: 'Enter', ...mod })
      expect(screen.queryByRole('group', { name: /Confirm:/ })).toBeNull()
    }
    expect(posts).toEqual([])
  })

  it('cancels active hold and closes open confirm step when choice changes (draftKey change), and cleans up on unmount', async () => {
    const posts: string[] = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      if (init?.method === 'POST') posts.push(String(input))
      return jsonReply(makeListing())
    })

    const view = render(<RecordRequests seat={SEAT} />)
    const article = await screen.findByRole('article')
    const select = within(article).getByLabelText('Answer') as HTMLSelectElement
    fireEvent.change(select, { target: { value: 'not_proved' } })
    const btn = within(article).getByRole('button', { name: /Hold to record this answer/ })

    vi.useFakeTimers()
    // 1. Open confirm step, then change to another valid choice -> step MUST close without stealing focus!
    fireEvent.click(btn)
    expect(screen.getByRole('group', { name: /Confirm: record this answer/ })).toBeTruthy()
    act(() => { select.focus() })
    fireEvent.change(select, { target: { value: 'proofing_needed' } })
    expect(screen.queryByRole('group', { name: /Confirm:/ })).toBeNull()
    expect(document.activeElement).toBe(select)

    // 2. Start hold, change choice mid-hold -> hold MUST cancel and commit nothing!
    fireEvent.pointerDown(btn, { button: 0, isPrimary: true })
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS / 2) })
    fireEvent.change(select, { target: { value: 'answered_after_proof' } })
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS + 50) })
    expect(posts).toEqual([])

    // 3. Unmount mid-hold -> timer cleared, zero POSTs after unmount!
    fireEvent.pointerDown(btn, { button: 0, isPrimary: true })
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS / 2) })
    view.unmount()
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS + 50) })
    expect(posts).toEqual([])
  })

  it('keeps sibling act disarmed while Confirm POST is in flight even after mid-flight Cancel, and restores focus on 409', async () => {
    const pending = deferred<Response>()
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (_input, init) => {
      if (init?.method === 'POST') return pending.promise
      return jsonReply(makeListing())
    })

    render(<RecordRequests seat={SEAT} />)
    const article = await screen.findByRole('article')
    fireEvent.change(within(article).getByLabelText('Answer'), { target: { value: 'not_proved' } })
    fireEvent.change(within(article).getByLabelText('Reason to pass'), { target: { value: 'may_concern_me' } })
    const answerBtn = within(article).getByRole('button', { name: /Hold to record this answer/ }) as HTMLButtonElement
    const passBtn = within(article).getByRole('button', { name: /Hold to pass to the backup/ }) as HTMLButtonElement

    vi.useFakeTimers()
    fireEvent.click(answerBtn)
    const group = screen.getByRole('group', { name: /Confirm: record this answer/ })
    const confirmBtn = within(group).getByRole('button', { name: /Confirm:/ }) as HTMLButtonElement
    const cancelBtn = within(group).getByRole('button', { name: 'Cancel' }) as HTMLButtonElement

    fireEvent.click(confirmBtn)
    expect(confirmBtn.disabled).toBe(true)
    expect(answerBtn.disabled).toBe(true)
    expect(passBtn.disabled).toBe(true)

    // Mid-flight Cancel closes the step (per R1-P1-2A) while in-flight POST keeps both acts disarmed.
    fireEvent.click(cancelBtn)
    expect(screen.queryByRole('group', { name: /Confirm:/ })).toBeNull()
    expect(answerBtn.disabled).toBe(true)
    expect(passBtn.disabled).toBe(true)

    // Refusal settles -> both re-enable and focus returns to Answer hold control.
    await act(async () => {
      pending.resolve(jsonReply({ detail: 'conflict' }, 409))
      await vi.advanceTimersByTimeAsync(0)
    })
    expect(answerBtn.disabled).toBe(false)
    expect(passBtn.disabled).toBe(false)
    expect(document.activeElement).toBe(answerBtn)
  })
})

describe('R2 audit regression witnesses — P1-1 through P2-2', () => {
  it('P1-1: Order B pointerUp between DOM disabled=false commit and passive useEffect flush still suppresses trailing compat click', async () => {
    const pending = deferred<Response>()
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (_input, init) => {
      if (init?.method === 'POST') return pending.promise
      return jsonReply(makeListing())
    })

    render(<RecordRequests seat={SEAT} />)
    const article = await screen.findByRole('article')
    fireEvent.change(within(article).getByLabelText('Reason to pass'), {
      target: { value: 'conflict_of_interest' },
    })

    vi.useFakeTimers()
    const passBtn = within(article).getByRole('button', { name: /Hold to pass to the backup/ }) as HTMLButtonElement

    fireEvent.pointerDown(passBtn, { button: 0, pointerId: 1, pointerType: 'touch', isPrimary: true })
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS) })
    expect(passBtn.disabled).toBe(true)

    // Under real React 19 production scheduling (outside act()'s eager flush),
    // React commits `disabled=false` to DOM in a microtask/render before passive
    // `useEffect([busy, stop])` flushes on a subsequent MessageChannel task.
    // Intercept the exact DOM attribute commit via MutationObserver and dispatch
    // the Order B `pointerup` BEFORE passive effects run.
    let releasedAtDomCommit = false
    const domCommitted = deferred<void>()
    const observer = new MutationObserver(() => {
      if (!releasedAtDomCommit && !passBtn.disabled) {
        releasedAtDomCommit = true
        fireEvent.pointerUp(passBtn, { button: 0, pointerId: 1, pointerType: 'touch', isPrimary: true })
        domCommitted.resolve()
      }
    })
    observer.observe(passBtn, { attributes: true, attributeFilter: ['disabled'] })

    const prevActEnv = (globalThis as { IS_REACT_ACT_ENVIRONMENT?: boolean }).IS_REACT_ACT_ENVIRONMENT
    ;(globalThis as { IS_REACT_ACT_ENVIRONMENT?: boolean }).IS_REACT_ACT_ENVIRONMENT = false
    try {
      pending.resolve(jsonReply({ detail: 'conflict' }, 409))
      await domCommitted.promise
    } finally {
      ;(globalThis as { IS_REACT_ACT_ENVIRONMENT?: boolean }).IS_REACT_ACT_ENVIRONMENT = prevActEnv
      observer.disconnect()
    }
    expect(releasedAtDomCommit).toBe(true)
    // Now flush React's scheduled passive useEffect([busy, stop]) AFTER pointerUp already ran!
    await settle()

    // Trailing compat click after passive effects flushed MUST still be suppressed.
    fireEvent.click(passBtn)
    expect(screen.queryByRole('group', { name: /Confirm:/ })).toBeNull()

    // Next fresh tap still opens confirmation on first try.
    await freshTap(passBtn)
    expect(screen.getByRole('group', { name: /Confirm: pass to the backup/ })).toBeTruthy()
  })

  it('P1-2: foreign pointerId, secondary touch, and right-click pointerup never clobber another row/pointer hold or Order B release; stray pointerup never cancels Space hold', async () => {
    const pending = deferred<Response>()
    const posts: string[] = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      if (init?.method === 'POST') {
        posts.push(String(input))
        if (String(input).includes(REQ_1_ID)) return pending.promise
        return jsonReply({ ok: true })
      }
      return jsonReply(makeListing([
        makeRequest({ request_id: REQ_1_ID, reference: 'aaaaaaaa' }),
        makeRequest({ request_id: REQ_2_ID, reference: 'bbbbbbbb' }),
      ]))
    })

    render(<RecordRequests seat={SEAT} />)
    const row1 = await screen.findByRole('article', { name: 'Request aaaaaaaa' })
    const row2 = screen.getByRole('article', { name: 'Request bbbbbbbb' })
    fireEvent.change(within(row1).getByLabelText('Reason to pass'), { target: { value: 'may_concern_me' } })
    fireEvent.change(within(row2).getByLabelText('Reason to pass'), { target: { value: 'may_concern_me' } })

    vi.useFakeTimers()
    const row1Pass = within(row1).getByRole('button', { name: /Hold to pass to the backup/ }) as HTMLButtonElement
    const row2Pass = within(row2).getByRole('button', { name: /Hold to pass to the backup/ }) as HTMLButtonElement

    // 1. Start pointer hold on row1 with pointerId=1; mismatched pointerId=2 & right-click pointerUp
    //    must NOT cancel the active hold!
    fireEvent.pointerDown(row1Pass, { button: 0, pointerId: 1, pointerType: 'touch', isPrimary: true })
    await act(async () => { await vi.advanceTimersByTimeAsync(300) })
    fireEvent.pointerUp(row1Pass, { button: 0, pointerId: 2, pointerType: 'touch', isPrimary: false })
    fireEvent.pointerLeave(row1Pass, { button: -1, pointerId: 2, pointerType: 'touch', isPrimary: false })
    fireEvent.pointerCancel(row1Pass, { button: -1, pointerId: 2, pointerType: 'touch', isPrimary: false })
    fireEvent.pointerUp(row1Pass, { button: 2, pointerId: 1, pointerType: 'mouse', isPrimary: true })
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS - 300) })
    expect(posts).toEqual([`/api/console/record-requests/${REQ_1_ID}/pass`])
    expect(row1Pass.disabled).toBe(true)

    // 2. While row1 POST is in flight (finger pointerId=1 still held), row2 fires pointerUp (pointerId=2)
    //    and right-click pointerUp: neither may clear row1's pending Order B release!
    fireEvent.pointerUp(row2Pass, { button: 0, pointerId: 2, pointerType: 'touch', isPrimary: true })
    fireEvent.pointerUp(window, { button: 2, pointerId: 1, pointerType: 'mouse', isPrimary: true })

    // Fast 409 re-enables row1Pass; now finger pointerId=1 lifts -> compat click MUST be suppressed!
    await act(async () => {
      pending.resolve(jsonReply({ detail: 'conflict' }, 409))
      await vi.advanceTimersByTimeAsync(0)
    })
    fireEvent.pointerUp(row1Pass, { button: 0, pointerId: 1, pointerType: 'touch', isPrimary: true })
    fireEvent.click(row1Pass)
    expect(screen.queryByRole('group', { name: /Confirm:/ })).toBeNull()

    // 3. Space-key hold on row2Pass must NOT be cancelled by a stray pointerUp on row2Pass!
    act(() => { row2Pass.focus() })
    fireEvent.keyDown(row2Pass, { key: ' ' })
    await act(async () => { await vi.advanceTimersByTimeAsync(300) })
    fireEvent.pointerUp(row2Pass, { button: 0, pointerId: 9, pointerType: 'mouse', isPrimary: true })
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS - 300) })
    expect(posts).toEqual([
      `/api/console/record-requests/${REQ_1_ID}/pass`,
      `/api/console/record-requests/${REQ_2_ID}/pass`,
    ])
  })

  it('P1-3: retargeted pointerdown on parent .actrow blocks reflow click, and releasing while still blocked clears drain for post-Cancel click', async () => {
    const posts: string[] = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      if (init?.method === 'POST') posts.push(String(input))
      return jsonReply(makeListing())
    })

    render(<RecordRequests seat={SEAT} />)
    const article = await screen.findByRole('article')
    fireEvent.change(within(article).getByLabelText('Answer'), { target: { value: 'not_proved' } })
    fireEvent.change(within(article).getByLabelText('Reason to pass'), { target: { value: 'conflict_of_interest' } })

    vi.useFakeTimers()
    const answerBtn = within(article).getByRole('button', { name: /Hold to record this answer/ }) as HTMLButtonElement
    const passBtn = within(article).getByRole('button', { name: /Hold to pass to the backup/ }) as HTMLButtonElement
    const passActRow = passBtn.closest('.actrow') as HTMLElement

    // 1. Real-browser retargeting: while Answer confirm step is open, pointerdown over disabled Pass
    //    lands with ev.target === parent .actrow, blurs Answer step (unblocking Pass), then click arrives.
    fireEvent.click(answerBtn)
    const answerStep = screen.getByRole('group', { name: /Confirm: record this answer/ })
    expect(passBtn.disabled).toBe(true)

    fireEvent.pointerDown(passActRow, { button: 0, pointerId: 3, pointerType: 'touch', isPrimary: true })
    fireEvent.blur(answerStep, { relatedTarget: null })
    expect(passBtn.disabled).toBe(false)
    fireEvent.pointerUp(passBtn, { button: 0, pointerId: 3, pointerType: 'touch', isPrimary: true })
    fireEvent.click(passBtn)
    expect(screen.queryByRole('group', { name: /Confirm: pass to the backup/ })).toBeNull()
    expect(posts).toEqual([])

    // 2. If pointerdown lands on blocked Pass .actrow and RELEASES while Pass is STILL blocked,
    //    drain MUST clear immediately so clicking Cancel and then bare-clicking Pass works on first try!
    await freshTap(answerBtn)
    expect(passBtn.disabled).toBe(true)
    fireEvent.pointerDown(passActRow, { button: 0, pointerId: 4, pointerType: 'touch', isPrimary: true })
    fireEvent.pointerUp(passActRow, { button: 0, pointerId: 4, pointerType: 'touch', isPrimary: true })
    fireEvent.click(screen.getByRole('button', { name: 'Cancel' }))
    expect(passBtn.disabled).toBe(false)
    fireEvent.click(passBtn)
    expect(screen.getByRole('group', { name: /Confirm: pass to the backup/ })).toBeTruthy()
  })

  it('P1-4: non-primary pointer with empty pointerType never starts a hold, while primary unknown-device pointer still works', async () => {
    const posts: string[] = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      if (init?.method === 'POST') posts.push(String(input))
      return jsonReply(makeListing())
    })

    render(<RecordRequests seat={SEAT} />)
    const article = await screen.findByRole('article')
    fireEvent.change(within(article).getByLabelText('Answer'), { target: { value: 'not_proved' } })
    const answerBtn = within(article).getByRole('button', { name: /Hold to record this answer/ })

    vi.useFakeTimers()
    // Unknown-device secondary pointers (empty pointerType, non-zero pointerId, isPrimary: false)
    fireEvent.pointerDown(answerBtn, { button: 0, pointerId: 2, pointerType: '', isPrimary: false })
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS + 50) })
    fireEvent.pointerDown(answerBtn, { button: 0, pointerId: 1, pointerType: '', isPrimary: false })
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS + 50) })
    expect(posts).toEqual([])

    // Unknown-device primary pointer (empty pointerType, isPrimary: true) STILL commits on HOLD_MS.
    fireEvent.pointerDown(answerBtn, { button: 0, pointerId: 1, pointerType: '', isPrimary: true })
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS) })
    expect(posts).toEqual([`/api/console/record-requests/${REQ_1_ID}/answer`])
  })

  it('P2-1: slow deliberate tap (350ms, motor-impaired operator) opens confirm step on first tap while 450ms aborted hold triggers cancel drain', async () => {
    vi.spyOn(globalThis, 'fetch').mockResolvedValue(jsonReply(makeListing()))
    render(<RecordRequests seat={SEAT} />)
    const article = await screen.findByRole('article')
    fireEvent.change(within(article).getByLabelText('Reason to pass'), { target: { value: 'may_concern_me' } })

    vi.useFakeTimers()
    const passBtn = within(article).getByRole('button', { name: /Hold to pass to the backup/ })

    // 350ms slow deliberate tap MUST open confirmation on the FIRST tap!
    await freshTap(passBtn, 350)
    expect(screen.getByRole('group', { name: /Confirm: pass to the backup/ })).toBeTruthy()
    fireEvent.click(screen.getByRole('button', { name: 'Cancel' }))

    // 450ms aborted hold MUST drain trailing compat click!
    fireEvent.pointerDown(passBtn, { button: 0, pointerId: 1, pointerType: 'touch', isPrimary: true })
    await act(async () => { await vi.advanceTimersByTimeAsync(450) })
    fireEvent.pointerUp(passBtn, { button: 0, pointerId: 1, pointerType: 'touch', isPrimary: true })
    fireEvent.click(passBtn)
    expect(screen.queryByRole('group', { name: /Confirm:/ })).toBeNull()
  })

  it('P2-2: Space keyUp calls preventDefault() to block Firefox click synthesis', async () => {
    vi.spyOn(globalThis, 'fetch').mockResolvedValue(jsonReply(makeListing()))
    render(<RecordRequests seat={SEAT} />)
    const article = await screen.findByRole('article')
    fireEvent.change(within(article).getByLabelText('Answer'), { target: { value: 'not_proved' } })

    vi.useFakeTimers()
    const answerBtn = within(article).getByRole('button', { name: /Hold to record this answer/ })
    act(() => { answerBtn.focus() })
    fireEvent.keyDown(answerBtn, { key: ' ' })
    await act(async () => { await vi.advanceTimersByTimeAsync(100) })

    const keyUpEvent = new KeyboardEvent('keyup', { key: ' ', bubbles: true, cancelable: true })
    fireEvent(answerBtn, keyUpEvent)
    expect(keyUpEvent.defaultPrevented).toBe(true)
  })
})

describe('R3 real-Chromium 161 action-crossing witnesses — Hazard 1, Hazard 2 & P2 Space-keyup', () => {
  it('Hazard 1 (touch double-tap & mouse double-click at single point x117 y301 with 168px focus-scroll): 0 POSTs on rapid/same-point tap; deliberate post-settle click & keyboard Enter commit 1 POST', async () => {
    const posts: string[] = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      if (init?.method === 'POST') {
        posts.push(String(input))
        return jsonReply({ answer_class: 'proofing_needed' })
      }
      return jsonReply(makeListing())
    })

    render(<RecordRequests seat={SEAT} />)
    const article = await screen.findByRole('article')
    fireEvent.change(within(article).getByLabelText('Reason to pass'), { target: { value: 'may_concern_me' } })
    fireEvent.change(within(article).getByLabelText('Answer'), { target: { value: 'proofing_needed' } })

    vi.useFakeTimers()
    const answerBtn = within(article).getByRole('button', { name: /Hold to record this answer/ })

    // 1. Touch double-tap at (117, 301) across 168px focus-scroll, 200ms apart -> 0 POSTs!
    fireEvent.pointerDown(answerBtn, { button: 0, pointerId: 1, pointerType: 'touch', isPrimary: true, clientX: 117, clientY: 301 })
    await act(async () => { await vi.advanceTimersByTimeAsync(50) })
    fireEvent.pointerUp(answerBtn, { button: 0, pointerId: 1, pointerType: 'touch', isPrimary: true, clientX: 117, clientY: 301 })
    fireEvent.click(answerBtn, { clientX: 117, clientY: 301 })
    const group = screen.getByRole('group', { name: /Confirm: record this answer/ })
    const confirmBtn = within(group).getByRole('button', { name: /Confirm: record this answer/ })
    // Simulate Chromium focus-scroll shifting Confirm right under (117, 301)
    fireEvent.scroll(window)

    await act(async () => { await vi.advanceTimersByTimeAsync(200) })
    fireEvent.pointerDown(confirmBtn, { button: 0, pointerId: 2, pointerType: 'touch', isPrimary: true, clientX: 117, clientY: 301 })
    await act(async () => { await vi.advanceTimersByTimeAsync(50) })
    fireEvent.pointerUp(confirmBtn, { button: 0, pointerId: 2, pointerType: 'touch', isPrimary: true, clientX: 117, clientY: 301 })
    fireEvent.click(confirmBtn, { clientX: 117, clientY: 301 })
    await settle()
    expect(posts).toEqual([])
    expect(screen.getByRole('group', { name: /Confirm: record this answer/ })).toBeTruthy()

    // Even after 450ms settle, a slower tap at the exact same (117, 301) with zero pointer movement is ALSO blocked once!
    await act(async () => { await vi.advanceTimersByTimeAsync(500) })
    fireEvent.pointerDown(confirmBtn, { button: 0, pointerId: 3, pointerType: 'touch', isPrimary: true, clientX: 117, clientY: 301 })
    fireEvent.pointerUp(confirmBtn, { button: 0, pointerId: 3, pointerType: 'touch', isPrimary: true, clientX: 117, clientY: 301 })
    fireEvent.click(confirmBtn, { clientX: 117, clientY: 301 })
    await settle()
    expect(posts).toEqual([])

    // Close and verify mouse double-click at (117, 301) also emits 0 POSTs!
    fireEvent.click(within(group).getByRole('button', { name: 'Cancel' }))
    fireEvent.pointerDown(answerBtn, { button: 0, pointerId: 1, pointerType: 'mouse', isPrimary: true, clientX: 117, clientY: 301 })
    fireEvent.mouseDown(answerBtn, { button: 0, clientX: 117, clientY: 301 })
    fireEvent.pointerUp(answerBtn, { button: 0, pointerId: 1, pointerType: 'mouse', isPrimary: true, clientX: 117, clientY: 301 })
    fireEvent.click(answerBtn, { clientX: 117, clientY: 301 })
    const group2 = screen.getByRole('group', { name: /Confirm: record this answer/ })
    const confirmBtn2 = within(group2).getByRole('button', { name: /Confirm: record this answer/ })
    await act(async () => { await vi.advanceTimersByTimeAsync(150) })
    fireEvent.pointerDown(confirmBtn2, { button: 0, pointerId: 1, pointerType: 'mouse', isPrimary: true, clientX: 117, clientY: 301 })
    fireEvent.mouseDown(confirmBtn2, { button: 0, clientX: 117, clientY: 301 })
    fireEvent.pointerUp(confirmBtn2, { button: 0, pointerId: 1, pointerType: 'mouse', isPrimary: true, clientX: 117, clientY: 301 })
    fireEvent.click(confirmBtn2, { clientX: 117, clientY: 301 })
    await settle()
    expect(posts).toEqual([])

    // Deliberate post-settle pointer click at a distinct Confirm coordinate (210, 360) commits 1 POST!
    await act(async () => { await vi.advanceTimersByTimeAsync(500) })
    fireEvent.pointerDown(confirmBtn2, { button: 0, pointerId: 1, pointerType: 'mouse', isPrimary: true, clientX: 210, clientY: 360 })
    fireEvent.mouseDown(confirmBtn2, { button: 0, clientX: 210, clientY: 360 })
    fireEvent.pointerUp(confirmBtn2, { button: 0, pointerId: 1, pointerType: 'mouse', isPrimary: true, clientX: 210, clientY: 360 })
    fireEvent.click(confirmBtn2, { clientX: 210, clientY: 360 })
    await settle()
    expect(posts).toEqual([`/api/console/record-requests/${REQ_1_ID}/answer`])

    // Keyboard Enter on Confirm commits immediately even right after opening (<450ms)!
    fireEvent.change(within(article).getByLabelText('Answer'), { target: { value: 'not_proved' } })
    fireEvent.keyDown(answerBtn, { key: 'Enter' })
    const confirmBtn3 = within(screen.getByRole('group', { name: /Confirm: record this answer/ }))
      .getByRole('button', { name: /Confirm: record this answer/ })
    act(() => { confirmBtn3.focus() })
    fireEvent.click(confirmBtn3)
    await settle()
    expect(posts).toHaveLength(2)
  })

  it('Hazard 2 (Cancel becomes Confirm on 1024->1280 resize while Cancel holds focus): blocks mouse & touch at (355, 670) both <450ms and >2000ms after resize; allows deliberate mouse re-aim and keyboard Tab+Enter', async () => {
    const posts: string[] = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      if (init?.method === 'POST') {
        posts.push(String(input))
        return jsonReply({ answer_class: 'not_proved' })
      }
      return jsonReply(makeListing())
    })

    render(<RecordRequests seat={SEAT} />)
    const article = await screen.findByRole('article')
    fireEvent.change(within(article).getByLabelText('Answer'), { target: { value: 'not_proved' } })

    vi.useFakeTimers()
    const answerBtn = within(article).getByRole('button', { name: /Hold to record this answer/ })

    // 1. Mouse case: Cancel holds focus, mouse aimed at (355, 670), 1024 -> 1280 resize occurs,
    //    then click lands on Confirm at (355, 670) BOTH at +200ms and at +2500ms -> 0 POSTs!
    fireEvent.keyDown(answerBtn, { key: 'Enter' })
    const group = screen.getByRole('group', { name: /Confirm: record this answer/ })
    const confirmBtn = within(group).getByRole('button', { name: /Confirm: record this answer/ })
    const cancelBtn = within(group).getByRole('button', { name: 'Cancel' })

    act(() => { cancelBtn.focus() })
    expect(document.activeElement).toBe(cancelBtn)
    fireEvent.pointerMove(window, { pointerId: 1, pointerType: 'mouse', isPrimary: true, clientX: 355, clientY: 670 })
    fireEvent(window, new Event('resize'))

    // +200ms (<450ms): blocked, focus stays on Cancel!
    await act(async () => { await vi.advanceTimersByTimeAsync(200) })
    fireEvent.pointerDown(confirmBtn, { button: 0, pointerId: 1, pointerType: 'mouse', isPrimary: true, clientX: 355, clientY: 670 })
    fireEvent.mouseDown(confirmBtn, { button: 0, clientX: 355, clientY: 670 })
    fireEvent.pointerUp(confirmBtn, { button: 0, pointerId: 1, pointerType: 'mouse', isPrimary: true, clientX: 355, clientY: 670 })
    fireEvent.click(confirmBtn, { clientX: 355, clientY: 670 })
    await settle()
    expect(posts).toEqual([])
    expect(document.activeElement).toBe(cancelBtn)

    // Re-trigger resize, wait >2000ms (>450ms!) with zero intervening pointermove -> STILL blocked!
    fireEvent(window, new Event('resize'))
    await act(async () => { await vi.advanceTimersByTimeAsync(2500) })
    fireEvent.pointerDown(confirmBtn, { button: 0, pointerId: 1, pointerType: 'mouse', isPrimary: true, clientX: 355, clientY: 670 })
    fireEvent.mouseDown(confirmBtn, { button: 0, clientX: 355, clientY: 670 })
    fireEvent.pointerUp(confirmBtn, { button: 0, pointerId: 1, pointerType: 'mouse', isPrimary: true, clientX: 355, clientY: 670 })
    fireEvent.click(confirmBtn, { clientX: 355, clientY: 670 })
    await settle()
    expect(posts).toEqual([])
    expect(document.activeElement).toBe(cancelBtn)

    // 2. Touch case (no prior pointermove!): Cancel has focus, resize happens, wait 2500ms,
    //    touch tap hits Confirm at (355, 670) -> BLOCKED (0 POSTs)!
    fireEvent.click(cancelBtn)
    fireEvent.keyDown(answerBtn, { key: 'Enter' })
    const groupTouch = screen.getByRole('group', { name: /Confirm: record this answer/ })
    const confirmTouch = within(groupTouch).getByRole('button', { name: /Confirm: record this answer/ })
    const cancelTouch = within(groupTouch).getByRole('button', { name: 'Cancel' })
    act(() => { cancelTouch.focus() })
    fireEvent(window, new Event('resize'))
    await act(async () => { await vi.advanceTimersByTimeAsync(2500) })
    fireEvent.pointerDown(confirmTouch, { button: 0, pointerId: 7, pointerType: 'touch', isPrimary: true, clientX: 355, clientY: 670 })
    fireEvent.pointerUp(confirmTouch, { button: 0, pointerId: 7, pointerType: 'touch', isPrimary: true, clientX: 355, clientY: 670 })
    fireEvent.click(confirmTouch, { clientX: 355, clientY: 670 })
    await settle()
    expect(posts).toEqual([])
    expect(document.activeElement).toBe(cancelTouch)

    // 3. Deliberate mouse re-aim (>8px pointermove) after resize + post-settle click -> commits 1 POST!
    fireEvent.pointerMove(window, { pointerId: 1, pointerType: 'mouse', isPrimary: true, clientX: 355, clientY: 670 })
    fireEvent(window, new Event('resize'))
    await act(async () => { await vi.advanceTimersByTimeAsync(500) })
    fireEvent.pointerMove(window, { pointerId: 1, pointerType: 'mouse', isPrimary: true, clientX: 430, clientY: 670 })
    fireEvent.pointerDown(confirmTouch, { button: 0, pointerId: 1, pointerType: 'mouse', isPrimary: true, clientX: 430, clientY: 670 })
    fireEvent.mouseDown(confirmTouch, { button: 0, clientX: 430, clientY: 670 })
    fireEvent.pointerUp(confirmTouch, { button: 0, pointerId: 1, pointerType: 'mouse', isPrimary: true, clientX: 430, clientY: 670 })
    fireEvent.click(confirmTouch, { clientX: 430, clientY: 670 })
    await settle()
    expect(posts).toEqual([`/api/console/record-requests/${REQ_1_ID}/answer`])

    // 4. Deliberate keyboard Tab to Confirm + Enter immediately after resize -> commits 1 POST!
    fireEvent.change(within(article).getByLabelText('Answer'), { target: { value: 'not_proved' } })
    fireEvent.keyDown(answerBtn, { key: 'Enter' })
    const groupKb = screen.getByRole('group', { name: /Confirm: record this answer/ })
    const confirmKb = within(groupKb).getByRole('button', { name: /Confirm: record this answer/ })
    const cancelKb = within(groupKb).getByRole('button', { name: 'Cancel' })
    act(() => { cancelKb.focus() })
    fireEvent(window, new Event('resize'))
    act(() => { confirmKb.focus() })
    fireEvent.click(confirmKb)
    await settle()
    expect(posts).toHaveLength(2)
  })

  it('P2 Space keyUp mid-pointer-hold does not cancel the active pointer hold or clear activePointerId', async () => {
    const posts: string[] = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      if (init?.method === 'POST') {
        posts.push(String(input))
        return jsonReply({ answer_class: 'not_proved' })
      }
      return jsonReply(makeListing())
    })

    render(<RecordRequests seat={SEAT} />)
    const article = await screen.findByRole('article')
    fireEvent.change(within(article).getByLabelText('Answer'), { target: { value: 'not_proved' } })
    const answerBtn = within(article).getByRole('button', { name: /Hold to record this answer/ })

    vi.useFakeTimers()
    fireEvent.pointerDown(answerBtn, { button: 0, pointerId: 11, pointerType: 'mouse', isPrimary: true })
    await act(async () => { await vi.advanceTimersByTimeAsync(300) })
    // Stray Space keyUp while pointer hold is active must NOT abort the pointer hold!
    fireEvent.keyUp(answerBtn, { key: ' ' })
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS - 300) })
    expect(posts).toEqual([`/api/console/record-requests/${REQ_1_ID}/answer`])
  })

  it('Hazard 3 (no layout jump after 409): pointerDown, short tap openStep, cancelled press, and in-flight hold keep refusal banner stable until new response settles or input is edited', async () => {
    let pending = deferred<Response>()
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (_input, init) => {
      if (init?.method === 'POST') return pending.promise
      return jsonReply(makeListing())
    })

    render(<RecordRequests seat={SEAT} />)
    const article = await screen.findByRole('article')
    fireEvent.change(within(article).getByLabelText('Answer'), { target: { value: 'not_proved' } })
    const status = screen.getByRole('status')
    const answerBtn = within(article).getByRole('button', { name: /Hold to record this answer/ })

    vi.useFakeTimers()
    // Produce a 409 refusal via 900ms hold.
    fireEvent.pointerDown(answerBtn, { button: 0, pointerId: 1, pointerType: 'touch', isPrimary: true })
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS) })
    fireEvent.pointerUp(window, { button: 0, pointerId: 1, pointerType: 'touch', isPrimary: true })
    await act(async () => {
      pending.resolve(jsonReply({ detail: 'conflict' }, 409))
      await vi.advanceTimersByTimeAsync(0)
    })
    expect(status.textContent).toContain('Refused:')

    // 1. Fresh short tap on Answer: pointerDown AND click/openStep MUST keep refusal banner
    //    stable in place (preventing the 67px vertical jump that shifted Pass into aim).
    fireEvent.pointerDown(answerBtn, { button: 0, pointerId: 2, pointerType: 'touch', isPrimary: true, clientX: 287, clientY: 561 })
    await act(async () => { await vi.advanceTimersByTimeAsync(50) })
    expect(status.textContent).toContain('Refused:')
    fireEvent.pointerUp(answerBtn, { button: 0, pointerId: 2, pointerType: 'touch', isPrimary: true, clientX: 287, clientY: 561 })
    fireEvent.click(answerBtn, { clientX: 287, clientY: 561 })
    expect(screen.getByRole('group', { name: /Confirm: record this answer/ })).toBeTruthy()
    expect(status.textContent).toContain('Refused:')
    fireEvent.click(screen.getByRole('button', { name: 'Cancel' }))
    expect(status.textContent).toContain('Refused:')

    // 2. Cancelled press also keeps refusal banner stable in place.
    fireEvent.pointerDown(answerBtn, { button: 0, pointerId: 3, pointerType: 'touch', isPrimary: true })
    await act(async () => { await vi.advanceTimersByTimeAsync(200) })
    fireEvent.pointerCancel(answerBtn, { pointerId: 3, pointerType: 'touch', isPrimary: true })
    expect(status.textContent).toContain('Refused:')

    // 3. Full 900ms hold keeps refusal banner in place while in flight, then replaces it atomically on 200 OK!
    pending = deferred<Response>()
    fireEvent.pointerDown(answerBtn, { button: 0, pointerId: 4, pointerType: 'touch', isPrimary: true })
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS) })
    expect(status.textContent).toContain('Refused:')
    await act(async () => {
      pending.resolve(jsonReply({ answer_class: 'not_proved' }, 200))
      await vi.advanceTimersByTimeAsync(0)
    })
    expect(status.textContent).toContain('Answer recorded for aaaaaaaa.')
  })

  it('Side-Kick Finding 1: off-button window pointerup, window blur, and document hidden cancel active 900ms pointer and Space holds', async () => {
    const posts: string[] = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      if (init?.method === 'POST') {
        posts.push(String(input))
        return jsonReply({ answered: 1 })
      }
      return jsonReply(makeListing([makeRequest()], [{
        flood_id: FLOOD_ID,
        reference: 'ffffffff',
        opened_at: '2026-11-25T02:00:00+00:00',
        marked: 2,
        unanswered: 2,
      }]))
    })

    render(<RecordRequests seat={SEAT} />)
    const article = await screen.findByRole('article')
    fireEvent.change(within(article).getByLabelText('Reason to pass'), { target: { value: 'may_concern_me' } })
    const passBtn = within(article).getByRole('button', { name: /Hold to pass to the backup/ })
    const floodBulk = screen.getByRole('button', { name: /Hold to close the flood and answer/ })

    vi.useFakeTimers()
    // 1. Off-button window pointerup (e.g. layout shift moved button away) cancels active 900ms pointer hold!
    fireEvent.pointerDown(passBtn, { button: 0, pointerId: 21, pointerType: 'touch', isPrimary: true })
    await act(async () => { await vi.advanceTimersByTimeAsync(300) })
    fireEvent.pointerUp(document.body, { button: 0, pointerId: 21, pointerType: 'touch', isPrimary: true })
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS) })
    expect(posts).toEqual([])

    // 2. Window blur cancels active Flood bulk pointer hold AND Space hold!
    fireEvent.pointerDown(floodBulk, { button: 0, pointerId: 22, pointerType: 'mouse', isPrimary: true })
    await act(async () => { await vi.advanceTimersByTimeAsync(300) })
    fireEvent(window, new Event('blur'))
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS) })
    expect(posts).toEqual([])

    act(() => { passBtn.focus() })
    fireEvent.keyDown(passBtn, { key: ' ' })
    await act(async () => { await vi.advanceTimersByTimeAsync(300) })
    fireEvent(window, new Event('blur'))
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS) })
    expect(posts).toEqual([])

    // 3. Document visibilitychange (tab hidden) cancels active Space hold!
    fireEvent.keyDown(passBtn, { key: ' ' })
    await act(async () => { await vi.advanceTimersByTimeAsync(300) })
    Object.defineProperty(document, 'hidden', { configurable: true, value: true })
    try {
      fireEvent(document, new Event('visibilitychange'))
    } finally {
      Object.defineProperty(document, 'hidden', { configurable: true, value: false })
    }
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS) })
    expect(posts).toEqual([])
  })

  it('Side-Kick Finding 2: real touch order pointerdown -> pointerup -> blur -> click on disabled sibling drains compat click, while explicit Cancel still allows immediate sibling click', async () => {
    const posts: string[] = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      if (init?.method === 'POST') posts.push(String(input))
      return jsonReply(makeListing())
    })

    render(<RecordRequests seat={SEAT} />)
    const article = await screen.findByRole('article')
    fireEvent.change(within(article).getByLabelText('Answer'), { target: { value: 'not_proved' } })
    fireEvent.change(within(article).getByLabelText('Reason to pass'), { target: { value: 'conflict_of_interest' } })

    vi.useFakeTimers()
    const answerBtn = within(article).getByRole('button', { name: /Hold to record this answer/ }) as HTMLButtonElement
    const passBtn = within(article).getByRole('button', { name: /Hold to pass to the backup/ }) as HTMLButtonElement
    const passActRow = passBtn.closest('.actrow') as HTMLElement

    // 1. Real touch order: pointerdown -> pointerup (while STILL blocked!) -> blur (closes Answer, unblocks Pass) -> click(Pass).
    fireEvent.click(answerBtn)
    const answerStep = screen.getByRole('group', { name: /Confirm: record this answer/ })
    expect(passBtn.disabled).toBe(true)

    fireEvent.pointerDown(passActRow, { button: 0, pointerId: 31, pointerType: 'touch', isPrimary: true })
    fireEvent.pointerUp(passActRow, { button: 0, pointerId: 31, pointerType: 'touch', isPrimary: true })
    expect(passBtn.disabled).toBe(true)
    fireEvent.blur(answerStep, { relatedTarget: null })
    expect(passBtn.disabled).toBe(false)
    fireEvent.click(passBtn)
    expect(screen.queryByRole('group', { name: /Confirm: pass to the backup/ })).toBeNull()
    expect(posts).toEqual([])

    // 2. Explicit Cancel still clears blocked drain immediately so immediate bare click on Pass succeeds!
    await freshTap(answerBtn)
    expect(passBtn.disabled).toBe(true)
    fireEvent.pointerDown(passActRow, { button: 0, pointerId: 32, pointerType: 'touch', isPrimary: true })
    fireEvent.pointerUp(passActRow, { button: 0, pointerId: 32, pointerType: 'touch', isPrimary: true })
    fireEvent.click(screen.getByRole('button', { name: 'Cancel' }))
    expect(passBtn.disabled).toBe(false)
    fireEvent.click(passBtn)
    expect(screen.getByRole('group', { name: /Confirm: pass to the backup/ })).toBeTruthy()
  })

  it('Side-Kick P2: repeated Space keydown calls preventDefault() to stop page scroll during 900ms hold', async () => {
    vi.spyOn(globalThis, 'fetch').mockResolvedValue(jsonReply(makeListing()))
    render(<RecordRequests seat={SEAT} />)
    const article = await screen.findByRole('article')
    fireEvent.change(within(article).getByLabelText('Answer'), { target: { value: 'not_proved' } })
    const answerBtn = within(article).getByRole('button', { name: /Hold to record this answer/ })

    vi.useFakeTimers()
    act(() => { answerBtn.focus() })
    fireEvent.keyDown(answerBtn, { key: ' ', repeat: false })
    const repeatEv = new KeyboardEvent('keydown', { key: ' ', repeat: true, bubbles: true, cancelable: true })
    fireEvent(answerBtn, repeatEv)
    expect(repeatEv.defaultPrevented).toBe(true)
    fireEvent.keyUp(answerBtn, { key: ' ' })
  })
})

describe('R4 audit regression witnesses — P1-1, P1-2 & P2-1', () => {
  it('P1-1: window blur and document hidden unconditionally clear Order B and blocked-pointer latches', async () => {
    let pending = deferred<Response>()
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (_input, init) => {
      if (init?.method === 'POST') return pending.promise
      return jsonReply(makeListing())
    })

    render(<RecordRequests seat={SEAT} />)
    const article = await screen.findByRole('article')
    fireEvent.change(within(article).getByLabelText('Answer'), { target: { value: 'not_proved' } })
    fireEvent.change(within(article).getByLabelText('Reason to pass'), { target: { value: 'conflict_of_interest' } })

    vi.useFakeTimers()
    const answerBtn = within(article).getByRole('button', { name: /Hold to record this answer/ }) as HTMLButtonElement
    const passBtn = within(article).getByRole('button', { name: /Hold to pass to the backup/ }) as HTMLButtonElement
    const passActRow = passBtn.closest('.actrow') as HTMLElement

    // 1. Order B + window blur (Alt-Tab & off-window release while POST in flight):
    //    returning and receiving mouse pointerUp(pointerId=1) on Pass must NOT arm
    //    suppressSingleClickUntil and swallow the next bare click!
    fireEvent.pointerDown(passBtn, { button: 0, pointerId: 1, pointerType: 'mouse', isPrimary: true })
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS) })
    expect(passBtn.disabled).toBe(true)
    fireEvent(window, new Event('blur'))
    await act(async () => {
      pending.resolve(jsonReply({ detail: 'conflict' }, 409))
      await vi.advanceTimersByTimeAsync(0)
    })
    expect(passBtn.disabled).toBe(false)
    fireEvent.pointerUp(passBtn, { button: 0, pointerId: 1, pointerType: 'mouse', isPrimary: true })
    fireEvent.click(passBtn)
    expect(screen.getByRole('group', { name: /Confirm: pass to the backup/ })).toBeTruthy()
    fireEvent.click(screen.getByRole('button', { name: 'Cancel' }))

    // 2. Order B + document.hidden visibilitychange clears latch identically.
    pending = deferred<Response>()
    fireEvent.pointerDown(passBtn, { button: 0, pointerId: 1, pointerType: 'mouse', isPrimary: true })
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS) })
    expect(passBtn.disabled).toBe(true)
    Object.defineProperty(document, 'hidden', { configurable: true, value: true })
    try {
      fireEvent(document, new Event('visibilitychange'))
    } finally {
      Object.defineProperty(document, 'hidden', { configurable: true, value: false })
    }
    await act(async () => {
      pending.resolve(jsonReply({ detail: 'conflict' }, 409))
      await vi.advanceTimersByTimeAsync(0)
    })
    expect(passBtn.disabled).toBe(false)
    fireEvent.pointerUp(passBtn, { button: 0, pointerId: 1, pointerType: 'mouse', isPrimary: true })
    fireEvent.click(passBtn)
    expect(screen.getByRole('group', { name: /Confirm: pass to the backup/ })).toBeTruthy()
    fireEvent.click(screen.getByRole('button', { name: 'Cancel' }))

    // 3. Blocked-pointer latch + window blur: pressing disabled Pass .actrow then
    //    Alt-Tabbing must NOT leave blockedPointerActive stuck true across explicit Cancel!
    fireEvent.click(answerBtn)
    expect(passBtn.disabled).toBe(true)
    fireEvent.pointerDown(passActRow, { button: 0, pointerId: 1, pointerType: 'mouse', isPrimary: true })
    fireEvent(window, new Event('blur'))
    fireEvent.click(screen.getByRole('button', { name: 'Cancel' }))
    expect(passBtn.disabled).toBe(false)
    fireEvent.click(passBtn)
    expect(screen.getByRole('group', { name: /Confirm: pass to the backup/ })).toBeTruthy()
  })

  it('P1-2: 1px mouse micro-jitter after keyboard-opened resize never disarms Hazard 2; >8px re-aim commits', async () => {
    const posts: string[] = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      if (init?.method === 'POST') {
        posts.push(String(input))
        return jsonReply({ answer_class: 'not_proved' })
      }
      return jsonReply(makeListing())
    })

    render(<RecordRequests seat={SEAT} />)
    const article = await screen.findByRole('article')
    fireEvent.change(within(article).getByLabelText('Answer'), { target: { value: 'not_proved' } })
    const answerBtn = within(article).getByRole('button', { name: /Hold to record this answer/ })

    vi.useFakeTimers()
    // 1. Parked cursor with no prior pointermove (jsdom 0x0 rect): resize, wait >2s,
    //    1px mouse micro-jitter (355,670) -> (355,671) must STILL block Confirm!
    fireEvent.keyDown(answerBtn, { key: 'Enter' })
    const group1 = screen.getByRole('group', { name: /Confirm: record this answer/ })
    const confirm1 = within(group1).getByRole('button', { name: /Confirm: record this answer/ })
    const cancel1 = within(group1).getByRole('button', { name: 'Cancel' })
    act(() => { cancel1.focus() })
    fireEvent(window, new Event('resize'))
    await act(async () => { await vi.advanceTimersByTimeAsync(2500) })

    fireEvent.pointerMove(window, { pointerId: 1, pointerType: 'mouse', isPrimary: true, clientX: 355, clientY: 670 })
    fireEvent.pointerMove(window, { pointerId: 1, pointerType: 'mouse', isPrimary: true, clientX: 355, clientY: 671 })
    fireEvent.pointerDown(confirm1, { button: 0, pointerId: 1, pointerType: 'mouse', isPrimary: true, clientX: 355, clientY: 671 })
    fireEvent.mouseDown(confirm1, { button: 0, clientX: 355, clientY: 671 })
    fireEvent.pointerUp(confirm1, { button: 0, pointerId: 1, pointerType: 'mouse', isPrimary: true, clientX: 355, clientY: 671 })
    fireEvent.click(confirm1, { clientX: 355, clientY: 671 })
    await settle()
    expect(posts).toEqual([])
    expect(document.activeElement).toBe(cancel1)

    // Deliberate >8px mouse travel after a fresh resize + post-settle click commits 1 POST.
    fireEvent(window, new Event('resize'))
    await act(async () => { await vi.advanceTimersByTimeAsync(500) })
    fireEvent.pointerMove(window, { pointerId: 1, pointerType: 'mouse', isPrimary: true, clientX: 430, clientY: 670 })
    fireEvent.pointerDown(confirm1, { button: 0, pointerId: 1, pointerType: 'mouse', isPrimary: true, clientX: 430, clientY: 670 })
    fireEvent.mouseDown(confirm1, { button: 0, clientX: 430, clientY: 670 })
    fireEvent.pointerUp(confirm1, { button: 0, pointerId: 1, pointerType: 'mouse', isPrimary: true, clientX: 430, clientY: 670 })
    fireEvent.click(confirm1, { clientX: 430, clientY: 670 })
    await settle()
    expect(posts).toEqual([`/api/console/record-requests/${REQ_1_ID}/answer`])

    // 2. Real-browser non-zero pre-resize Cancel rect centered at (355, 670), shifted to
    //    (480, 670) on resize: 1px micro-jitter at (355, 671) stays blocked, while a
    //    single deliberate move to (430, 670) (>8px from Cancel's pre-resize center) clears!
    fireEvent.change(within(article).getByLabelText('Answer'), { target: { value: 'proofing_needed' } })
    fireEvent.keyDown(answerBtn, { key: 'Enter' })
    const group2 = screen.getByRole('group', { name: /Confirm: record this answer/ })
    const confirm2 = within(group2).getByRole('button', { name: /Confirm: record this answer/ })
    const cancel2 = within(group2).getByRole('button', { name: 'Cancel' })
    let cancelLeft = 305
    vi.spyOn(cancel2, 'getBoundingClientRect').mockImplementation(() => ({
      x: cancelLeft,
      y: 650,
      top: 650,
      bottom: 690,
      left: cancelLeft,
      right: cancelLeft + 100,
      width: 100,
      height: 40,
      toJSON: () => ({}),
    }))
    act(() => { cancel2.focus() })
    // Simulate 1024 -> 1280 layout shift moving Cancel right to center (480, 670) before resize fires.
    cancelLeft = 430
    fireEvent(window, new Event('resize'))
    await act(async () => { await vi.advanceTimersByTimeAsync(2500) })

    // 1px micro-jitter near pre-resize Cancel center (355, 670) must remain blocked!
    fireEvent.pointerMove(window, { pointerId: 1, pointerType: 'mouse', isPrimary: true, clientX: 355, clientY: 671 })
    fireEvent.pointerDown(confirm2, { button: 0, pointerId: 1, pointerType: 'mouse', isPrimary: true, clientX: 355, clientY: 671 })
    fireEvent.mouseDown(confirm2, { button: 0, clientX: 355, clientY: 671 })
    fireEvent.pointerUp(confirm2, { button: 0, pointerId: 1, pointerType: 'mouse', isPrimary: true, clientX: 355, clientY: 671 })
    fireEvent.click(confirm2, { clientX: 355, clientY: 671 })
    await settle()
    expect(posts).toHaveLength(1)
    expect(document.activeElement).toBe(cancel2)

    // Single deliberate move away from Cancel's center (75px > 8px) clears and commits!
    fireEvent.click(cancel2)
    fireEvent.keyDown(answerBtn, { key: 'Enter' })
    const group3 = screen.getByRole('group', { name: /Confirm: record this answer/ })
    const confirm3 = within(group3).getByRole('button', { name: /Confirm: record this answer/ })
    const cancel3 = within(group3).getByRole('button', { name: 'Cancel' })
    let cancel3Left = 305
    vi.spyOn(cancel3, 'getBoundingClientRect').mockImplementation(() => ({
      x: cancel3Left,
      y: 650,
      top: 650,
      bottom: 690,
      left: cancel3Left,
      right: cancel3Left + 100,
      width: 100,
      height: 40,
      toJSON: () => ({}),
    }))
    act(() => { cancel3.focus() })
    cancel3Left = 430
    fireEvent(window, new Event('resize'))
    await act(async () => { await vi.advanceTimersByTimeAsync(500) })
    fireEvent.pointerMove(window, { pointerId: 1, pointerType: 'mouse', isPrimary: true, clientX: 430, clientY: 670 })
    fireEvent.pointerDown(confirm3, { button: 0, pointerId: 1, pointerType: 'mouse', isPrimary: true, clientX: 430, clientY: 670 })
    fireEvent.mouseDown(confirm3, { button: 0, clientX: 430, clientY: 670 })
    fireEvent.pointerUp(confirm3, { button: 0, pointerId: 1, pointerType: 'mouse', isPrimary: true, clientX: 430, clientY: 670 })
    fireEvent.click(confirm3, { clientX: 430, clientY: 670 })
    await settle()
    expect(posts).toHaveLength(2)
  })

  it('P2-1: secondary finger pointerup off-button never clears Finger 1 blocked settle-window state on Confirm', async () => {
    const posts: string[] = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      if (init?.method === 'POST') {
        posts.push(String(input))
        return jsonReply({ answer_class: 'not_proved' })
      }
      return jsonReply(makeListing())
    })

    render(<RecordRequests seat={SEAT} />)
    const article = await screen.findByRole('article')
    fireEvent.change(within(article).getByLabelText('Answer'), { target: { value: 'not_proved' } })
    const answerBtn = within(article).getByRole('button', { name: /Hold to record this answer/ })

    vi.useFakeTimers()
    fireEvent.pointerDown(answerBtn, { button: 0, pointerId: 1, pointerType: 'touch', isPrimary: true, clientX: 117, clientY: 301 })
    fireEvent.pointerUp(answerBtn, { button: 0, pointerId: 1, pointerType: 'touch', isPrimary: true, clientX: 117, clientY: 301 })
    fireEvent.click(answerBtn, { clientX: 117, clientY: 301 })
    const confirmBtn = within(screen.getByRole('group', { name: /Confirm: record this answer/ }))
      .getByRole('button', { name: /Confirm: record this answer/ })

    // At t=400ms (inside 450ms settle window), Finger 1 presses Confirm at a distinct point (210, 360) -> blocked=true.
    await act(async () => { await vi.advanceTimersByTimeAsync(400) })
    fireEvent.pointerDown(confirmBtn, { button: 0, pointerId: 1, pointerType: 'touch', isPrimary: true, clientX: 210, clientY: 360 })

    // Secondary Finger 2 lifts off document.body -> must NOT wipe Finger 1's blocked confirmPointerActRef!
    fireEvent.pointerUp(document.body, { button: 0, pointerId: 2, pointerType: 'touch', isPrimary: false })

    // At t=500ms (past 450ms settle window), Finger 1 lifts on Confirm and emits click -> MUST STILL BE BLOCKED!
    await act(async () => { await vi.advanceTimersByTimeAsync(100) })
    fireEvent.pointerUp(confirmBtn, { button: 0, pointerId: 1, pointerType: 'touch', isPrimary: true, clientX: 210, clientY: 360 })
    fireEvent.click(confirmBtn, { clientX: 210, clientY: 360 })
    await settle()
    expect(posts).toEqual([])
  })
})

describe('R5 live Chromium 161 reflow witnesses — Finding A & Finding B', () => {
  it('Finding A: unknown pointer origin parked off-center inside Cancel (309..401) + 1px travel (375,671) and points x=363/364/375 stay blocked after 1024->1280 resize; genuine re-aim outside former Cancel (220,670) commits', async () => {
    const posts: string[] = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      if (init?.method === 'POST') {
        posts.push(String(input))
        return jsonReply({ answer_class: 'not_proved' })
      }
      return jsonReply(makeListing())
    })

    render(<RecordRequests seat={SEAT} />)
    const article = await screen.findByRole('article')
    fireEvent.change(within(article).getByLabelText('Answer'), { target: { value: 'not_proved' } })
    const answerBtn = within(article).getByRole('button', { name: /Hold to record this answer/ })

    vi.useFakeTimers()
    // Unknown pointer origin (parked at (375, 670) before opening confirm step — zero prior pointermove).
    fireEvent.keyDown(answerBtn, { key: 'Enter' })
    const group = screen.getByRole('group', { name: /Confirm: record this answer/ })
    const confirmBtn = within(group).getByRole('button', { name: /Confirm: record this answer/ })
    const cancelBtn = within(group).getByRole('button', { name: 'Cancel' })

    // Pre-resize 1024 layout: Cancel spans x: 309.30..400.88, y: 645.69..693.66 (center 355, 670).
    let cancelBox = { left: 309.3, top: 645.69, right: 400.88, bottom: 693.66, width: 91.58, height: 47.97 }
    vi.spyOn(cancelBtn, 'getBoundingClientRect').mockImplementation(() => ({
      x: cancelBox.left,
      y: cancelBox.top,
      ...cancelBox,
      toJSON: () => ({}),
    }))
    act(() => { cancelBtn.focus() })
    expect(document.activeElement).toBe(cancelBtn)

    // Viewport widens 1024 -> 1280: Confirm now covers x: 171..425.11, Cancel shifts right.
    cancelBox = { left: 435.0, top: 645.89, right: 526.58, bottom: 693.86, width: 91.58, height: 47.97 }
    fireEvent(window, new Event('resize'))

    // 1px actual travel (375, 670) -> (375, 671), wait 610ms, click -> MUST NOT POST!
    fireEvent.pointerMove(window, { pointerId: 1, pointerType: 'mouse', isPrimary: true, clientX: 375, clientY: 671 })
    await act(async () => { await vi.advanceTimersByTimeAsync(610) })
    fireEvent.pointerDown(confirmBtn, { button: 0, pointerId: 1, pointerType: 'mouse', isPrimary: true, clientX: 375, clientY: 671 })
    fireEvent.mouseDown(confirmBtn, { button: 0, clientX: 375, clientY: 671 })
    fireEvent.pointerUp(confirmBtn, { button: 0, pointerId: 1, pointerType: 'mouse', isPrimary: true, clientX: 375, clientY: 671 })
    fireEvent.click(confirmBtn, { clientX: 375, clientY: 671 })
    await settle()
    expect(posts).toEqual([])
    expect(document.activeElement).toBe(cancelBtn)

    // Points x=363 and x=364 inside former Cancel (309.30..400.88) also stay blocked!
    for (const x of [363, 364, 375]) {
      await act(async () => { await vi.advanceTimersByTimeAsync(500) })
      fireEvent.pointerMove(window, { pointerId: 1, pointerType: 'mouse', isPrimary: true, clientX: x, clientY: 670 })
      fireEvent.pointerDown(confirmBtn, { button: 0, pointerId: 1, pointerType: 'mouse', isPrimary: true, clientX: x, clientY: 670 })
      fireEvent.mouseDown(confirmBtn, { button: 0, clientX: x, clientY: 670 })
      fireEvent.pointerUp(confirmBtn, { button: 0, pointerId: 1, pointerType: 'mouse', isPrimary: true, clientX: x, clientY: 670 })
      fireEvent.click(confirmBtn, { clientX: x, clientY: 670 })
      await settle()
      expect(posts).toEqual([])
      expect(document.activeElement).toBe(cancelBtn)
    }

    // Genuine re-aim outside former Cancel onto Confirm's distinct area (220, 670) commits 1 POST!
    fireEvent.pointerMove(window, { pointerId: 1, pointerType: 'mouse', isPrimary: true, clientX: 220, clientY: 670 })
    fireEvent.pointerDown(confirmBtn, { button: 0, pointerId: 1, pointerType: 'mouse', isPrimary: true, clientX: 220, clientY: 670 })
    fireEvent.mouseDown(confirmBtn, { button: 0, clientX: 220, clientY: 670 })
    fireEvent.pointerUp(confirmBtn, { button: 0, pointerId: 1, pointerType: 'mouse', isPrimary: true, clientX: 220, clientY: 670 })
    fireEvent.click(confirmBtn, { clientX: 220, clientY: 670 })
    await settle()
    expect(posts).toEqual([`/api/console/record-requests/${REQ_1_ID}/answer`])
  })

  it('Finding B: repeated touch & mouse taps/clicks at (355,670) inside former Cancel stay blocked across 50ms/695ms/1500ms; fresh-area touch tap (220,670), keyboard Enter, and bare AT click commit', async () => {
    const posts: string[] = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      if (init?.method === 'POST') {
        posts.push(String(input))
        return jsonReply({ answer_class: 'not_proved' })
      }
      return jsonReply(makeListing())
    })

    render(<RecordRequests seat={SEAT} />)
    const article = await screen.findByRole('article')
    fireEvent.change(within(article).getByLabelText('Answer'), { target: { value: 'not_proved' } })
    const answerBtn = within(article).getByRole('button', { name: /Hold to record this answer/ })

    vi.useFakeTimers()
    // 1. Touch repeated taps at (355, 670) inside former Cancel: 50ms, 695ms, 1500ms -> ALL blocked!
    fireEvent.keyDown(answerBtn, { key: 'Enter' })
    const groupTouch = screen.getByRole('group', { name: /Confirm: record this answer/ })
    const confirmTouch = within(groupTouch).getByRole('button', { name: /Confirm: record this answer/ })
    const cancelTouch = within(groupTouch).getByRole('button', { name: 'Cancel' })
    let cancelTouchBox = { left: 309.3, top: 645.69, right: 400.88, bottom: 693.66, width: 91.58, height: 47.97 }
    vi.spyOn(cancelTouch, 'getBoundingClientRect').mockImplementation(() => ({
      x: cancelTouchBox.left,
      y: cancelTouchBox.top,
      ...cancelTouchBox,
      toJSON: () => ({}),
    }))
    act(() => { cancelTouch.focus() })
    cancelTouchBox = { left: 435.0, top: 645.89, right: 526.58, bottom: 693.86, width: 91.58, height: 47.97 }
    fireEvent(window, new Event('resize'))

    for (const [idx, waitMs] of [[1, 50], [2, 645], [3, 805]] as const) {
      await act(async () => { await vi.advanceTimersByTimeAsync(waitMs) })
      fireEvent.pointerDown(confirmTouch, { button: 0, pointerId: idx, pointerType: 'touch', isPrimary: true, clientX: 355, clientY: 670 })
      fireEvent.pointerUp(confirmTouch, { button: 0, pointerId: idx, pointerType: 'touch', isPrimary: true, clientX: 355, clientY: 670 })
      fireEvent.click(confirmTouch, { clientX: 355, clientY: 670 })
      await settle()
      expect(posts).toEqual([])
      expect(document.activeElement).toBe(cancelTouch)
    }

    // Fresh touch tap on distinct Confirm area (220, 670) outside former Cancel commits 1 POST!
    fireEvent.pointerDown(confirmTouch, { button: 0, pointerId: 4, pointerType: 'touch', isPrimary: true, clientX: 220, clientY: 670 })
    fireEvent.pointerUp(confirmTouch, { button: 0, pointerId: 4, pointerType: 'touch', isPrimary: true, clientX: 220, clientY: 670 })
    fireEvent.click(confirmTouch, { clientX: 220, clientY: 670 })
    await settle()
    expect(posts).toEqual([`/api/console/record-requests/${REQ_1_ID}/answer`])

    // 2. Mouse repeated clicks at (355, 670) inside former Cancel: 50ms, 695ms, 1500ms -> ALL blocked!
    fireEvent.change(within(article).getByLabelText('Answer'), { target: { value: 'proofing_needed' } })
    fireEvent.keyDown(answerBtn, { key: 'Enter' })
    const groupMouse = screen.getByRole('group', { name: /Confirm: record this answer/ })
    const confirmMouse = within(groupMouse).getByRole('button', { name: /Confirm: record this answer/ })
    const cancelMouse = within(groupMouse).getByRole('button', { name: 'Cancel' })
    let cancelMouseBox = { left: 309.3, top: 645.69, right: 400.88, bottom: 693.66, width: 91.58, height: 47.97 }
    vi.spyOn(cancelMouse, 'getBoundingClientRect').mockImplementation(() => ({
      x: cancelMouseBox.left,
      y: cancelMouseBox.top,
      ...cancelMouseBox,
      toJSON: () => ({}),
    }))
    act(() => { cancelMouse.focus() })
    cancelMouseBox = { left: 435.0, top: 645.89, right: 526.58, bottom: 693.86, width: 91.58, height: 47.97 }
    fireEvent(window, new Event('resize'))

    for (const waitMs of [50, 645, 805]) {
      await act(async () => { await vi.advanceTimersByTimeAsync(waitMs) })
      fireEvent.pointerDown(confirmMouse, { button: 0, pointerId: 1, pointerType: 'mouse', isPrimary: true, clientX: 355, clientY: 670 })
      fireEvent.mouseDown(confirmMouse, { button: 0, clientX: 355, clientY: 670 })
      fireEvent.pointerUp(confirmMouse, { button: 0, pointerId: 1, pointerType: 'mouse', isPrimary: true, clientX: 355, clientY: 670 })
      fireEvent.click(confirmMouse, { clientX: 355, clientY: 670 })
      await settle()
      expect(posts).toHaveLength(1)
      expect(document.activeElement).toBe(cancelMouse)
    }

    // 3. Keyboard Tab -> Confirm -> Enter commits immediately with zero timing barrier!
    act(() => { confirmMouse.focus() })
    fireEvent.keyDown(confirmMouse, { key: 'Enter' })
    fireEvent.click(confirmMouse)
    await settle()
    expect(posts).toHaveLength(2)

    // 4. Bare AT click (no pointerdown, 0,0 coords) right after resize commits immediately!
    fireEvent.change(within(article).getByLabelText('Answer'), { target: { value: 'answered_after_proof' } })
    fireEvent.keyDown(answerBtn, { key: 'Enter' })
    const groupAt = screen.getByRole('group', { name: /Confirm: record this answer/ })
    const confirmAt = within(groupAt).getByRole('button', { name: /Confirm: record this answer/ })
    const cancelAt = within(groupAt).getByRole('button', { name: 'Cancel' })
    act(() => { cancelAt.focus() })
    fireEvent(window, new Event('resize'))
    fireEvent.click(confirmAt)
    await settle()
    expect(posts).toHaveLength(3)
  })

  it('Side-Kick R2-ATTACK-1: switching select at 899ms (hold) or before passive effects flush (confirm) never commits the unheld/unconfirmed payload', async () => {
    const posts: { url: string; body: unknown }[] = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      if (init?.method === 'POST') {
        posts.push({ url: String(input), body: init.body ? JSON.parse(String(init.body)) : null })
        return jsonReply({ ok: true })
      }
      return jsonReply(makeListing())
    })

    render(<RecordRequests seat={SEAT} />)
    const article = await screen.findByRole('article')
    const answerSelect = within(article).getByLabelText('Answer') as HTMLSelectElement
    fireEvent.change(answerSelect, { target: { value: 'proofing_needed' } })
    const answerBtn = within(article).getByRole('button', { name: /Hold to record this answer/ })

    vi.useFakeTimers()
    // 1. Active hold race: switch select at 899ms right before 900ms timer fires without
    //    waiting for passive useEffect flush -> MUST cancel/bail with 0 POSTs!
    fireEvent.pointerDown(answerBtn, { button: 0, pointerId: 1, pointerType: 'mouse', isPrimary: true })
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS - 1) })

    const setSelectNative = (el: HTMLSelectElement, next: string) => {
      Object.getOwnPropertyDescriptor(HTMLSelectElement.prototype, 'value')!.set!.call(el, next)
      el.dispatchEvent(new Event('change', { bubbles: true }))
    }

    const prevActEnv = (globalThis as { IS_REACT_ACT_ENVIRONMENT?: boolean }).IS_REACT_ACT_ENVIRONMENT
    ;(globalThis as { IS_REACT_ACT_ENVIRONMENT?: boolean }).IS_REACT_ACT_ENVIRONMENT = false
    try {
      // Simulate real React 19 production scheduling (bypassing RTL's act() wrapper):
      // native select change commits DOM + useLayoutEffect synchronously before passive useEffect flushes.
      setSelectNative(answerSelect, 'not_a_record_request')
      vi.advanceTimersByTime(1)
    } finally {
      ;(globalThis as { IS_REACT_ACT_ENVIRONMENT?: boolean }).IS_REACT_ACT_ENVIRONMENT = prevActEnv
    }
    await settle()
    expect(posts).toEqual([])

    // 2. Open confirmstep race: native select change + Confirm click before passive effects flush -> 0 POSTs!
    fireEvent.change(answerSelect, { target: { value: 'proofing_needed' } })
    fireEvent.keyDown(answerBtn, { key: 'Enter' })
    const confirmBtn = within(screen.getByRole('group', { name: /Confirm: record this answer/ }))
      .getByRole('button', { name: /Confirm: record this answer/ })
    ;(globalThis as { IS_REACT_ACT_ENVIRONMENT?: boolean }).IS_REACT_ACT_ENVIRONMENT = false
    try {
      setSelectNative(answerSelect, 'not_a_record_request')
      confirmBtn.click()
    } finally {
      ;(globalThis as { IS_REACT_ACT_ENVIRONMENT?: boolean }).IS_REACT_ACT_ENVIRONMENT = prevActEnv
    }
    await settle()
    expect(posts).toEqual([])
  })

  it('Side-Kick R2-ATTACK-3a & 3b: WebKit compat mousedown >50ms after pointerdown does not overwrite blocked=true, and 460ms hesitant touch focus does not wipe openTapPoint/reflowStaleAim', async () => {
    const posts: string[] = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      if (init?.method === 'POST') {
        posts.push(String(input))
        return jsonReply({ answer_class: 'not_proved' })
      }
      return jsonReply(makeListing())
    })

    render(<RecordRequests seat={SEAT} />)
    const article = await screen.findByRole('article')
    fireEvent.change(within(article).getByLabelText('Answer'), { target: { value: 'not_proved' } })
    const answerBtn = within(article).getByRole('button', { name: /Hold to record this answer/ })

    vi.useFakeTimers()
    // 3a. WebKit compat mousedown arriving 100ms after blocked pointerdown (post-settle) MUST NOT overwrite blocked=true!
    fireEvent.pointerDown(answerBtn, { button: 0, pointerId: 1, pointerType: 'touch', isPrimary: true, clientX: 117, clientY: 301 })
    fireEvent.pointerUp(answerBtn, { button: 0, pointerId: 1, pointerType: 'touch', isPrimary: true, clientX: 117, clientY: 301 })
    fireEvent.click(answerBtn, { clientX: 117, clientY: 301 })
    const confirm1 = within(screen.getByRole('group', { name: /Confirm: record this answer/ }))
      .getByRole('button', { name: /Confirm: record this answer/ })

    await act(async () => { await vi.advanceTimersByTimeAsync(400) })
    fireEvent.pointerDown(confirm1, { button: 0, pointerId: 2, pointerType: 'touch', isPrimary: true, clientX: 210, clientY: 360 })
    await act(async () => { await vi.advanceTimersByTimeAsync(100) })
    fireEvent.pointerUp(confirm1, { button: 0, pointerId: 2, pointerType: 'touch', isPrimary: true, clientX: 210, clientY: 360 })
    // WebKit fires compat mousedown AFTER pointerup (100ms > 50ms after pointerdown)
    fireEvent.mouseDown(confirm1, { button: 0, clientX: 210, clientY: 360 })
    fireEvent.click(confirm1, { clientX: 210, clientY: 360 })
    await settle()
    expect(posts).toEqual([])

    // 3b. Hesitant 460ms finger press on Confirm at same openTapPoint (117, 301) followed by
    //     pointerup -> focus -> click MUST NOT let onFocus wipe openTapPointRef!
    await act(async () => { await vi.advanceTimersByTimeAsync(600) })
    fireEvent.pointerDown(confirm1, { button: 0, pointerId: 3, pointerType: 'touch', isPrimary: true, clientX: 117, clientY: 301 })
    await act(async () => { await vi.advanceTimersByTimeAsync(460) })
    fireEvent.pointerUp(confirm1, { button: 0, pointerId: 3, pointerType: 'touch', isPrimary: true, clientX: 117, clientY: 301 })
    act(() => { confirm1.focus() })
    // Even if another blocked click follows (no pendingPtr), openTapPointRef must not have been wiped by touch focus!
    // Verify reflowStaleAimRef is also preserved across a 460ms hesitant touch press after resize!
    fireEvent.click(confirm1, { clientX: 117, clientY: 301 })
    await settle()
    expect(posts).toEqual([])

    fireEvent.click(within(screen.getByRole('group', { name: /Confirm: record this answer/ }))
      .getByRole('button', { name: 'Cancel' }))
    fireEvent.keyDown(answerBtn, { key: 'Enter' })
    const group2 = screen.getByRole('group', { name: /Confirm: record this answer/ })
    const confirm2 = within(group2).getByRole('button', { name: /Confirm: record this answer/ })
    const cancel2 = within(group2).getByRole('button', { name: 'Cancel' })
    act(() => { cancel2.focus() })
    fireEvent(window, new Event('resize'))
    await act(async () => { await vi.advanceTimersByTimeAsync(2500) })

    fireEvent.pointerDown(confirm2, { button: 0, pointerId: 4, pointerType: 'touch', isPrimary: true, clientX: 355, clientY: 670 })
    await act(async () => { await vi.advanceTimersByTimeAsync(460) })
    fireEvent.pointerUp(confirm2, { button: 0, pointerId: 4, pointerType: 'touch', isPrimary: true, clientX: 355, clientY: 670 })
    act(() => { confirm2.focus() })
    fireEvent.click(confirm2, { clientX: 355, clientY: 670 })
    await settle()
    expect(posts).toEqual([])
    // Verify reflowStaleAimRef was NOT wiped by the hesitant touch focus: a subsequent click at (355, 670) is ALSO blocked!
    fireEvent.click(confirm2, { clientX: 355, clientY: 670 })
    await settle()
    expect(posts).toEqual([])
  })

  it('Side-Kick R2-ATTACK-4: contextmenu on Confirm and expired lost-click TTL never leave confirmPointerActRef latched to swallow bare AT clicks', async () => {
    const posts: string[] = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      if (init?.method === 'POST') {
        posts.push(String(input))
        return jsonReply({ answer_class: 'not_proved' })
      }
      return jsonReply(makeListing())
    })

    render(<RecordRequests seat={SEAT} />)
    const article = await screen.findByRole('article')
    fireEvent.change(within(article).getByLabelText('Answer'), { target: { value: 'not_proved' } })
    const answerBtn = within(article).getByRole('button', { name: /Hold to record this answer/ })

    vi.useFakeTimers()
    // 1. Blocked pointerdown + contextmenu + pointerup (no click) -> bare AT click (0,0) commits!
    fireEvent.keyDown(answerBtn, { key: 'Enter' })
    const confirm1 = within(screen.getByRole('group', { name: /Confirm: record this answer/ }))
      .getByRole('button', { name: /Confirm: record this answer/ })
    await act(async () => { await vi.advanceTimersByTimeAsync(200) })
    fireEvent.pointerDown(confirm1, { button: 0, pointerId: 5, pointerType: 'touch', isPrimary: true, clientX: 210, clientY: 360 })
    fireEvent.contextMenu(confirm1)
    fireEvent.pointerUp(confirm1, { button: 0, pointerId: 5, pointerType: 'touch', isPrimary: true, clientX: 210, clientY: 360 })

    // Bare AT click (no pointerdown, 0,0 coords) must NOT be swallowed!
    fireEvent.click(confirm1)
    await settle()
    expect(posts).toHaveLength(1)

    // 2. Blocked pointerdown + pointerup with lost click (NO contextmenu) -> after TTL (10s), bare AT click commits!
    fireEvent.change(within(article).getByLabelText('Answer'), { target: { value: 'proofing_needed' } })
    fireEvent.keyDown(answerBtn, { key: 'Enter' })
    const confirm2 = within(screen.getByRole('group', { name: /Confirm: record this answer/ }))
      .getByRole('button', { name: /Confirm: record this answer/ })
    await act(async () => { await vi.advanceTimersByTimeAsync(200) })
    fireEvent.pointerDown(confirm2, { button: 0, pointerId: 6, pointerType: 'touch', isPrimary: true, clientX: 210, clientY: 360 })
    fireEvent.pointerUp(confirm2, { button: 0, pointerId: 6, pointerType: 'touch', isPrimary: true, clientX: 210, clientY: 360 })
    await act(async () => { await vi.advanceTimersByTimeAsync(10_000) })
    fireEvent.click(confirm2)
    await settle()
    expect(posts).toHaveLength(2)
  })

  it('UI issue 563 (Pass 409 -> Answer): status sits below rows (zero button shift), and displaced sibling guard blocks holds/taps at Pass pre-refusal rect (+12px fuzz) while allowing deliberate Answer hold or keyboard Space', async () => {
    const posts: string[] = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      if (init?.method === 'POST') {
        const url = String(input)
        posts.push(url)
        if (url.endsWith('/pass')) return jsonReply({ detail: 'conflict' }, 409)
        return jsonReply({ answer_class: 'proofing_needed' })
      }
      return jsonReply(makeListing())
    })

    render(<RecordRequests seat={SEAT} />)
    const article = await screen.findByRole('article')
    const status = screen.getByRole('status')
    // Structural layout invariant: status banner renders AFTER request rows so growing
    // or clearing refusal text never shifts Answer or Pass vertically in document flow.
    expect(Boolean(article.compareDocumentPosition(status) & Node.DOCUMENT_POSITION_FOLLOWING)).toBe(true)

    fireEvent.change(within(article).getByLabelText('Answer'), { target: { value: 'proofing_needed' } })
    fireEvent.change(within(article).getByLabelText('Reason to pass'), { target: { value: 'conflict_of_interest' } })
    const answerBtn = within(article).getByRole('button', { name: /Hold to record this answer/ })
    const passBtn = within(article).getByRole('button', { name: /Hold to pass to the backup/ })

    // Pre-refusal Pass button geometry: y 560.45..622.14; simulated shifted Answer: y 500.80..562.48.
    vi.spyOn(passBtn, 'getBoundingClientRect').mockReturnValue({
      x: 200,
      y: 560.45,
      left: 200,
      top: 560.45,
      right: 400,
      bottom: 622.14,
      width: 200,
      height: 61.69,
      toJSON: () => ({}),
    })
    vi.spyOn(answerBtn, 'getBoundingClientRect').mockReturnValue({
      x: 200,
      y: 500.8,
      left: 200,
      top: 500.8,
      right: 400,
      bottom: 562.48,
      width: 200,
      height: 61.68,
      toJSON: () => ({}),
    })

    vi.useFakeTimers()
    // Hold Pass at (287, 561) for 900ms -> lift -> 409 refusal settles.
    fireEvent.pointerDown(passBtn, { button: 0, pointerId: 1, pointerType: 'touch', isPrimary: true, clientX: 287, clientY: 561 })
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS) })
    fireEvent.pointerUp(passBtn, { button: 0, pointerId: 1, pointerType: 'touch', isPrimary: true, clientX: 287, clientY: 561 })
    await settle()
    expect(posts).toEqual([`/api/console/record-requests/${REQ_1_ID}/pass`])

    // Defense-in-depth: even if layout shifted Answer onto (287, 561), holding or tapping Answer there MUST NOT act!
    fireEvent.pointerDown(answerBtn, { button: 0, pointerId: 2, pointerType: 'touch', isPrimary: true, clientX: 287, clientY: 561 })
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS + 50) })
    fireEvent.pointerUp(answerBtn, { button: 0, pointerId: 2, pointerType: 'touch', isPrimary: true, clientX: 287, clientY: 561 })
    fireEvent.click(answerBtn, { clientX: 287, clientY: 561 })
    expect(screen.queryByRole('group', { name: /Confirm: record this answer/ })).toBeNull()
    expect(posts).toEqual([`/api/console/record-requests/${REQ_1_ID}/pass`])

    // After another Pass 409, touch-fuzz margin 6px above Pass's old top edge (287, 555) MUST also be blocked!
    fireEvent.pointerDown(passBtn, { button: 0, pointerId: 3, pointerType: 'touch', isPrimary: true, clientX: 287, clientY: 561 })
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS) })
    fireEvent.pointerUp(passBtn, { button: 0, pointerId: 3, pointerType: 'touch', isPrimary: true, clientX: 287, clientY: 561 })
    await settle()
    fireEvent.pointerDown(answerBtn, { button: 0, pointerId: 4, pointerType: 'touch', isPrimary: true, clientX: 287, clientY: 555 })
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS + 50) })
    fireEvent.pointerUp(answerBtn, { button: 0, pointerId: 4, pointerType: 'touch', isPrimary: true, clientX: 287, clientY: 555 })
    fireEvent.click(answerBtn, { clientX: 287, clientY: 555 })
    expect(screen.queryByRole('group', { name: /Confirm: record this answer/ })).toBeNull()
    expect(posts).toEqual([
      `/api/console/record-requests/${REQ_1_ID}/pass`,
      `/api/console/record-requests/${REQ_1_ID}/pass`,
    ])

    // Deliberate hold on Answer away from Pass's old zone (287, 515) commits Answer on first try!
    fireEvent.pointerDown(answerBtn, { button: 0, pointerId: 5, pointerType: 'touch', isPrimary: true, clientX: 287, clientY: 515 })
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS) })
    fireEvent.pointerUp(answerBtn, { button: 0, pointerId: 5, pointerType: 'touch', isPrimary: true, clientX: 287, clientY: 515 })
    await settle()
    expect(posts).toEqual([
      `/api/console/record-requests/${REQ_1_ID}/pass`,
      `/api/console/record-requests/${REQ_1_ID}/pass`,
      `/api/console/record-requests/${REQ_1_ID}/answer`,
    ])

    // Trigger Pass 409 again, then verify keyboard Space hold on Answer still commits immediately!
    fireEvent.change(within(article).getByLabelText('Answer'), { target: { value: 'not_proved' } })
    fireEvent.pointerDown(passBtn, { button: 0, pointerId: 6, pointerType: 'touch', isPrimary: true, clientX: 287, clientY: 561 })
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS) })
    fireEvent.pointerUp(passBtn, { button: 0, pointerId: 6, pointerType: 'touch', isPrimary: true, clientX: 287, clientY: 561 })
    await settle()
    act(() => { answerBtn.focus() })
    fireEvent.keyDown(answerBtn, { key: ' ' })
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS) })
    await settle()
    expect(posts).toHaveLength(5)
  })

  it('UI issue 563 (3 stationary taps 570ms/574ms apart at same point): tap 1 opens, taps 2 & 3 stay blocked; deliberate tap >24px away commits', async () => {
    const posts: string[] = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      if (init?.method === 'POST') {
        posts.push(String(input))
        return jsonReply({ answer_class: 'proofing_needed' })
      }
      return jsonReply(makeListing())
    })

    render(<RecordRequests seat={SEAT} />)
    const article = await screen.findByRole('article')
    fireEvent.change(within(article).getByLabelText('Answer'), { target: { value: 'proofing_needed' } })
    const answerBtn = within(article).getByRole('button', { name: /Hold to record this answer/ })

    vi.useFakeTimers()
    // Tap #1 at (117, 301) opens .confirmstep.
    fireEvent.pointerDown(answerBtn, { button: 0, pointerId: 1, pointerType: 'touch', isPrimary: true, clientX: 117, clientY: 301 })
    fireEvent.pointerUp(answerBtn, { button: 0, pointerId: 1, pointerType: 'touch', isPrimary: true, clientX: 117, clientY: 301 })
    fireEvent.click(answerBtn, { clientX: 117, clientY: 301 })
    const confirmBtn = within(screen.getByRole('group', { name: /Confirm: record this answer/ }))
      .getByRole('button', { name: /Confirm: record this answer/ })

    // Tap #2 at (117, 301) 570ms later -> blocked WITHOUT clearing openTapPointRef!
    await act(async () => { await vi.advanceTimersByTimeAsync(570) })
    fireEvent.pointerDown(confirmBtn, { button: 0, pointerId: 2, pointerType: 'touch', isPrimary: true, clientX: 117, clientY: 301 })
    fireEvent.pointerUp(confirmBtn, { button: 0, pointerId: 2, pointerType: 'touch', isPrimary: true, clientX: 117, clientY: 301 })
    fireEvent.click(confirmBtn, { clientX: 117, clientY: 301 })
    await settle()
    expect(posts).toEqual([])

    // Tap #3 at (117, 301) 574ms later -> MUST STILL BE BLOCKED!
    await act(async () => { await vi.advanceTimersByTimeAsync(574) })
    fireEvent.pointerDown(confirmBtn, { button: 0, pointerId: 3, pointerType: 'touch', isPrimary: true, clientX: 117, clientY: 301 })
    fireEvent.pointerUp(confirmBtn, { button: 0, pointerId: 3, pointerType: 'touch', isPrimary: true, clientX: 117, clientY: 301 })
    fireEvent.click(confirmBtn, { clientX: 117, clientY: 301 })
    await settle()
    expect(posts).toEqual([])

    // Deliberate tap >24px away at (210, 360) commits 1 POST!
    fireEvent.pointerDown(confirmBtn, { button: 0, pointerId: 4, pointerType: 'touch', isPrimary: true, clientX: 210, clientY: 360 })
    fireEvent.pointerUp(confirmBtn, { button: 0, pointerId: 4, pointerType: 'touch', isPrimary: true, clientX: 210, clientY: 360 })
    fireEvent.click(confirmBtn, { clientX: 210, clientY: 360 })
    await settle()
    expect(posts).toEqual([`/api/console/record-requests/${REQ_1_ID}/answer`])
  })
})

describe('R6 Side-Kick R3 & UI scroll-before-resize witnesses — R3-ATTACK-1 through R3-ATTACK-5', () => {
  it('R3-ATTACK-1: 200px touchscreen drag-off cancels active 900ms hold under implicit touch capture, and 200ms off-button lift drains confirmstep', async () => {
    const posts: string[] = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      if (init?.method === 'POST') {
        posts.push(String(input))
        return jsonReply({ ok: true })
      }
      return jsonReply(makeListing())
    })

    render(<RecordRequests seat={SEAT} />)
    const article = await screen.findByRole('article')
    fireEvent.change(within(article).getByLabelText('Reason to pass'), { target: { value: 'conflict_of_interest' } })
    const passBtn = within(article).getByRole('button', { name: /Hold to pass to the backup/ })
    vi.spyOn(passBtn, 'getBoundingClientRect').mockReturnValue({
      x: 200, y: 560, left: 200, top: 560, right: 400, bottom: 620, width: 200, height: 60, toJSON: () => ({}),
    })

    vi.useFakeTimers()
    // 1. Touch drag 200px off-button while target stays passBtn (implicit touch capture, no pointerleave) -> 0 POSTs!
    fireEvent.pointerDown(passBtn, { button: 0, pointerId: 1, pointerType: 'touch', isPrimary: true, clientX: 287, clientY: 590 })
    await act(async () => { await vi.advanceTimersByTimeAsync(300) })
    fireEvent.pointerMove(passBtn, { pointerId: 1, pointerType: 'touch', isPrimary: true, clientX: 287, clientY: 350 })
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS) })
    expect(posts).toEqual([])

    // 2. Touch lift 200px off-button at 200ms (target still passBtn) -> drains compat click, 0 confirmsteps!
    fireEvent.pointerDown(passBtn, { button: 0, pointerId: 2, pointerType: 'touch', isPrimary: true, clientX: 287, clientY: 590 })
    await act(async () => { await vi.advanceTimersByTimeAsync(200) })
    fireEvent.pointerUp(passBtn, { button: 0, pointerId: 2, pointerType: 'touch', isPrimary: true, clientX: 287, clientY: 350 })
    fireEvent.click(passBtn, { clientX: 287, clientY: 350 })
    expect(screen.queryByRole('group', { name: /Confirm: pass to the backup/ })).toBeNull()
    expect(posts).toEqual([])
  })

  it('R3-ATTACK-2: 4px touch-fuzz outside Confirm preserves confirmPointerActRef across pointerup and blocks touch-adjusted focus+click from wiping Confirm guards', async () => {
    const posts: string[] = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      if (init?.method === 'POST') {
        posts.push(String(input))
        return jsonReply({ answer_class: 'not_proved' })
      }
      return jsonReply(makeListing())
    })

    render(<RecordRequests seat={SEAT} />)
    const article = await screen.findByRole('article')
    fireEvent.change(within(article).getByLabelText('Answer'), { target: { value: 'not_proved' } })
    const answerBtn = within(article).getByRole('button', { name: /Hold to record this answer/ })

    vi.useFakeTimers()
    // 1. Settle-window tap: pointerdown on Confirm at t=400ms, pointerup 4px outside Confirm on .confirmstep
    //    at t=500ms, followed by Blink touch-adjusted focus+click on Confirm -> MUST stay blocked!
    fireEvent.pointerDown(answerBtn, { button: 0, pointerId: 1, pointerType: 'touch', isPrimary: true, clientX: 117, clientY: 301 })
    fireEvent.pointerUp(answerBtn, { button: 0, pointerId: 1, pointerType: 'touch', isPrimary: true, clientX: 117, clientY: 301 })
    fireEvent.click(answerBtn, { clientX: 117, clientY: 301 })
    const group1 = screen.getByRole('group', { name: /Confirm: record this answer/ })
    const confirm1 = within(group1).getByRole('button', { name: /Confirm: record this answer/ })
    vi.spyOn(confirm1, 'getBoundingClientRect').mockReturnValue({
      x: 171, y: 645, left: 171, top: 645, right: 425, bottom: 693, width: 254, height: 48, toJSON: () => ({}),
    })

    await act(async () => { await vi.advanceTimersByTimeAsync(400) })
    fireEvent.pointerDown(confirm1, { button: 0, pointerId: 2, pointerType: 'touch', isPrimary: true, clientX: 210, clientY: 650 })
    await act(async () => { await vi.advanceTimersByTimeAsync(100) })
    fireEvent.pointerUp(group1, { button: 0, pointerId: 2, pointerType: 'touch', isPrimary: true, clientX: 210, clientY: 641 })
    act(() => { confirm1.focus() })
    fireEvent.click(confirm1, { clientX: 210, clientY: 641 })
    await settle()
    expect(posts).toEqual([])

    // 2. Touch pointerdown itself 4px outside Confirm on .confirmstep after resize + touch-adjusted focus+click -> MUST stay blocked!
    fireEvent.click(within(group1).getByRole('button', { name: 'Cancel' }))
    fireEvent.keyDown(answerBtn, { key: 'Enter' })
    const group2 = screen.getByRole('group', { name: /Confirm: record this answer/ })
    const confirm2 = within(group2).getByRole('button', { name: /Confirm: record this answer/ })
    const cancel2 = within(group2).getByRole('button', { name: 'Cancel' })
    vi.spyOn(confirm2, 'getBoundingClientRect').mockReturnValue({
      x: 171, y: 645, left: 171, top: 645, right: 425, bottom: 693, width: 254, height: 48, toJSON: () => ({}),
    })
    let cancel2Box = { left: 309, top: 645, right: 401, bottom: 693, width: 92, height: 48 }
    vi.spyOn(cancel2, 'getBoundingClientRect').mockImplementation(() => ({
      x: cancel2Box.left, y: cancel2Box.top, ...cancel2Box, toJSON: () => ({}),
    }))
    act(() => { cancel2.focus() })
    cancel2Box = { left: 435, top: 645, right: 527, bottom: 693, width: 92, height: 48 }
    fireEvent(window, new Event('resize'))
    await act(async () => { await vi.advanceTimersByTimeAsync(2500) })

    fireEvent.pointerDown(group2, { button: 0, pointerId: 3, pointerType: 'touch', isPrimary: true, clientX: 355, clientY: 641 })
    fireEvent.pointerUp(group2, { button: 0, pointerId: 3, pointerType: 'touch', isPrimary: true, clientX: 355, clientY: 641 })
    act(() => { confirm2.focus() })
    fireEvent.click(confirm2, { clientX: 355, clientY: 641 })
    await settle()
    expect(posts).toEqual([])

    // 3. Genuine keyboard Tab -> focus -> Enter still commits immediately!
    fireEvent.keyDown(window, { key: 'Tab' })
    act(() => { confirm2.focus() })
    fireEvent.keyDown(confirm2, { key: 'Enter' })
    fireEvent.click(confirm2)
    await settle()
    expect(posts).toHaveLength(1)
  })

  it('R3-ATTACK-3 & UI issue 563: scroll before resize (Cancel-focused or stepRef-focused) and multi-event resize keep scrolled Cancel rect protected', async () => {
    const posts: string[] = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      if (init?.method === 'POST') {
        posts.push(String(input))
        return jsonReply({ answer_class: 'not_proved' })
      }
      return jsonReply(makeListing())
    })

    render(<RecordRequests seat={SEAT} />)
    const article = await screen.findByRole('article')
    fireEvent.change(within(article).getByLabelText('Answer'), { target: { value: 'not_proved' } })
    const answerBtn = within(article).getByRole('button', { name: /Hold to record this answer/ })

    vi.useFakeTimers()
    // 1. Cancel focused (y 645..693) -> ArrowDown scroll moves Cancel to y 525..573 -> resize 1024->1280
    //    moves Confirm onto (355, 550) and Cancel right to x 435..527 -> touch (355, 550) AND 1px mouse
    //    (355, 551) + 606ms + click MUST BOTH BE BLOCKED!
    fireEvent.keyDown(answerBtn, { key: 'Enter' })
    const group1 = screen.getByRole('group', { name: /Confirm: record this answer/ })
    const confirm1 = within(group1).getByRole('button', { name: /Confirm: record this answer/ })
    const cancel1 = within(group1).getByRole('button', { name: 'Cancel' })
    let box1 = { left: 309, top: 645, right: 401, bottom: 693, width: 92, height: 48 }
    vi.spyOn(cancel1, 'getBoundingClientRect').mockImplementation(() => ({
      x: box1.left, y: box1.top, ...box1, toJSON: () => ({}),
    }))
    act(() => { cancel1.focus() })

    // Scroll 2908 -> 3028 (120px up in viewport): Cancel now spans y 525..573.
    box1 = { left: 309, top: 525, right: 401, bottom: 573, width: 92, height: 48 }
    fireEvent.scroll(window)

    // Resize 1024 -> 1280 (+ duplicate resize event): Cancel shifts right to x 435..527, Confirm covers (355, 550).
    box1 = { left: 435, top: 525, right: 527, bottom: 573, width: 92, height: 48 }
    fireEvent(window, new Event('resize'))
    fireEvent(window, new Event('resize'))

    // Touch at (355, 550) after 606ms -> BLOCKED!
    await act(async () => { await vi.advanceTimersByTimeAsync(606) })
    fireEvent.pointerDown(confirm1, { button: 0, pointerId: 1, pointerType: 'touch', isPrimary: true, clientX: 355, clientY: 550 })
    fireEvent.pointerUp(confirm1, { button: 0, pointerId: 1, pointerType: 'touch', isPrimary: true, clientX: 355, clientY: 550 })
    fireEvent.click(confirm1, { clientX: 355, clientY: 550 })
    await settle()
    expect(posts).toEqual([])

    // Mouse 1px move to (355, 551), wait 606ms, click -> BLOCKED!
    fireEvent.pointerMove(window, { pointerId: 1, pointerType: 'mouse', isPrimary: true, clientX: 355, clientY: 551 })
    await act(async () => { await vi.advanceTimersByTimeAsync(606) })
    fireEvent.pointerDown(confirm1, { button: 0, pointerId: 1, pointerType: 'mouse', isPrimary: true, clientX: 355, clientY: 551 })
    fireEvent.mouseDown(confirm1, { button: 0, clientX: 355, clientY: 551 })
    fireEvent.pointerUp(confirm1, { button: 0, pointerId: 1, pointerType: 'mouse', isPrimary: true, clientX: 355, clientY: 551 })
    fireEvent.click(confirm1, { clientX: 355, clientY: 551 })
    await settle()
    expect(posts).toEqual([])

    // Deliberate tap outside scrolled Cancel at (220, 550) commits 1 POST!
    fireEvent.pointerDown(confirm1, { button: 0, pointerId: 2, pointerType: 'touch', isPrimary: true, clientX: 220, clientY: 550 })
    fireEvent.pointerUp(confirm1, { button: 0, pointerId: 2, pointerType: 'touch', isPrimary: true, clientX: 220, clientY: 550 })
    fireEvent.click(confirm1, { clientX: 220, clientY: 550 })
    await settle()
    expect(posts).toHaveLength(1)

    // 2. stepRef focused (NOT Cancel!) -> 150px scroll (y 645..693 -> y 495..543) -> resize ->
    //    touch (355, 520) AND 9px mouse drift inside scrolled Cancel (355, 520) -> (364, 520) MUST BOTH BE BLOCKED!
    fireEvent.change(within(article).getByLabelText('Answer'), { target: { value: 'proofing_needed' } })
    fireEvent.keyDown(answerBtn, { key: 'Enter' })
    const group2 = screen.getByRole('group', { name: /Confirm: record this answer/ })
    const confirm2 = within(group2).getByRole('button', { name: /Confirm: record this answer/ })
    const cancel2 = within(group2).getByRole('button', { name: 'Cancel' })
    expect(document.activeElement).toBe(group2)
    let box2 = { left: 309, top: 645, right: 401, bottom: 693, width: 92, height: 48 }
    vi.spyOn(cancel2, 'getBoundingClientRect').mockImplementation(() => ({
      x: box2.left, y: box2.top, ...box2, toJSON: () => ({}),
    }))
    // 150px scroll while stepRef holds focus: Cancel now spans y 495..543.
    box2 = { left: 309, top: 495, right: 401, bottom: 543, width: 92, height: 48 }
    fireEvent.scroll(window)
    // Resize shifts Cancel right to x 435..527.
    box2 = { left: 435, top: 495, right: 527, bottom: 543, width: 92, height: 48 }
    fireEvent(window, new Event('resize'))
    await act(async () => { await vi.advanceTimersByTimeAsync(600) })

    fireEvent.pointerDown(confirm2, { button: 0, pointerId: 3, pointerType: 'touch', isPrimary: true, clientX: 355, clientY: 520 })
    fireEvent.pointerUp(confirm2, { button: 0, pointerId: 3, pointerType: 'touch', isPrimary: true, clientX: 355, clientY: 520 })
    fireEvent.click(confirm2, { clientX: 355, clientY: 520 })
    await settle()
    expect(posts).toHaveLength(1)

    fireEvent.pointerMove(window, { pointerId: 1, pointerType: 'mouse', isPrimary: true, clientX: 355, clientY: 520 })
    fireEvent.pointerMove(window, { pointerId: 1, pointerType: 'mouse', isPrimary: true, clientX: 364, clientY: 520 })
    fireEvent.pointerDown(confirm2, { button: 0, pointerId: 1, pointerType: 'mouse', isPrimary: true, clientX: 364, clientY: 520 })
    fireEvent.mouseDown(confirm2, { button: 0, clientX: 364, clientY: 520 })
    fireEvent.pointerUp(confirm2, { button: 0, pointerId: 1, pointerType: 'mouse', isPrimary: true, clientX: 364, clientY: 520 })
    fireEvent.click(confirm2, { clientX: 364, clientY: 520 })
    await settle()
    expect(posts).toHaveLength(1)
  })

  it('R3-ATTACK-4: siblingRefused clears on scroll (4A), non-overlapping live rect (4B), 5s TTL, and one absorbed attempt on FloodActs (4C) without permanent deadlock', async () => {
    const posts: string[] = []
    let floodCloseFail = true
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      if (init?.method === 'POST') {
        const url = String(input)
        const body = init.body ? JSON.parse(String(init.body)) as Record<string, unknown> : {}
        const val = body.answer_all_not_a_record_request !== undefined
          ? String(body.answer_all_not_a_record_request)
          : String(body.answer_class || body.reason || '')
        posts.push(`${url}:${val}`)
        if (url.endsWith('/answer')) return jsonReply({ detail: 'conflict' }, 409)
        if (url.endsWith('/end') && body.answer_all_not_a_record_request === false && floodCloseFail) {
          return jsonReply({ detail: 'conflict' }, 409)
        }
        return jsonReply({ ok: true, answered: 2 })
      }
      return jsonReply(makeListing([makeRequest()], [{
        flood_id: FLOOD_ID,
        reference: 'ffffffff',
        opened_at: '2026-11-25T02:00:00+00:00',
        marked: 2,
        unanswered: 2,
      }]))
    })

    render(<RecordRequests seat={SEAT} />)
    const article = await screen.findByRole('article')
    fireEvent.change(within(article).getByLabelText('Answer'), { target: { value: 'not_proved' } })
    fireEvent.change(within(article).getByLabelText('Reason to pass'), { target: { value: 'conflict_of_interest' } })
    const answerBtn = within(article).getByRole('button', { name: /Hold to record this answer/ })
    const passBtn = within(article).getByRole('button', { name: /Hold to pass to the backup/ })
    const floodClose = screen.getByRole('button', { name: /Hold to close the flood\s*closed by/ })
    const floodBulk = screen.getByRole('button', { name: /Hold to close the flood and answer/ })

    vi.spyOn(answerBtn, 'getBoundingClientRect').mockReturnValue({
      x: 200, y: 500, left: 200, top: 500, right: 400, bottom: 560, width: 200, height: 60, toJSON: () => ({}),
    })
    let passBox = { left: 200, top: 500, right: 400, bottom: 560, width: 200, height: 60 }
    vi.spyOn(passBtn, 'getBoundingClientRect').mockImplementation(() => ({
      x: passBox.left, y: passBox.top, ...passBox, toJSON: () => ({}),
    }))

    vi.useFakeTimers()
    // 4A. Answer 409 at (287, 530) -> window scroll moves Pass AWAY from Answer's old rect -> Pass succeeds on FIRST try!
    fireEvent.pointerDown(answerBtn, { button: 0, pointerId: 1, pointerType: 'touch', isPrimary: true, clientX: 287, clientY: 530 })
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS) })
    fireEvent.pointerUp(answerBtn, { button: 0, pointerId: 1, pointerType: 'touch', isPrimary: true, clientX: 287, clientY: 530 })
    await settle()
    passBox = { left: 200, top: 350, right: 400, bottom: 410, width: 200, height: 60 }
    fireEvent.scroll(window)
    fireEvent.pointerDown(passBtn, { button: 0, pointerId: 2, pointerType: 'touch', isPrimary: true, clientX: 287, clientY: 380 })
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS) })
    fireEvent.pointerUp(passBtn, { button: 0, pointerId: 2, pointerType: 'touch', isPrimary: true, clientX: 287, clientY: 380 })
    await settle()
    expect(posts[posts.length - 1]).toContain('/pass:conflict_of_interest')

    // 4B. Answer 409 -> Pass live rect no longer overlaps Answer's old rect (+12px) -> Pass works immediately!
    //     And when rects DO overlap, 60s TTL clears siblingRefused so Pass still succeeds on first try!
    fireEvent.change(within(article).getByLabelText('Reason to pass'), { target: { value: 'may_concern_me' } })
    fireEvent.pointerDown(answerBtn, { button: 0, pointerId: 3, pointerType: 'touch', isPrimary: true, clientX: 287, clientY: 530 })
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS) })
    fireEvent.pointerUp(answerBtn, { button: 0, pointerId: 3, pointerType: 'touch', isPrimary: true, clientX: 287, clientY: 530 })
    await settle()
    passBox = { left: 200, top: 600, right: 400, bottom: 660, width: 200, height: 60 }
    fireEvent.pointerDown(passBtn, { button: 0, pointerId: 4, pointerType: 'touch', isPrimary: true, clientX: 287, clientY: 620 })
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS) })
    fireEvent.pointerUp(passBtn, { button: 0, pointerId: 4, pointerType: 'touch', isPrimary: true, clientX: 287, clientY: 620 })
    await settle()
    expect(posts[posts.length - 1]).toContain('/pass:may_concern_me')

    // 60s TTL with overlapping rects: Pass succeeds on FIRST try (no permanent deadlock)!
    fireEvent.change(within(article).getByLabelText('Reason to pass'), { target: { value: 'cannot_answer_in_time' } })
    passBox = { left: 200, top: 500, right: 400, bottom: 560, width: 200, height: 60 }
    fireEvent.pointerDown(answerBtn, { button: 0, pointerId: 8, pointerType: 'touch', isPrimary: true, clientX: 287, clientY: 530 })
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS) })
    fireEvent.pointerUp(answerBtn, { button: 0, pointerId: 8, pointerType: 'touch', isPrimary: true, clientX: 287, clientY: 530 })
    await settle()
    await act(async () => { await vi.advanceTimersByTimeAsync(60_000) })
    fireEvent.pointerDown(passBtn, { button: 0, pointerId: 9, pointerType: 'touch', isPrimary: true, clientX: 287, clientY: 530 })
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS) })
    fireEvent.pointerUp(passBtn, { button: 0, pointerId: 9, pointerType: 'touch', isPrimary: true, clientX: 287, clientY: 530 })
    await settle()
    expect(posts[posts.length - 1]).toContain('/pass:cannot_answer_in_time')

    // 4C. FloodActs: Close 409 at (287, 300) -> 1st displaced hold on Bulk at (287, 300) is absorbed (0 bulk POST),
    //     then 2nd deliberate hold on Bulk commits cleanly without permanent deadlock!
    vi.spyOn(floodClose, 'getBoundingClientRect').mockReturnValue({
      x: 200, y: 270, left: 200, top: 270, right: 400, bottom: 330, width: 200, height: 60, toJSON: () => ({}),
    })
    vi.spyOn(floodBulk, 'getBoundingClientRect').mockReturnValue({
      x: 200, y: 270, left: 200, top: 270, right: 400, bottom: 330, width: 200, height: 60, toJSON: () => ({}),
    })
    fireEvent.pointerDown(floodClose, { button: 0, pointerId: 5, pointerType: 'touch', isPrimary: true, clientX: 287, clientY: 300 })
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS) })
    fireEvent.pointerUp(floodClose, { button: 0, pointerId: 5, pointerType: 'touch', isPrimary: true, clientX: 287, clientY: 300 })
    await settle()
    const beforeBulkCount = posts.length

    // 1st displaced attempt absorbed (0 bulk POST, 0 confirmstep)
    fireEvent.pointerDown(floodBulk, { button: 0, pointerId: 6, pointerType: 'touch', isPrimary: true, clientX: 287, clientY: 300 })
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS + 50) })
    fireEvent.pointerUp(floodBulk, { button: 0, pointerId: 6, pointerType: 'touch', isPrimary: true, clientX: 287, clientY: 300 })
    fireEvent.click(floodBulk, { clientX: 287, clientY: 300 })
    expect(posts).toHaveLength(beforeBulkCount)
    expect(screen.queryByRole('group', { name: /Confirm: close the flood and answer/ })).toBeNull()

    // 2nd deliberate attempt on Bulk commits cleanly!
    floodCloseFail = false
    fireEvent.pointerDown(floodBulk, { button: 0, pointerId: 7, pointerType: 'touch', isPrimary: true, clientX: 287, clientY: 300 })
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS) })
    fireEvent.pointerUp(floodBulk, { button: 0, pointerId: 7, pointerType: 'touch', isPrimary: true, clientX: 287, clientY: 300 })
    await settle()
    expect(posts[posts.length - 1]).toContain('/end:true')
  })

  it('R3-ATTACK-5: aborted hold clears lastHoldPointerPointRef so bare (0,0) AT click 10s later does not inherit stale openTapPoint', async () => {
    const posts: string[] = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      if (init?.method === 'POST') {
        posts.push(String(input))
        return jsonReply({ answer_class: 'not_proved' })
      }
      return jsonReply(makeListing())
    })

    render(<RecordRequests seat={SEAT} />)
    const article = await screen.findByRole('article')
    fireEvent.change(within(article).getByLabelText('Answer'), { target: { value: 'not_proved' } })
    const answerBtn = within(article).getByRole('button', { name: /Hold to record this answer/ })

    vi.useFakeTimers()
    // Aborted hold at (117, 301)
    fireEvent.pointerDown(answerBtn, { button: 0, pointerId: 1, pointerType: 'touch', isPrimary: true, clientX: 117, clientY: 301 })
    fireEvent.pointerCancel(answerBtn, { pointerId: 1, pointerType: 'touch', isPrimary: true, clientX: 117, clientY: 301 })

    // 10s later, bare AT click (0,0) opens confirmstep; post-settle click on Confirm at (117, 301) MUST commit!
    await act(async () => { await vi.advanceTimersByTimeAsync(10_000) })
    fireEvent.click(answerBtn)
    const confirmBtn = within(screen.getByRole('group', { name: /Confirm: record this answer/ }))
      .getByRole('button', { name: /Confirm: record this answer/ })
    await act(async () => { await vi.advanceTimersByTimeAsync(500) })
    fireEvent.pointerDown(confirmBtn, { button: 0, pointerId: 2, pointerType: 'mouse', isPrimary: true, clientX: 117, clientY: 301 })
    fireEvent.mouseDown(confirmBtn, { button: 0, clientX: 117, clientY: 301 })
    fireEvent.pointerUp(confirmBtn, { button: 0, pointerId: 2, pointerType: 'mouse', isPrimary: true, clientX: 117, clientY: 301 })
    fireEvent.click(confirmBtn, { clientX: 117, clientY: 301 })
    await settle()
    expect(posts).toEqual([`/api/console/record-requests/${REQ_1_ID}/answer`])
  })
})

describe('R7 brutal attacker witnesses — R6-P1-1 through R6-P2-1', () => {
  it('R6-P1-1: no-op height-only resize and nested scroll with unchanged non-null Cancel/Confirm rects never deadlock touch taps on Confirm', async () => {
    const posts: string[] = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      if (init?.method === 'POST') {
        posts.push(String(input))
        return jsonReply({ answer_class: 'not_proved' })
      }
      return jsonReply(makeListing())
    })

    render(<RecordRequests seat={SEAT} />)
    const article = await screen.findByRole('article')
    fireEvent.change(within(article).getByLabelText('Answer'), { target: { value: 'not_proved' } })
    const answerBtn = within(article).getByRole('button', { name: /Hold to record this answer/ })

    vi.useFakeTimers()
    fireEvent.keyDown(answerBtn, { key: 'Enter' })
    const group = screen.getByRole('group', { name: /Confirm: record this answer/ })
    const confirmBtn = within(group).getByRole('button', { name: /Confirm: record this answer/ })
    const cancelBtn = within(group).getByRole('button', { name: 'Cancel' })
    vi.spyOn(confirmBtn, 'getBoundingClientRect').mockReturnValue({
      x: 171, y: 645, left: 171, top: 645, right: 300, bottom: 693, width: 129, height: 48, toJSON: () => ({}),
    })
    vi.spyOn(cancelBtn, 'getBoundingClientRect').mockReturnValue({
      x: 309, y: 645, left: 309, top: 645, right: 401, bottom: 693, width: 92, height: 48, toJSON: () => ({}),
    })
    act(() => { cancelBtn.focus() })
    await act(async () => { await vi.advanceTimersByTimeAsync(500) })

    // No-op height resize & unrelated nested scroll: Cancel and Confirm rects did NOT move!
    fireEvent(window, new Event('resize'))
    fireEvent.scroll(window)

    // Deliberate touch tap on Confirm center (235, 670) MUST commit on FIRST try (never deadlocked)!
    fireEvent.pointerDown(confirmBtn, { button: 0, pointerId: 1, pointerType: 'touch', isPrimary: true, clientX: 235, clientY: 670 })
    fireEvent.pointerUp(confirmBtn, { button: 0, pointerId: 1, pointerType: 'touch', isPrimary: true, clientX: 235, clientY: 670 })
    fireEvent.click(confirmBtn, { clientX: 235, clientY: 670 })
    await settle()
    expect(posts).toEqual([`/api/console/record-requests/${REQ_1_ID}/answer`])
  })

  it('R6-P1-2: FloodClose two-step Confirm 409 snapshots Confirm rect so FloodBulk displaced into Confirm old rect absorbs repeat tap/hold', async () => {
    const posts: string[] = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (_input, init) => {
      if (init?.method === 'POST') {
        const body = init.body ? JSON.parse(String(init.body)) as Record<string, unknown> : {}
        const isBulk = body.answer_all_not_a_record_request === true
        posts.push(isBulk ? 'bulk' : 'close')
        if (!isBulk) return jsonReply({ detail: 'conflict' }, 409)
        return jsonReply({ answered: 2 })
      }
      return jsonReply(makeListing([makeRequest()], [{
        flood_id: FLOOD_ID,
        reference: 'ffffffff',
        opened_at: '2026-11-25T02:00:00+00:00',
        marked: 2,
        unanswered: 2,
      }]))
    })

    render(<RecordRequests seat={SEAT} />)
    await screen.findByRole('article')
    const floodClose = screen.getByRole('button', { name: /Hold to close the flood\s*closed by/ })
    const floodBulk = screen.getByRole('button', { name: /Hold to close the flood and answer/ })

    // Hold button sits at y 200..240; Bulk sits at y 340..380 while Confirm step is open.
    vi.spyOn(floodClose, 'getBoundingClientRect').mockReturnValue({
      x: 100, y: 200, left: 100, top: 200, right: 260, bottom: 240, width: 160, height: 40, toJSON: () => ({}),
    })
    let bulkBox = { left: 100, top: 340, right: 260, bottom: 380, width: 160, height: 40 }
    vi.spyOn(floodBulk, 'getBoundingClientRect').mockImplementation(() => ({
      x: bulkBox.left, y: bulkBox.top, ...bulkBox, toJSON: () => ({}),
    }))

    vi.useFakeTimers()
    // Open FloodClose two-step confirm (Confirm button sits at y 270..310).
    fireEvent.click(floodClose)
    const confirmClose = within(screen.getByRole('group', { name: /Confirm: close the flood/ }))
      .getByRole('button', { name: /Confirm: close the flood/ })
    vi.spyOn(confirmClose, 'getBoundingClientRect').mockReturnValue({
      x: 100, y: 270, left: 100, top: 270, right: 260, bottom: 310, width: 160, height: 40, toJSON: () => ({}),
    })

    await act(async () => { await vi.advanceTimersByTimeAsync(500) })
    fireEvent.pointerDown(confirmClose, { button: 0, pointerId: 1, pointerType: 'touch', isPrimary: true, clientX: 180, clientY: 290 })
    fireEvent.pointerUp(confirmClose, { button: 0, pointerId: 1, pointerType: 'touch', isPrimary: true, clientX: 180, clientY: 290 })
    fireEvent.click(confirmClose, { clientX: 180, clientY: 290 })
    await settle()
    expect(posts).toEqual(['close'])

    // Confirm step collapsed on 409 -> FloodBulk jumped UP into Confirm's old y 270..310!
    bulkBox = { left: 100, top: 270, right: 260, bottom: 310, width: 160, height: 40 }
    fireEvent.pointerDown(floodBulk, { button: 0, pointerId: 2, pointerType: 'touch', isPrimary: true, clientX: 180, clientY: 290 })
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS + 50) })
    fireEvent.pointerUp(floodBulk, { button: 0, pointerId: 2, pointerType: 'touch', isPrimary: true, clientX: 180, clientY: 290 })
    fireEvent.click(floodBulk, { clientX: 180, clientY: 290 })
    await settle()
    expect(posts).toEqual(['close'])
    expect(screen.queryByRole('group', { name: /Confirm: close the flood and answer/ })).toBeNull()
  })

  it('R6-P1-3: touch 4px below or 4px left of Confirm outside .confirmstep during <450ms settle blocks retargeted compat mousedown+click', async () => {
    const posts: string[] = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      if (init?.method === 'POST') {
        posts.push(String(input))
        return jsonReply({ answer_class: 'not_proved' })
      }
      return jsonReply(makeListing())
    })

    render(<RecordRequests seat={SEAT} />)
    const article = await screen.findByRole('article')
    fireEvent.change(within(article).getByLabelText('Answer'), { target: { value: 'not_proved' } })
    const answerBtn = within(article).getByRole('button', { name: /Hold to record this answer/ })
    const actRow = answerBtn.closest('.actrow') as HTMLElement

    vi.useFakeTimers()
    // 1. 4px below Confirm (y=697, outside .confirmstep on <article>) at t=400ms -> retargeted at t=500ms -> BLOCKED!
    fireEvent.pointerDown(answerBtn, { button: 0, pointerId: 1, pointerType: 'touch', isPrimary: true, clientX: 117, clientY: 301 })
    fireEvent.pointerUp(answerBtn, { button: 0, pointerId: 1, pointerType: 'touch', isPrimary: true, clientX: 117, clientY: 301 })
    fireEvent.click(answerBtn, { clientX: 117, clientY: 301 })
    const confirm1 = within(screen.getByRole('group', { name: /Confirm: record this answer/ }))
      .getByRole('button', { name: /Confirm: record this answer/ })
    vi.spyOn(confirm1, 'getBoundingClientRect').mockReturnValue({
      x: 171, y: 645, left: 171, top: 645, right: 425, bottom: 693, width: 254, height: 48, toJSON: () => ({}),
    })

    await act(async () => { await vi.advanceTimersByTimeAsync(400) })
    fireEvent.pointerDown(article, { button: 0, pointerId: 2, pointerType: 'touch', isPrimary: true, clientX: 210, clientY: 697 })
    await act(async () => { await vi.advanceTimersByTimeAsync(100) })
    fireEvent.pointerUp(article, { button: 0, pointerId: 2, pointerType: 'touch', isPrimary: true, clientX: 210, clientY: 697 })
    fireEvent.mouseDown(confirm1, { button: 0, clientX: 210, clientY: 697 })
    act(() => { confirm1.focus() })
    fireEvent.click(confirm1, { clientX: 210, clientY: 697 })
    await settle()
    expect(posts).toEqual([])

    // 2. 4px left of Confirm (x=167, outside .confirmstep on .actrow) at t=400ms after reopen -> BLOCKED!
    fireEvent.click(within(screen.getByRole('group')).getByRole('button', { name: 'Cancel' }))
    fireEvent.pointerDown(answerBtn, { button: 0, pointerId: 3, pointerType: 'touch', isPrimary: true, clientX: 117, clientY: 301 })
    fireEvent.pointerUp(answerBtn, { button: 0, pointerId: 3, pointerType: 'touch', isPrimary: true, clientX: 117, clientY: 301 })
    fireEvent.click(answerBtn, { clientX: 117, clientY: 301 })
    const confirm2 = within(screen.getByRole('group', { name: /Confirm: record this answer/ }))
      .getByRole('button', { name: /Confirm: record this answer/ })
    vi.spyOn(confirm2, 'getBoundingClientRect').mockReturnValue({
      x: 171, y: 645, left: 171, top: 645, right: 425, bottom: 693, width: 254, height: 48, toJSON: () => ({}),
    })

    await act(async () => { await vi.advanceTimersByTimeAsync(400) })
    fireEvent.pointerDown(actRow, { button: 0, pointerId: 4, pointerType: 'touch', isPrimary: true, clientX: 167, clientY: 670 })
    await act(async () => { await vi.advanceTimersByTimeAsync(100) })
    fireEvent.pointerUp(actRow, { button: 0, pointerId: 4, pointerType: 'touch', isPrimary: true, clientX: 167, clientY: 670 })
    fireEvent.mouseDown(confirm2, { button: 0, clientX: 167, clientY: 670 })
    act(() => { confirm2.focus() })
    fireEvent.click(confirm2, { clientX: 167, clientY: 670 })
    await settle()
    expect(posts).toEqual([])
  })

  it('R6-P2-1: smooth 4-frame drag-resize leaves Confirm pixels outside original Cancel rect tappable, while deferred-commit multi-event resize still protects original Cancel rect', async () => {
    const posts: string[] = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      if (init?.method === 'POST') {
        posts.push(String(input))
        return jsonReply({ answer_class: 'not_proved' })
      }
      return jsonReply(makeListing())
    })

    render(<RecordRequests seat={SEAT} />)
    const article = await screen.findByRole('article')
    fireEvent.change(within(article).getByLabelText('Answer'), { target: { value: 'not_proved' } })
    const answerBtn = within(article).getByRole('button', { name: /Hold to record this answer/ })

    vi.useFakeTimers()
    // 1. Smooth 4-frame drag-resize: Cancel [310..390] -> [390..470] -> [470..550] -> [550..630],
    //    Confirm finishes at [340..540]. Original [310..390] stays blocked, while (460, 670) commits!
    fireEvent.keyDown(answerBtn, { key: 'Enter' })
    const group1 = screen.getByRole('group', { name: /Confirm: record this answer/ })
    const confirm1 = within(group1).getByRole('button', { name: /Confirm: record this answer/ })
    const cancel1 = within(group1).getByRole('button', { name: 'Cancel' })
    let cancel1Box = { left: 310, top: 645, right: 390, bottom: 693, width: 80, height: 48 }
    let confirm1Box = { left: 171, top: 645, right: 300, bottom: 693, width: 129, height: 48 }
    vi.spyOn(cancel1, 'getBoundingClientRect').mockImplementation(() => ({
      x: cancel1Box.left, y: cancel1Box.top, ...cancel1Box, toJSON: () => ({}),
    }))
    vi.spyOn(confirm1, 'getBoundingClientRect').mockImplementation(() => ({
      x: confirm1Box.left, y: confirm1Box.top, ...confirm1Box, toJSON: () => ({}),
    }))
    act(() => { cancel1.focus() })

    for (const [cLeft, fLeft, fRight] of [[390, 230, 380], [470, 290, 460], [550, 340, 540]] as const) {
      await act(async () => { await vi.advanceTimersByTimeAsync(16) })
      cancel1Box = { left: cLeft, top: 645, right: cLeft + 80, bottom: 693, width: 80, height: 48 }
      confirm1Box = { left: fLeft, top: 645, right: fRight, bottom: 693, width: fRight - fLeft, height: 48 }
      fireEvent(window, new Event('resize'))
    }
    await act(async () => { await vi.advanceTimersByTimeAsync(600) })

    // Original pre-drag Cancel position (355, 670) MUST stay blocked!
    fireEvent.pointerDown(confirm1, { button: 0, pointerId: 1, pointerType: 'touch', isPrimary: true, clientX: 355, clientY: 670 })
    fireEvent.pointerUp(confirm1, { button: 0, pointerId: 1, pointerType: 'touch', isPrimary: true, clientX: 355, clientY: 670 })
    fireEvent.click(confirm1, { clientX: 355, clientY: 670 })
    await settle()
    expect(posts).toEqual([])

    // Final Confirm pixel (460, 670) outside original [310..390] (formerly transient frame [390..470]) MUST commit!
    fireEvent.pointerDown(confirm1, { button: 0, pointerId: 2, pointerType: 'touch', isPrimary: true, clientX: 460, clientY: 670 })
    fireEvent.pointerUp(confirm1, { button: 0, pointerId: 2, pointerType: 'touch', isPrimary: true, clientX: 460, clientY: 670 })
    fireEvent.click(confirm1, { clientX: 460, clientY: 670 })
    await settle()
    expect(posts).toEqual([`/api/console/record-requests/${REQ_1_ID}/answer`])

    // 2. Deferred-commit multi-event resize: Event 1 sees unchanged [310..390], Event 2 sees shifted [435..527] ->
    //    original [310..390] MUST STILL be pushed and block (355, 670)!
    fireEvent.change(within(article).getByLabelText('Answer'), { target: { value: 'proofing_needed' } })
    fireEvent.keyDown(answerBtn, { key: 'Enter' })
    const group2 = screen.getByRole('group', { name: /Confirm: record this answer/ })
    const confirm2 = within(group2).getByRole('button', { name: /Confirm: record this answer/ })
    const cancel2 = within(group2).getByRole('button', { name: 'Cancel' })
    let cancel2Box = { left: 310, top: 645, right: 390, bottom: 693, width: 80, height: 48 }
    vi.spyOn(cancel2, 'getBoundingClientRect').mockImplementation(() => ({
      x: cancel2Box.left, y: cancel2Box.top, ...cancel2Box, toJSON: () => ({}),
    }))
    act(() => { cancel2.focus() })

    // Event 1 before layout commits (unchanged [310..390])
    fireEvent(window, new Event('resize'))
    // Event 2 after layout commits (shifted [435..527])
    cancel2Box = { left: 435, top: 645, right: 527, bottom: 693, width: 92, height: 48 }
    fireEvent(window, new Event('resize'))
    await act(async () => { await vi.advanceTimersByTimeAsync(600) })

    fireEvent.pointerDown(confirm2, { button: 0, pointerId: 3, pointerType: 'touch', isPrimary: true, clientX: 355, clientY: 670 })
    fireEvent.pointerUp(confirm2, { button: 0, pointerId: 3, pointerType: 'touch', isPrimary: true, clientX: 355, clientY: 670 })
    fireEvent.click(confirm2, { clientX: 355, clientY: 670 })
    await settle()
    expect(posts).toHaveLength(1)
  })
})

describe('R8 Side-Kick R4 & UI issue 563 witnesses — R4-ATTACK-1 through R4-ATTACK-3', () => {
  it('R4-ATTACK-1 & UI issue 563: revealStatusBanner programmatic scroll shifting Pass/FloodBulk into refused sibling rect preserves siblingRefused (touch, mouse, and Space-to-parked-mouse)', async () => {
    const posts: string[] = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      if (init?.method === 'POST') {
        const url = String(input)
        const body = init.body ? JSON.parse(String(init.body)) as Record<string, unknown> : {}
        const isBulk = body.answer_all_not_a_record_request === true
        posts.push(url.endsWith('/end') ? (isBulk ? 'bulk' : 'close') : url)
        if (url.endsWith('/answer') || (url.endsWith('/end') && !isBulk)) {
          return jsonReply({ detail: 'conflict' }, 409)
        }
        return jsonReply({ ok: true, answered: 2 })
      }
      return jsonReply(makeListing([makeRequest()], [{
        flood_id: FLOOD_ID,
        reference: 'ffffffff',
        opened_at: '2026-11-25T02:00:00+00:00',
        marked: 2,
        unanswered: 2,
      }]))
    })

    render(<RecordRequests seat={SEAT} />)
    const article = await screen.findByRole('article')
    const status = screen.getByRole('status')
    fireEvent.change(within(article).getByLabelText('Answer'), { target: { value: 'proofing_needed' } })
    fireEvent.change(within(article).getByLabelText('Reason to pass'), { target: { value: 'conflict_of_interest' } })
    const answerBtn = within(article).getByRole('button', { name: /Hold to record this answer/ })
    const passBtn = within(article).getByRole('button', { name: /Hold to pass to the backup/ })
    const floodClose = screen.getByRole('button', { name: /Hold to close the flood\s*closed by/ })
    const floodBulk = screen.getByRole('button', { name: /Hold to close the flood and answer/ })

    // 1. Answer 409 at (117, 410): revealStatusBanner() calls scrollIntoView() which scrolls Pass
    //    into y 380..440 and dispatches window scroll -> repeat touch hold on Pass MUST BE BLOCKED!
    vi.spyOn(answerBtn, 'getBoundingClientRect').mockReturnValue({
      x: 40, y: 380, left: 40, top: 380, right: 200, bottom: 440, width: 160, height: 60, toJSON: () => ({}),
    })
    let passBox = { left: 40, top: 470, right: 200, bottom: 530, width: 160, height: 60 }
    vi.spyOn(passBtn, 'getBoundingClientRect').mockImplementation(() => ({
      x: passBox.left, y: passBox.top, ...passBox, toJSON: () => ({}),
    }))
    vi.spyOn(status, 'getBoundingClientRect').mockReturnValue({
      x: 0, y: 900, left: 0, top: 900, right: 400, bottom: 960, width: 400, height: 60, toJSON: () => ({}),
    })
    let onScrollIntoView: () => void = () => {}
    Object.defineProperty(status, 'scrollIntoView', {
      configurable: true,
      value: vi.fn(() => { onScrollIntoView() }),
    })

    vi.useFakeTimers()
    onScrollIntoView = () => {
      passBox = { left: 40, top: 380, right: 200, bottom: 440, width: 160, height: 60 }
      window.dispatchEvent(new Event('scroll'))
    }
    fireEvent.pointerDown(answerBtn, { button: 0, pointerId: 1, pointerType: 'touch', isPrimary: true, clientX: 117, clientY: 410 })
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS) })
    fireEvent.pointerUp(answerBtn, { button: 0, pointerId: 1, pointerType: 'touch', isPrimary: true, clientX: 117, clientY: 410 })
    await settle()
    expect(posts).toEqual([`/api/console/record-requests/${REQ_1_ID}/answer`])

    // Repeat touch hold at (117, 410) now hitting displaced Pass -> MUST BE BLOCKED!
    fireEvent.pointerDown(passBtn, { button: 0, pointerId: 2, pointerType: 'touch', isPrimary: true, clientX: 117, clientY: 410 })
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS + 50) })
    fireEvent.pointerUp(passBtn, { button: 0, pointerId: 2, pointerType: 'touch', isPrimary: true, clientX: 117, clientY: 410 })
    fireEvent.click(passBtn, { clientX: 117, clientY: 410 })
    expect(posts).toEqual([`/api/console/record-requests/${REQ_1_ID}/answer`])
    expect(screen.queryByRole('group', { name: /Confirm: pass to the backup/ })).toBeNull()

    // 2. FloodClose 409 + scroll shifting FloodBulk into FloodClose's old rect -> mouse repeat hold BLOCKED!
    vi.spyOn(floodClose, 'getBoundingClientRect').mockReturnValue({
      x: 40, y: 200, left: 40, top: 200, right: 200, bottom: 260, width: 160, height: 60, toJSON: () => ({}),
    })
    let bulkBox = { left: 40, top: 290, right: 200, bottom: 350, width: 160, height: 60 }
    vi.spyOn(floodBulk, 'getBoundingClientRect').mockImplementation(() => ({
      x: bulkBox.left, y: bulkBox.top, ...bulkBox, toJSON: () => ({}),
    }))
    onScrollIntoView = () => {
      bulkBox = { left: 40, top: 200, right: 200, bottom: 260, width: 160, height: 60 }
      window.dispatchEvent(new Event('scroll'))
    }
    fireEvent.pointerDown(floodClose, { button: 0, pointerId: 1, pointerType: 'mouse', isPrimary: true, clientX: 117, clientY: 230 })
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS) })
    fireEvent.pointerUp(floodClose, { button: 0, pointerId: 1, pointerType: 'mouse', isPrimary: true, clientX: 117, clientY: 230 })
    await settle()
    expect(posts[posts.length - 1]).toBe('close')

    fireEvent.pointerDown(floodBulk, { button: 0, pointerId: 1, pointerType: 'mouse', isPrimary: true, clientX: 117, clientY: 230 })
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS + 50) })
    fireEvent.pointerUp(floodBulk, { button: 0, pointerId: 1, pointerType: 'mouse', isPrimary: true, clientX: 117, clientY: 230 })
    fireEvent.click(floodBulk, { clientX: 117, clientY: 230 })
    expect(posts[posts.length - 1]).toBe('close')

    // 3. Space hold on Answer while mouse is parked at (117, 410) -> 409 + scroll shifts Pass under (117, 410) ->
    //    stationary parked mouse hold on Pass at (117, 410) is BLOCKED; deliberate move away commits!
    passBox = { left: 40, top: 470, right: 200, bottom: 530, width: 160, height: 60 }
    fireEvent.pointerMove(window, { pointerId: 1, pointerType: 'mouse', isPrimary: true, clientX: 117, clientY: 410 })
    onScrollIntoView = () => {
      passBox = { left: 40, top: 380, right: 200, bottom: 440, width: 160, height: 60 }
      window.dispatchEvent(new Event('scroll'))
    }
    act(() => { answerBtn.focus() })
    fireEvent.keyDown(answerBtn, { key: ' ' })
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS) })
    fireEvent.keyUp(answerBtn, { key: ' ' })
    await settle()
    const countAfterSpace = posts.length

    // Stationary parked mouse at (117, 410) -> BLOCKED!
    fireEvent.pointerDown(passBtn, { button: 0, pointerId: 1, pointerType: 'mouse', isPrimary: true, clientX: 117, clientY: 410 })
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS + 50) })
    fireEvent.pointerUp(passBtn, { button: 0, pointerId: 1, pointerType: 'mouse', isPrimary: true, clientX: 117, clientY: 410 })
    fireEvent.click(passBtn, { clientX: 117, clientY: 410 })
    expect(posts).toHaveLength(countAfterSpace)

    // Deliberate mouse re-aim outside displaced zone -> commits Pass cleanly!
    passBox = { left: 40, top: 470, right: 200, bottom: 530, width: 160, height: 60 }
    fireEvent.pointerMove(window, { pointerId: 1, pointerType: 'mouse', isPrimary: true, clientX: 117, clientY: 500 })
    fireEvent.pointerDown(passBtn, { button: 0, pointerId: 1, pointerType: 'mouse', isPrimary: true, clientX: 117, clientY: 500 })
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS) })
    fireEvent.pointerUp(passBtn, { button: 0, pointerId: 1, pointerType: 'mouse', isPrimary: true, clientX: 117, clientY: 500 })
    await settle()
    expect(posts[posts.length - 1]).toBe(`/api/console/record-requests/${REQ_1_ID}/pass`)
  })

  it('UI issue 563: active-hold PageDown offscreen scroll at 142ms and silent layout shift before 900ms abort the hold', async () => {
    const posts: string[] = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      if (init?.method === 'POST') {
        posts.push(String(input))
        return jsonReply({ answer_class: 'proofing_needed' })
      }
      return jsonReply(makeListing())
    })

    render(<RecordRequests seat={SEAT} />)
    const article = await screen.findByRole('article')
    fireEvent.change(within(article).getByLabelText('Answer'), { target: { value: 'proofing_needed' } })
    const answerBtn = within(article).getByRole('button', { name: /Hold to record this answer/ })

    let answerBox = { left: 40, top: 380, right: 200, bottom: 440, width: 160, height: 60 }
    vi.spyOn(answerBtn, 'getBoundingClientRect').mockImplementation(() => ({
      x: answerBox.left, y: answerBox.top, ...answerBox, toJSON: () => ({}),
    }))

    vi.useFakeTimers()
    // 1. PageDown at 142ms scrolls Answer offscreen to y -271..-210 while finger stays stationary at (117, 410) -> 0 POSTs!
    fireEvent.pointerDown(answerBtn, { button: 0, pointerId: 1, pointerType: 'touch', isPrimary: true, clientX: 117, clientY: 410 })
    await act(async () => { await vi.advanceTimersByTimeAsync(142) })
    answerBox = { left: 40, top: -271, right: 200, bottom: -210, width: 160, height: 61 }
    fireEvent.scroll(window)
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS) })
    expect(posts).toEqual([])

    // 2. Even without a scroll event, button moving away from finger (y 200..260) before 900ms commit aborts -> 0 POSTs!
    answerBox = { left: 40, top: 380, right: 200, bottom: 440, width: 160, height: 60 }
    fireEvent.pointerDown(answerBtn, { button: 0, pointerId: 2, pointerType: 'touch', isPrimary: true, clientX: 117, clientY: 410 })
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS - 10) })
    answerBox = { left: 40, top: 200, right: 200, bottom: 260, width: 160, height: 60 }
    await act(async () => { await vi.advanceTimersByTimeAsync(20) })
    expect(posts).toEqual([])
  })

  it('R4-ATTACK-2: alternating scroll and resize cycles cap cancelPrevRectsRef so Confirm is never permanently deadlocked across evicted rects', async () => {
    const posts: string[] = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      if (init?.method === 'POST') {
        posts.push(String(input))
        return jsonReply({ answer_class: 'not_proved' })
      }
      return jsonReply(makeListing())
    })

    render(<RecordRequests seat={SEAT} />)
    const article = await screen.findByRole('article')
    fireEvent.change(within(article).getByLabelText('Answer'), { target: { value: 'not_proved' } })
    const answerBtn = within(article).getByRole('button', { name: /Hold to record this answer/ })

    vi.useFakeTimers()
    fireEvent.keyDown(answerBtn, { key: 'Enter' })
    const group = screen.getByRole('group', { name: /Confirm: record this answer/ })
    const confirmBtn = within(group).getByRole('button', { name: /Confirm: record this answer/ })
    const cancelBtn = within(group).getByRole('button', { name: 'Cancel' })

    // Start with Cancel over (220, 670), then run 10 alternating scroll+resize cycles separated by >500ms
    // moving Cancel far away while Confirm finishes covering (220, 670).
    let cancelBox = { left: 180, top: 645, right: 260, bottom: 693, width: 80, height: 48 }
    vi.spyOn(cancelBtn, 'getBoundingClientRect').mockImplementation(() => ({
      x: cancelBox.left, y: cancelBox.top, ...cancelBox, toJSON: () => ({}),
    }))
    act(() => { cancelBtn.focus() })

    for (let i = 1; i <= 10; i++) {
      await act(async () => { await vi.advanceTimersByTimeAsync(500) })
      cancelBox = { left: 300 + i * 35, top: 645 - i * 10, right: 380 + i * 35, bottom: 693 - i * 10, width: 80, height: 48 }
      fireEvent.scroll(window)
      await act(async () => { await vi.advanceTimersByTimeAsync(500) })
      cancelBox = { left: 320 + i * 35, top: 645 - i * 10, right: 400 + i * 35, bottom: 693 - i * 10, width: 80, height: 48 }
      fireEvent(window, new Event('resize'))
    }
    await act(async () => { await vi.advanceTimersByTimeAsync(600) })

    // Earliest rect [180..260, 645..693] has been evicted by the cap, so tapping Confirm at (220, 670) commits!
    fireEvent.pointerDown(confirmBtn, { button: 0, pointerId: 1, pointerType: 'touch', isPrimary: true, clientX: 220, clientY: 670 })
    fireEvent.pointerUp(confirmBtn, { button: 0, pointerId: 1, pointerType: 'touch', isPrimary: true, clientX: 220, clientY: 670 })
    fireEvent.click(confirmBtn, { clientX: 220, clientY: 670 })
    await settle()
    expect(posts).toEqual([`/api/console/record-requests/${REQ_1_ID}/answer`])
  })

  it('R4-ATTACK-3: onWinTouchNearConfirm never intercepts adjacent interactive siblings (Cancel, select) within 12px, and off-Confirm contextmenu clears endedAt=null latch', async () => {
    const posts: string[] = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      if (init?.method === 'POST') {
        posts.push(String(input))
        return jsonReply({ answer_class: 'not_proved' })
      }
      return jsonReply(makeListing())
    })

    render(<RecordRequests seat={SEAT} />)
    const article = await screen.findByRole('article')
    const answerSelect = within(article).getByLabelText('Answer')
    fireEvent.change(answerSelect, { target: { value: 'not_proved' } })
    const answerBtn = within(article).getByRole('button', { name: /Hold to record this answer/ })

    vi.useFakeTimers()
    fireEvent.keyDown(answerBtn, { key: 'Enter' })
    const group = screen.getByRole('group', { name: /Confirm: record this answer/ })
    const confirmBtn = within(group).getByRole('button', { name: /Confirm: record this answer/ })
    const cancelBtn = within(group).getByRole('button', { name: 'Cancel' })
    vi.spyOn(confirmBtn, 'getBoundingClientRect').mockReturnValue({
      x: 171, y: 645, left: 171, top: 645, right: 300, bottom: 693, width: 129, height: 48, toJSON: () => ({}),
    })

    // 1. Inside 450ms settle window, touching adjacent Cancel (6px right of Confirm at x=306)
    //    or <select> (6px above Confirm at y=639) must NOT call preventDefault()!
    await act(async () => { await vi.advanceTimersByTimeAsync(200) })
    const cancelTouchEv = new PointerEvent('pointerdown', {
      bubbles: true, cancelable: true, button: 0, pointerId: 1, pointerType: 'touch', isPrimary: true, clientX: 306, clientY: 670,
    })
    fireEvent(cancelBtn, cancelTouchEv)
    expect(cancelTouchEv.defaultPrevented).toBe(false)

    const selectTouchEv = new PointerEvent('pointerdown', {
      bubbles: true, cancelable: true, button: 0, pointerId: 2, pointerType: 'touch', isPrimary: true, clientX: 210, clientY: 639,
    })
    fireEvent(answerSelect, selectTouchEv)
    expect(selectTouchEv.defaultPrevented).toBe(false)

    // 2. Blocked pointerdown on Confirm (endedAt=null) + off-Confirm contextmenu on document.body (no pointerup) ->
    //    must clear confirmPointerActRef so a bare AT click (0,0) commits cleanly!
    fireEvent.pointerDown(confirmBtn, { button: 0, pointerId: 3, pointerType: 'touch', isPrimary: true, clientX: 210, clientY: 670 })
    fireEvent.contextMenu(document.body)
    fireEvent.click(confirmBtn)
    await settle()
    expect(posts).toEqual([`/api/console/record-requests/${REQ_1_ID}/answer`])
  })

  it('R8-P1-1: 8-frame smooth scroll (16px/frame) moving Pass [520..560] into Answer pre-refusal [390..430] preserves siblingRefused across Frame 1..8, while non-overlapping scroll-away clears cleanly', async () => {
    const posts: string[] = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      if (init?.method === 'POST') {
        const url = String(input)
        posts.push(url)
        if (url.endsWith('/answer')) return jsonReply({ detail: 'conflict' }, 409)
        return jsonReply({ ok: true })
      }
      return jsonReply(makeListing())
    })

    render(<RecordRequests seat={SEAT} />)
    const article = await screen.findByRole('article')
    fireEvent.change(within(article).getByLabelText('Answer'), { target: { value: 'proofing_needed' } })
    fireEvent.change(within(article).getByLabelText('Reason to pass'), { target: { value: 'conflict_of_interest' } })
    const answerBtn = within(article).getByRole('button', { name: /Hold to record this answer/ })
    const passBtn = within(article).getByRole('button', { name: /Hold to pass to the backup/ })

    vi.spyOn(answerBtn, 'getBoundingClientRect').mockReturnValue({
      x: 40, y: 390, left: 40, top: 390, right: 200, bottom: 430, width: 160, height: 40, toJSON: () => ({}),
    })
    let passTop = 520
    vi.spyOn(passBtn, 'getBoundingClientRect').mockImplementation(() => ({
      x: 40, y: passTop, left: 40, top: passTop, right: 200, bottom: passTop + 40, width: 160, height: 40, toJSON: () => ({}),
    }))

    vi.useFakeTimers()
    // 1. Hold Answer at (117, 410) -> 409 refusal.
    fireEvent.pointerDown(answerBtn, { button: 0, pointerId: 1, pointerType: 'touch', isPrimary: true, clientX: 117, clientY: 410 })
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS) })
    fireEvent.pointerUp(answerBtn, { button: 0, pointerId: 1, pointerType: 'touch', isPrimary: true, clientX: 117, clientY: 410 })
    await settle()
    expect(posts).toEqual([`/api/console/record-requests/${REQ_1_ID}/answer`])

    // 2. Simulate 8-frame behavior:'smooth' scroll (16px/frame): Frame 1 moves Pass [504..544] (not overlapping
    //    Answer [390..430] yet!), Frame 8 lands Pass at [392..432] directly under (117, 410)!
    for (let frame = 1; frame <= 8; frame++) {
      await act(async () => { await vi.advanceTimersByTimeAsync(16) })
      passTop = 520 - frame * 16
      fireEvent.scroll(window)
    }
    expect(passTop).toBe(392)

    // Involuntary hold at (117, 410) after Frame 8 arrives MUST BE BLOCKED (0 /pass POSTs)!
    fireEvent.pointerDown(passBtn, { button: 0, pointerId: 2, pointerType: 'touch', isPrimary: true, clientX: 117, clientY: 410 })
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS + 50) })
    fireEvent.pointerUp(passBtn, { button: 0, pointerId: 2, pointerType: 'touch', isPrimary: true, clientX: 117, clientY: 410 })
    fireEvent.click(passBtn, { clientX: 117, clientY: 410 })
    expect(posts).toEqual([`/api/console/record-requests/${REQ_1_ID}/answer`])
    expect(screen.queryByRole('group', { name: /Confirm: pass to the backup/ })).toBeNull()

    // 3. Non-overlapping scroll-away (Pass sits at [200..240]) still clears siblingRefused dynamically on pointerdown -> commits!
    passTop = 520
    fireEvent.pointerDown(answerBtn, { button: 0, pointerId: 3, pointerType: 'touch', isPrimary: true, clientX: 117, clientY: 410 })
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS) })
    fireEvent.pointerUp(answerBtn, { button: 0, pointerId: 3, pointerType: 'touch', isPrimary: true, clientX: 117, clientY: 410 })
    await settle()
    passTop = 200
    fireEvent.scroll(window)
    fireEvent.pointerDown(passBtn, { button: 0, pointerId: 4, pointerType: 'touch', isPrimary: true, clientX: 117, clientY: 220 })
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS) })
    fireEvent.pointerUp(passBtn, { button: 0, pointerId: 4, pointerType: 'touch', isPrimary: true, clientX: 117, clientY: 220 })
    await settle()
    expect(posts[posts.length - 1]).toBe(`/api/console/record-requests/${REQ_1_ID}/pass`)
  })
})

describe('R10 Side-Kick R5 & UI Space+PageDown witnesses — R5-ATTACK-1 through R5-P2-1', () => {
  it('R5-ATTACK-1: 6-frame interleaved resize+scroll never evicts original pre-resize Cancel rect (1A), and 3000ms TTL prevents 60s+ Confirm deadlock after stepped resizes (1B)', async () => {
    const posts: string[] = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      if (init?.method === 'POST') {
        posts.push(String(input))
        return jsonReply({ answer_class: 'not_proved' })
      }
      return jsonReply(makeListing())
    })

    render(<RecordRequests seat={SEAT} />)
    const article = await screen.findByRole('article')
    fireEvent.change(within(article).getByLabelText('Answer'), { target: { value: 'not_proved' } })
    const answerBtn = within(article).getByRole('button', { name: /Hold to record this answer/ })

    vi.useFakeTimers()
    // 1A. 6 frames (96ms) of interleaved resize + scroll MUST NOT evict original pre-resize Cancel [309..401, 645..693]!
    fireEvent.keyDown(answerBtn, { key: 'Enter' })
    const group1 = screen.getByRole('group', { name: /Confirm: record this answer/ })
    const confirm1 = within(group1).getByRole('button', { name: /Confirm: record this answer/ })
    const cancel1 = within(group1).getByRole('button', { name: 'Cancel' })
    let box1 = { left: 309, top: 645, right: 401, bottom: 693, width: 92, height: 48 }
    vi.spyOn(cancel1, 'getBoundingClientRect').mockImplementation(() => ({
      x: box1.left, y: box1.top, ...box1, toJSON: () => ({}),
    }))
    act(() => { cancel1.focus() })

    for (let f = 1; f <= 6; f++) {
      await act(async () => { await vi.advanceTimersByTimeAsync(16) })
      box1 = { left: 309 + f * 40, top: 645 - f * 8, right: 401 + f * 40, bottom: 693 - f * 8, width: 92, height: 48 }
      fireEvent(window, new Event('resize'))
      box1 = { left: 309 + f * 40, top: 645 - f * 12, right: 401 + f * 40, bottom: 693 - f * 12, width: 92, height: 48 }
      fireEvent.scroll(window)
    }
    await act(async () => { await vi.advanceTimersByTimeAsync(600) })

    // Original pre-resize Cancel position (355, 670) MUST STILL BE BLOCKED!
    fireEvent.pointerDown(confirm1, { button: 0, pointerId: 1, pointerType: 'touch', isPrimary: true, clientX: 355, clientY: 670 })
    fireEvent.pointerUp(confirm1, { button: 0, pointerId: 1, pointerType: 'touch', isPrimary: true, clientX: 355, clientY: 670 })
    fireEvent.click(confirm1, { clientX: 355, clientY: 670 })
    await settle()
    expect(posts).toEqual([])

    // 1B. Stepped resizes >450ms apart covering Confirm's rect [171..350] MUST NOT permanently deadlock Confirm 60s later!
    for (const left of [180, 240, 300]) {
      await act(async () => { await vi.advanceTimersByTimeAsync(500) })
      box1 = { left, top: 645, right: left + 92, bottom: 693, width: 92, height: 48 }
      fireEvent(window, new Event('resize'))
    }
    // Advance 60s (past 3000ms TTL) -> touch tap on Confirm at (235, 670) MUST commit on FIRST try!
    await act(async () => { await vi.advanceTimersByTimeAsync(60_000) })
    fireEvent.pointerDown(confirm1, { button: 0, pointerId: 2, pointerType: 'touch', isPrimary: true, clientX: 235, clientY: 670 })
    fireEvent.pointerUp(confirm1, { button: 0, pointerId: 2, pointerType: 'touch', isPrimary: true, clientX: 235, clientY: 670 })
    fireEvent.click(confirm1, { clientX: 235, clientY: 670 })
    await settle()
    expect(posts).toEqual([`/api/console/record-requests/${REQ_1_ID}/answer`])
  })

  it('R5-ATTACK-2: lifted lastRefused blocks cross-card refusal scroll crossings (Flood1->Flood2 Bulk, Req1->Req2 Answer, Flood1->Req1 Answer)', async () => {
    const FLOOD_2_ID = 'eeeeeeee-0000-4000-8000-000000000002'
    const posts: string[] = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      if (init?.method === 'POST') {
        const url = String(input)
        const body = init.body ? JSON.parse(String(init.body)) as Record<string, unknown> : {}
        const isBulk = body.answer_all_not_a_record_request === true
        posts.push(`${url}:${isBulk ? 'bulk' : String(body.answer_class || body.reason || 'close')}`)
        if (url.includes(FLOOD_ID) && !isBulk) return jsonReply({ detail: 'conflict' }, 409)
        if (url.includes(REQ_1_ID) && url.endsWith('/pass')) return jsonReply({ detail: 'conflict' }, 409)
        return jsonReply({ ok: true, answered: 2 })
      }
      return jsonReply(makeListing([
        makeRequest({ request_id: REQ_1_ID, reference: 'aaaaaaaa' }),
        makeRequest({ request_id: REQ_2_ID, reference: 'bbbbbbbb' }),
      ], [
        { flood_id: FLOOD_ID, reference: 'ffffffff', opened_at: '2026-11-25T02:00:00+00:00', marked: 2, unanswered: 2 },
        { flood_id: FLOOD_2_ID, reference: 'eeeeeeee', opened_at: '2026-11-25T02:05:00+00:00', marked: 3, unanswered: 3 },
      ]))
    })

    render(<RecordRequests seat={SEAT} />)
    const row1 = await screen.findByRole('article', { name: 'Request aaaaaaaa' })
    const row2 = screen.getByRole('article', { name: 'Request bbbbbbbb' })
    fireEvent.change(within(row1).getByLabelText('Answer'), { target: { value: 'proofing_needed' } })
    fireEvent.change(within(row1).getByLabelText('Reason to pass'), { target: { value: 'conflict_of_interest' } })
    fireEvent.change(within(row2).getByLabelText('Answer'), { target: { value: 'not_proved' } })

    const flood1Close = screen.getByRole('button', { name: /Flood ffffffff.*Hold to close the flood\s*closed by/ })
    const flood2Bulk = screen.getByRole('button', { name: /Flood eeeeeeee.*Hold to close the flood and answer/ })
    const req1Answer = within(row1).getByRole('button', { name: /Hold to record this answer/ })
    const req1Pass = within(row1).getByRole('button', { name: /Hold to pass to the backup/ })
    const req2Answer = within(row2).getByRole('button', { name: /Hold to record this answer/ })

    vi.spyOn(flood1Close, 'getBoundingClientRect').mockReturnValue({
      x: 40, y: 200, left: 40, top: 200, right: 200, bottom: 260, width: 160, height: 60, toJSON: () => ({}),
    })
    vi.spyOn(flood2Bulk, 'getBoundingClientRect').mockReturnValue({
      x: 40, y: 200, left: 40, top: 200, right: 200, bottom: 260, width: 160, height: 60, toJSON: () => ({}),
    })
    vi.spyOn(req1Pass, 'getBoundingClientRect').mockReturnValue({
      x: 40, y: 380, left: 40, top: 380, right: 200, bottom: 440, width: 160, height: 60, toJSON: () => ({}),
    })
    vi.spyOn(req2Answer, 'getBoundingClientRect').mockReturnValue({
      x: 40, y: 380, left: 40, top: 380, right: 200, bottom: 440, width: 160, height: 60, toJSON: () => ({}),
    })
    vi.spyOn(req1Answer, 'getBoundingClientRect').mockReturnValue({
      x: 40, y: 200, left: 40, top: 200, right: 200, bottom: 260, width: 160, height: 60, toJSON: () => ({}),
    })

    vi.useFakeTimers()
    // 2A. Flood1 Close 409 at (117, 230) -> Flood2 Bulk scrolled into (117, 230) MUST BE ABSORBED!
    fireEvent.pointerDown(flood1Close, { button: 0, pointerId: 1, pointerType: 'touch', isPrimary: true, clientX: 117, clientY: 230 })
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS) })
    fireEvent.pointerUp(flood1Close, { button: 0, pointerId: 1, pointerType: 'touch', isPrimary: true, clientX: 117, clientY: 230 })
    await settle()
    const countAfter2A = posts.length
    fireEvent.pointerDown(flood2Bulk, { button: 0, pointerId: 2, pointerType: 'touch', isPrimary: true, clientX: 117, clientY: 230 })
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS + 50) })
    fireEvent.pointerUp(flood2Bulk, { button: 0, pointerId: 2, pointerType: 'touch', isPrimary: true, clientX: 117, clientY: 230 })
    fireEvent.click(flood2Bulk, { clientX: 117, clientY: 230 })
    expect(posts).toHaveLength(countAfter2A)

    // 2B. Req1 Pass 409 at (117, 410) -> Req2 Answer scrolled into (117, 410) MUST BE ABSORBED!
    fireEvent.pointerDown(req1Pass, { button: 0, pointerId: 3, pointerType: 'touch', isPrimary: true, clientX: 117, clientY: 410 })
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS) })
    fireEvent.pointerUp(req1Pass, { button: 0, pointerId: 3, pointerType: 'touch', isPrimary: true, clientX: 117, clientY: 410 })
    await settle()
    const countAfter2B = posts.length
    fireEvent.pointerDown(req2Answer, { button: 0, pointerId: 4, pointerType: 'touch', isPrimary: true, clientX: 117, clientY: 410 })
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS + 50) })
    fireEvent.pointerUp(req2Answer, { button: 0, pointerId: 4, pointerType: 'touch', isPrimary: true, clientX: 117, clientY: 410 })
    fireEvent.click(req2Answer, { clientX: 117, clientY: 410 })
    expect(posts).toHaveLength(countAfter2B)

    // 2C. Flood1 Close 409 at (117, 230) -> Req1 Answer scrolled into (117, 230) MUST BE ABSORBED!
    fireEvent.pointerDown(flood1Close, { button: 0, pointerId: 5, pointerType: 'touch', isPrimary: true, clientX: 117, clientY: 230 })
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS) })
    fireEvent.pointerUp(flood1Close, { button: 0, pointerId: 5, pointerType: 'touch', isPrimary: true, clientX: 117, clientY: 230 })
    await settle()
    const countAfter2C = posts.length
    fireEvent.pointerDown(req1Answer, { button: 0, pointerId: 6, pointerType: 'touch', isPrimary: true, clientX: 117, clientY: 230 })
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS + 50) })
    fireEvent.pointerUp(req1Answer, { button: 0, pointerId: 6, pointerType: 'touch', isPrimary: true, clientX: 117, clientY: 230 })
    fireEvent.click(req1Answer, { clientX: 117, clientY: 230 })
    expect(posts).toHaveLength(countAfter2C)
  })

  it('R5-ATTACK-3 & UI issue 563: Space hold + PageDown/wheel or visualViewport zoom offscreen aborts cleanly on Answer and FloodBulk', async () => {
    const posts: string[] = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      if (init?.method === 'POST') {
        posts.push(String(input))
        return jsonReply({ ok: true, answered: 2 })
      }
      return jsonReply(makeListing([makeRequest()], [{
        flood_id: FLOOD_ID, reference: 'ffffffff', opened_at: '2026-11-25T02:00:00+00:00', marked: 2, unanswered: 2,
      }]))
    })

    render(<RecordRequests seat={SEAT} />)
    const article = await screen.findByRole('article')
    fireEvent.change(within(article).getByLabelText('Answer'), { target: { value: 'proofing_needed' } })
    const answerBtn = within(article).getByRole('button', { name: /Hold to record this answer/ })
    const floodBulk = screen.getByRole('button', { name: /Hold to close the flood and answer/ })

    let answerBox = { left: 40, top: 380, right: 200, bottom: 440, width: 160, height: 60 }
    vi.spyOn(answerBtn, 'getBoundingClientRect').mockImplementation(() => ({
      x: answerBox.left, y: answerBox.top, ...answerBox, toJSON: () => ({}),
    }))
    let bulkBox = { left: 40, top: 200, right: 200, bottom: 260, width: 160, height: 60 }
    vi.spyOn(floodBulk, 'getBoundingClientRect').mockImplementation(() => ({
      x: bulkBox.left, y: bulkBox.top, ...bulkBox, toJSON: () => ({}),
    }))

    vi.useFakeTimers()
    // 3A. Space hold on Answer + PageDown scroll moves Answer offscreen y -271..-210 at 142ms -> 0 POSTs!
    act(() => { answerBtn.focus() })
    fireEvent.keyDown(answerBtn, { key: ' ' })
    await act(async () => { await vi.advanceTimersByTimeAsync(142) })
    answerBox = { left: 40, top: -271, right: 200, bottom: -210, width: 160, height: 61 }
    fireEvent.scroll(window)
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS) })
    expect(posts).toEqual([])

    // 3B. Space hold on FloodBulk + offscreen shift right before 900ms commit -> 0 POSTs!
    act(() => { floodBulk.focus() })
    fireEvent.keyDown(floodBulk, { key: ' ' })
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS - 10) })
    bulkBox = { left: 40, top: -271, right: 200, bottom: -210, width: 160, height: 61 }
    await act(async () => { await vi.advanceTimersByTimeAsync(20) })
    expect(posts).toEqual([])

    // 3C. Space hold on Answer with <4px visible inside zoomed visualViewport.height -> aborts, 0 POSTs!
    const prevVV = window.visualViewport
    Object.defineProperty(window, 'visualViewport', {
      configurable: true,
      value: { width: 320, height: 350, addEventListener: vi.fn(), removeEventListener: vi.fn() },
    })
    try {
      answerBox = { left: 40, top: 200, right: 200, bottom: 260, width: 160, height: 60 }
      act(() => { answerBtn.focus() })
      fireEvent.keyDown(answerBtn, { key: ' ' })
      await act(async () => { await vi.advanceTimersByTimeAsync(200) })
      // Only 2px (<4px) remains inside zoomed visualViewport height 350!
      answerBox = { left: 40, top: 348, right: 200, bottom: 408, width: 160, height: 60 }
      fireEvent.scroll(window)
      await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS) })
      expect(posts).toEqual([])
    } finally {
      Object.defineProperty(window, 'visualViewport', { configurable: true, value: prevVV })
    }
  })

  it('R5-P2-1: window contextmenu clears absorbedDisplacedActiveRef so a later pointerup never arms a stale cancelDrainUntil', async () => {
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (_input, init) => {
      if (init?.method === 'POST') return jsonReply({ detail: 'conflict' }, 409)
      return jsonReply(makeListing())
    })

    render(<RecordRequests seat={SEAT} />)
    const article = await screen.findByRole('article')
    fireEvent.change(within(article).getByLabelText('Answer'), { target: { value: 'proofing_needed' } })
    fireEvent.change(within(article).getByLabelText('Reason to pass'), { target: { value: 'conflict_of_interest' } })
    const answerBtn = within(article).getByRole('button', { name: /Hold to record this answer/ })
    const passBtn = within(article).getByRole('button', { name: /Hold to pass to the backup/ })

    vi.spyOn(answerBtn, 'getBoundingClientRect').mockReturnValue({
      x: 40, y: 380, left: 40, top: 380, right: 200, bottom: 440, width: 160, height: 60, toJSON: () => ({}),
    })
    let passBox = { left: 40, top: 380, right: 200, bottom: 440, width: 160, height: 60 }
    vi.spyOn(passBtn, 'getBoundingClientRect').mockImplementation(() => ({
      x: passBox.left, y: passBox.top, ...passBox, toJSON: () => ({}),
    }))

    vi.useFakeTimers()
    fireEvent.pointerDown(answerBtn, { button: 0, pointerId: 1, pointerType: 'touch', isPrimary: true, clientX: 117, clientY: 410 })
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS) })
    fireEvent.pointerUp(answerBtn, { button: 0, pointerId: 1, pointerType: 'touch', isPrimary: true, clientX: 117, clientY: 410 })
    await settle()

    // Absorbed displaced pointerdown on Pass -> contextmenu interrupts -> advance 500ms ->
    // later pointerUp with pointerId=1 must NOT arm cancelDrainUntil and swallow bare AT click!
    fireEvent.pointerDown(passBtn, { button: 0, pointerId: 1, pointerType: 'touch', isPrimary: true, clientX: 117, clientY: 410 })
    fireEvent.contextMenu(document.body)
    await act(async () => { await vi.advanceTimersByTimeAsync(500) })
    passBox = { left: 40, top: 600, right: 200, bottom: 660, width: 160, height: 60 }
    fireEvent.pointerUp(document.body, { button: 0, pointerId: 1, pointerType: 'touch', isPrimary: true })
    fireEvent.click(passBtn)
    expect(screen.getByRole('group', { name: /Confirm: pass to the backup/ })).toBeTruthy()
  })

  it('R10-P1-1: neutral .confirmstep clear ignores settle-window grazes, 14px near-Confirm/old-Cancel grazes, and Cancel touches, while allowing post-settle far neutral tap', async () => {
    const posts: string[] = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      if (init?.method === 'POST') {
        posts.push(String(input))
        return jsonReply({ answer_class: 'not_proved' })
      }
      return jsonReply(makeListing())
    })

    render(<RecordRequests seat={SEAT} />)
    const article = await screen.findByRole('article')
    fireEvent.change(within(article).getByLabelText('Answer'), { target: { value: 'not_proved' } })
    const answerBtn = within(article).getByRole('button', { name: /Hold to record this answer/ })

    vi.useFakeTimers()
    fireEvent.keyDown(answerBtn, { key: 'Enter' })
    const group = screen.getByRole('group', { name: /Confirm: record this answer/ })
    const confirmBtn = within(group).getByRole('button', { name: /Confirm: record this answer/ })
    const cancelBtn = within(group).getByRole('button', { name: 'Cancel' })
    const wnote = group.querySelector('.wnote') as HTMLElement

    let cancelBox = { left: 309, top: 645, right: 401, bottom: 693, width: 92, height: 48 }
    vi.spyOn(cancelBtn, 'getBoundingClientRect').mockImplementation(() => ({
      x: cancelBox.left, y: cancelBox.top, ...cancelBox, toJSON: () => ({}),
    }))
    vi.spyOn(confirmBtn, 'getBoundingClientRect').mockReturnValue({
      x: 171, y: 645, left: 171, top: 645, right: 425, bottom: 693, width: 254, height: 48, toJSON: () => ({}),
    })
    act(() => { cancelBtn.focus() })

    // Resize 1024 -> 1280 shifts Cancel to [435..527, 645..693]; Confirm now covers old Cancel [309..401, 645..693].
    cancelBox = { left: 435, top: 645, right: 527, bottom: 693, width: 92, height: 48 }
    fireEvent(window, new Event('resize'))

    // 1. At t = 100ms (inside 450ms settle), grazing .wnote far away (120, 600) must NOT wipe cancelPrevRectsRef!
    await act(async () => { await vi.advanceTimersByTimeAsync(100) })
    fireEvent.pointerDown(wnote, { button: 0, pointerId: 1, pointerType: 'touch', isPrimary: true, clientX: 120, clientY: 600 })
    fireEvent.pointerUp(wnote, { button: 0, pointerId: 1, pointerType: 'touch', isPrimary: true, clientX: 120, clientY: 600 })

    // 2. At t = 600ms (post-settle), 14px near-Confirm graze (250, 631) AND 14px near-old-Cancel graze (355, 631)
    //    on .wnote must NOT wipe cancelPrevRectsRef!
    await act(async () => { await vi.advanceTimersByTimeAsync(500) })
    fireEvent.pointerDown(wnote, { button: 0, pointerId: 2, pointerType: 'touch', isPrimary: true, clientX: 250, clientY: 631 })
    fireEvent.pointerUp(wnote, { button: 0, pointerId: 2, pointerType: 'touch', isPrimary: true, clientX: 250, clientY: 631 })
    fireEvent.pointerDown(wnote, { button: 0, pointerId: 7, pointerType: 'touch', isPrimary: true, clientX: 355, clientY: 631 })
    fireEvent.pointerUp(wnote, { button: 0, pointerId: 7, pointerType: 'touch', isPrimary: true, clientX: 355, clientY: 631 })

    // 3. Touching/dragging off Cancel button at (480, 670) must NOT wipe cancelPrevRectsRef!
    fireEvent.pointerDown(cancelBtn, { button: 0, pointerId: 3, pointerType: 'touch', isPrimary: true, clientX: 480, clientY: 670 })
    fireEvent.pointerUp(document.body, { button: 0, pointerId: 3, pointerType: 'touch', isPrimary: true, clientX: 550, clientY: 670 })

    // Tap on Confirm at old Cancel center (355, 670) MUST STILL BE BLOCKED!
    fireEvent.pointerDown(confirmBtn, { button: 0, pointerId: 4, pointerType: 'touch', isPrimary: true, clientX: 355, clientY: 670 })
    fireEvent.pointerUp(confirmBtn, { button: 0, pointerId: 4, pointerType: 'touch', isPrimary: true, clientX: 355, clientY: 670 })
    fireEvent.click(confirmBtn, { clientX: 355, clientY: 670 })
    await settle()
    expect(posts).toEqual([])

    // 4. Genuine post-settle neutral .wnote tap >24px from Confirm & old Cancel at (120, 600) clears stale-aim cleanly!
    fireEvent.pointerDown(wnote, { button: 0, pointerId: 5, pointerType: 'touch', isPrimary: true, clientX: 120, clientY: 600 })
    fireEvent.pointerUp(wnote, { button: 0, pointerId: 5, pointerType: 'touch', isPrimary: true, clientX: 120, clientY: 600 })
    fireEvent.pointerDown(confirmBtn, { button: 0, pointerId: 6, pointerType: 'touch', isPrimary: true, clientX: 355, clientY: 670 })
    fireEvent.pointerUp(confirmBtn, { button: 0, pointerId: 6, pointerType: 'touch', isPrimary: true, clientX: 355, clientY: 670 })
    fireEvent.click(confirmBtn, { clientX: 355, clientY: 670 })
    await settle()
    expect(posts).toEqual([`/api/console/record-requests/${REQ_1_ID}/answer`])
  })
})
