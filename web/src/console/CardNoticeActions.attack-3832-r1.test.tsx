// PR 3832 Round 1 adversarial witness suite for CardNoticeActions.tsx.
// Fictional data only. Every test holds its state open by construction
// (deferred promises or fake timers), never by machine speed.
import { act, cleanup, fireEvent, render, screen, waitFor, within } from '@testing-library/react'
import { afterEach, describe, expect, it, vi } from 'vitest'

import { CardNoticeActions, HOLD_MS, type Seat } from './CardNoticeActions'
import { Drafts, SeatMemoryScope, useDraft, useSeatMemory } from './session'

const CARD_A = '11111111-1111-4111-8111-aaaa00003832'
const NOTICE_ONE = 'aaaaaaaa-1111-4111-8111-bbbb00003832'
const EVENT_OLD = 'cccccccc-1111-4111-8111-dddd00003831'
const EVENT_NEW = 'cccccccc-1111-4111-8111-dddd00003832'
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

function makePointerEvent(
  type: string,
  opts: {
    button?: number
    pointerId?: number
    pointerType?: string
    isPrimary?: boolean
    clientX?: number
    clientY?: number
  } = {},
): Event {
  const ev = new MouseEvent(type, {
    bubbles: true,
    cancelable: true,
    button: opts.button ?? 0,
    clientX: opts.clientX ?? 0,
    clientY: opts.clientY ?? 0,
  })
  Object.defineProperty(ev, 'pointerId', { value: opts.pointerId ?? 1 })
  Object.defineProperty(ev, 'pointerType', { value: opts.pointerType ?? 'touch' })
  Object.defineProperty(ev, 'isPrimary', { value: opts.isPrimary ?? true })
  return ev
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
  Object.defineProperty(document, 'hidden', { value: false, configurable: true })
})

describe('PR 3832 R1 blocking witnesses — CardNoticeActions', () => {
  it('[R1-F1a] cancels active 900ms touch hold when pointerup arrives outside button within 12px touch fuzz (while ignoring foreign pointerId)', async () => {
    vi.useFakeTimers()
    let postCount = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (url.endsWith('/notices') && (!init?.method || init.method === 'GET')) {
        return json({ card_id: CARD_A, notices: [makeApprovedNotice()] })
      }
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
      target: { value: 'Wrong building listed' },
    })
    const holdBtn = within(withdrawSection).getByRole('button', { name: /Hold to withdraw notice/i })
    vi.spyOn(holdBtn, 'getBoundingClientRect').mockReturnValue({
      left: 100, top: 100, right: 260, bottom: 144, width: 160, height: 44, x: 100, y: 100,
      toJSON: () => ({}),
    } as DOMRect)

    // Positive + negative control: uninterrupted 900ms hold commits even if a foreign pointer releases on document.body
    act(() => {
      holdBtn.dispatchEvent(
        makePointerEvent('pointerdown', { pointerId: 1, pointerType: 'touch', clientX: 150, clientY: 120 }),
      )
    })
    await act(async () => { vi.advanceTimersByTime(150) })
    act(() => {
      document.body.dispatchEvent(
        makePointerEvent('pointerup', { pointerId: 99, pointerType: 'touch', isPrimary: false, clientX: 10, clientY: 10 }),
      )
    })
    await act(async () => {
      vi.advanceTimersByTime(HOLD_MS)
      await Promise.resolve()
      await Promise.resolve()
    })
    expect(postCount).toBe(1)
    act(() => {
      holdBtn.dispatchEvent(
        makePointerEvent('pointerup', { pointerId: 1, pointerType: 'touch', clientX: 150, clientY: 120 }),
      )
    })
    await act(async () => { vi.advanceTimersByTime(500) })

    // Defect witness: operator holds finger down, shifts 6px above top edge (within 12px touch fuzz),
    // and lifts finger on document.body at 150ms. Timer must cancel and never POST at 900ms.
    act(() => {
      holdBtn.dispatchEvent(
        makePointerEvent('pointerdown', { pointerId: 2, pointerType: 'touch', clientX: 150, clientY: 120 }),
      )
    })
    await act(async () => { vi.advanceTimersByTime(150) })
    act(() => {
      window.dispatchEvent(
        makePointerEvent('pointermove', { pointerId: 2, pointerType: 'touch', clientX: 150, clientY: 94 }),
      )
      document.body.dispatchEvent(
        makePointerEvent('pointerup', { pointerId: 2, pointerType: 'touch', clientX: 150, clientY: 94 }),
      )
    })
    await act(async () => {
      vi.advanceTimersByTime(HOLD_MS)
      await Promise.resolve()
    })
    expect(postCount).toBe(1)
  })

  it('[R1-F1b] cancels active 900ms hold when pointercancel arrives on document.body / window', async () => {
    vi.useFakeTimers()
    let postCount = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (url.endsWith('/notices')) return json({ card_id: CARD_A, notices: [makeApprovedNotice()] })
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

    act(() => {
      holdBtn.dispatchEvent(makePointerEvent('pointerdown', { pointerId: 1, pointerType: 'touch' }))
    })
    await act(async () => { vi.advanceTimersByTime(200) })
    act(() => {
      document.body.dispatchEvent(
        makePointerEvent('pointercancel', { button: -1, pointerId: 1, pointerType: 'touch' }),
      )
    })
    await act(async () => {
      vi.advanceTimersByTime(HOLD_MS)
      await Promise.resolve()
    })
    expect(postCount).toBe(0)
  })

  it('[R1-F2a] blocks Confirm POST when confirmstep was already dismissed synchronously by Escape or window blur in the same turn', async () => {
    let postCount = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (url.endsWith('/notices') && (!init?.method || init.method === 'GET')) {
        return json({ card_id: CARD_A, notices: [makeApprovedNotice()] })
      }
      if (url.endsWith('/ledger')) return json(makeLedger())
      if (url.endsWith('/late-disposition')) return json({ card_id: CARD_A, base: 'active' })
      if (url.endsWith(`/notices/${NOTICE_ONE}/withdraw`) && init?.method === 'POST') {
        postCount += 1
        return json({ detail: 'reason rejected' }, 422)
      }
      return json({ detail: 'unexpected' }, 500)
    })

    render(<CardNoticeActions cardId={CARD_A} seat={SEAT} />)
    const withdrawSection = await screen.findByRole('region', { name: 'Withdraw approved notice' })
    fireEvent.change(within(withdrawSection).getByRole('textbox'), {
      target: { value: 'Same-turn dismiss race' },
    })
    const holdBtn = within(withdrawSection).getByRole('button', { name: /Hold to withdraw notice/i })

    // Escape followed by same-turn Confirm click before React commits unmount
    fireEvent.click(holdBtn)
    const confirmAfterEsc = within(withdrawSection).getByRole('button', { name: /Confirm: withdraw notice/i })
    await act(async () => {
      window.dispatchEvent(new KeyboardEvent('keydown', { key: 'Escape', bubbles: true, cancelable: true }))
      confirmAfterEsc.click()
      await Promise.resolve()
    })
    expect(postCount).toBe(0)

    // Window blur followed by same-turn Confirm click before React commits unmount
    fireEvent.click(holdBtn)
    const confirmAfterBlur = within(withdrawSection).getByRole('button', { name: /Confirm: withdraw notice/i })
    await act(async () => {
      window.dispatchEvent(new Event('blur'))
      confirmAfterBlur.click()
      await Promise.resolve()
    })
    expect(postCount).toBe(0)

    // Positive control: normal visible, undismissed Confirm click commits once
    fireEvent.click(holdBtn)
    fireEvent.click(within(withdrawSection).getByRole('button', { name: /Confirm: withdraw notice/i }))
    await waitFor(() => expect(postCount).toBe(1))
  })

  it('[R1-F2b] blocks Confirm POST while document is hidden and ignores modified Confirm clicks (Ctrl/Meta/Shift/Alt)', async () => {
    let postCount = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (url.endsWith('/notices') && (!init?.method || init.method === 'GET')) {
        return json({ card_id: CARD_A, notices: [makeApprovedNotice()] })
      }
      if (url.endsWith('/ledger')) return json(makeLedger())
      if (url.endsWith('/late-disposition')) return json({ card_id: CARD_A, base: 'active' })
      if (url.endsWith(`/notices/${NOTICE_ONE}/withdraw`) && init?.method === 'POST') {
        postCount += 1
        return json({ detail: 'reason rejected' }, 422)
      }
      return json({ detail: 'unexpected' }, 500)
    })

    render(<CardNoticeActions cardId={CARD_A} seat={SEAT} />)
    const withdrawSection = await screen.findByRole('region', { name: 'Withdraw approved notice' })
    fireEvent.change(within(withdrawSection).getByRole('textbox'), {
      target: { value: 'Hidden and modifier confirm guard' },
    })
    const holdBtn = within(withdrawSection).getByRole('button', { name: /Hold to withdraw notice/i })

    fireEvent.click(holdBtn)
    const confirmBtn = within(withdrawSection).getByRole('button', { name: /Confirm: withdraw notice/i })

    // Hidden tab must not commit via confirm()
    Object.defineProperty(document, 'hidden', { value: true, configurable: true })
    Object.defineProperty(document, 'visibilityState', { value: 'hidden', configurable: true })
    fireEvent.click(confirmBtn)
    await act(async () => { await Promise.resolve() })
    const hiddenPosts = postCount

    // Modified clicks must not commit
    Object.defineProperty(document, 'hidden', { value: false, configurable: true })
    Object.defineProperty(document, 'visibilityState', { value: 'visible', configurable: true })
    fireEvent.click(confirmBtn, { ctrlKey: true })
    fireEvent.click(confirmBtn, { metaKey: true })
    fireEvent.click(confirmBtn, { shiftKey: true })
    fireEvent.click(confirmBtn, { altKey: true })
    await act(async () => { await Promise.resolve() })
    const modifierPosts = postCount - hiddenPosts
    expect({ hiddenPosts, modifierPosts }).toEqual({ hiddenPosts: 0, modifierPosts: 0 })

    // Positive control: visible unmodified Confirm click commits
    fireEvent.click(confirmBtn)
    await waitFor(() => expect(postCount).toBe(1))
  })

  it('[R1-F3] preserves harm-correction event_id handoff across route unmount so banner never lies "prefilled for confession below" over stale EVENT_OLD', async () => {
    const corrDeferred = deferred<Response>()
    let corrPosts = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (url.endsWith('/notices')) return json({ card_id: CARD_A, notices: [] })
      if (url.endsWith('/ledger')) return json(makeLedger())
      if (url.endsWith('/late-disposition')) return json({ card_id: CARD_A, base: 'active' })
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

    const corrSection = await screen.findByRole('region', { name: 'Record correction' })
    const confSection = screen.getByRole('region', { name: 'Open confession notice' })

    // Prior confession draft holds EVENT_OLD
    fireEvent.change(within(confSection).getByLabelText(/Correction event ID/i), {
      target: { value: EVENT_OLD },
    })

    fireEvent.change(within(corrSection).getByLabelText(/Corrected event ID/i), {
      target: { value: EVENT_OLD },
    })
    fireEvent.change(within(corrSection).getByLabelText(/Harmed recipient refs/i), {
      target: { value: 'mbr-001' },
    })
    fireEvent.change(within(corrSection).getByLabelText(/Why the record is being corrected/i), {
      target: { value: 'Wrong door named in notice' },
    })
    fireEvent.click(within(corrSection).getByRole('button', { name: /Hold to record correction/i }))
    fireEvent.click(within(corrSection).getByRole('button', { name: /Confirm: record correction/i }))
    await waitFor(() => expect(corrPosts).toBe(1))

    // Operator leaves console route (issue 941) while harm-correction POST is in flight
    rerender(<SeatMemoryScope><RouteHost mounted={false} /></SeatMemoryScope>)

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

    // Operator returns: wait for remount read + passive handoff effects to settle.
    // If the banner claims "prefilled for confession below", the input must actually hold EVENT_NEW.
    rerender(<SeatMemoryScope><RouteHost mounted /></SeatMemoryScope>)
    const confSection2 = await screen.findByRole('region', { name: 'Open confession notice' })
    await act(async () => {
      await Promise.resolve()
      await Promise.resolve()
      await Promise.resolve()
    })
    expect(screen.getByText(new RegExp(`Correction recorded \\(${EVENT_NEW}\\)`, 'i'))).toBeTruthy()
    const banner = screen.queryByText(/prefilled for confession below/i)
    const confInput = within(confSection2).getByLabelText(/Correction event ID/i) as HTMLInputElement
    if (banner) {
      expect(confInput.value).toBe(EVENT_NEW)
    }
  })

  it('[R1-F4] dismisses stale confession 409 banner when OpenConfessionAct consumes a new harm-correction handoff so it never resurfaces on a later failed read', async () => {
    let failNextRead = false
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (url.endsWith('/notices') && (!init?.method || init.method === 'GET')) {
        if (failNextRead) return json({ detail: 'read store unavailable' }, 500)
        return json({ card_id: CARD_A, notices: [makeApprovedNotice()] })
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
        return json({
          staged: false,
          harm_correction: true,
          issued_by: SEAT.handle,
          event_id: EVENT_NEW,
        }, 200)
      }
      if (url.endsWith(`/notices/${NOTICE_ONE}/withdraw`) && init?.method === 'POST') {
        failNextRead = true
        return json({ notice_id: NOTICE_ONE, state: 'withdrawn', held_rows_withdrawn: 0 }, 200)
      }
      return json({ detail: 'unexpected' }, 500)
    })

    render(
      <SeatMemoryScope>
        <RouteHost mounted />
      </SeatMemoryScope>,
    )

    // 1. Trigger a 409 confession refusal (sets both useRefusal and confession:card banner)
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

    // 2. Record a new harm correction -> hands off EVENT_NEW and clears inline confession refusal
    const corrSection = screen.getByRole('region', { name: 'Record correction' })
    fireEvent.change(within(corrSection).getByLabelText(/Corrected event ID/i), {
      target: { value: EVENT_OLD },
    })
    fireEvent.change(within(corrSection).getByLabelText(/Harmed recipient refs/i), {
      target: { value: 'mbr-001' },
    })
    fireEvent.change(within(corrSection).getByLabelText(/Why the record is being corrected/i), {
      target: { value: 'New harm correction' },
    })
    fireEvent.click(within(corrSection).getByRole('button', { name: /Hold to record correction/i }))
    fireEvent.click(within(corrSection).getByRole('button', { name: /Confirm: record correction/i }))

    await waitFor(() => {
      const inp = within(screen.getByRole('region', { name: 'Open confession notice' }))
        .getByLabelText(/Correction event ID/i) as HTMLInputElement
      expect(inp.value).toBe(EVENT_NEW)
    })
    expect(screen.queryByText(/this correction has already been confessed/i)).toBeNull()

    // 3. Subsequent act whose follow-up read fails 500 must NOT ghost-resurface the dismissed 409 confession refusal
    const withdrawSection = screen.getByRole('region', { name: 'Withdraw approved notice' })
    fireEvent.change(within(withdrawSection).getByRole('textbox'), {
      target: { value: 'Withdraw notice' },
    })
    fireEvent.click(within(withdrawSection).getByRole('button', { name: /Hold to withdraw notice/i }))
    fireEvent.click(within(withdrawSection).getByRole('button', { name: /Confirm: withdraw notice/i }))

    await screen.findByText(/read store unavailable/i)
    expect(screen.getByText(new RegExp(`Notice withdrawn \\(${NOTICE_ONE}\\)`, 'i'))).toBeTruthy()
    expect(screen.queryByText(/this correction has already been confessed/i)).toBeNull()
  })

  it('[R1-F5a] suppresses trailing release click when mid-hold external draftKey change cancels an active pointer hold', async () => {
    vi.useFakeTimers()
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input) => {
      const url = String(input)
      if (url.endsWith('/notices')) return json({ card_id: CARD_A, notices: [makeApprovedNotice()] })
      if (url.endsWith('/ledger')) return json(makeLedger())
      if (url.endsWith('/late-disposition')) return json({ card_id: CARD_A, base: 'active' })
      return json({ detail: 'unexpected' }, 500)
    })

    let externalSet!: (v: string) => void
    function ExternalMutator() {
      const [, setReason] = useDraft(`cna:withdraw:${NOTICE_ONE}`)
      externalSet = setReason
      return null
    }
    function Host() {
      const store = useSeatMemory(SEAT.handle)
      return (
        <Drafts.Provider value={store}>
          <ExternalMutator />
          <CardNoticeActions cardId={CARD_A} seat={SEAT} />
        </Drafts.Provider>
      )
    }

    render(<SeatMemoryScope><Host /></SeatMemoryScope>)
    await act(async () => {
      await Promise.resolve()
      await Promise.resolve()
      await Promise.resolve()
    })

    const withdrawSection = screen.getByRole('region', { name: 'Withdraw approved notice' })
    fireEvent.change(within(withdrawSection).getByRole('textbox'), {
      target: { value: 'Original draft A' },
    })
    const holdBtn = within(withdrawSection).getByRole('button', { name: /Hold to withdraw notice/i })

    // Active pointer hold interrupted mid-hold by shared SeatMemoryScope draft mutation
    fireEvent.pointerDown(holdBtn, { button: 0, pointerId: 1 })
    await act(async () => { vi.advanceTimersByTime(400) })
    act(() => { externalSet('Mutated draft B') })
    await act(async () => { vi.advanceTimersByTime(100) })

    // Lifting the still-held pointer must NOT open .confirmstep for unheld Draft B
    fireEvent.pointerUp(holdBtn, { button: 0, pointerId: 1 })
    fireEvent.click(holdBtn)
    expect(within(withdrawSection).queryByRole('button', { name: /Confirm: withdraw notice/i })).toBeNull()

    // Positive control: a fresh deliberate short tap afterward opens .confirmstep cleanly
    fireEvent.pointerDown(holdBtn, { button: 0, pointerId: 2 })
    await act(async () => { vi.advanceTimersByTime(40) })
    fireEvent.pointerUp(holdBtn, { button: 0, pointerId: 2 })
    fireEvent.click(holdBtn)
    expect(within(withdrawSection).queryByRole('button', { name: /Confirm: withdraw notice/i })).not.toBeNull()
  })

  it('[R1-F5b] ignores stray pointerCancel/touchCancel during an active keyboard Space hold', async () => {
    vi.useFakeTimers()
    let postCount = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (url.endsWith('/notices')) return json({ card_id: CARD_A, notices: [makeApprovedNotice()] })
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
      target: { value: 'Keyboard hold survives stray pointer cancel' },
    })
    const holdBtn = within(withdrawSection).getByRole('button', { name: /Hold to withdraw notice/i })
    holdBtn.focus()

    fireEvent.keyDown(holdBtn, { key: ' ', repeat: false })
    await act(async () => { vi.advanceTimersByTime(300) })
    fireEvent.pointerCancel(holdBtn, { button: -1, pointerId: 99 })
    fireEvent.touchCancel(holdBtn)
    await act(async () => {
      vi.advanceTimersByTime(HOLD_MS)
      await Promise.resolve()
    })
    expect(postCount).toBe(1)
  })
})
