// Independent adversarial witness for PR 3837 Round 2 (issue 3747 PR B1) on
// CardNoticeActions.tsx. Fictional data only. Zero colour literals, zero inline
// styles, zero raw setTimeout, and every async/timer case holds state open by
// construction.
import { act, cleanup, fireEvent, render, screen, within } from '@testing-library/react'
import { afterEach, describe, expect, it, vi } from 'vitest'

import { CardNoticeActions, HOLD_MS, type Seat } from './CardNoticeActions'
import { Drafts, SeatMemoryScope, useActed, useSeatMemory } from './session'

const CARD_A = '11111111-1111-4111-8111-aaaa00003838'
const NOTICE_APPROVED = 'aaaaaaaa-1111-4111-8111-bbbb00003838'
const NOTICE_DRAFT = 'cccccccc-1111-4111-8111-dddd00003838'
const SEAT_A: Seat = { handle: 'ops-coordinator', display_name: 'Ops Coordinator' }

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
    button: opts.button !== undefined ? opts.button : 0,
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
  seat = SEAT_A,
  collapsed = false,
  extra,
}: {
  seat?: Seat | null
  collapsed?: boolean
  extra?: React.ReactNode
}) {
  const store = useSeatMemory(seat ? seat.handle : null)
  return (
    <Drafts.Provider value={store}>
      {extra}
      <CardNoticeActions cardId={CARD_A} seat={seat} collapsed={collapsed} />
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

describe('PR 3837 R2 [F1] — presented unmounted 409 refusal & banner dismissal on <details> toggle and sibling/CaseRoom re-reads', () => {
  it('F1a: collapsed <details> collapse + reopen dismisses presented unmounted 409 refusal and confirmation banner without ghost-locking across Refresh, while preserving mounted 422', async () => {
    let failNextGet = false
    let postStatus = 409
    let withdrawn = false
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (url.endsWith('/notices')) {
        if (failNextGet) {
          failNextGet = false
          return json({ detail: 'storage offline' }, 500)
        }
        const list = [makeNotice(NOTICE_DRAFT, 'draft')]
        if (!withdrawn) list.push(makeNotice(NOTICE_APPROVED, 'approved'))
        return json({ card_id: CARD_A, notices: list })
      }
      if (url.endsWith(`/notices/${NOTICE_DRAFT}/instruction`) && init?.method === 'POST') {
        if (postStatus === 409) {
          failNextGet = true
          return json({ detail: 'notice is already approved; instruction is locked' }, 409)
        }
        return json({ detail: 'instruction failed validation' }, 422)
      }
      if (url.endsWith(`/notices/${NOTICE_APPROVED}/withdraw`) && init?.method === 'POST') {
        withdrawn = true
        return json({ notice_id: NOTICE_APPROVED, state: 'withdrawn', held_rows_withdrawn: 0 }, 200)
      }
      return json({ detail: 'unexpected' }, 500)
    })

    const { container } = render(
      <SeatMemoryScope>
        <RouteHost seat={SEAT_A} collapsed />
      </SeatMemoryScope>,
    )

    const details = container.querySelector('details') as HTMLDetailsElement
    details.open = true
    fireEvent(details, new Event('toggle'))

    const instSec = await screen.findByRole('region', { name: 'Draft instruction line' })
    fireEvent.change(within(instSec).getByRole('textbox'), { target: { value: 'Use east stair' } })
    fireEvent.click(within(instSec).getByRole('button', { name: /Hold to save instruction/i }))
    fireEvent.click(within(instSec).getByRole('button', { name: /Confirm: save instruction/i }))

    // Unmounted 409 refusal is presented alongside failed GET (500)
    expect(await screen.findByText(/storage offline/i)).toBeTruthy()
    expect(screen.getByText(/notice is already approved; instruction is locked/i)).toBeTruthy()

    // Collapse and re-open <details> -> fresh GET returns editable draft notice
    details.open = false
    fireEvent(details, new Event('toggle'))
    details.open = true
    fireEvent(details, new Event('toggle'))

    const instSec2 = await screen.findByRole('region', { name: 'Draft instruction line' })
    await within(instSec2).findByRole('button', { name: /Hold to save instruction/i })
    expect(within(instSec2).queryByText(/notice is already approved; instruction is locked/i)).toBeNull()

    // Even after Refresh, the stale 409 must not resurface
    fireEvent.click(screen.getByRole('button', { name: 'Refresh' }))
    const instSec3 = await screen.findByRole('region', { name: 'Draft instruction line' })
    await within(instSec3).findByRole('button', { name: /Hold to save instruction/i })
    expect(within(instSec3).queryByText(/notice is already approved; instruction is locked/i)).toBeNull()

    // Already-presented confirmation banner also dismisses on <details> collapse + reopen
    const withdrawSec = screen.getByRole('region', { name: 'Withdraw approved notice' })
    fireEvent.change(within(withdrawSec).getByRole('textbox'), { target: { value: 'Recalling notice' } })
    fireEvent.click(within(withdrawSec).getByRole('button', { name: /Hold to withdraw notice/i }))
    fireEvent.click(within(withdrawSec).getByRole('button', { name: /Confirm: withdraw notice/i }))
    expect(await screen.findByText(new RegExp(`Notice withdrawn \\(${NOTICE_APPROVED}\\)`, 'i'))).toBeTruthy()

    details.open = false
    fireEvent(details, new Event('toggle'))
    details.open = true
    fireEvent(details, new Event('toggle'))
    await screen.findByText(/No approved notices on this card to withdraw/i)
    expect(screen.queryByText(new RegExp(`Notice withdrawn \\(${NOTICE_APPROVED}\\)`, 'i'))).toBeNull()

    // Positive control: a mounted 422 refusal persists across Refresh
    postStatus = 422
    const instSec4 = screen.getByRole('region', { name: 'Draft instruction line' })
    fireEvent.click(within(instSec4).getByRole('button', { name: /Hold to save instruction/i }))
    fireEvent.click(within(instSec4).getByRole('button', { name: /Confirm: save instruction/i }))
    expect(await within(instSec4).findByText(/instruction failed validation/i)).toBeTruthy()
    fireEvent.click(screen.getByRole('button', { name: 'Refresh' }))
    const instSec5 = await screen.findByRole('region', { name: 'Draft instruction line' })
    expect(within(instSec5).getByText(/instruction failed validation/i)).toBeTruthy()
  })

  it('F1b: CaseRoom or sibling-notice re-read after presented unmounted 409 refusal clears the stale refusal cleanly without locking across Refresh', async () => {
    let failNextGet = false
    let draftState: 'draft' | 'approved' = 'draft'
    let appWithdrawn = false
    let bumpCaseRoom!: () => void

    function CaseRoomBridge() {
      const [, mark] = useActed(`caseroom:${CARD_A}`)
      bumpCaseRoom = mark
      return null
    }

    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (url.endsWith('/notices')) {
        if (failNextGet) {
          failNextGet = false
          return json({ detail: 'storage offline' }, 500)
        }
        const list = [makeNotice(NOTICE_DRAFT, draftState)]
        if (!appWithdrawn) list.push(makeNotice(NOTICE_APPROVED, 'approved'))
        return json({ card_id: CARD_A, notices: list })
      }
      if (url.endsWith(`/notices/${NOTICE_DRAFT}/instruction`) && init?.method === 'POST') {
        if (!appWithdrawn) {
          failNextGet = true
        } else {
          draftState = 'approved'
        }
        return json({ detail: 'notice is already approved; instruction is locked' }, 409)
      }
      if (url.endsWith(`/notices/${NOTICE_APPROVED}/withdraw`) && init?.method === 'POST') {
        appWithdrawn = true
        draftState = 'draft'
        return json({ notice_id: NOTICE_APPROVED, state: 'withdrawn', held_rows_withdrawn: 0 }, 200)
      }
      return json({ detail: 'unexpected' }, 500)
    })

    render(
      <SeatMemoryScope>
        <RouteHost seat={SEAT_A} extra={<CaseRoomBridge />} />
      </SeatMemoryScope>,
    )

    // 1. Trigger 409 + failed GET (500) -> unmounted 409 presented -> CaseRoom re-read returns draft
    const instSec = await screen.findByRole('region', { name: 'Draft instruction line' })
    fireEvent.change(within(instSec).getByRole('textbox'), { target: { value: 'Use south exit' } })
    fireEvent.click(within(instSec).getByRole('button', { name: /Hold to save instruction/i }))
    fireEvent.click(within(instSec).getByRole('button', { name: /Confirm: save instruction/i }))
    expect(await screen.findByText(/storage offline/i)).toBeTruthy()
    expect(screen.getByText(/notice is already approved; instruction is locked/i)).toBeTruthy()

    act(() => { bumpCaseRoom() })
    const instSec2 = await screen.findByRole('region', { name: 'Draft instruction line' })
    await within(instSec2).findByRole('button', { name: /Hold to save instruction/i })
    expect(within(instSec2).queryByText(/notice is already approved; instruction is locked/i)).toBeNull()

    // 2. Also verify sibling Withdraw act after presented unmounted 409 clears stale 409 cleanly
    draftState = 'draft'
    fireEvent.click(within(instSec2).getByRole('button', { name: /Hold to save instruction/i }))
    fireEvent.click(within(instSec2).getByRole('button', { name: /Confirm: save instruction/i }))
    expect(await screen.findByText(/storage offline/i)).toBeTruthy()
    expect(screen.getByText(/notice is already approved; instruction is locked/i)).toBeTruthy()

    act(() => { bumpCaseRoom() })
    const withdrawSec = await screen.findByRole('region', { name: 'Withdraw approved notice' })
    fireEvent.change(within(withdrawSec).getByRole('textbox'), { target: { value: 'Recall sibling notice' } })
    fireEvent.click(within(withdrawSec).getByRole('button', { name: /Hold to withdraw notice/i }))
    fireEvent.click(within(withdrawSec).getByRole('button', { name: /Confirm: withdraw notice/i }))
    expect(await screen.findByText(new RegExp(`Notice withdrawn \\(${NOTICE_APPROVED}\\)`, 'i'))).toBeTruthy()
    expect(screen.queryByText(/notice is already approved; instruction is locked/i)).toBeNull()
  })
})

describe('PR 3837 R2 [F2] — disabled-button retargeted pointerup preserves touch compat click suppression', () => {
  it('F2a: pointerup retargeted to parent (.actrow) while disabled during in-flight POST still suppresses delayed touch compat click after fast 422, while off-button drag clears suppression', async () => {
    vi.useFakeTimers()
    let postDef = deferred<Response>()
    let postCount = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (url.endsWith('/notices')) return json({ card_id: CARD_A, notices: [makeNotice(NOTICE_APPROVED, 'approved')] })
      if (url.endsWith(`/notices/${NOTICE_APPROVED}/withdraw`) && init?.method === 'POST') {
        postCount += 1
        return postDef.promise
      }
      return json({ detail: 'unexpected' }, 500)
    })

    render(<CardNoticeActions cardId={CARD_A} seat={SEAT_A} />)
    await act(async () => { await Promise.resolve(); await Promise.resolve(); await Promise.resolve() })

    const sec = screen.getByRole('region', { name: 'Withdraw approved notice' })
    fireEvent.change(within(sec).getByRole('textbox'), { target: { value: 'Disabled pointerup target check' } })
    const holdBtn = within(sec).getByRole('button', { name: /Hold to withdraw notice/i }) as HTMLButtonElement
    const actrow = holdBtn.closest('.actrow') as HTMLElement
    vi.spyOn(holdBtn, 'getBoundingClientRect').mockReturnValue({
      left: 100, top: 100, right: 260, bottom: 144, width: 160, height: 44, x: 100, y: 100,
      toJSON: () => ({}),
    } as DOMRect)

    // 1. 900ms touch hold commits -> holdBtn becomes disabled while POST is in flight
    act(() => {
      holdBtn.dispatchEvent(makePointerEvent('pointerdown', { pointerId: 1, pointerType: 'touch', clientX: 150, clientY: 120 }))
    })
    await act(async () => { vi.advanceTimersByTime(HOLD_MS); await Promise.resolve() })
    expect(postCount).toBe(1)
    expect(holdBtn.disabled).toBe(true)

    // 2. Finger lifts at (150, 120) while disabled -> browser dispatches pointerup on parent .actrow
    await act(async () => { vi.advanceTimersByTime(20) })
    act(() => {
      actrow.dispatchEvent(makePointerEvent('pointerup', { pointerId: 1, pointerType: 'touch', clientX: 150, clientY: 120 }))
    })

    // 3. Fast 422 refusal re-enables holdBtn 20ms later
    await act(async () => {
      vi.advanceTimersByTime(20)
      postDef.resolve(json({ detail: 'reason rejected' }, 422))
      await Promise.resolve(); await Promise.resolve(); await Promise.resolve()
    })
    expect(holdBtn.disabled).toBe(false)

    // 4. Delayed touch compat click 30ms later (inside 450ms COMPAT_CLICK_MS) must NOT open .confirmstep
    await act(async () => { vi.advanceTimersByTime(30) })
    fireEvent.click(holdBtn)
    expect(within(sec).queryByRole('button', { name: /Confirm: withdraw notice/i })).toBeNull()

    // 5. Positive control: dragging far off disabled button to (10, 10) on body clears suppression immediately
    postDef = deferred<Response>()
    act(() => {
      holdBtn.dispatchEvent(makePointerEvent('pointerdown', { pointerId: 2, pointerType: 'touch', clientX: 150, clientY: 120 }))
    })
    await act(async () => { vi.advanceTimersByTime(HOLD_MS); await Promise.resolve() })
    expect(postCount).toBe(2)
    expect(holdBtn.disabled).toBe(true)
    await act(async () => { vi.advanceTimersByTime(20) })
    act(() => {
      document.body.dispatchEvent(makePointerEvent('pointerup', { pointerId: 2, pointerType: 'touch', clientX: 10, clientY: 10 }))
    })
    await act(async () => {
      vi.advanceTimersByTime(20)
      postDef.resolve(json({ detail: 'reason rejected again' }, 422))
      await Promise.resolve(); await Promise.resolve(); await Promise.resolve()
    })
    expect(holdBtn.disabled).toBe(false)
    fireEvent.click(holdBtn)
    expect(within(sec).queryByRole('button', { name: /Confirm: withdraw notice/i })).not.toBeNull()
  })

  it('F2b: mid-hold invalidation disabling holdBtn with pointerup retargeted to parent (.actrow) suppresses delayed touch compat click', async () => {
    vi.useFakeTimers()
    const postDef = deferred<Response>()
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (url.endsWith('/notices')) return json({ card_id: CARD_A, notices: [makeNotice(NOTICE_DRAFT, 'draft')] })
      if (url.endsWith(`/notices/${NOTICE_DRAFT}/instruction`) && init?.method === 'POST') return postDef.promise
      return json({ detail: 'unexpected' }, 500)
    })

    function DualMount() {
      const store = useSeatMemory(SEAT_A.handle)
      return (
        <Drafts.Provider value={store}>
          <div data-testid="m1"><CardNoticeActions cardId={CARD_A} seat={SEAT_A} /></div>
          <div data-testid="m2"><CardNoticeActions cardId={CARD_A} seat={SEAT_A} /></div>
        </Drafts.Provider>
      )
    }

    render(<SeatMemoryScope><DualMount /></SeatMemoryScope>)
    await act(async () => { await Promise.resolve(); await Promise.resolve(); await Promise.resolve() })

    const m1 = screen.getByTestId('m1')
    const m2 = screen.getByTestId('m2')
    const clearBtn1 = within(m1).getByRole('button', { name: /Hold to clear instruction/i }) as HTMLButtonElement
    const actrow1 = clearBtn1.closest('.actrow') as HTMLElement
    vi.spyOn(clearBtn1, 'getBoundingClientRect').mockReturnValue({
      left: 100, top: 100, right: 260, bottom: 144, width: 160, height: 44, x: 100, y: 100,
      toJSON: () => ({}),
    } as DOMRect)

    // Start touch hold on Mount #1 Clear button at (150, 120)
    act(() => {
      clearBtn1.dispatchEvent(makePointerEvent('pointerdown', { pointerId: 1, pointerType: 'touch', clientX: 150, clientY: 120 }))
    })
    await act(async () => { vi.advanceTimersByTime(400) })

    // Mount #2 starts Clear POST -> shared sending=true disables clearBtn1 mid-hold
    fireEvent.click(within(m2).getByRole('button', { name: /Hold to clear instruction/i }))
    fireEvent.click(within(m2).getByRole('button', { name: /Confirm: clear instruction/i }))
    expect(clearBtn1.disabled).toBe(true)

    // Finger lifts on disabled clearBtn1 -> retargeted to actrow1 at (150, 120)
    await act(async () => { vi.advanceTimersByTime(20) })
    act(() => {
      actrow1.dispatchEvent(makePointerEvent('pointerup', { pointerId: 1, pointerType: 'touch', clientX: 150, clientY: 120 }))
    })

    // Mount #2 gets fast 422 -> clearBtn1 re-enables -> delayed touch compat click must NOT open .confirmstep
    await act(async () => {
      vi.advanceTimersByTime(20)
      postDef.resolve(json({ detail: 'refused' }, 422))
      await Promise.resolve(); await Promise.resolve(); await Promise.resolve()
    })
    expect(clearBtn1.disabled).toBe(false)
    await act(async () => { vi.advanceTimersByTime(30) })
    fireEvent.click(clearBtn1)
    expect(within(m1).queryByRole('button', { name: /Confirm: clear instruction/i })).toBeNull()
  })
})

describe('PR 3837 R2 [F3] — pre-flight .confirmstep closes immediately when sibling control or sibling mount starts shared useInFlight POST', () => {
  it('F3a: single-mount DraftInstructionAct closes Clear confirmstep when sibling Save commits via hold, while own Confirm keeps lock until settlement', async () => {
    vi.useFakeTimers()
    let postDef = deferred<Response>()
    let postCount = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (url.endsWith('/notices')) return json({ card_id: CARD_A, notices: [makeNotice(NOTICE_DRAFT, 'draft', 'Existing line')] })
      if (url.endsWith(`/notices/${NOTICE_DRAFT}/instruction`) && init?.method === 'POST') {
        postCount += 1
        return postDef.promise
      }
      return json({ detail: 'unexpected' }, 500)
    })

    render(<CardNoticeActions cardId={CARD_A} seat={SEAT_A} />)
    await act(async () => { await Promise.resolve(); await Promise.resolve(); await Promise.resolve() })

    const instSec = screen.getByRole('region', { name: 'Draft instruction line' })
    fireEvent.change(within(instSec).getByRole('textbox'), { target: { value: 'Updated north line' } })
    const saveBtn = within(instSec).getByRole('button', { name: /Hold to save instruction/i })
    const clearBtn = within(instSec).getByRole('button', { name: /Hold to clear instruction/i })

    // Touch-hold Save while Clear holds keyboard focus, then open Clear's .confirmstep before Save reaches 900ms
    clearBtn.focus()
    act(() => { saveBtn.dispatchEvent(makePointerEvent('pointerdown', { pointerId: 1, pointerType: 'touch' })) })
    await act(async () => { vi.advanceTimersByTime(500) })
    fireEvent.keyDown(clearBtn, { key: 'Enter' })
    expect(within(instSec).queryByRole('button', { name: /Confirm: clear instruction/i })).not.toBeNull()

    // Save commits at 900ms -> shared sending=true -> Clear's pre-flight .confirmstep MUST close immediately
    await act(async () => { vi.advanceTimersByTime(400); await Promise.resolve() })
    expect(postCount).toBe(1)
    expect(within(instSec).queryByRole('button', { name: /Confirm: clear instruction/i })).toBeNull()

    // Settle Save with 422 -> Clear's stale pre-flight .confirmstep must stay closed
    await act(async () => {
      postDef.resolve(json({ detail: 'instruction failed validation' }, 422))
      await Promise.resolve(); await Promise.resolve(); await Promise.resolve()
    })
    expect(within(instSec).queryByRole('button', { name: /Confirm: clear instruction/i })).toBeNull()
    act(() => { saveBtn.dispatchEvent(makePointerEvent('pointerup', { pointerId: 1, pointerType: 'touch' })) })
    await act(async () => { vi.advanceTimersByTime(500) })

    // Positive control: Save's OWN Confirm keeps its .confirmstep mounted while in-flight and returns focus on 422
    postDef = deferred<Response>()
    fireEvent.click(saveBtn)
    const confirmSave = within(instSec).getByRole('button', { name: /Confirm: save instruction/i })
    fireEvent.click(confirmSave)
    expect(postCount).toBe(2)
    expect(within(instSec).queryByRole('button', { name: /Confirm: save instruction/i })).not.toBeNull()
    await act(async () => {
      postDef.resolve(json({ detail: 'instruction still invalid' }, 422))
      await Promise.resolve(); await Promise.resolve(); await Promise.resolve()
    })
    expect(within(instSec).queryByRole('button', { name: /Confirm: save instruction/i })).toBeNull()
    expect(document.activeElement).toBe(saveBtn)
  })

  it('F3b: dual-mount WithdrawNoticeAct under SeatMemoryScope closes Mount #1 pre-flight confirmstep when Mount #2 commits via hold', async () => {
    vi.useFakeTimers()
    const postDef = deferred<Response>()
    let postCount = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (url.endsWith('/notices')) return json({ card_id: CARD_A, notices: [makeNotice(NOTICE_APPROVED, 'approved')] })
      if (url.endsWith(`/notices/${NOTICE_APPROVED}/withdraw`) && init?.method === 'POST') {
        postCount += 1
        return postDef.promise
      }
      return json({ detail: 'unexpected' }, 500)
    })

    function DualMount() {
      const store = useSeatMemory(SEAT_A.handle)
      return (
        <Drafts.Provider value={store}>
          <div data-testid="mount-1"><CardNoticeActions cardId={CARD_A} seat={SEAT_A} /></div>
          <div data-testid="mount-2"><CardNoticeActions cardId={CARD_A} seat={SEAT_A} /></div>
        </Drafts.Provider>
      )
    }

    render(<SeatMemoryScope><DualMount /></SeatMemoryScope>)
    await act(async () => { await Promise.resolve(); await Promise.resolve(); await Promise.resolve() })

    const m1 = screen.getByTestId('mount-1')
    const m2 = screen.getByTestId('mount-2')
    fireEvent.change(within(m1).getByRole('textbox'), { target: { value: 'Dual mount shared in-flight guard' } })

    const hold1 = within(m1).getByRole('button', { name: /Hold to withdraw notice/i })
    const hold2 = within(m2).getByRole('button', { name: /Hold to withdraw notice/i })
    hold1.focus()
    act(() => { hold2.dispatchEvent(makePointerEvent('pointerdown', { pointerId: 1, pointerType: 'touch' })) })
    await act(async () => { vi.advanceTimersByTime(500) })
    fireEvent.keyDown(hold1, { key: 'Enter' })
    expect(within(m1).queryByRole('button', { name: /Confirm: withdraw notice/i })).not.toBeNull()

    await act(async () => { vi.advanceTimersByTime(400); await Promise.resolve() })
    expect(postCount).toBe(1)
    expect(within(m1).queryByRole('button', { name: /Confirm: withdraw notice/i })).toBeNull()

    await act(async () => {
      postDef.resolve(json({ detail: 'reason rejected' }, 422))
      await Promise.resolve(); await Promise.resolve(); await Promise.resolve()
    })
    expect(within(m1).queryByRole('button', { name: /Confirm: withdraw notice/i })).toBeNull()
    expect(within(m1).getByText(/reason rejected/i)).toBeTruthy()
  })
})
