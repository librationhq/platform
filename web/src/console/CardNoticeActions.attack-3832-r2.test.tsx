// PR 3832 Round 2 adversarial witness suite for CardNoticeActions.tsx.
// Fictional data only. Every test holds its state open by construction
// (deferred promises or fake timers), never by machine speed.
import { act, cleanup, fireEvent, render, screen, waitFor, within } from '@testing-library/react'
import { afterEach, describe, expect, it, vi } from 'vitest'

import { CardNoticeActions, HOLD_MS, type Seat } from './CardNoticeActions'
import { Drafts, SeatMemoryScope, useSeatMemory } from './session'

const CARD_A = '11111111-1111-4111-8111-aaaa00003833'
const NOTICE_ONE = 'aaaaaaaa-1111-4111-8111-bbbb00003833'
const EVENT_OLD = 'cccccccc-1111-4111-8111-dddd00003833'
const EVENT_NEW = 'cccccccc-1111-4111-8111-dddd00003834'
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

function makeApprovedNotice(id = NOTICE_ONE, state = 'approved') {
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
        event_id: EVENT_OLD,
        seq: 12,
        literal: 'correction.issued',
        actor_type: 'human',
        actor_ref: 'dean-rivera',
        actor_kind: 'seat',
        payload_keys: ['reason'],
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

function RouteHost({ mounted, collapsed = false }: { mounted: boolean; collapsed?: boolean }) {
  const store = useSeatMemory(SEAT.handle)
  return (
    <Drafts.Provider value={store}>
      {mounted ? <CardNoticeActions cardId={CARD_A} seat={SEAT} collapsed={collapsed} /> : <p>away</p>}
    </Drafts.Provider>
  )
}

afterEach(() => {
  cleanup()
  vi.useRealTimers()
  vi.restoreAllMocks()
  Object.defineProperty(document, 'visibilityState', { value: 'visible', configurable: true })
  Object.defineProperty(document, 'hidden', { value: false, configurable: true })
})

describe('PR 3832 R2 blocking witnesses — CardNoticeActions', () => {
  it('[R2-F1a] preserves concurrent confession 409 refusal when deferred harm-correction handoff is consumed after confession settles', async () => {
    const confDeferred = deferred<Response>()
    let confPosts = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (url.endsWith('/notices')) return json({ card_id: CARD_A, notices: [] })
      if (url.endsWith('/ledger')) return json(makeLedger())
      if (url.endsWith('/late-disposition')) return json({ card_id: CARD_A, base: 'active' })
      if (url.endsWith(`/cards/${CARD_A}/confessions`) && init?.method === 'POST') {
        confPosts += 1
        return confDeferred.promise
      }
      if (url.endsWith(`/cards/${CARD_A}/corrections`) && init?.method === 'POST') {
        return json({
          staged: false,
          harm_correction: true,
          issued_by: SEAT.handle,
          event_id: EVENT_NEW,
        }, 200)
      }
      return json({ detail: 'unexpected' }, 500)
    })

    render(
      <SeatMemoryScope>
        <RouteHost mounted />
      </SeatMemoryScope>,
    )

    // 1. Start authorizing confession for EVENT_OLD (stays in flight)
    const confSection = await screen.findByRole('region', { name: 'Open confession notice' })
    fireEvent.change(within(confSection).getByLabelText(/Correction event ID/i), {
      target: { value: EVENT_OLD },
    })
    fireEvent.change(within(confSection).getByLabelText(/Confession expiry/i), {
      target: { value: '2026-12-22T18:00:00Z' },
    })
    fireEvent.click(within(confSection).getByRole('button', { name: /Hold to authorize confession/i }))
    fireEvent.click(within(confSection).getByRole('button', { name: /Confirm: authorize confession/i }))
    await waitFor(() => expect(confPosts).toBe(1))

    // 2. Concurrently record harm correction -> settles 200 OK with EVENT_NEW while confession is still in flight
    const corrSection = screen.getByRole('region', { name: 'Record correction' })
    fireEvent.change(within(corrSection).getByLabelText(/Corrected event ID/i), {
      target: { value: EVENT_OLD },
    })
    fireEvent.change(within(corrSection).getByLabelText(/Harmed recipient refs/i), {
      target: { value: 'mbr-001' },
    })
    fireEvent.change(within(corrSection).getByLabelText(/Why the record is being corrected/i), {
      target: { value: 'Follow-up harm correction while confession in flight' },
    })
    fireEvent.click(within(corrSection).getByRole('button', { name: /Hold to record correction/i }))
    fireEvent.click(within(corrSection).getByRole('button', { name: /Confirm: record correction/i }))
    await screen.findByText(new RegExp(`Correction recorded \\(${EVENT_NEW}\\)`, 'i'))

    // 3. In-flight confession POST settles 409 Conflict (send-freeze active)
    await act(async () => {
      confDeferred.resolve(json({
        detail: 'campus send-freeze is active; confession requires two-person ceremony',
      }, 409))
      await Promise.resolve()
      await Promise.resolve()
      await Promise.resolve()
    })

    // Handoff prefills EVENT_NEW, AND the just-arrived 409 refusal of EVENT_OLD must NOT be silently wiped
    await waitFor(() => {
      const confInp = within(screen.getByRole('region', { name: 'Open confession notice' }))
        .getByLabelText(/Correction event ID/i) as HTMLInputElement
      expect(confInp.value).toBe(EVENT_NEW)
    })
    expect(screen.queryByText(/campus send-freeze is active/i)).not.toBeNull()

    // Positive control: editing confession expiry afterward dismisses the refusal cleanly
    const confSectionAfter = screen.getByRole('region', { name: 'Open confession notice' })
    fireEvent.change(within(confSectionAfter).getByLabelText(/Confession expiry/i), {
      target: { value: '2026-12-23T18:00:00Z' },
    })
    expect(screen.queryByText(/campus send-freeze is active/i)).toBeNull()
  })

  it('[R2-F1b] preserves confession 409 refusal settling after harm correction across route unmount and remount', async () => {
    const confDeferred = deferred<Response>()
    const corrDeferred = deferred<Response>()
    let confPosts = 0
    let corrPosts = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (url.endsWith('/notices')) return json({ card_id: CARD_A, notices: [] })
      if (url.endsWith('/ledger')) return json(makeLedger())
      if (url.endsWith('/late-disposition')) return json({ card_id: CARD_A, base: 'active' })
      if (url.endsWith(`/cards/${CARD_A}/confessions`) && init?.method === 'POST') {
        confPosts += 1
        return confDeferred.promise
      }
      if (url.endsWith(`/cards/${CARD_A}/corrections`) && init?.method === 'POST') {
        corrPosts += 1
        return corrDeferred.promise
      }
      return json({ detail: 'unexpected' }, 500)
    })

    const { rerender } = render(
      <SeatMemoryScope>
        <RouteHost mounted />
      </SeatMemoryScope>,
    )

    const confSection = await screen.findByRole('region', { name: 'Open confession notice' })
    fireEvent.change(within(confSection).getByLabelText(/Correction event ID/i), {
      target: { value: EVENT_OLD },
    })
    fireEvent.change(within(confSection).getByLabelText(/Confession expiry/i), {
      target: { value: '2026-12-22T18:00:00Z' },
    })
    fireEvent.click(within(confSection).getByRole('button', { name: /Hold to authorize confession/i }))
    fireEvent.click(within(confSection).getByRole('button', { name: /Confirm: authorize confession/i }))
    await waitFor(() => expect(confPosts).toBe(1))

    const corrSection = screen.getByRole('region', { name: 'Record correction' })
    fireEvent.change(within(corrSection).getByLabelText(/Corrected event ID/i), {
      target: { value: EVENT_OLD },
    })
    fireEvent.change(within(corrSection).getByLabelText(/Harmed recipient refs/i), {
      target: { value: 'mbr-001' },
    })
    fireEvent.change(within(corrSection).getByLabelText(/Why the record is being corrected/i), {
      target: { value: 'Harm correction before leaving console route' },
    })
    fireEvent.click(within(corrSection).getByRole('button', { name: /Hold to record correction/i }))
    fireEvent.click(within(corrSection).getByRole('button', { name: /Confirm: record correction/i }))
    await waitFor(() => expect(corrPosts).toBe(1))

    // Operator leaves console route (issue 941) while both acts are in flight
    rerender(<SeatMemoryScope><RouteHost mounted={false} /></SeatMemoryScope>)

    // Harm correction settles 200 OK first, then confession settles 409 Conflict
    await act(async () => {
      corrDeferred.resolve(json({
        staged: false,
        harm_correction: true,
        issued_by: SEAT.handle,
        event_id: EVENT_NEW,
      }, 200))
      await Promise.resolve()
      await Promise.resolve()
      confDeferred.resolve(json({ detail: 'harmed member mbr-009 has no resolvable membership' }, 409))
      await Promise.resolve()
      await Promise.resolve()
      await Promise.resolve()
    })

    // Operator returns to card: both EVENT_NEW prefill and the 409 refusal of EVENT_OLD must survive
    rerender(<SeatMemoryScope><RouteHost mounted /></SeatMemoryScope>)
    const confSection2 = await screen.findByRole('region', { name: 'Open confession notice' })
    await waitFor(() => {
      expect((within(confSection2).getByLabelText(/Correction event ID/i) as HTMLInputElement).value).toBe(EVENT_NEW)
    })
    expect(screen.queryByText(/harmed member mbr-009 has no resolvable membership/i)).not.toBeNull()
  })

  it('[R2-F1c] clears stale prior confession 409 banner when harm correction settles while collapsed so re-open 500 read never ghost-resurfaces it', async () => {
    const corrDeferred = deferred<Response>()
    let failNextRead = false
    let corrPosts = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (url.endsWith('/notices') && (!init?.method || init.method === 'GET')) {
        if (failNextRead) return json({ detail: 'read store unavailable' }, 500)
        return json({ card_id: CARD_A, notices: [] })
      }
      if (url.endsWith('/ledger')) {
        if (failNextRead) return json({ detail: 'read store unavailable' }, 500)
        return json(makeLedger())
      }
      if (url.endsWith('/late-disposition')) return json({ card_id: CARD_A, base: 'active' })
      if (url.endsWith(`/cards/${CARD_A}/confessions`) && init?.method === 'POST') {
        return json({ detail: 'this correction has already been confessed' }, 409)
      }
      if (url.endsWith(`/cards/${CARD_A}/corrections`) && init?.method === 'POST') {
        corrPosts += 1
        return corrDeferred.promise
      }
      return json({ detail: 'unexpected' }, 500)
    })

    const { container } = render(
      <SeatMemoryScope>
        <RouteHost mounted collapsed />
      </SeatMemoryScope>,
    )
    const details = container.querySelector('details') as HTMLDetailsElement
    details.open = true
    fireEvent(details, new Event('toggle'))

    // 1. Prior 409 confession refusal on EVENT_OLD
    const confSection = await screen.findByRole('region', { name: 'Open confession notice' })
    fireEvent.change(within(confSection).getByLabelText(/Correction event ID/i), {
      target: { value: EVENT_OLD },
    })
    fireEvent.change(within(confSection).getByLabelText(/Confession expiry/i), {
      target: { value: '2026-12-22T18:00:00Z' },
    })
    fireEvent.click(within(confSection).getByRole('button', { name: /Hold to authorize confession/i }))
    fireEvent.click(within(confSection).getByRole('button', { name: /Confirm: authorize confession/i }))
    await screen.findByText(/this correction has already been confessed/i)

    // 2. Submit new harm correction and collapse panel before it settles
    const corrSection = screen.getByRole('region', { name: 'Record correction' })
    fireEvent.change(within(corrSection).getByLabelText(/Corrected event ID/i), {
      target: { value: EVENT_OLD },
    })
    fireEvent.change(within(corrSection).getByLabelText(/Harmed recipient refs/i), {
      target: { value: 'mbr-001' },
    })
    fireEvent.change(within(corrSection).getByLabelText(/Why the record is being corrected/i), {
      target: { value: 'New harm correction settling while collapsed' },
    })
    fireEvent.click(within(corrSection).getByRole('button', { name: /Hold to record correction/i }))
    fireEvent.click(within(corrSection).getByRole('button', { name: /Confirm: record correction/i }))
    await waitFor(() => expect(corrPosts).toBe(1))

    details.open = false
    fireEvent(details, new Event('toggle'))

    await act(async () => {
      corrDeferred.resolve(json({
        staged: false,
        harm_correction: true,
        issued_by: SEAT.handle,
        event_id: EVENT_NEW,
      }, 200))
      await Promise.resolve()
      await Promise.resolve()
      await Promise.resolve()
    })

    // 3. Re-open panel when read fails 500: stale 409 confession refusal must NOT ghost-resurface
    failNextRead = true
    details.open = true
    fireEvent(details, new Event('toggle'))
    await screen.findByText(/read store unavailable/i)
    expect(screen.getByText(new RegExp(`Correction recorded \\(${EVENT_NEW}\\)`, 'i'))).toBeTruthy()
    expect(screen.queryByText(/this correction has already been confessed/i)).toBeNull()
  })

  it('[R2-F2] cancels active Space hold when Spacebar is released with code=Space and modifier-altered key (e.g. macOS Option+Space)', async () => {
    vi.useFakeTimers()
    let postCount = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (url.endsWith('/notices')) return json({ card_id: CARD_A, notices: [makeApprovedNotice()] })
      if (url.endsWith('/ledger')) return json(makeLedger())
      if (url.endsWith('/late-disposition')) return json({ card_id: CARD_A, base: 'active' })
      if (url.endsWith(`/notices/${NOTICE_ONE}/withdraw`) && init?.method === 'POST') {
        postCount += 1
        return json({ detail: 'reason rejected' }, 422)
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
      target: { value: 'Spacebar release with Option modifier' },
    })
    const holdBtn = within(withdrawSection).getByRole('button', { name: /Hold to withdraw notice/i })
    holdBtn.focus()

    // Positive control: uninterrupted 900ms Space hold commits once
    act(() => {
      holdBtn.dispatchEvent(new KeyboardEvent('keydown', { key: ' ', code: 'Space', bubbles: true, cancelable: true }))
    })
    await act(async () => {
      vi.advanceTimersByTime(HOLD_MS)
      await Promise.resolve()
      await Promise.resolve()
    })
    expect(postCount).toBe(1)
    act(() => {
      holdBtn.dispatchEvent(new KeyboardEvent('keyup', { key: ' ', code: 'Space', bubbles: true, cancelable: true }))
    })

    // Defect witness: operator starts Space hold, presses Option/Alt, and releases Space at 200ms
    // (macOS emits key='\u00a0' with code='Space'). Timer must cancel and never POST at 900ms.
    act(() => {
      holdBtn.dispatchEvent(new KeyboardEvent('keydown', { key: ' ', code: 'Space', bubbles: true, cancelable: true }))
    })
    await act(async () => { vi.advanceTimersByTime(200) })
    const modKeyUp = new KeyboardEvent('keyup', {
      key: '\u00a0', code: 'Space', altKey: true, bubbles: true, cancelable: true,
    })
    act(() => { holdBtn.dispatchEvent(modKeyUp) })

    await act(async () => {
      vi.advanceTimersByTime(HOLD_MS)
      await Promise.resolve()
    })
    expect({ postCount, defaultPrevented: modKeyUp.defaultPrevented }).toEqual({
      postCount: 1,
      defaultPrevented: true,
    })
  })

  it('[R2-F3] tears down watchPostCommitPointer on window touchcancel after scroll-abort so listeners do not leak and next click opens confirmstep', async () => {
    vi.useFakeTimers()
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input) => {
      const url = String(input)
      if (url.endsWith('/notices')) return json({ card_id: CARD_A, notices: [makeApprovedNotice()] })
      if (url.endsWith('/ledger')) return json(makeLedger())
      if (url.endsWith('/late-disposition')) return json({ card_id: CARD_A, base: 'active' })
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
      target: { value: 'Scroll then touchcancel witness' },
    })
    const holdBtn = within(withdrawSection).getByRole('button', { name: /Hold to withdraw notice/i })

    fireEvent.pointerDown(holdBtn, { button: 0, pointerId: 1 })
    await act(async () => { vi.advanceTimersByTime(200) })
    act(() => { window.dispatchEvent(new Event('scroll')) })
    expect(activeWin.size).toBe(2)

    // System scroll gesture dispatches touchcancel on document.body (outside button)
    act(() => { document.body.dispatchEvent(new Event('touchcancel', { bubbles: true })) })
    const leakedListeners = activeWin.size

    // Next assistive click must open confirmstep immediately without being swallowed
    fireEvent.click(holdBtn)
    const confirmOpened = within(withdrawSection).queryByRole('button', { name: /Confirm: withdraw notice/i }) !== null
    expect({ leakedListeners, confirmOpened }).toEqual({ leakedListeners: 0, confirmOpened: true })
  })

  it('[R2-F4] refuses to open confirmstep via click or Enter while document is hidden', async () => {
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input) => {
      const url = String(input)
      if (url.endsWith('/notices')) return json({ card_id: CARD_A, notices: [makeApprovedNotice()] })
      if (url.endsWith('/ledger')) return json(makeLedger())
      if (url.endsWith('/late-disposition')) return json({ card_id: CARD_A, base: 'active' })
      return json({ detail: 'unexpected' }, 500)
    })

    render(<CardNoticeActions cardId={CARD_A} seat={SEAT} />)
    const withdrawSection = await screen.findByRole('region', { name: 'Withdraw approved notice' })
    fireEvent.change(within(withdrawSection).getByRole('textbox'), {
      target: { value: 'Hidden tab openStep guard' },
    })
    const holdBtn = within(withdrawSection).getByRole('button', { name: /Hold to withdraw notice/i })

    Object.defineProperty(document, 'hidden', { value: true, configurable: true })
    Object.defineProperty(document, 'visibilityState', { value: 'hidden', configurable: true })
    fireEvent.click(holdBtn)
    fireEvent.keyDown(holdBtn, { key: 'Enter' })
    expect(within(withdrawSection).queryByRole('button', { name: /Confirm: withdraw notice/i })).toBeNull()

    // Positive control: once tab is visible, deliberate click opens confirmstep cleanly
    Object.defineProperty(document, 'hidden', { value: false, configurable: true })
    Object.defineProperty(document, 'visibilityState', { value: 'visible', configurable: true })
    fireEvent.click(holdBtn)
    expect(within(withdrawSection).queryByRole('button', { name: /Confirm: withdraw notice/i })).not.toBeNull()
  })
})
