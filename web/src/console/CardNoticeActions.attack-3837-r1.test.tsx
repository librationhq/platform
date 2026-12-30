// Independent adversarial witness for PR 3837 Round 1 (issue 3747 PR B1) on
// CardNoticeActions.tsx. Fictional data only. Zero colour literals, zero inline
// styles, zero raw setTimeout, and every async/timer case holds state open by
// construction.
import { act, cleanup, fireEvent, render, screen, waitFor, within } from '@testing-library/react'
import { afterEach, describe, expect, it, vi } from 'vitest'

import { CardNoticeActions, HOLD_MS, type Seat } from './CardNoticeActions'
import { Drafts, SeatMemoryScope, useSeatMemory } from './session'

const CARD_A = '11111111-1111-4111-8111-aaaa00003837'
const NOTICE_APPROVED = 'aaaaaaaa-1111-4111-8111-bbbb00003837'
const NOTICE_DRAFT = 'cccccccc-1111-4111-8111-dddd00003837'
const SEAT_A: Seat = { handle: 'ops-coordinator', display_name: 'Ops Coordinator' }
const SEAT_B: Seat = { handle: 'duty-approver', display_name: 'Duty Approver' }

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

function makePointerEvent(
  type: string,
  opts: {
    button?: number
    pointerId?: number
    pointerType?: string
    isPrimary?: boolean
    ctrlKey?: boolean
    altKey?: boolean
    metaKey?: boolean
    shiftKey?: boolean
    clientX?: number
    clientY?: number
  } = {},
): Event {
  const ev = new MouseEvent(type, {
    bubbles: true,
    cancelable: true,
    button: opts.button !== undefined ? opts.button : 0,
    ctrlKey: Boolean(opts.ctrlKey),
    altKey: Boolean(opts.altKey),
    metaKey: Boolean(opts.metaKey),
    shiftKey: Boolean(opts.shiftKey),
    clientX: opts.clientX !== undefined ? opts.clientX : 0,
    clientY: opts.clientY !== undefined ? opts.clientY : 0,
  })
  Object.defineProperty(ev, 'pointerId', { value: opts.pointerId !== undefined ? opts.pointerId : 1 })
  Object.defineProperty(ev, 'pointerType', { value: opts.pointerType !== undefined ? opts.pointerType : 'touch' })
  Object.defineProperty(ev, 'isPrimary', { value: opts.isPrimary !== undefined ? opts.isPrimary : true })
  return ev
}

function makeNotice(
  id: string,
  state: 'approved' | 'draft' | 'pending_approval' | 'withdrawn' | 'sent',
  instruction: string | null = null,
) {
  return {
    notice_id: id,
    state,
    owner_ref: 'duty-facilities',
    urgency: 'urgent',
    harm_correction: false,
    expiry: '2026-12-22T18:00:00Z',
    approval: state === 'approved'
      ? {
          approver_ref: 'dean-rivera',
          reason: 'Confirmed pipe burst in North Hall',
          approved_at: '2026-12-20T12:00:00Z',
        }
      : null,
    recipient_count: 14,
    deliveries: [],
    confession: null,
    words: {
      source: state === 'approved' ? 'signed_artifact' : 'notice_columns',
      body: 'Campus notice about North Hall.',
      instruction,
      refusal: null,
    },
    approvable: state === 'pending_approval',
    unapprovable_reason: null,
    aggregate_cap_hold: null,
  }
}

function RouteHost({
  mounted,
  seat = SEAT_A,
}: {
  mounted: boolean
  seat?: Seat | null
}) {
  const store = useSeatMemory(seat ? seat.handle : null)
  return (
    <Drafts.Provider value={store}>
      {mounted ? <CardNoticeActions cardId={CARD_A} seat={seat} /> : <p>away</p>}
    </Drafts.Provider>
  )
}

function trackWindowListeners(types: string[]) {
  const active = new Set<string>()
  const origAdd = window.addEventListener.bind(window)
  const origRem = window.removeEventListener.bind(window)
  const ids = new WeakMap<object, number>()
  let seq = 1
  const tag = (type: string, fn: unknown, opts: unknown) => {
    const cap = typeof opts === 'boolean' ? opts : Boolean((opts as AddEventListenerOptions)?.capture)
    let id = 0
    if (fn && (typeof fn === 'object' || typeof fn === 'function')) {
      id = ids.get(fn as object) || 0
      if (!id) {
        id = seq++
        ids.set(fn as object, id)
      }
    }
    return `${type}:${id}:${cap}`
  }
  const wanted = new Set(types)
  vi.spyOn(window, 'addEventListener').mockImplementation((t, fn, opts) => {
    if (wanted.has(t)) active.add(tag(t, fn, opts))
    return origAdd(t, fn, opts)
  })
  vi.spyOn(window, 'removeEventListener').mockImplementation((t, fn, opts) => {
    if (wanted.has(t)) active.delete(tag(t, fn, opts))
    return origRem(t, fn, opts)
  })
  return active
}

afterEach(() => {
  cleanup()
  vi.useRealTimers()
  vi.restoreAllMocks()
  Object.defineProperty(document, 'visibilityState', { value: 'visible', configurable: true })
  Object.defineProperty(document, 'hidden', { value: false, configurable: true })
})

describe('PR 3837 R1 [F1] — active 900ms hold & post-commit watcher window contextmenu guard', () => {
  it('F1a: touch hold within 12px fuzz is aborted by capture-phase window contextmenu (body and non-bubbling child) without committing', async () => {
    vi.useFakeTimers()
    let postCount = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (url.endsWith('/notices')) {
        return json({ card_id: CARD_A, notices: [makeNotice(NOTICE_APPROVED, 'approved')] })
      }
      if (url.endsWith(`/notices/${NOTICE_APPROVED}/withdraw`) && init?.method === 'POST') {
        postCount += 1
        return json({ detail: 'reason rejected' }, 422)
      }
      return json({ detail: 'unexpected' }, 500)
    })

    const activeWin = trackWindowListeners(['pointerup', 'pointercancel', 'contextmenu'])
    render(<CardNoticeActions cardId={CARD_A} seat={SEAT_A} />)
    await act(async () => { await Promise.resolve(); await Promise.resolve(); await Promise.resolve() })

    const sec = screen.getByRole('region', { name: 'Withdraw approved notice' })
    fireEvent.change(within(sec).getByRole('textbox'), { target: { value: 'Touch contextmenu guard' } })
    const holdBtn = within(sec).getByRole('button', { name: /Hold to withdraw notice/i })
    vi.spyOn(holdBtn, 'getBoundingClientRect').mockReturnValue({
      left: 100, top: 100, right: 260, bottom: 144, width: 160, height: 44, x: 100, y: 100,
      toJSON: () => ({}),
    } as DOMRect)

    // Touch drifts 6px off button (inside 12px touch fuzz) and OS long-press fires contextmenu on body
    act(() => {
      holdBtn.dispatchEvent(makePointerEvent('pointerdown', { pointerId: 1, pointerType: 'touch', clientX: 150, clientY: 120 }))
    })
    await act(async () => { vi.advanceTimersByTime(300) })
    act(() => {
      window.dispatchEvent(makePointerEvent('pointermove', { pointerId: 1, pointerType: 'touch', clientX: 150, clientY: 94 }))
      document.body.dispatchEvent(new MouseEvent('contextmenu', { bubbles: true, cancelable: true }))
    })
    await act(async () => {
      vi.advanceTimersByTime(HOLD_MS)
      await Promise.resolve()
      await Promise.resolve()
    })
    expect(postCount).toBe(0)
    act(() => {
      document.body.dispatchEvent(makePointerEvent('pointerup', { pointerId: 1, pointerType: 'touch' }))
    })
    expect(activeWin.size).toBe(0)

    // Non-bubbling contextmenu on nested <small> inside button must also abort a mouse hold via capture-phase
    // listener (a finger's own long press sends the same menu, and that hold goes on)
    const smallEl = holdBtn.querySelector('small') as HTMLElement
    act(() => {
      holdBtn.dispatchEvent(makePointerEvent('pointerdown', { pointerId: 2, pointerType: 'mouse', clientX: 150, clientY: 120 }))
    })
    await act(async () => { vi.advanceTimersByTime(300) })
    act(() => {
      smallEl.dispatchEvent(new MouseEvent('contextmenu', { bubbles: false, cancelable: true }))
    })
    await act(async () => {
      vi.advanceTimersByTime(HOLD_MS)
      await Promise.resolve()
      await Promise.resolve()
    })
    expect(postCount).toBe(0)
    act(() => {
      document.body.dispatchEvent(makePointerEvent('pointerup', { pointerId: 2, pointerType: 'mouse' }))
    })
    expect(activeWin.size).toBe(0)

    // Positive control: uninterrupted 900ms touch hold commits once
    act(() => {
      holdBtn.dispatchEvent(makePointerEvent('pointerdown', { pointerId: 3, pointerType: 'touch', clientX: 150, clientY: 120 }))
    })
    await act(async () => {
      vi.advanceTimersByTime(HOLD_MS)
      await Promise.resolve()
      await Promise.resolve()
    })
    expect(postCount).toBe(1)
    act(() => {
      holdBtn.dispatchEvent(makePointerEvent('pointerup', { pointerId: 3, pointerType: 'touch', clientX: 150, clientY: 120 }))
    })
    expect(activeWin.size).toBe(0)
  })

  it('F1b: keyboard Space hold is aborted by window/body right-click contextmenu without committing', async () => {
    vi.useFakeTimers()
    let postCount = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (url.endsWith('/notices')) {
        return json({ card_id: CARD_A, notices: [makeNotice(NOTICE_APPROVED, 'approved')] })
      }
      if (url.endsWith(`/notices/${NOTICE_APPROVED}/withdraw`) && init?.method === 'POST') {
        postCount += 1
        return json({ detail: 'reason rejected' }, 422)
      }
      return json({ detail: 'unexpected' }, 500)
    })

    const activeWin = trackWindowListeners(['pointerup', 'pointercancel', 'contextmenu'])
    render(<CardNoticeActions cardId={CARD_A} seat={SEAT_A} />)
    await act(async () => { await Promise.resolve(); await Promise.resolve(); await Promise.resolve() })

    const sec = screen.getByRole('region', { name: 'Withdraw approved notice' })
    fireEvent.change(within(sec).getByRole('textbox'), { target: { value: 'Space contextmenu guard' } })
    const holdBtn = within(sec).getByRole('button', { name: /Hold to withdraw notice/i })
    holdBtn.focus()

    fireEvent.keyDown(holdBtn, { key: ' ', code: 'Space', repeat: false })
    await act(async () => { vi.advanceTimersByTime(300) })
    act(() => {
      document.body.dispatchEvent(new MouseEvent('contextmenu', { bubbles: true, cancelable: true }))
    })
    await act(async () => {
      vi.advanceTimersByTime(HOLD_MS)
      await Promise.resolve()
      await Promise.resolve()
    })
    expect(postCount).toBe(0)
    expect(activeWin.size).toBe(0)
  })

  it('F1c: watchPostCommitPointer cleans up window listeners on capture-phase contextmenu', async () => {
    vi.useFakeTimers()
    vi.spyOn(globalThis, 'fetch').mockResolvedValue(
      json({ card_id: CARD_A, notices: [makeNotice(NOTICE_APPROVED, 'approved')] }),
    )
    const activeWin = trackWindowListeners(['pointerup', 'pointercancel', 'contextmenu'])

    render(<CardNoticeActions cardId={CARD_A} seat={SEAT_A} />)
    await act(async () => { await Promise.resolve(); await Promise.resolve(); await Promise.resolve() })

    const sec = screen.getByRole('region', { name: 'Withdraw approved notice' })
    fireEvent.change(within(sec).getByRole('textbox'), { target: { value: 'Watcher contextmenu cleanup' } })
    const holdBtn = within(sec).getByRole('button', { name: /Hold to withdraw notice/i })

    act(() => {
      holdBtn.dispatchEvent(makePointerEvent('pointerdown', { pointerId: 1, pointerType: 'touch' }))
    })
    await act(async () => { vi.advanceTimersByTime(200) })
    act(() => { window.dispatchEvent(new Event('scroll')) })
    expect(activeWin.size).toBeGreaterThan(0)
    act(() => {
      document.body.dispatchEvent(new MouseEvent('contextmenu', { bubbles: true, cancelable: true }))
    })
    expect(activeWin.size).toBe(0)
  })
})

describe('PR 3837 R1 [F2] — confirmstep pointercancel, drag-off release, and modifier-chord dismissal', () => {
  it('F2a: pointercancel after Safari blur(relatedTarget=null) dismisses confirmstep', async () => {
    let postCount = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (url.endsWith('/notices')) return json({ card_id: CARD_A, notices: [makeNotice(NOTICE_APPROVED, 'approved')] })
      if (init?.method === 'POST') {
        postCount += 1
        return json({ detail: 'reason rejected' }, 422)
      }
      return json({ detail: 'unexpected' }, 500)
    })

    render(<CardNoticeActions cardId={CARD_A} seat={SEAT_A} />)
    const sec = await screen.findByRole('region', { name: 'Withdraw approved notice' })
    fireEvent.change(within(sec).getByRole('textbox'), { target: { value: 'Pointercancel dismissal' } })
    const holdBtn = within(sec).getByRole('button', { name: /Hold to withdraw notice/i })

    fireEvent.click(holdBtn)
    const confirmBtn = within(sec).getByRole('button', { name: /Confirm: withdraw notice/i })
    const step = confirmBtn.closest('.confirmstep') as HTMLElement
    act(() => {
      confirmBtn.dispatchEvent(makePointerEvent('pointerdown', { pointerId: 1, pointerType: 'touch' }))
      fireEvent.blur(step, { relatedTarget: null })
      confirmBtn.dispatchEvent(makePointerEvent('pointercancel', { button: -1, pointerId: 1, pointerType: 'touch' }))
    })
    await act(async () => { await Promise.resolve() })
    expect(within(sec).queryByRole('button', { name: /Confirm: withdraw notice/i })).toBeNull()

    // Positive control: unmodified primary press + Safari blur + inside pointerup + click still commits
    fireEvent.click(holdBtn)
    const confirmOk = within(sec).getByRole('button', { name: /Confirm: withdraw notice/i })
    const stepOk = confirmOk.closest('.confirmstep') as HTMLElement
    act(() => {
      confirmOk.dispatchEvent(makePointerEvent('pointerdown', { pointerId: 2, pointerType: 'touch' }))
      fireEvent.blur(stepOk, { relatedTarget: null })
    })
    expect(within(sec).queryByRole('button', { name: /Confirm: withdraw notice/i })).not.toBeNull()
    act(() => {
      confirmOk.dispatchEvent(makePointerEvent('pointerup', { pointerId: 2, pointerType: 'touch' }))
    })
    fireEvent.click(confirmOk)
    await waitFor(() => expect(postCount).toBe(1))
  })

  it('F2b: drag-off pointerup outside confirmstep after Safari blur(relatedTarget=null) dismisses confirmstep', async () => {
    vi.spyOn(globalThis, 'fetch').mockResolvedValue(
      json({ card_id: CARD_A, notices: [makeNotice(NOTICE_APPROVED, 'approved')] }),
    )
    render(<CardNoticeActions cardId={CARD_A} seat={SEAT_A} />)
    const sec = await screen.findByRole('region', { name: 'Withdraw approved notice' })
    fireEvent.change(within(sec).getByRole('textbox'), { target: { value: 'Drag-off release dismissal' } })
    const holdBtn = within(sec).getByRole('button', { name: /Hold to withdraw notice/i })

    fireEvent.click(holdBtn)
    const confirmBtn = within(sec).getByRole('button', { name: /Confirm: withdraw notice/i })
    const step = confirmBtn.closest('.confirmstep') as HTMLElement
    act(() => {
      confirmBtn.dispatchEvent(makePointerEvent('pointerdown', { pointerId: 1, pointerType: 'mouse' }))
      fireEvent.blur(step, { relatedTarget: null })
      document.body.dispatchEvent(makePointerEvent('pointerup', { pointerId: 1, pointerType: 'mouse' }))
    })
    await act(async () => { await Promise.resolve() })
    expect(within(sec).queryByRole('button', { name: /Confirm: withdraw notice/i })).toBeNull()
  })

  it('F2c: Meta/Alt/Shift pointerdown and mousedown on Confirm do not latch stepPointerActive and allow blur dismissal', async () => {
    vi.spyOn(globalThis, 'fetch').mockResolvedValue(
      json({ card_id: CARD_A, notices: [makeNotice(NOTICE_APPROVED, 'approved')] }),
    )
    render(<CardNoticeActions cardId={CARD_A} seat={SEAT_A} />)
    const sec = await screen.findByRole('region', { name: 'Withdraw approved notice' })
    fireEvent.change(within(sec).getByRole('textbox'), { target: { value: 'Modifier chord guard' } })
    const holdBtn = within(sec).getByRole('button', { name: /Hold to withdraw notice/i })

    for (const [idx, mod] of ([{ metaKey: true }, { altKey: true }, { shiftKey: true }] as const).entries()) {
      fireEvent.click(holdBtn)
      const confirmBtn = within(sec).getByRole('button', { name: /Confirm: withdraw notice/i })
      const step = confirmBtn.closest('.confirmstep') as HTMLElement
      act(() => {
        confirmBtn.dispatchEvent(makePointerEvent('pointerdown', { button: 0, pointerId: 10 + idx, pointerType: 'mouse', ...mod }))
        fireEvent.mouseDown(confirmBtn, { button: 0, ...mod })
        fireEvent.blur(step, { relatedTarget: null })
      })
      expect(within(sec).queryByRole('button', { name: /Confirm: withdraw notice/i })).toBeNull()
    }
  })
})

describe('PR 3837 R1 [F3] — presented refusal dismissal on failed follow-up GET and commit-window Refresh', () => {
  it('F3a: 409 followed by failed GET /notices (500) then Refresh clears dismissed 409 without ghost-resurfacing while preserving mounted 422', async () => {
    let noticeState: 'draft' | 'approved' = 'draft'
    let failNextGet = false
    let postStatus = 409
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (url.endsWith('/notices')) {
        if (failNextGet) {
          failNextGet = false
          return json({ detail: 'storage offline' }, 500)
        }
        return json({ card_id: CARD_A, notices: [makeNotice(NOTICE_DRAFT, noticeState)] })
      }
      if (url.endsWith(`/notices/${NOTICE_DRAFT}/instruction`) && init?.method === 'POST') {
        if (postStatus === 409) {
          failNextGet = true
          return json({ detail: 'notice is already approved; instruction is locked' }, 409)
        }
        return json({ detail: 'instruction failed validation' }, 422)
      }
      return json({ detail: 'unexpected' }, 500)
    })

    render(<SeatMemoryScope><RouteHost mounted seat={SEAT_A} /></SeatMemoryScope>)
    const instSec = await screen.findByRole('region', { name: 'Draft instruction line' })
    fireEvent.change(within(instSec).getByRole('textbox'), { target: { value: 'Use east stair' } })
    fireEvent.click(within(instSec).getByRole('button', { name: /Hold to save instruction/i }))
    fireEvent.click(within(instSec).getByRole('button', { name: /Confirm: save instruction/i }))

    expect(await screen.findByText(/storage offline/i)).toBeTruthy()
    expect(screen.getByText(/notice is already approved; instruction is locked/i)).toBeTruthy()

    noticeState = 'draft'
    fireEvent.click(screen.getByRole('button', { name: 'Refresh' }))
    await screen.findByRole('button', { name: /Hold to save instruction/i })
    expect(screen.queryByText(/notice is already approved; instruction is locked/i)).toBeNull()

    // Positive control: mounted 422 refusal persists across Refresh
    postStatus = 422
    fireEvent.click(screen.getByRole('button', { name: /Hold to save instruction/i }))
    fireEvent.click(screen.getByRole('button', { name: /Confirm: save instruction/i }))
    expect(await screen.findByText(/instruction failed validation/i)).toBeTruthy()
    fireEvent.click(screen.getByRole('button', { name: 'Refresh' }))
    await screen.findByRole('button', { name: /Hold to save instruction/i })
    expect(screen.getByText(/instruction failed validation/i)).toBeTruthy()
  })

  it('F3b: Refresh clicked in DOM-commit-to-passive-effect window right after 409 unmounted banner commits clears refusal cleanly', async () => {
    let noticeState: 'draft' | 'approved' = 'draft'
    let armedClick = false
    let clickedInCommitWindow = false
    let gets = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (url.endsWith('/notices')) {
        gets += 1
        return json({ card_id: CARD_A, notices: [makeNotice(NOTICE_DRAFT, noticeState)] })
      }
      if (url.endsWith(`/notices/${NOTICE_DRAFT}/instruction`) && init?.method === 'POST') {
        noticeState = 'approved'
        armedClick = true
        return json({ detail: 'notice is already approved; instruction is locked' }, 409)
      }
      return json({ detail: 'unexpected' }, 500)
    })

    const { container } = render(<SeatMemoryScope><RouteHost mounted seat={SEAT_A} /></SeatMemoryScope>)
    const observer = new MutationObserver(() => {
      if (!armedClick) return
      const text = container.textContent || ''
      if (
        text.includes('notice is already approved; instruction is locked')
        && text.includes('No draft or pending-approval notices on this card.')
      ) {
        armedClick = false
        clickedInCommitWindow = true
        noticeState = 'draft'
        const refreshBtn = container.querySelector('button.quiet') as HTMLButtonElement | null
        refreshBtn?.click()
      }
    })
    observer.observe(container, { childList: true, subtree: true })

    try {
      const instSec = await screen.findByRole('region', { name: 'Draft instruction line' })
      fireEvent.change(within(instSec).getByRole('textbox'), { target: { value: 'Use north exit' } })
      fireEvent.click(within(instSec).getByRole('button', { name: /Hold to save instruction/i }))
      fireEvent.click(within(instSec).getByRole('button', { name: /Confirm: save instruction/i }))

      await waitFor(() => expect(clickedInCommitWindow).toBe(true))
      await waitFor(() => expect(gets).toBe(3))
      await screen.findByRole('button', { name: /Hold to save instruction/i })
      expect(screen.queryByText(/notice is already approved; instruction is locked/i)).toBeNull()
    } finally {
      observer.disconnect()
    }
  })
})

describe('PR 3837 R1 [F4] — cross-seat ABA & sign-out session isolation', () => {
  it('F4a: SEAT_A -> SEAT_B -> SEAT_A (ABA) isolates Session 2 from Session 1 stale 200 OK POST while preserving same-seat route unmount', async () => {
    const postAba = deferred<Response>()
    let getCount = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (url.endsWith('/notices')) {
        getCount += 1
        return json({ card_id: CARD_A, notices: [makeNotice(NOTICE_APPROVED, 'approved')] })
      }
      if (url.endsWith(`/notices/${NOTICE_APPROVED}/withdraw`) && init?.method === 'POST') {
        return postAba.promise
      }
      return json({ detail: 'unexpected' }, 500)
    })

    const view = render(<CardNoticeActions cardId={CARD_A} seat={SEAT_A} />)
    const sec = await screen.findByRole('region', { name: 'Withdraw approved notice' })
    expect(getCount).toBe(1)

    fireEvent.change(within(sec).getByRole('textbox'), { target: { value: 'Session 1 ABA reason' } })
    fireEvent.click(within(sec).getByRole('button', { name: /Hold to withdraw notice/i }))
    fireEvent.click(within(sec).getByRole('button', { name: /Confirm: withdraw notice/i }))

    view.rerender(<CardNoticeActions cardId={CARD_A} seat={SEAT_B} />)
    await waitFor(() => expect(getCount).toBe(2))
    await screen.findByRole('region', { name: 'Withdraw approved notice' })

    view.rerender(<CardNoticeActions cardId={CARD_A} seat={SEAT_A} />)
    await waitFor(() => expect(getCount).toBe(3))
    await screen.findByRole('region', { name: 'Withdraw approved notice' })

    await act(async () => {
      postAba.resolve(json({ notice_id: NOTICE_APPROVED, state: 'withdrawn', held_rows_withdrawn: 0 }, 200))
      await Promise.resolve(); await Promise.resolve(); await Promise.resolve()
    })
    expect(getCount).toBe(3)
    expect(screen.queryByText(new RegExp(`Notice withdrawn \\(${NOTICE_APPROVED}\\)`, 'i'))).toBeNull()
    view.unmount()

    // Positive control: same-seat route unmount -> settle -> remount (issue 941) preserves unseen banner
    const postRoute = deferred<Response>()
    let routeState: 'approved' | 'withdrawn' = 'approved'
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (url.endsWith('/notices')) return json({ card_id: CARD_A, notices: [makeNotice(NOTICE_APPROVED, routeState)] })
      if (url.endsWith(`/notices/${NOTICE_APPROVED}/withdraw`) && init?.method === 'POST') return postRoute.promise
      return json({ detail: 'unexpected' }, 500)
    })

    const viewRoute = render(<SeatMemoryScope><RouteHost mounted seat={SEAT_A} /></SeatMemoryScope>)
    const secRoute = await screen.findByRole('region', { name: 'Withdraw approved notice' })
    fireEvent.change(within(secRoute).getByRole('textbox'), { target: { value: 'Route transition reason' } })
    fireEvent.click(within(secRoute).getByRole('button', { name: /Hold to withdraw notice/i }))
    fireEvent.click(within(secRoute).getByRole('button', { name: /Confirm: withdraw notice/i }))

    viewRoute.rerender(<SeatMemoryScope><RouteHost mounted={false} seat={SEAT_A} /></SeatMemoryScope>)
    routeState = 'withdrawn'
    await act(async () => {
      postRoute.resolve(json({ notice_id: NOTICE_APPROVED, state: 'withdrawn', held_rows_withdrawn: 0 }, 200))
      await Promise.resolve(); await Promise.resolve(); await Promise.resolve()
    })
    viewRoute.rerender(<SeatMemoryScope><RouteHost mounted seat={SEAT_A} /></SeatMemoryScope>)
    expect(await screen.findByText(new RegExp(`Notice withdrawn \\(${NOTICE_APPROVED}\\)`, 'i'))).toBeTruthy()
  })

  it('F4b: SEAT_A -> null -> SEAT_A (sign-out and re-sign-in) isolates Session 2 from Session 1 stale 422 refusal', async () => {
    const postSignOut = deferred<Response>()
    let getCount = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (url.endsWith('/notices')) {
        getCount += 1
        return json({ card_id: CARD_A, notices: [makeNotice(NOTICE_APPROVED, 'approved')] })
      }
      if (url.endsWith(`/notices/${NOTICE_APPROVED}/withdraw`) && init?.method === 'POST') {
        return postSignOut.promise
      }
      return json({ detail: 'unexpected' }, 500)
    })

    const view = render(<CardNoticeActions cardId={CARD_A} seat={SEAT_A} />)
    const sec = await screen.findByRole('region', { name: 'Withdraw approved notice' })
    expect(getCount).toBe(1)

    fireEvent.change(within(sec).getByRole('textbox'), { target: { value: 'Pre-signout reason' } })
    fireEvent.click(within(sec).getByRole('button', { name: /Hold to withdraw notice/i }))
    fireEvent.click(within(sec).getByRole('button', { name: /Confirm: withdraw notice/i }))

    view.rerender(<CardNoticeActions cardId={CARD_A} seat={null} />)
    expect(screen.getByText(/Asking is free; acting signs your name/i)).toBeTruthy()

    view.rerender(<CardNoticeActions cardId={CARD_A} seat={SEAT_A} />)
    await waitFor(() => expect(getCount).toBe(2))
    await screen.findByRole('region', { name: 'Withdraw approved notice' })

    await act(async () => {
      postSignOut.resolve(json({ detail: 'stale pre-signout refusal' }, 422))
      await Promise.resolve(); await Promise.resolve(); await Promise.resolve()
    })
    expect(getCount).toBe(2)
    expect(screen.queryByText(/stale pre-signout refusal/i)).toBeNull()
  })
})
