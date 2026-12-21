// PR 3812 Round 2 adversarial witness suite for CardNoticeActions.tsx.
// Fictional data only. Every test holds its state open by construction
// (deferred promises or fake timers), never by machine speed.
import { act, cleanup, fireEvent, render, screen, waitFor, within } from '@testing-library/react'
import { afterEach, describe, expect, it, vi } from 'vitest'

import { CardNoticeActions, HOLD_MS, type Seat } from './CardNoticeActions'
import { Drafts, SeatMemoryScope, useSeatMemory } from './session'

const CARD_A = '11111111-1111-4111-8111-aaaa00002001'
const NOTICE_APPROVED = 'aaaaaaaa-1111-4111-8111-bbbb00002001'
const EVENT_CORR = 'cccccccc-1111-4111-8111-dddd00002001'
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

function makeApprovedNotice(id = NOTICE_APPROVED, state = 'approved') {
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

afterEach(() => {
  cleanup()
  vi.useRealTimers()
  vi.restoreAllMocks()
  Object.defineProperty(document, 'visibilityState', { value: 'visible', configurable: true })
})

describe('PR 3812 R2 blocking witnesses — CardNoticeActions', () => {
  it('[R2-F2a] surfaces 409 refusal on remounted panel after issue 941 route unmount when withdrawn/dispatching notice leaves approved list', async () => {
    const postDeferred = deferred<Response>()
    let phase = 0
    let postCount = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (url.endsWith('/notices') && (!init?.method || init.method === 'GET')) {
        return json({
          card_id: CARD_A,
          notices: [makeApprovedNotice(NOTICE_APPROVED, phase === 0 ? 'approved' : 'dispatching')],
        })
      }
      if (url.endsWith('/ledger')) return json(makeLedger())
      if (url.endsWith('/late-disposition')) return json({ card_id: CARD_A, base: 'active' })
      if (url.endsWith(`/notices/${NOTICE_APPROVED}/withdraw`) && init?.method === 'POST') {
        postCount += 1
        return postDeferred.promise
      }
      return json({ detail: 'unexpected' }, 500)
    })

    const { rerender } = render(
      <SeatMemoryScope>
        <RouteHost mounted />
      </SeatMemoryScope>,
    )

    const withdrawSection = await screen.findByRole('region', { name: 'Withdraw approved notice' })
    fireEvent.change(within(withdrawSection).getByRole('textbox'), {
      target: { value: 'Wrong building listed' },
    })
    fireEvent.click(within(withdrawSection).getByRole('button', { name: /Hold to withdraw notice/i }))
    fireEvent.click(within(withdrawSection).getByRole('button', { name: /Confirm: withdraw notice/i }))
    await waitFor(() => expect(postCount).toBe(1))

    // Route unmount and remount while POST is still in flight
    rerender(<SeatMemoryScope><RouteHost mounted={false} /></SeatMemoryScope>)
    rerender(<SeatMemoryScope><RouteHost mounted /></SeatMemoryScope>)

    const withdrawSection2 = await screen.findByRole('region', { name: 'Withdraw approved notice' })
    expect((within(withdrawSection2).getByRole('button', { name: /Hold to withdraw notice/i }) as HTMLButtonElement).disabled).toBe(true)

    // Mount 1 POST settles 409 because the notice already entered dispatching
    phase = 1
    await act(async () => {
      postDeferred.resolve(json({ detail: 'notice is already dispatching and cannot be withdrawn' }, 409))
      await Promise.resolve()
      await Promise.resolve()
      await Promise.resolve()
    })

    await waitFor(() => {
      expect(screen.getByText(/No approved notices on this card to withdraw/i)).toBeTruthy()
    })
    expect(screen.getByText(/notice is already dispatching and cannot be withdrawn/i)).toBeTruthy()
  })

  it('[R2-F2b] preserves confirmed 200 OK withdrawal banner across issue 941 route unmount when remount follow-up reads fail 500', async () => {
    const postDeferred = deferred<Response>()
    let failReads = false
    let postCount = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (url.endsWith('/notices') && (!init?.method || init.method === 'GET')) {
        if (failReads) return json({ detail: 'read store unavailable' }, 500)
        return json({ card_id: CARD_A, notices: [makeApprovedNotice()] })
      }
      if (url.endsWith('/ledger')) {
        if (failReads) return json({ detail: 'read store unavailable' }, 500)
        return json(makeLedger())
      }
      if (url.endsWith('/late-disposition')) return json({ card_id: CARD_A, base: 'active' })
      if (url.endsWith(`/notices/${NOTICE_APPROVED}/withdraw`) && init?.method === 'POST') {
        postCount += 1
        return postDeferred.promise
      }
      return json({ detail: 'unexpected' }, 500)
    })

    const { rerender } = render(
      <SeatMemoryScope>
        <RouteHost mounted />
      </SeatMemoryScope>,
    )

    const withdrawSection = await screen.findByRole('region', { name: 'Withdraw approved notice' })
    fireEvent.change(within(withdrawSection).getByRole('textbox'), {
      target: { value: 'Wrong door named' },
    })
    fireEvent.click(within(withdrawSection).getByRole('button', { name: /Hold to withdraw notice/i }))
    fireEvent.click(within(withdrawSection).getByRole('button', { name: /Confirm: withdraw notice/i }))
    await waitFor(() => expect(postCount).toBe(1))

    rerender(<SeatMemoryScope><RouteHost mounted={false} /></SeatMemoryScope>)
    rerender(<SeatMemoryScope><RouteHost mounted /></SeatMemoryScope>)
    await screen.findByRole('region', { name: 'Withdraw approved notice' })

    failReads = true
    await act(async () => {
      postDeferred.resolve(json({ notice_id: NOTICE_APPROVED, state: 'withdrawn', held_rows_withdrawn: 0 }, 200))
      await Promise.resolve()
      await Promise.resolve()
      await Promise.resolve()
    })

    await waitFor(() => {
      expect(screen.getByText(/read store unavailable/i)).toBeTruthy()
    })
    expect(screen.getByText(new RegExp(`Notice withdrawn \\(${NOTICE_APPROVED}\\)`, 'i'))).toBeTruthy()
  })

  it('[R2-F3] clears post-commit pointer latch and window listeners on visibilitychange hidden during in-flight POST so subsequent assistive click opens confirmstep', async () => {
    vi.useFakeTimers()
    const postDeferred = deferred<Response>()
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (url.endsWith('/notices') && (!init?.method || init.method === 'GET')) {
        return json({ card_id: CARD_A, notices: [makeApprovedNotice()] })
      }
      if (url.endsWith('/ledger')) return json(makeLedger())
      if (url.endsWith('/late-disposition')) return json({ card_id: CARD_A, base: 'active' })
      if (url.endsWith(`/notices/${NOTICE_APPROVED}/withdraw`) && init?.method === 'POST') {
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
      target: { value: 'Tab switch during POST' },
    })
    const holdBtn = within(withdrawSection).getByRole('button', { name: /Hold to withdraw notice/i })

    fireEvent.pointerDown(holdBtn, { button: 0, pointerId: 1 })
    await act(async () => {
      vi.advanceTimersByTime(HOLD_MS)
      await Promise.resolve()
    })
    expect(activeWin.size).toBe(2)

    // Operator switches tab while POST is in flight; pointer released outside this window
    Object.defineProperty(document, 'visibilityState', { value: 'hidden', configurable: true })
    act(() => { document.dispatchEvent(new Event('visibilitychange')) })

    await act(async () => {
      vi.advanceTimersByTime(600)
      postDeferred.resolve(json({ detail: 'reason rejected by server check' }, 422))
      await Promise.resolve()
      await Promise.resolve()
      await Promise.resolve()
    })

    Object.defineProperty(document, 'visibilityState', { value: 'visible', configurable: true })
    act(() => { document.dispatchEvent(new Event('visibilitychange')) })
    await act(async () => { vi.advanceTimersByTime(5000) })

    // Window capture listeners must not remain leaked, and assistive .click() must open confirmstep
    expect(activeWin.size).toBe(0)
    fireEvent.click(holdBtn)
    expect(within(withdrawSection).queryByRole('button', { name: /Confirm: withdraw notice/i })).not.toBeNull()
  })

  it('[R2-F4] does not open confirmstep when pointer held across mid-hold scroll abort is released after 450ms', async () => {
    vi.useFakeTimers()
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input) => {
      const url = String(input)
      if (url.endsWith('/notices')) return json({ card_id: CARD_A, notices: [makeApprovedNotice()] })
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
      target: { value: 'Wrong door named' },
    })
    const holdBtn = within(withdrawSection).getByRole('button', { name: /Hold to withdraw notice/i })

    // Pointer hold begins; scroll aborts at 200ms; operator finishes lifting finger at 850ms (>450ms later)
    fireEvent.pointerDown(holdBtn, { button: 0, pointerId: 1 })
    await act(async () => { vi.advanceTimersByTime(200) })
    act(() => { window.dispatchEvent(new Event('scroll')) })
    await act(async () => { vi.advanceTimersByTime(650) })
    fireEvent.pointerUp(holdBtn, { button: 0, pointerId: 1 })
    fireEvent.click(holdBtn)

    expect(within(withdrawSection).queryByRole('button', { name: /Confirm: withdraw notice/i })).toBeNull()

    // A fresh deliberate tap afterward still opens confirmstep cleanly
    fireEvent.pointerDown(holdBtn, { button: 0, pointerId: 2 })
    await act(async () => { vi.advanceTimersByTime(40) })
    fireEvent.pointerUp(holdBtn, { button: 0, pointerId: 2 })
    fireEvent.click(holdBtn)
    expect(within(withdrawSection).queryByRole('button', { name: /Confirm: withdraw notice/i })).not.toBeNull()
  })

  it('[R2-F5] withholds stale pre-collapse controls when collapsed panel re-expands while fresh GET reads are in flight', async () => {
    let baseReads = 0
    let noticesReads = 0
    const secondNotices = deferred<Response>()
    const secondBase = deferred<Response>()
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input) => {
      const url = String(input)
      if (url.endsWith('/notices')) {
        noticesReads += 1
        if (noticesReads === 1) return json({ card_id: CARD_A, notices: [makeApprovedNotice()] })
        return secondNotices.promise
      }
      if (url.endsWith('/ledger')) return json(makeLedger())
      if (url.endsWith('/late-disposition')) {
        baseReads += 1
        if (baseReads === 1) return json({ card_id: CARD_A, base: 'resolved' })
        return secondBase.promise
      }
      return json({ detail: 'unexpected' }, 500)
    })

    const { container } = render(<CardNoticeActions cardId={CARD_A} seat={SEAT} collapsed />)
    const details = container.querySelector('details') as HTMLDetailsElement
    details.open = true
    fireEvent(details, new Event('toggle'))

    await screen.findByText(/Card state: resolved \(eligible to reopen/i)
    expect(document.querySelector(`article[data-notice-id="${NOTICE_APPROVED}"]`)).not.toBeNull()

    // Collapse panel; server state advances externally; re-expand panel
    details.open = false
    fireEvent(details, new Event('toggle'))
    details.open = true
    fireEvent(details, new Event('toggle'))

    await waitFor(() => {
      expect(noticesReads).toBe(2)
      expect(baseReads).toBe(2)
    })

    // While the fresh re-expand reads are in flight, stale pre-collapse controls must not stand armed
    expect(document.querySelector(`article[data-notice-id="${NOTICE_APPROVED}"]`)).toBeNull()
    expect(screen.queryByText(/Card state: resolved \(eligible to reopen/i)).toBeNull()

    secondNotices.resolve(json({ card_id: CARD_A, notices: [makeApprovedNotice(NOTICE_APPROVED, 'withdrawn')] }))
    secondBase.resolve(json({ card_id: CARD_A, base: 'active' }))
    await waitFor(() => {
      expect(screen.getByText(/No approved notices on this card to withdraw/i)).toBeTruthy()
      expect(screen.getByText(/Card state is active/i)).toBeTruthy()
    })
  })
})
