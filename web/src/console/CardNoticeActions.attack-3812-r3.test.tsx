// PR 3812 Round 3 adversarial witness suite for CardNoticeActions.tsx.
// Fictional data only. Every test holds its state open by construction
// (deferred promises or fake timers), never by machine speed.
import { act, cleanup, fireEvent, render, screen, waitFor, within } from '@testing-library/react'
import { afterEach, describe, expect, it, vi } from 'vitest'

import { CardNoticeActions, HOLD_MS, type Seat } from './CardNoticeActions'
import { Drafts, SeatMemoryScope, useSeatMemory } from './session'

const CARD_A = '11111111-1111-4111-8111-aaaa00003001'
const NOTICE_ONE = 'aaaaaaaa-1111-4111-8111-bbbb00003001'
const NOTICE_TWO = 'aaaaaaaa-1111-4111-8111-bbbb00003002'
const EVENT_CORR = 'cccccccc-1111-4111-8111-dddd00003001'
const SEAT: Seat = { handle: 'ops-coordinator', display_name: 'Ops Coordinator' }

function json(body: unknown, status = 200): Response {
  return new Response(JSON.stringify(body), {
    status,
    headers: { 'Content-Type': 'application/json' },
  })
}

function deferred<T>() {
  let resolve!: (value: T) => void
  let reject!: (err: unknown) => void
  const promise = new Promise<T>((res, rej) => {
    resolve = res
    reject = rej
  })
  return { promise, resolve, reject }
}

function makeApprovedNotice(id: string, state = 'approved') {
  return {
    notice_id: id,
    state,
    owner_ref: 'duty-facilities',
    urgency: 'urgent',
    harm_correction: false,
    expiry: '2026-12-22T18:00:00Z',
    approval: {
      approver_ref: 'dean-rivera',
      reason: 'Confirmed pipe burst in North Hall',
      approved_at: '2026-12-20T12:00:00Z',
    },
    recipient_count: 14,
    deliveries: [],
    confession: null,
    words: {
      source: 'signed_artifact',
      body: 'Campus notice about North Hall.',
      instruction: null,
      refusal: null,
    },
    approvable: false,
    unapprovable_reason: null,
    aggregate_cap_hold: null,
  }
}

function makeLedger() {
  return {
    card_id: CARD_A,
    entries: [
      {
        event_id: EVENT_CORR,
        seq: 12,
        literal: 'correction.issued',
        actor_type: 'human',
        actor_ref: 'dean-rivera',
        actor_kind: 'seat',
        recorded_at: '2026-12-20T12:15:00Z',
      },
    ],
    chain: {
      entries: 12,
      breaks: 0,
      first_break: null,
      at: '2026-12-20T12:20:00Z',
      checked: ['bytes', 'linkage'],
      unchecked: ['anchor'],
    },
  }
}

function RouteHost({ mounted }: { mounted: boolean }) {
  const store = useSeatMemory(SEAT.handle)
  return (
    <Drafts.Provider value={store}>
      {mounted ? <CardNoticeActions cardId={CARD_A} seat={SEAT} /> : <p>away</p>}
    </Drafts.Provider>
  )
}

function StandaloneRouteHost({ mounted }: { mounted: boolean }) {
  return mounted ? <CardNoticeActions cardId={CARD_A} seat={SEAT} /> : <p>away</p>
}

afterEach(() => {
  cleanup()
  vi.useRealTimers()
  vi.restoreAllMocks()
  Object.defineProperty(document, 'visibilityState', { value: 'visible', configurable: true })
  Object.defineProperty(document, 'hidden', { value: false, configurable: true })
})

describe('PR 3812 R3 blocking witnesses — CardNoticeActions', () => {
  it('[R3-F1a] retains unmounted 409 refusal for notice 1 when concurrent withdrawal of notice 2 settles 200 OK', async () => {
    const postOne = deferred<Response>()
    const postTwo = deferred<Response>()
    let stateOne = 'approved'
    let stateTwo = 'approved'
    let postOneCalls = 0
    let postTwoCalls = 0

    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (url.endsWith('/notices') && (!init?.method || init.method === 'GET')) {
        return json({
          card_id: CARD_A,
          notices: [
            makeApprovedNotice(NOTICE_ONE, stateOne),
            makeApprovedNotice(NOTICE_TWO, stateTwo),
          ],
        })
      }
      if (url.endsWith('/ledger')) return json(makeLedger())
      if (url.endsWith('/late-disposition')) return json({ card_id: CARD_A, base: 'active' })
      if (url.endsWith(`/notices/${NOTICE_ONE}/withdraw`) && init?.method === 'POST') {
        postOneCalls += 1
        return postOne.promise
      }
      if (url.endsWith(`/notices/${NOTICE_TWO}/withdraw`) && init?.method === 'POST') {
        postTwoCalls += 1
        return postTwo.promise
      }
      return json({ detail: 'unexpected' }, 500)
    })

    render(
      <SeatMemoryScope>
        <RouteHost mounted />
      </SeatMemoryScope>,
    )

    const withdrawSection = await screen.findByRole('region', { name: 'Withdraw approved notice' })
    const rowOne = withdrawSection.querySelector(`article[data-notice-id="${NOTICE_ONE}"]`) as HTMLElement
    const rowTwo = withdrawSection.querySelector(`article[data-notice-id="${NOTICE_TWO}"]`) as HTMLElement
    expect(rowOne).not.toBeNull()
    expect(rowTwo).not.toBeNull()

    fireEvent.change(within(rowOne).getByRole('textbox'), {
      target: { value: 'Wrong building on notice one' },
    })
    fireEvent.change(within(rowTwo).getByRole('textbox'), {
      target: { value: 'Wrong building on notice two' },
    })

    // Start both withdrawals concurrently before either settles.
    fireEvent.click(within(rowOne).getByRole('button', { name: /Hold to withdraw notice/i }))
    fireEvent.click(within(rowOne).getByRole('button', { name: /Confirm: withdraw notice/i }))
    await waitFor(() => expect(postOneCalls).toBe(1))

    fireEvent.click(within(rowTwo).getByRole('button', { name: /Hold to withdraw notice/i }))
    fireEvent.click(within(rowTwo).getByRole('button', { name: /Confirm: withdraw notice/i }))
    await waitFor(() => expect(postTwoCalls).toBe(1))

    // Notice 1 settles 409 because it already entered dispatching; Notice 2 settles 200 OK.
    stateOne = 'dispatching'
    await act(async () => {
      postOne.resolve(json({ detail: 'notice one is already dispatching and cannot be withdrawn' }, 409))
      await Promise.resolve()
      await Promise.resolve()
      await Promise.resolve()
    })

    stateTwo = 'withdrawn'
    await act(async () => {
      postTwo.resolve(json({ notice_id: NOTICE_TWO, state: 'withdrawn', held_rows_withdrawn: 0 }, 200))
      await Promise.resolve()
      await Promise.resolve()
      await Promise.resolve()
    })

    await waitFor(() => {
      expect(screen.getByText(/No approved notices on this card to withdraw/i)).toBeTruthy()
    })
    // Notice 2's 200 OK banner must not silently erase Notice 1's unmounted 409 refusal.
    expect(screen.getByText(new RegExp(`Notice withdrawn \\(${NOTICE_TWO}\\)`, 'i'))).toBeTruthy()
    expect(screen.getByText(/notice one is already dispatching and cannot be withdrawn/i)).toBeTruthy()
  })

  it('[R3-F1b] preserves both unmounted 409 refusal and sibling 200 OK banner when two concurrent acts settle during route unmount', async () => {
    const postOne = deferred<Response>()
    const postTwo = deferred<Response>()
    let stateOne = 'approved'
    let stateTwo = 'approved'
    let postOneCalls = 0
    let postTwoCalls = 0

    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (url.endsWith('/notices') && (!init?.method || init.method === 'GET')) {
        return json({
          card_id: CARD_A,
          notices: [
            makeApprovedNotice(NOTICE_ONE, stateOne),
            makeApprovedNotice(NOTICE_TWO, stateTwo),
          ],
        })
      }
      if (url.endsWith('/ledger')) return json(makeLedger())
      if (url.endsWith('/late-disposition')) return json({ card_id: CARD_A, base: 'active' })
      if (url.endsWith(`/notices/${NOTICE_ONE}/withdraw`) && init?.method === 'POST') {
        postOneCalls += 1
        return postOne.promise
      }
      if (url.endsWith(`/notices/${NOTICE_TWO}/withdraw`) && init?.method === 'POST') {
        postTwoCalls += 1
        return postTwo.promise
      }
      return json({ detail: 'unexpected' }, 500)
    })

    const { rerender } = render(
      <SeatMemoryScope>
        <RouteHost mounted />
      </SeatMemoryScope>,
    )

    const withdrawSection = await screen.findByRole('region', { name: 'Withdraw approved notice' })
    const rowOne = withdrawSection.querySelector(`article[data-notice-id="${NOTICE_ONE}"]`) as HTMLElement
    const rowTwo = withdrawSection.querySelector(`article[data-notice-id="${NOTICE_TWO}"]`) as HTMLElement

    fireEvent.change(within(rowOne).getByRole('textbox'), {
      target: { value: 'Wrong door on notice one' },
    })
    fireEvent.change(within(rowTwo).getByRole('textbox'), {
      target: { value: 'Wrong door on notice two' },
    })

    fireEvent.click(within(rowOne).getByRole('button', { name: /Hold to withdraw notice/i }))
    fireEvent.click(within(rowOne).getByRole('button', { name: /Confirm: withdraw notice/i }))
    await waitFor(() => expect(postOneCalls).toBe(1))

    fireEvent.click(within(rowTwo).getByRole('button', { name: /Hold to withdraw notice/i }))
    fireEvent.click(within(rowTwo).getByRole('button', { name: /Confirm: withdraw notice/i }))
    await waitFor(() => expect(postTwoCalls).toBe(1))

    // Operator leaves console route while both withdrawals are still in flight.
    rerender(<SeatMemoryScope><RouteHost mounted={false} /></SeatMemoryScope>)

    stateOne = 'dispatching'
    stateTwo = 'withdrawn'
    await act(async () => {
      postOne.resolve(json({ detail: 'notice one entered dispatching before recall' }, 409))
      await Promise.resolve()
      await Promise.resolve()
      postTwo.resolve(json({ notice_id: NOTICE_TWO, state: 'withdrawn', held_rows_withdrawn: 0 }, 200))
      await Promise.resolve()
      await Promise.resolve()
      await Promise.resolve()
    })

    // Operator returns to the card: both the withdrawal confirmation and the 409 refusal must appear.
    rerender(<SeatMemoryScope><RouteHost mounted /></SeatMemoryScope>)
    await waitFor(() => {
      expect(screen.getByText(/No approved notices on this card to withdraw/i)).toBeTruthy()
    })
    expect(screen.getByText(new RegExp(`Notice withdrawn \\(${NOTICE_TWO}\\)`, 'i'))).toBeTruthy()
    expect(screen.getByText(/notice one entered dispatching before recall/i)).toBeTruthy()
  })

  it('[R3-F2] refreshes remounted standalone CardNoticeActions inside SeatMemoryScope when unmounted POST settles 200 OK', async () => {
    const postDeferred = deferred<Response>()
    let noticesReads = 0
    let phase = 0
    let postCalls = 0

    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (url.endsWith('/notices') && (!init?.method || init.method === 'GET')) {
        noticesReads += 1
        return json({
          card_id: CARD_A,
          notices: [makeApprovedNotice(NOTICE_ONE, phase === 0 ? 'approved' : 'withdrawn')],
        })
      }
      if (url.endsWith('/ledger')) return json(makeLedger())
      if (url.endsWith('/late-disposition')) return json({ card_id: CARD_A, base: 'active' })
      if (url.endsWith(`/notices/${NOTICE_ONE}/withdraw`) && init?.method === 'POST') {
        postCalls += 1
        return postDeferred.promise
      }
      return json({ detail: 'unexpected' }, 500)
    })

    const { rerender } = render(
      <SeatMemoryScope>
        <StandaloneRouteHost mounted />
      </SeatMemoryScope>,
    )

    const withdrawSection = await screen.findByRole('region', { name: 'Withdraw approved notice' })
    fireEvent.change(within(withdrawSection).getByRole('textbox'), {
      target: { value: 'Wrong floor listed' },
    })
    fireEvent.click(within(withdrawSection).getByRole('button', { name: /Hold to withdraw notice/i }))
    fireEvent.click(within(withdrawSection).getByRole('button', { name: /Confirm: withdraw notice/i }))
    await waitFor(() => expect(postCalls).toBe(1))

    // Unmount and remount standalone CardNoticeActions under SeatMemoryScope while POST is in flight.
    rerender(<SeatMemoryScope><StandaloneRouteHost mounted={false} /></SeatMemoryScope>)
    rerender(<SeatMemoryScope><StandaloneRouteHost mounted /></SeatMemoryScope>)
    await screen.findByRole('region', { name: 'Withdraw approved notice' })
    expect(noticesReads).toBe(2)

    phase = 1
    await act(async () => {
      postDeferred.resolve(json({ notice_id: NOTICE_ONE, state: 'withdrawn', held_rows_withdrawn: 0 }, 200))
      await Promise.resolve()
      await Promise.resolve()
      await Promise.resolve()
    })

    // Mount 2 must re-read notices through fallbackDrafts and never show the withdrawn notice as approved
    // beneath its own withdrawal confirmation banner.
    await waitFor(() => {
      expect(screen.getByText(new RegExp(`Notice withdrawn \\(${NOTICE_ONE}\\)`, 'i'))).toBeTruthy()
      expect(screen.getByText(/No approved notices on this card to withdraw/i)).toBeTruthy()
    })
    expect(noticesReads).toBeGreaterThanOrEqual(3)
    expect(document.querySelector(`article[data-notice-id="${NOTICE_ONE}"]`)).toBeNull()
  })

  it('[R3-F3a] cancels active 900ms hold on window blur even when button does not hold focus and tab remains visible', async () => {
    vi.useFakeTimers()
    let postCount = 0

    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (url.endsWith('/notices')) return json({ card_id: CARD_A, notices: [makeApprovedNotice(NOTICE_ONE)] })
      if (url.endsWith('/ledger')) return json(makeLedger())
      if (url.endsWith('/late-disposition')) return json({ card_id: CARD_A, base: 'active' })
      if (url.endsWith(`/notices/${NOTICE_ONE}/withdraw`) && init?.method === 'POST') {
        postCount += 1
        return json({ notice_id: NOTICE_ONE, state: 'withdrawn', held_rows_withdrawn: 0 })
      }
      return json({ detail: 'unexpected' }, 500)
    })

    render(<CardNoticeActions cardId={CARD_A} seat={SEAT} />)
    await act(async () => {
      await Promise.resolve()
      await Promise.resolve()
      await Promise.resolve()
    })

    const withdrawSection = screen.getByRole('region', { name: 'Withdraw approved notice' })
    fireEvent.change(within(withdrawSection).getByRole('textbox'), {
      target: { value: 'Wrong door named' },
    })
    const holdBtn = within(withdrawSection).getByRole('button', { name: /Hold to withdraw notice/i })

    // Pointer hold begins without DOM focus on the button (macOS Safari/Firefox button behavior).
    fireEvent.pointerDown(holdBtn, { button: 0, pointerId: 1 })
    await act(async () => { vi.advanceTimersByTime(300) })

    // Operator clicks a side-by-side desktop window: window blurs while tab stays visible.
    act(() => {
      window.dispatchEvent(new Event('blur'))
    })

    await act(async () => {
      vi.advanceTimersByTime(HOLD_MS)
      await Promise.resolve()
    })
    expect(postCount).toBe(0)
  })

  it('[R3-F3b] tears down post-commit pointer latch and window listeners on window blur during in-flight POST while tab remains visible', async () => {
    vi.useFakeTimers()
    const postDeferred = deferred<Response>()

    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (url.endsWith('/notices') && (!init?.method || init.method === 'GET')) {
        return json({ card_id: CARD_A, notices: [makeApprovedNotice(NOTICE_ONE)] })
      }
      if (url.endsWith('/ledger')) return json(makeLedger())
      if (url.endsWith('/late-disposition')) return json({ card_id: CARD_A, base: 'active' })
      if (url.endsWith(`/notices/${NOTICE_ONE}/withdraw`) && init?.method === 'POST') {
        return postDeferred.promise
      }
      return json({ detail: 'unexpected' }, 500)
    })

    const activeWin = new Set<string>()
    const origAdd = window.addEventListener.bind(window)
    const origRem = window.removeEventListener.bind(window)
    const ids = new WeakMap<object, number>()
    let seq = 1
    const tag = (type: string, fn: unknown, opts: unknown) => {
      const cap = typeof opts === 'boolean' ? opts : Boolean((opts as AddEventListenerOptions)?.capture)
      let id = 0
      if (fn && (typeof fn === 'object' || typeof fn === 'function')) {
        id = ids.get(fn as object) ?? 0
        if (!id) { id = seq++; ids.set(fn as object, id) }
      }
      return `${type}:${id}:${cap}`
    }
    vi.spyOn(window, 'addEventListener').mockImplementation((t, fn, opts) => {
      if (t === 'pointerup' || t === 'pointercancel') activeWin.add(tag(t, fn, opts))
      return origAdd(t, fn, opts)
    })
    vi.spyOn(window, 'removeEventListener').mockImplementation((t, fn, opts) => {
      if (t === 'pointerup' || t === 'pointercancel') activeWin.delete(tag(t, fn, opts))
      return origRem(t, fn, opts)
    })

    render(<CardNoticeActions cardId={CARD_A} seat={SEAT} />)
    await act(async () => {
      await Promise.resolve()
      await Promise.resolve()
      await Promise.resolve()
    })

    const withdrawSection = screen.getByRole('region', { name: 'Withdraw approved notice' })
    fireEvent.change(within(withdrawSection).getByRole('textbox'), {
      target: { value: 'Window blur during POST' },
    })
    const holdBtn = within(withdrawSection).getByRole('button', { name: /Hold to withdraw notice/i })
    holdBtn.focus()

    fireEvent.pointerDown(holdBtn, { button: 0, pointerId: 1 })
    await act(async () => {
      vi.advanceTimersByTime(HOLD_MS)
      await Promise.resolve()
    })
    expect(activeWin.size).toBe(2)

    // Side-by-side window receives focus (button.blur + window.blur while document stays visible);
    // pointer is released in the other window.
    act(() => {
      fireEvent.blur(holdBtn)
      window.dispatchEvent(new Event('blur'))
    })

    await act(async () => {
      vi.advanceTimersByTime(600)
      postDeferred.resolve(json({ detail: 'reason rejected by server check' }, 422))
      await Promise.resolve()
      await Promise.resolve()
      await Promise.resolve()
    })

    // Window capture listeners must be torn down and assistive .click() must open confirmstep immediately.
    expect(activeWin.size).toBe(0)
    fireEvent.click(holdBtn)
    expect(within(withdrawSection).queryByRole('button', { name: /Confirm: withdraw notice/i })).not.toBeNull()
  })

  it('[R3-F4a] preserves post-commit pointer release watcher across pointerleave during slow POST so re-enter release after 450ms never opens confirmstep', async () => {
    vi.useFakeTimers()
    const postDeferred = deferred<Response>()
    let postCount = 0

    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (url.endsWith('/notices') && (!init?.method || init.method === 'GET')) {
        return json({ card_id: CARD_A, notices: [makeApprovedNotice(NOTICE_ONE)] })
      }
      if (url.endsWith('/ledger')) return json(makeLedger())
      if (url.endsWith('/late-disposition')) return json({ card_id: CARD_A, base: 'active' })
      if (url.endsWith(`/notices/${NOTICE_ONE}/withdraw`) && init?.method === 'POST') {
        postCount += 1
        return postDeferred.promise
      }
      return json({ detail: 'unexpected' }, 500)
    })

    render(<CardNoticeActions cardId={CARD_A} seat={SEAT} />)
    await act(async () => {
      await Promise.resolve()
      await Promise.resolve()
      await Promise.resolve()
    })

    const withdrawSection = screen.getByRole('region', { name: 'Withdraw approved notice' })
    fireEvent.change(within(withdrawSection).getByRole('textbox'), {
      target: { value: 'Pointer leave during slow POST' },
    })
    const holdBtn = within(withdrawSection).getByRole('button', { name: /Hold to withdraw notice/i })

    fireEvent.pointerDown(holdBtn, { button: 0, pointerId: 1 })
    await act(async () => {
      vi.advanceTimersByTime(HOLD_MS)
      await Promise.resolve()
    })
    expect(postCount).toBe(1)

    // Pointer drifts off button during slow POST, then POST settles 422 after >450ms and pointer lifts back on button.
    await act(async () => { vi.advanceTimersByTime(100) })
    fireEvent.pointerLeave(holdBtn, { pointerId: 1 })
    await act(async () => {
      vi.advanceTimersByTime(550)
      postDeferred.resolve(json({ detail: 'reason rejected by server check' }, 422))
      await Promise.resolve()
      await Promise.resolve()
      await Promise.resolve()
    })

    fireEvent.pointerUp(holdBtn, { button: 0, pointerId: 1 })
    fireEvent.click(holdBtn)
    expect(within(withdrawSection).queryByRole('button', { name: /Confirm: withdraw notice/i })).toBeNull()
  })

  it('[R3-F4b] suppresses spurious confirmstep when pointer held across mid-hold pointerleave drifts back and releases after 450ms', async () => {
    vi.useFakeTimers()

    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input) => {
      const url = String(input)
      if (url.endsWith('/notices')) return json({ card_id: CARD_A, notices: [makeApprovedNotice(NOTICE_ONE)] })
      if (url.endsWith('/ledger')) return json(makeLedger())
      if (url.endsWith('/late-disposition')) return json({ card_id: CARD_A, base: 'active' })
      return json({ detail: 'unexpected' }, 500)
    })

    render(<CardNoticeActions cardId={CARD_A} seat={SEAT} />)
    await act(async () => {
      await Promise.resolve()
      await Promise.resolve()
      await Promise.resolve()
    })

    const withdrawSection = screen.getByRole('region', { name: 'Withdraw approved notice' })
    fireEvent.change(within(withdrawSection).getByRole('textbox'), {
      target: { value: 'Mid-hold leave drift test' },
    })
    const holdBtn = within(withdrawSection).getByRole('button', { name: /Hold to withdraw notice/i })

    fireEvent.pointerDown(holdBtn, { button: 0, pointerId: 1 })
    await act(async () => { vi.advanceTimersByTime(200) })
    fireEvent.pointerLeave(holdBtn, { pointerId: 1 })
    await act(async () => { vi.advanceTimersByTime(650) })
    fireEvent.pointerUp(holdBtn, { button: 0, pointerId: 1 })
    fireEvent.click(holdBtn)
    expect(within(withdrawSection).queryByRole('button', { name: /Confirm: withdraw notice/i })).toBeNull()

    // A fresh deliberate tap afterward still opens confirmstep cleanly.
    fireEvent.pointerDown(holdBtn, { button: 0, pointerId: 2 })
    await act(async () => { vi.advanceTimersByTime(40) })
    fireEvent.pointerUp(holdBtn, { button: 0, pointerId: 2 })
    fireEvent.click(holdBtn)
    expect(within(withdrawSection).queryByRole('button', { name: /Confirm: withdraw notice/i })).not.toBeNull()
  })

  it('[R3-F5] prevents default on Space auto-repeat keydown and Space keyup during a 900ms keyboard hold', async () => {
    vi.useFakeTimers()
    let postCount = 0

    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (url.endsWith('/notices')) return json({ card_id: CARD_A, notices: [makeApprovedNotice(NOTICE_ONE)] })
      if (url.endsWith('/ledger')) return json(makeLedger())
      if (url.endsWith('/late-disposition')) return json({ card_id: CARD_A, base: 'active' })
      if (url.endsWith(`/notices/${NOTICE_ONE}/withdraw`) && init?.method === 'POST') {
        postCount += 1
        return json({ notice_id: NOTICE_ONE, state: 'withdrawn', held_rows_withdrawn: 0 })
      }
      return json({ detail: 'unexpected' }, 500)
    })

    render(<CardNoticeActions cardId={CARD_A} seat={SEAT} />)
    await act(async () => {
      await Promise.resolve()
      await Promise.resolve()
      await Promise.resolve()
    })

    const withdrawSection = screen.getByRole('region', { name: 'Withdraw approved notice' })
    fireEvent.change(within(withdrawSection).getByRole('textbox'), {
      target: { value: 'Keyboard space repeat test' },
    })
    const holdBtn = within(withdrawSection).getByRole('button', { name: /Hold to withdraw notice/i })

    const initialDown = new KeyboardEvent('keydown', { key: ' ', bubbles: true, cancelable: true, repeat: false })
    act(() => { holdBtn.dispatchEvent(initialDown) })
    expect(initialDown.defaultPrevented).toBe(true)

    // OS key-repeat arrives ~400ms into the 900ms hold; if unprevented it scrolls the page and aborts the hold.
    await act(async () => { vi.advanceTimersByTime(400) })
    const repeatDown = new KeyboardEvent('keydown', { key: ' ', bubbles: true, cancelable: true, repeat: true })
    act(() => { holdBtn.dispatchEvent(repeatDown) })
    expect(repeatDown.defaultPrevented).toBe(true)

    const keyUp = new KeyboardEvent('keyup', { key: ' ', bubbles: true, cancelable: true })
    act(() => { holdBtn.dispatchEvent(keyUp) })
    expect(keyUp.defaultPrevented).toBe(true)
    expect(postCount).toBe(0)
  })
})
