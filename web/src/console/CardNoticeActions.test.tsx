// PR B1 (issue 3747) test suite for CardNoticeActions.tsx:
// WithdrawNoticeAct, DraftInstructionAct, CardNoticeActions shell, and all
// HoldToSign ceremony invariants (R1, R2, R3 R3-F1/R3-F3, and issue 3834 R1).
// Fictional data only. Every async/timer test holds state open by construction.
import { act, cleanup, fireEvent, render, screen, waitFor, within } from '@testing-library/react'
import { afterEach, describe, expect, it, vi } from 'vitest'

import { CardNoticeActions, HOLD_MS, type Seat } from './CardNoticeActions'
import { createHoldToSignStore } from './holdToSign'
import { Drafts, SeatMemoryScope, useDraft, useSeatMemory } from './session'

const CARD_A = '11111111-1111-4111-8111-aaaa00003747'
const NOTICE_APPROVED = 'aaaaaaaa-1111-4111-8111-bbbb00003747'
const NOTICE_APPROVED_2 = 'aaaaaaaa-1111-4111-8111-bbbb00003748'
const NOTICE_DRAFT = 'cccccccc-1111-4111-8111-dddd00003747'
const NOTICE_PENDING = 'cccccccc-1111-4111-8111-dddd00003748'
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
    clientX?: number
    clientY?: number
  } = {},
): Event {
  const ev = new MouseEvent(type, {
    bubbles: true,
    cancelable: true,
    button: opts.button !== undefined ? opts.button : 0,
    ctrlKey: Boolean(opts.ctrlKey),
    clientX: opts.clientX !== undefined ? opts.clientX : 0,
    clientY: opts.clientY !== undefined ? opts.clientY : 0,
  })
  if (opts.pointerId !== undefined) {
    Object.defineProperty(ev, 'pointerId', { value: opts.pointerId })
  } else {
    Object.defineProperty(ev, 'pointerId', { value: 1 })
  }
  if (opts.pointerType !== undefined) {
    Object.defineProperty(ev, 'pointerType', { value: opts.pointerType })
  } else {
    Object.defineProperty(ev, 'pointerType', { value: 'touch' })
  }
  if (opts.isPrimary !== undefined) {
    Object.defineProperty(ev, 'isPrimary', { value: opts.isPrimary })
  } else {
    Object.defineProperty(ev, 'isPrimary', { value: true })
  }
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
      source: 'signed_artifact',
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
  collapsed = false,
}: {
  mounted: boolean
  seat?: Seat | null
  collapsed?: boolean
}) {
  const store = useSeatMemory(seat ? seat.handle : null)
  return (
    <Drafts.Provider value={store}>
      {mounted ? <CardNoticeActions cardId={CARD_A} seat={seat} collapsed={collapsed} /> : <p>away</p>}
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

describe('CardNoticeActions — shell, read states, and banner lifecycle', () => {
  it('renders unsigned guidance without fetching when no seat is signed in', () => {
    const fetchSpy = vi.spyOn(globalThis, 'fetch')
    render(<CardNoticeActions cardId={CARD_A} seat={null} />)
    expect(screen.getByText(/Asking is free; acting signs your name/i)).toBeTruthy()
    expect(fetchSpy).not.toHaveBeenCalled()
  })

  it('waits until collapsed details opens before fetching /notices and renders empty states with single F5 DRAFT mark', async () => {
    const fetchSpy = vi.spyOn(globalThis, 'fetch').mockResolvedValue(
      json({ card_id: CARD_A, notices: [] }),
    )
    const { container } = render(<CardNoticeActions cardId={CARD_A} seat={SEAT_A} collapsed />)
    expect(fetchSpy).not.toHaveBeenCalled()

    const details = container.querySelector('details') as HTMLDetailsElement
    details.open = true
    fireEvent(details, new Event('toggle'))

    await screen.findByText('DRAFT, not locked')
    expect(fetchSpy).toHaveBeenCalledTimes(1)
    expect(String(fetchSpy.mock.calls[0][0])).toBe(`/api/console/cards/${CARD_A}/notices`)
    expect(screen.getAllByText('DRAFT, not locked')).toHaveLength(1)
    expect(screen.getByText(/No approved notices on this card to withdraw/i)).toBeTruthy()
    expect(screen.getByText(/No draft or pending-approval notices on this card/i)).toBeTruthy()
  })

  it('handles 403, 404, 500 (with Refresh retry), and incomplete wire payload fail-closed', async () => {
    let phase = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation(async () => {
      phase += 1
      if (phase === 1) return json({ detail: 'seat lacks notice read right' }, 403)
      if (phase === 2) return json({ detail: 'card not found' }, 404)
      if (phase === 3) return json({ detail: 'storage offline' }, 500)
      if (phase === 4) return json({ card_id: CARD_A, notices: 'bad-wire' }, 200)
      return json({ card_id: CARD_A, notices: [] }, 200)
    })

    const { rerender } = render(<CardNoticeActions cardId={CARD_A} seat={SEAT_A} />)
    expect(await screen.findByText(/seat lacks notice read right/i)).toBeTruthy()

    rerender(<CardNoticeActions cardId={`${CARD_A}-2`} seat={SEAT_A} />)
    expect(await screen.findByText(/card not found/i)).toBeTruthy()

    rerender(<CardNoticeActions cardId={`${CARD_A}-3`} seat={SEAT_A} />)
    expect(await screen.findByText(/storage offline/i)).toBeTruthy()
    fireEvent.click(screen.getByRole('button', { name: 'Refresh' }))
    expect(await screen.findByText(/Card notices response was incomplete/i)).toBeTruthy()
    fireEvent.click(screen.getByRole('button', { name: 'Refresh' }))
    expect(await screen.findByText('DRAFT, not locked')).toBeTruthy()
  })

  it('persists unseen banner across unmount/remount, isolates across seat switch, and coexists across concurrent notices', async () => {
    const defA = deferred<Response>()
    const defB = deferred<Response>()
    let notices = [makeNotice(NOTICE_APPROVED, 'approved'), makeNotice(NOTICE_APPROVED_2, 'approved')]

    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (url.endsWith('/notices')) return json({ card_id: CARD_A, notices })
      if (url.endsWith(`/notices/${NOTICE_APPROVED}/withdraw`) && init?.method === 'POST') {
        return defA.promise
      }
      if (url.endsWith(`/notices/${NOTICE_APPROVED_2}/withdraw`) && init?.method === 'POST') {
        return defB.promise
      }
      return json({ detail: 'unexpected' }, 500)
    })

    const { rerender } = render(
      <SeatMemoryScope>
        <RouteHost mounted seat={SEAT_A} />
      </SeatMemoryScope>,
    )
    const section = await screen.findByRole('region', { name: 'Withdraw approved notice' })
    const artA = section.querySelector(`[data-notice-id="${NOTICE_APPROVED}"]`) as HTMLElement
    const artB = section.querySelector(`[data-notice-id="${NOTICE_APPROVED_2}"]`) as HTMLElement
    fireEvent.change(within(artA).getByRole('textbox'), { target: { value: 'Wrong door on A' } })
    fireEvent.change(within(artB).getByRole('textbox'), { target: { value: 'Wrong door on B' } })

    fireEvent.click(within(artA).getByRole('button', { name: /Hold to withdraw notice/i }))
    fireEvent.click(within(artA).getByRole('button', { name: /Confirm: withdraw notice/i }))
    fireEvent.click(within(artB).getByRole('button', { name: /Hold to withdraw notice/i }))
    fireEvent.click(within(artB).getByRole('button', { name: /Confirm: withdraw notice/i }))

    // Leave route before both settle (issue 941)
    rerender(<SeatMemoryScope><RouteHost mounted={false} seat={SEAT_A} /></SeatMemoryScope>)

    notices = [makeNotice(NOTICE_APPROVED, 'withdrawn'), makeNotice(NOTICE_APPROVED_2, 'withdrawn')]
    await act(async () => {
      defA.resolve(json({ detail: 'notice A already withdrawn by dean-rivera' }, 409))
      defB.resolve(json({ notice_id: NOTICE_APPROVED_2, state: 'withdrawn', held_rows_withdrawn: 0 }, 200))
      await Promise.resolve()
      await Promise.resolve()
      await Promise.resolve()
    })

    // Return as SEAT_A: both unseen banners appear together (refusal + confirmation)
    rerender(<SeatMemoryScope><RouteHost mounted seat={SEAT_A} /></SeatMemoryScope>)
    expect(await screen.findByText(/notice A already withdrawn by dean-rivera/i)).toBeTruthy()
    expect(screen.getByText(new RegExp(`Notice withdrawn \\(${NOTICE_APPROVED_2}\\)`, 'i'))).toBeTruthy()

    // Switching seat drops prior seat's banners
    rerender(<SeatMemoryScope><RouteHost mounted seat={SEAT_B} /></SeatMemoryScope>)
    await screen.findByText('DRAFT, not locked')
    expect(screen.queryByText(/notice A already withdrawn by dean-rivera/i)).toBeNull()
    expect(screen.queryByText(new RegExp(`Notice withdrawn \\(${NOTICE_APPROVED_2}\\)`, 'i'))).toBeNull()
  })

  it('does not ghost-resurface a dismissed unmounted instruction 409 refusal after unmount or Refresh when notice returns to draft, while preserving mounted 422 refusals', async () => {
    let noticeState: 'draft' | 'approved' = 'draft'
    let postStatus = 409
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (url.endsWith('/notices')) {
        return json({ card_id: CARD_A, notices: [makeNotice(NOTICE_DRAFT, noticeState)] })
      }
      if (url.endsWith(`/notices/${NOTICE_DRAFT}/instruction`) && init?.method === 'POST') {
        if (postStatus === 409) {
          noticeState = 'approved'
          return json({ detail: 'notice is already approved; instruction is locked' }, 409)
        }
        return json({ detail: 'instruction failed validation' }, 422)
      }
      return json({ detail: 'unexpected' }, 500)
    })

    const { rerender } = render(
      <SeatMemoryScope>
        <RouteHost mounted seat={SEAT_A} />
      </SeatMemoryScope>,
    )

    const instSec = await screen.findByRole('region', { name: 'Draft instruction line' })
    fireEvent.change(within(instSec).getByRole('textbox'), {
      target: { value: 'Use east stair only' },
    })
    fireEvent.click(within(instSec).getByRole('button', { name: /Hold to save instruction/i }))
    fireEvent.click(within(instSec).getByRole('button', { name: /Confirm: save instruction/i }))

    // Form unmounts on approved state and shows the unmounted 409 refusal
    await screen.findByText(/No draft or pending-approval notices on this card/i)
    expect(screen.getByText(/notice is already approved; instruction is locked/i)).toBeTruthy()

    // Explicit Refresh clears the dismissed unmounted 409 when notice returns to draft
    noticeState = 'draft'
    fireEvent.click(screen.getByRole('button', { name: 'Refresh' }))
    const instSec2 = await screen.findByRole('region', { name: 'Draft instruction line' })
    await within(instSec2).findByRole('button', { name: /Hold to save instruction/i })
    expect(within(instSec2).queryByText(/notice is already approved; instruction is locked/i)).toBeNull()

    // Positive control: a mounted 422 refusal persists across Refresh
    postStatus = 422
    fireEvent.click(within(instSec2).getByRole('button', { name: /Hold to save instruction/i }))
    fireEvent.click(within(instSec2).getByRole('button', { name: /Confirm: save instruction/i }))
    await within(instSec2).findByText(/instruction failed validation/i)
    fireEvent.click(screen.getByRole('button', { name: 'Refresh' }))
    const instSec3 = await screen.findByRole('region', { name: 'Draft instruction line' })
    expect(within(instSec3).getByText(/instruction failed validation/i)).toBeTruthy()

    // Trigger 409 again, then leave route and return when notice is back in draft: no ghost refusal
    postStatus = 409
    fireEvent.click(within(instSec3).getByRole('button', { name: /Hold to save instruction/i }))
    fireEvent.click(within(instSec3).getByRole('button', { name: /Confirm: save instruction/i }))
    await screen.findByText(/notice is already approved; instruction is locked/i)

    rerender(<SeatMemoryScope><RouteHost mounted={false} seat={SEAT_A} /></SeatMemoryScope>)
    noticeState = 'draft'
    rerender(<SeatMemoryScope><RouteHost mounted seat={SEAT_A} /></SeatMemoryScope>)
    const instSec4 = await screen.findByRole('region', { name: 'Draft instruction line' })
    await within(instSec4).findByRole('button', { name: /Hold to save instruction/i })
    expect(within(instSec4).queryByText(/notice is already approved; instruction is locked/i)).toBeNull()
  })
})

describe('CardNoticeActions — WithdrawNoticeAct and DraftInstructionAct', () => {
  it('WithdrawNoticeAct rejects invisible reasons, posts strict { reason } payload, and handles 401/403/422/500 + DON T 6 fallback', async () => {
    const payloads: unknown[] = []
    let withdrawAttempt = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (url.endsWith('/notices')) {
        return json({
          card_id: CARD_A,
          notices: withdrawAttempt >= 5 ? [] : [makeNotice(NOTICE_APPROVED, 'approved')],
        })
      }
      if (url.endsWith(`/notices/${NOTICE_APPROVED}/withdraw`) && init?.method === 'POST') {
        withdrawAttempt += 1
        payloads.push(JSON.parse(String(init.body)))
        if (withdrawAttempt === 1) return json({ detail: 'session expired' }, 401)
        if (withdrawAttempt === 2) return json({ detail: 'seat lacks withdraw right' }, 403)
        if (withdrawAttempt === 3) return json({ detail: ' \u200b\ufeff ' }, 422)
        if (withdrawAttempt === 4) return json({ detail: 'backend unavailable' }, 500)
        return json({ notice_id: NOTICE_APPROVED, state: 'withdrawn', held_rows_withdrawn: 2 }, 200)
      }
      return json({ detail: 'unexpected' }, 500)
    })

    render(<CardNoticeActions cardId={CARD_A} seat={SEAT_A} />)
    const sec = await screen.findByRole('region', { name: 'Withdraw approved notice' })
    const input = within(sec).getByRole('textbox') as HTMLInputElement
    const holdBtn = within(sec).getByRole('button', { name: /Hold to withdraw notice/i }) as HTMLButtonElement

    // Empty and invisible reasons keep Hold disabled
    expect(holdBtn.disabled).toBe(true)
    fireEvent.change(input, { target: { value: ' \u200b\u200d\ufeff ' } })
    expect(holdBtn.disabled).toBe(true)

    fireEvent.change(input, { target: { value: 'North Hall reopened' } })
    expect(holdBtn.disabled).toBe(false)

    // 401 refusal
    fireEvent.click(holdBtn)
    fireEvent.click(within(sec).getByRole('button', { name: /Confirm: withdraw notice/i }))
    expect(await within(sec).findByText(/session expired/i)).toBeTruthy()
    expect(input.value).toBe('North Hall reopened')

    // 403 refusal
    fireEvent.click(holdBtn)
    fireEvent.click(within(sec).getByRole('button', { name: /Confirm: withdraw notice/i }))
    expect(await within(sec).findByText(/seat lacks withdraw right/i)).toBeTruthy()

    // 422 with invisible-only detail falls back via DON'T 6
    fireEvent.click(holdBtn)
    fireEvent.click(within(sec).getByRole('button', { name: /Confirm: withdraw notice/i }))
    expect(await within(sec).findByText(/the withdrawal was refused \(422\)/i)).toBeTruthy()

    // 500 refusal
    fireEvent.click(holdBtn)
    fireEvent.click(within(sec).getByRole('button', { name: /Confirm: withdraw notice/i }))
    expect(await within(sec).findByText(/backend unavailable/i)).toBeTruthy()

    // 200 OK
    fireEvent.click(holdBtn)
    fireEvent.click(within(sec).getByRole('button', { name: /Confirm: withdraw notice/i }))
    expect(await screen.findByText(new RegExp(`Notice withdrawn \\(${NOTICE_APPROVED}\\) by Ops Coordinator`, 'i'))).toBeTruthy()
    expect(payloads[0]).toEqual({ reason: 'North Hall reopened' })
  })

  it('DraftInstructionAct saves and clears instruction lines on draft and pending_approval notices with strict payloads', async () => {
    const payloads: Array<{ url: string; body: unknown }> = []
    let currentInst: string | null = 'Initial guidance'
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (url.endsWith('/notices')) {
        return json({
          card_id: CARD_A,
          notices: [
            makeNotice(NOTICE_DRAFT, 'draft', currentInst),
            makeNotice(NOTICE_PENDING, 'pending_approval', null),
          ],
        })
      }
      if (url.endsWith('/instruction') && init?.method === 'POST') {
        const body = JSON.parse(String(init.body)) as { line: string | null }
        payloads.push({ url, body })
        currentInst = body.line
        return json({
          notice_id: NOTICE_DRAFT,
          instruction: body.line,
          typed_by: body.line === null ? ' \u200b ' : 'ops-coordinator',
        }, 200)
      }
      return json({ detail: 'unexpected' }, 500)
    })

    render(<CardNoticeActions cardId={CARD_A} seat={SEAT_A} />)
    const sec = await screen.findByRole('region', { name: 'Draft instruction line' })
    expect(within(sec).getByText(/Current instruction: Initial guidance/i)).toBeTruthy()
    expect(within(sec).getByText(/No instruction line recorded yet/i)).toBeTruthy()

    const draftArticle = sec.querySelector(`[data-notice-id="${NOTICE_DRAFT}"]`) as HTMLElement
    const saveBtn = within(draftArticle).getByRole('button', { name: /Hold to save instruction/i }) as HTMLButtonElement
    const clearBtn = within(draftArticle).getByRole('button', { name: /Hold to clear instruction/i }) as HTMLButtonElement
    expect(saveBtn.disabled).toBe(true)
    expect(clearBtn.disabled).toBe(false)

    // Save instruction
    fireEvent.change(within(draftArticle).getByRole('textbox'), {
      target: { value: 'Enter through South Courtyard' },
    })
    expect(saveBtn.disabled).toBe(false)
    fireEvent.click(saveBtn)
    fireEvent.click(within(draftArticle).getByRole('button', { name: /Confirm: save instruction/i }))
    expect(await screen.findByText(new RegExp(`Instruction line saved for ${NOTICE_DRAFT} by ops-coordinator`, 'i'))).toBeTruthy()
    expect(payloads[0]).toEqual({
      url: `/api/console/notices/${NOTICE_DRAFT}/instruction`,
      body: { line: 'Enter through South Courtyard' },
    })

    // Clear instruction (blank typed_by falls back to signerName via DON'T 6)
    const secAfter = await screen.findByRole('region', { name: 'Draft instruction line' })
    const draftArticleAfter = secAfter.querySelector(`[data-notice-id="${NOTICE_DRAFT}"]`) as HTMLElement
    const clearBtnAfter = within(draftArticleAfter)
      .getByRole('button', { name: /Hold to clear instruction/i })
    fireEvent.click(clearBtnAfter)
    fireEvent.click(within(draftArticleAfter).getByRole('button', { name: /Confirm: clear instruction/i }))
    expect(await screen.findByText(new RegExp(`Instruction line cleared for ${NOTICE_DRAFT} by Ops Coordinator`, 'i'))).toBeTruthy()
    expect(payloads[1]).toEqual({
      url: `/api/console/notices/${NOTICE_DRAFT}/instruction`,
      body: { line: null },
    })
  })
})

describe('HoldToSign ceremony hardening — R1, R2, R3, and issue 3834 R1 parity', () => {
  it('[R3-F1] suppresses delayed touch compat click when pointer releases during in-flight POST and fast 422 re-enables the button', async () => {
    vi.useFakeTimers()
    const postDef = deferred<Response>()
    let postCount = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (url.endsWith('/notices') && (!init?.method || init.method === 'GET')) {
        return json({ card_id: CARD_A, notices: [makeNotice(NOTICE_APPROVED, 'approved')] })
      }
      if (url.endsWith(`/notices/${NOTICE_APPROVED}/withdraw`) && init?.method === 'POST') {
        postCount += 1
        return postDef.promise
      }
      return json({ detail: 'unexpected' }, 500)
    })

    render(<CardNoticeActions cardId={CARD_A} seat={SEAT_A} />)
    await act(async () => {
      await Promise.resolve()
      await Promise.resolve()
      await Promise.resolve()
    })

    const withdrawSection = screen.getByRole('region', { name: 'Withdraw approved notice' })
    fireEvent.change(within(withdrawSection).getByRole('textbox'), {
      target: { value: 'Wrong door named in approved notice' },
    })
    const holdBtn = within(withdrawSection).getByRole('button', {
      name: /Hold to withdraw notice/i,
    }) as HTMLButtonElement

    // 1. Touch hold completes at 900ms -> commits -> button disabled while POST is in flight
    act(() => {
      holdBtn.dispatchEvent(
        makePointerEvent('pointerdown', { pointerId: 1, pointerType: 'touch' }),
      )
    })
    await act(async () => {
      vi.advanceTimersByTime(HOLD_MS)
      await Promise.resolve()
    })
    expect(postCount).toBe(1)
    expect(holdBtn.disabled).toBe(true)

    // 2. Operator lifts finger 20ms after commit while POST is still in flight
    await act(async () => { vi.advanceTimersByTime(20) })
    act(() => {
      holdBtn.dispatchEvent(
        makePointerEvent('pointerup', { pointerId: 1, pointerType: 'touch' }),
      )
    })

    // 3. 20ms later, fast 422 refusal settles -> button re-enables with refusal shown
    await act(async () => {
      vi.advanceTimersByTime(20)
      postDef.resolve(json({ detail: 'withdrawal reason rejected by server' }, 422))
      await Promise.resolve()
      await Promise.resolve()
      await Promise.resolve()
    })
    expect(holdBtn.disabled).toBe(false)
    expect(within(withdrawSection).getByText(/withdrawal reason rejected by server/i)).toBeTruthy()

    // 4. 30ms later (inside COMPAT_CLICK_MS=450ms), delayed touch compat click must NOT open .confirmstep
    await act(async () => { vi.advanceTimersByTime(30) })
    fireEvent.click(holdBtn)
    expect(
      within(withdrawSection).queryByRole('button', { name: /Confirm: withdraw notice/i }),
    ).toBeNull()

    // Positive control: a fresh deliberate short tap afterward opens .confirmstep cleanly
    act(() => {
      holdBtn.dispatchEvent(
        makePointerEvent('pointerdown', { pointerId: 2, pointerType: 'touch' }),
      )
    })
    await act(async () => { vi.advanceTimersByTime(40) })
    act(() => {
      holdBtn.dispatchEvent(
        makePointerEvent('pointerup', { pointerId: 2, pointerType: 'touch' }),
      )
    })
    fireEvent.click(holdBtn)
    expect(
      within(withdrawSection).queryByRole('button', { name: /Confirm: withdraw notice/i }),
    ).not.toBeNull()
  })

  it('[R3-F3] capture-phase window touchcancel clears confirmstep pointer latch, dismisses confirmstep, and leaks zero listeners', async () => {
    let postCount = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (url.endsWith('/notices') && (!init?.method || init.method === 'GET')) {
        return json({ card_id: CARD_A, notices: [makeNotice(NOTICE_APPROVED, 'approved')] })
      }
      if (url.endsWith(`/notices/${NOTICE_APPROVED}/withdraw`) && init?.method === 'POST') {
        postCount += 1
        return json({ detail: 'reason rejected' }, 422)
      }
      return json({ detail: 'unexpected' }, 500)
    })

    const activeWin = trackWindowListeners(['touchcancel', 'contextmenu', 'pointerdown', 'pointerup', 'pointercancel'])

    render(<CardNoticeActions cardId={CARD_A} seat={SEAT_A} />)
    const withdrawSection = await screen.findByRole('region', { name: 'Withdraw approved notice' })
    fireEvent.change(within(withdrawSection).getByRole('textbox'), {
      target: { value: 'Confirmstep touchcancel witness' },
    })
    const holdBtn = within(withdrawSection).getByRole('button', { name: /Hold to withdraw notice/i })

    // Positive control: Safari blur(relatedTarget=null) during an active pointerdown keeps confirmstep alive
    fireEvent.click(holdBtn)
    const confirmCtrl = within(withdrawSection).getByRole('button', { name: /Confirm: withdraw notice/i })
    const stepCtrl = confirmCtrl.closest('.confirmstep') as HTMLElement
    act(() => {
      confirmCtrl.dispatchEvent(
        makePointerEvent('pointerdown', { pointerId: 1, pointerType: 'touch' }),
      )
      fireEvent.blur(stepCtrl, { relatedTarget: null })
    })
    expect(
      within(withdrawSection).queryByRole('button', { name: /Confirm: withdraw notice/i }),
    ).not.toBeNull()
    act(() => {
      confirmCtrl.dispatchEvent(
        makePointerEvent('pointerup', { pointerId: 1, pointerType: 'touch' }),
      )
    })
    fireEvent.click(confirmCtrl)
    await waitFor(() => expect(postCount).toBe(1))
    await waitFor(() => expect(activeWin.size).toBe(0))

    // Bubbling touchcancel on document.body dismisses confirmstep and cleans up listeners
    fireEvent.click(holdBtn)
    const confirmBtn = within(withdrawSection).getByRole('button', { name: /Confirm: withdraw notice/i })
    const step = confirmBtn.closest('.confirmstep') as HTMLElement
    act(() => {
      confirmBtn.dispatchEvent(
        makePointerEvent('pointerdown', { pointerId: 2, pointerType: 'touch' }),
      )
      document.body.dispatchEvent(new Event('touchcancel', { bubbles: true }))
    })
    await act(async () => { await Promise.resolve() })
    fireEvent.blur(step, { relatedTarget: null })
    expect(
      within(withdrawSection).queryByRole('button', { name: /Confirm: withdraw notice/i }),
    ).toBeNull()
    expect(activeWin.size).toBe(0)

    // Non-bubbling touchcancel on a nested node is still caught by capture-phase window listener
    fireEvent.click(holdBtn)
    const confirmBtn2 = within(withdrawSection).getByRole('button', { name: /Confirm: withdraw notice/i })
    act(() => {
      confirmBtn2.dispatchEvent(
        makePointerEvent('pointerdown', { pointerId: 3, pointerType: 'touch' }),
      )
      confirmBtn2.dispatchEvent(new Event('touchcancel', { bubbles: false }))
    })
    await act(async () => { await Promise.resolve() })
    expect(
      within(withdrawSection).queryByRole('button', { name: /Confirm: withdraw notice/i }),
    ).toBeNull()
    expect(activeWin.size).toBe(0)
  })

  it('[3834 R1 F2 parity] capture-phase window contextmenu dismisses confirmstep cleanly and Ctrl+Click does not latch stepPointerActive', async () => {
    vi.spyOn(globalThis, 'fetch').mockResolvedValue(
      json({ card_id: CARD_A, notices: [makeNotice(NOTICE_APPROVED, 'approved')] }),
    )
    const activeWin = trackWindowListeners(['contextmenu', 'touchcancel'])

    render(<CardNoticeActions cardId={CARD_A} seat={SEAT_A} />)
    const withdrawSection = await screen.findByRole('region', { name: 'Withdraw approved notice' })
    fireEvent.change(within(withdrawSection).getByRole('textbox'), {
      target: { value: 'Confirmstep contextmenu and ctrlKey guard' },
    })
    const holdBtn = within(withdrawSection).getByRole('button', { name: /Hold to withdraw notice/i })

    // 1. macOS Ctrl+Click (button: 0, ctrlKey: true) on Confirm must NOT latch stepPointerActive/stepInteracting
    fireEvent.click(holdBtn)
    const confirmBtn = within(withdrawSection).getByRole('button', { name: /Confirm: withdraw notice/i })
    const step = confirmBtn.closest('.confirmstep') as HTMLElement
    act(() => {
      confirmBtn.dispatchEvent(
        makePointerEvent('pointerdown', { button: 0, pointerId: 1, pointerType: 'mouse', ctrlKey: true }),
      )
      fireEvent.mouseDown(confirmBtn, { button: 0, ctrlKey: true })
      fireEvent.blur(step, { relatedTarget: null })
    })
    expect(
      within(withdrawSection).queryByRole('button', { name: /Confirm: withdraw notice/i }),
    ).toBeNull()
    expect(activeWin.size).toBe(0)

    // 2. Capture-phase window contextmenu (even non-bubbling) dismisses confirmstep with 0 leaked listeners
    fireEvent.click(holdBtn)
    const confirmBtn2 = within(withdrawSection).getByRole('button', { name: /Confirm: withdraw notice/i })
    act(() => {
      confirmBtn2.dispatchEvent(new MouseEvent('contextmenu', { bubbles: false, cancelable: true }))
    })
    expect(
      within(withdrawSection).queryByRole('button', { name: /Confirm: withdraw notice/i }),
    ).toBeNull()
    expect(activeWin.size).toBe(0)
  })

  it('[3834 R1 F1 parity] Hold trigger rejects secondary pointers (isPrimary=false with pointerId or pointerType) while accepting jsdom default synthetic pointerDown', async () => {
    vi.useFakeTimers()
    let postCount = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (url.endsWith('/notices')) return json({ card_id: CARD_A, notices: [makeNotice(NOTICE_APPROVED, 'approved')] })
      if (url.endsWith(`/notices/${NOTICE_APPROVED}/withdraw`) && init?.method === 'POST') {
        postCount += 1
        return json({ detail: 'reason rejected' }, 422)
      }
      return json({ detail: 'unexpected' }, 500)
    })

    render(<CardNoticeActions cardId={CARD_A} seat={SEAT_A} />)
    await act(async () => {
      await Promise.resolve()
      await Promise.resolve()
      await Promise.resolve()
    })

    const withdrawSection = screen.getByRole('region', { name: 'Withdraw approved notice' })
    fireEvent.change(within(withdrawSection).getByRole('textbox'), {
      target: { value: 'Secondary pointer guard' },
    })
    const holdBtn = within(withdrawSection).getByRole('button', { name: /Hold to withdraw notice/i })

    // 1. Secondary pointer with pointerId=2 and empty pointerType (untyped secondary pointer) must NOT start hold
    const untypedSecondary = new MouseEvent('pointerdown', { bubbles: true, cancelable: true, button: 0 })
    Object.defineProperty(untypedSecondary, 'pointerId', { value: 2 })
    Object.defineProperty(untypedSecondary, 'pointerType', { value: '' })
    Object.defineProperty(untypedSecondary, 'isPrimary', { value: false })
    act(() => { holdBtn.dispatchEvent(untypedSecondary) })
    await act(async () => {
      vi.advanceTimersByTime(HOLD_MS)
      await Promise.resolve()
    })
    expect(postCount).toBe(0)

    // 2. Secondary touch pointer (pointerType='touch', isPrimary=false) must NOT start hold
    act(() => {
      holdBtn.dispatchEvent(
        makePointerEvent('pointerdown', { pointerId: 0, pointerType: 'touch', isPrimary: false }),
      )
    })
    await act(async () => {
      vi.advanceTimersByTime(HOLD_MS)
      await Promise.resolve()
    })
    expect(postCount).toBe(0)

    // 3. Positive control: jsdom bare synthetic default (isTrusted=false, pointerType='', pointerId=0, isPrimary=false) commits
    const jsdomDefault = new MouseEvent('pointerdown', { bubbles: true, cancelable: true, button: 0 })
    Object.defineProperty(jsdomDefault, 'pointerId', { value: 0 })
    Object.defineProperty(jsdomDefault, 'pointerType', { value: '' })
    Object.defineProperty(jsdomDefault, 'isPrimary', { value: false })
    act(() => { holdBtn.dispatchEvent(jsdomDefault) })
    await act(async () => {
      vi.advanceTimersByTime(HOLD_MS)
      await Promise.resolve()
      await Promise.resolve()
    })
    expect(postCount).toBe(1)
  })

  it('[R1-F1 + drag + layout-shift] aborts hold on outside pointerup, pointercancel, drag-off, or layout shift while ignoring foreign pointerId', async () => {
    vi.useFakeTimers()
    let postCount = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (url.endsWith('/notices')) return json({ card_id: CARD_A, notices: [makeNotice(NOTICE_APPROVED, 'approved')] })
      if (url.endsWith(`/notices/${NOTICE_APPROVED}/withdraw`) && init?.method === 'POST') {
        postCount += 1
        return json({ detail: 'reason rejected' }, 422)
      }
      return json({ detail: 'unexpected' }, 500)
    })

    render(<CardNoticeActions cardId={CARD_A} seat={SEAT_A} />)
    await act(async () => {
      await Promise.resolve()
      await Promise.resolve()
      await Promise.resolve()
    })

    const withdrawSection = screen.getByRole('region', { name: 'Withdraw approved notice' })
    fireEvent.change(within(withdrawSection).getByRole('textbox'), {
      target: { value: 'Geometry and multi-touch hold guard' },
    })
    const holdBtn = within(withdrawSection).getByRole('button', { name: /Hold to withdraw notice/i })
    let rectTop = 100
    vi.spyOn(holdBtn, 'getBoundingClientRect').mockImplementation(() => ({
      left: 100, top: rectTop, right: 260, bottom: rectTop + 44, width: 160, height: 44, x: 100, y: rectTop,
      toJSON: () => ({}),
    } as DOMRect))

    // Foreign pointerId releasing on body does NOT cancel primary hold
    act(() => {
      holdBtn.dispatchEvent(makePointerEvent('pointerdown', { pointerId: 1, pointerType: 'touch', clientX: 150, clientY: 120 }))
    })
    await act(async () => { vi.advanceTimersByTime(150) })
    act(() => {
      document.body.dispatchEvent(makePointerEvent('pointerup', { pointerId: 99, pointerType: 'touch', isPrimary: false, clientX: 10, clientY: 10 }))
    })
    await act(async () => {
      vi.advanceTimersByTime(HOLD_MS)
      await Promise.resolve()
      await Promise.resolve()
    })
    expect(postCount).toBe(1)
    act(() => {
      holdBtn.dispatchEvent(makePointerEvent('pointerup', { pointerId: 1, pointerType: 'touch', clientX: 150, clientY: 120 }))
    })
    await act(async () => { vi.advanceTimersByTime(500) })

    // Outside pointerup within 12px touch fuzz cancels hold
    act(() => {
      holdBtn.dispatchEvent(makePointerEvent('pointerdown', { pointerId: 2, pointerType: 'touch', clientX: 150, clientY: 120 }))
    })
    await act(async () => { vi.advanceTimersByTime(150) })
    act(() => {
      window.dispatchEvent(makePointerEvent('pointermove', { pointerId: 2, pointerType: 'touch', clientX: 150, clientY: 94 }))
      document.body.dispatchEvent(makePointerEvent('pointerup', { pointerId: 2, pointerType: 'touch', clientX: 150, clientY: 94 }))
    })
    await act(async () => { vi.advanceTimersByTime(HOLD_MS) })
    expect(postCount).toBe(1)

    // Drag outside touch fuzz cancels hold
    act(() => {
      holdBtn.dispatchEvent(makePointerEvent('pointerdown', { pointerId: 3, pointerType: 'touch', clientX: 150, clientY: 120 }))
    })
    await act(async () => { vi.advanceTimersByTime(150) })
    act(() => {
      window.dispatchEvent(makePointerEvent('pointermove', { pointerId: 3, pointerType: 'touch', clientX: 400, clientY: 400 }))
    })
    await act(async () => { vi.advanceTimersByTime(HOLD_MS) })
    expect(postCount).toBe(1)
    act(() => {
      document.body.dispatchEvent(makePointerEvent('pointerup', { pointerId: 3, pointerType: 'touch' }))
    })

    // Layout shift > 4px cancels hold at commit
    act(() => {
      holdBtn.dispatchEvent(makePointerEvent('pointerdown', { pointerId: 4, pointerType: 'touch', clientX: 150, clientY: 120 }))
    })
    rectTop = 140
    await act(async () => { vi.advanceTimersByTime(HOLD_MS) })
    expect(postCount).toBe(1)
    act(() => {
      document.body.dispatchEvent(makePointerEvent('pointerup', { pointerId: 4, pointerType: 'touch' }))
    })

    // pointercancel on document.body cancels hold
    act(() => {
      holdBtn.dispatchEvent(makePointerEvent('pointerdown', { pointerId: 5, pointerType: 'touch', clientX: 150, clientY: 160 }))
    })
    await act(async () => { vi.advanceTimersByTime(200) })
    act(() => {
      document.body.dispatchEvent(makePointerEvent('pointercancel', { button: -1, pointerId: 5, pointerType: 'touch' }))
    })
    await act(async () => { vi.advanceTimersByTime(HOLD_MS) })
    expect(postCount).toBe(1)
  })

  it('[R2-F2 + R1-F5b] Option+Space cancels Space hold while stray pointercancel/touchcancel does not', async () => {
    vi.useFakeTimers()
    let postCount = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (url.endsWith('/notices')) return json({ card_id: CARD_A, notices: [makeNotice(NOTICE_APPROVED, 'approved')] })
      if (url.endsWith(`/notices/${NOTICE_APPROVED}/withdraw`) && init?.method === 'POST') {
        postCount += 1
        return json({ detail: 'reason rejected' }, 422)
      }
      return json({ detail: 'unexpected' }, 500)
    })

    render(<CardNoticeActions cardId={CARD_A} seat={SEAT_A} />)
    await act(async () => {
      await Promise.resolve()
      await Promise.resolve()
      await Promise.resolve()
    })

    const withdrawSection = screen.getByRole('region', { name: 'Withdraw approved notice' })
    fireEvent.change(within(withdrawSection).getByRole('textbox'), {
      target: { value: 'Keyboard Space hold invariants' },
    })
    const holdBtn = within(withdrawSection).getByRole('button', { name: /Hold to withdraw notice/i })
    holdBtn.focus()

    // Stray pointerCancel and touchCancel during Space hold are ignored
    fireEvent.keyDown(holdBtn, { key: ' ', code: 'Space', repeat: false })
    await act(async () => { vi.advanceTimersByTime(300) })
    fireEvent.pointerCancel(holdBtn, { button: -1, pointerId: 99 })
    fireEvent.touchCancel(holdBtn)
    await act(async () => {
      vi.advanceTimersByTime(HOLD_MS)
      await Promise.resolve()
      await Promise.resolve()
    })
    expect(postCount).toBe(1)
    act(() => {
      holdBtn.dispatchEvent(new KeyboardEvent('keyup', { key: ' ', code: 'Space', bubbles: true, cancelable: true }))
    })

    // macOS Option+Space release (key='\u00a0', code='Space', altKey=true) cancels Space hold
    act(() => {
      holdBtn.dispatchEvent(new KeyboardEvent('keydown', { key: ' ', code: 'Space', bubbles: true, cancelable: true }))
    })
    await act(async () => { vi.advanceTimersByTime(200) })
    const modKeyUp = new KeyboardEvent('keyup', {
      key: '\u00a0', code: 'Space', altKey: true, bubbles: true, cancelable: true,
    })
    act(() => { holdBtn.dispatchEvent(modKeyUp) })
    await act(async () => { vi.advanceTimersByTime(HOLD_MS) })
    expect(postCount).toBe(1)
    expect(modKeyUp.defaultPrevented).toBe(true)
  })

  it('[R2-F3 + R2-F4 + R1-F2 + R1-F5a] enforces touchcancel cleanup in watchPostCommitPointer, hidden-tab guards, same-turn dismiss race, modifier guards, and mid-hold draftKey mutation', async () => {
    vi.useFakeTimers()
    let postCount = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (url.endsWith('/notices')) return json({ card_id: CARD_A, notices: [makeNotice(NOTICE_APPROVED, 'approved')] })
      if (url.endsWith(`/notices/${NOTICE_APPROVED}/withdraw`) && init?.method === 'POST') {
        postCount += 1
        return json({ detail: 'reason rejected' }, 422)
      }
      return json({ detail: 'unexpected' }, 500)
    })

    const activeWin = trackWindowListeners(['pointerup', 'pointercancel'])
    let externalSet!: (v: string) => void
    function ExternalMutator() {
      const [, setReason] = useDraft(`cna:withdraw:${NOTICE_APPROVED}`)
      externalSet = setReason
      return null
    }
    function Host() {
      const store = useSeatMemory(SEAT_A.handle)
      return (
        <Drafts.Provider value={store}>
          <ExternalMutator />
          <CardNoticeActions cardId={CARD_A} seat={SEAT_A} />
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

    // R2-F3: scroll-abort + window touchcancel leaks 0 listeners and unlocks next click
    act(() => {
      holdBtn.dispatchEvent(makePointerEvent('pointerdown', { button: 0, pointerId: 1, pointerType: 'touch' }))
    })
    await act(async () => { vi.advanceTimersByTime(200) })
    act(() => { window.dispatchEvent(new Event('scroll')) })
    expect(activeWin.size).toBe(2)
    act(() => { document.body.dispatchEvent(new Event('touchcancel', { bubbles: true })) })
    expect(activeWin.size).toBe(0)

    // R2-F4: hidden tab blocks openStep via click and Enter
    Object.defineProperty(document, 'hidden', { value: true, configurable: true })
    Object.defineProperty(document, 'visibilityState', { value: 'hidden', configurable: true })
    fireEvent.click(holdBtn)
    fireEvent.keyDown(holdBtn, { key: 'Enter' })
    expect(within(withdrawSection).queryByRole('button', { name: /Confirm: withdraw notice/i })).toBeNull()
    Object.defineProperty(document, 'hidden', { value: false, configurable: true })
    Object.defineProperty(document, 'visibilityState', { value: 'visible', configurable: true })

    // R1-F2a & R1-F2b: same-turn Escape/blur dismiss + hidden/modified Confirm clicks blocked
    fireEvent.click(holdBtn)
    const confirmAfterEsc = within(withdrawSection).getByRole('button', { name: /Confirm: withdraw notice/i })
    await act(async () => {
      window.dispatchEvent(new KeyboardEvent('keydown', { key: 'Escape', bubbles: true, cancelable: true }))
      confirmAfterEsc.click()
      await Promise.resolve()
    })
    expect(postCount).toBe(0)

    fireEvent.click(holdBtn)
    const confirmBtn = within(withdrawSection).getByRole('button', { name: /Confirm: withdraw notice/i })
    Object.defineProperty(document, 'hidden', { value: true, configurable: true })
    Object.defineProperty(document, 'visibilityState', { value: 'hidden', configurable: true })
    fireEvent.click(confirmBtn)
    Object.defineProperty(document, 'hidden', { value: false, configurable: true })
    Object.defineProperty(document, 'visibilityState', { value: 'visible', configurable: true })
    fireEvent.click(confirmBtn, { ctrlKey: true })
    fireEvent.click(confirmBtn, { metaKey: true })
    fireEvent.click(confirmBtn, { shiftKey: true })
    fireEvent.click(confirmBtn, { altKey: true })
    await act(async () => { await Promise.resolve() })
    expect(postCount).toBe(0)
    fireEvent.click(within(withdrawSection).getByRole('button', { name: /Cancel/i }))

    // R1-F5a: mid-hold external draftKey mutation cancels hold and suppresses release click
    act(() => {
      holdBtn.dispatchEvent(makePointerEvent('pointerdown', { button: 0, pointerId: 1, pointerType: 'touch' }))
    })
    await act(async () => { vi.advanceTimersByTime(400) })
    act(() => { externalSet('Mutated draft B') })
    await act(async () => { vi.advanceTimersByTime(100) })
    act(() => {
      holdBtn.dispatchEvent(makePointerEvent('pointerup', { button: 0, pointerId: 1, pointerType: 'touch' }))
    })
    fireEvent.click(holdBtn)
    expect(within(withdrawSection).queryByRole('button', { name: /Confirm: withdraw notice/i })).toBeNull()

    // Positive control: a fresh deliberate short tap afterward opens .confirmstep cleanly
    act(() => {
      holdBtn.dispatchEvent(makePointerEvent('pointerdown', { button: 0, pointerId: 2, pointerType: 'touch' }))
    })
    await act(async () => { vi.advanceTimersByTime(40) })
    act(() => {
      holdBtn.dispatchEvent(makePointerEvent('pointerup', { button: 0, pointerId: 2, pointerType: 'touch' }))
    })
    fireEvent.click(holdBtn)
    expect(within(withdrawSection).queryByRole('button', { name: /Confirm: withdraw notice/i })).not.toBeNull()
  })

  it('[R2 hardening D1] off-button contextmenu clears listeners immediately while prevented on-button contextmenu tracks finger lift cleanly without leaking', async () => {
    vi.useFakeTimers()
    let postCount = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (url.endsWith('/notices')) return json({ card_id: CARD_A, notices: [makeNotice(NOTICE_APPROVED, 'approved')] })
      if (url.endsWith(`/notices/${NOTICE_APPROVED}/withdraw`) && init?.method === 'POST') {
        postCount += 1
        return json({ detail: 'reason rejected' }, 422)
      }
      return json({ detail: 'unexpected' }, 500)
    })

    const activeWin = trackWindowListeners([
      'pointerup', 'pointercancel', 'touchcancel', 'contextmenu', 'blur', 'pagehide',
    ])
    render(<CardNoticeActions cardId={CARD_A} seat={SEAT_A} />)
    await act(async () => {
      await Promise.resolve()
      await Promise.resolve()
      await Promise.resolve()
    })

    const sec = screen.getByRole('region', { name: 'Withdraw approved notice' })
    fireEvent.change(within(sec).getByRole('textbox'), {
      target: { value: 'Contextmenu release without pointerup' },
    })
    const holdBtn = within(sec).getByRole('button', { name: /Hold to withdraw notice/i })

    // 1. Off-button contextmenu during active pointer hold (NO synthetic pointerup)
    act(() => {
      holdBtn.dispatchEvent(makePointerEvent('pointerdown', { pointerId: 1, pointerType: 'touch' }))
    })
    await act(async () => { vi.advanceTimersByTime(300) })
    act(() => {
      document.body.dispatchEvent(new MouseEvent('contextmenu', { bubbles: true, cancelable: true }))
    })
    expect(activeWin.size).toBe(0)
    await act(async () => {
      vi.advanceTimersByTime(HOLD_MS)
      await Promise.resolve()
    })
    expect(postCount).toBe(0)

    // Immediate bare click opens .confirmstep without needing a prior pointerup
    fireEvent.click(holdBtn)
    expect(within(sec).queryByRole('button', { name: /Confirm: withdraw notice/i })).not.toBeNull()
    fireEvent.click(within(sec).getByRole('button', { name: /Cancel/i }))
    expect(activeWin.size).toBe(0)

    // 2. Prevented on-button contextmenu during active touch hold (PR 3847 R2 physics):
    //    OS menu is prevented so finger remains down -> the hold goes on; a lift
    //    before HOLD_MS clears every window listener, swallows trailing touch click,
    //    and allows subsequent intentional click to open .confirmstep cleanly.
    const onBtnCtx = new MouseEvent('contextmenu', { bubbles: true, cancelable: true })
    act(() => {
      holdBtn.dispatchEvent(makePointerEvent('pointerdown', { pointerId: 2, pointerType: 'touch' }))
    })
    await act(async () => { vi.advanceTimersByTime(300) })
    act(() => {
      holdBtn.dispatchEvent(onBtnCtx)
    })
    expect(onBtnCtx.defaultPrevented).toBe(true)
    await act(async () => {
      vi.advanceTimersByTime(400)
      await Promise.resolve()
    })

    // Lifting the finger clears all window listeners and suppresses the single trailing touch click
    act(() => {
      holdBtn.dispatchEvent(makePointerEvent('pointerup', { pointerId: 2, pointerType: 'touch' }))
    })
    expect(activeWin.size).toBe(0)
    fireEvent.click(holdBtn)
    expect(within(sec).queryByRole('button', { name: /Confirm: withdraw notice/i })).toBeNull()
    await act(async () => {
      vi.advanceTimersByTime(HOLD_MS)
      await Promise.resolve()
    })
    expect(postCount).toBe(0)

    // Subsequent intentional bare click opens .confirmstep cleanly
    fireEvent.click(holdBtn)
    expect(within(sec).queryByRole('button', { name: /Confirm: withdraw notice/i })).not.toBeNull()
    fireEvent.click(within(sec).getByRole('button', { name: /Cancel/i }))
    expect(activeWin.size).toBe(0)
  })

  it('[R2 hardening D2] SEAT_A -> null -> resolve(200) -> SEAT_A clears sealed drafts in SeatMemoryScope for both acts while Session 2 receives zero stale banners or refusals (issue 534)', async () => {
    const withdrawDef = deferred<Response>()
    const withdrawRefusedDef = deferred<Response>()
    const instDef = deferred<Response>()
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (url.endsWith('/notices')) {
        return json({
          card_id: CARD_A,
          notices: [
            makeNotice(NOTICE_APPROVED, 'approved'),
            makeNotice(NOTICE_APPROVED_2, 'approved'),
            makeNotice(NOTICE_DRAFT, 'draft'),
          ],
        })
      }
      if (url.endsWith(`/notices/${NOTICE_APPROVED}/withdraw`) && init?.method === 'POST') {
        return withdrawDef.promise
      }
      if (url.endsWith(`/notices/${NOTICE_APPROVED_2}/withdraw`) && init?.method === 'POST') {
        return withdrawRefusedDef.promise
      }
      if (url.endsWith(`/notices/${NOTICE_DRAFT}/instruction`) && init?.method === 'POST') {
        return instDef.promise
      }
      return json({ detail: 'unexpected' }, 500)
    })

    const { rerender, container } = render(
      <SeatMemoryScope>
        <RouteHost mounted seat={SEAT_A} />
      </SeatMemoryScope>,
    )

    const withdrawSec1 = await screen.findByRole('region', { name: 'Withdraw approved notice' })
    const artApproved1 = withdrawSec1.querySelector(`[data-notice-id="${NOTICE_APPROVED}"]`) as HTMLElement
    const artApproved2 = withdrawSec1.querySelector(`[data-notice-id="${NOTICE_APPROVED_2}"]`) as HTMLElement
    const instSec1 = screen.getByRole('region', { name: 'Draft instruction line' })
    const artDraft1 = instSec1.querySelector(`[data-notice-id="${NOTICE_DRAFT}"]`) as HTMLElement

    fireEvent.change(within(artApproved1).getByRole('textbox'), {
      target: { value: 'Sealed withdrawal reason before sign-out' },
    })
    fireEvent.change(within(artApproved2).getByRole('textbox'), {
      target: { value: 'Unsent refused withdrawal reason' },
    })
    fireEvent.change(within(artDraft1).getByRole('textbox'), {
      target: { value: 'Sealed instruction line before sign-out' },
    })

    fireEvent.click(within(artApproved1).getByRole('button', { name: /Hold to withdraw notice/i }))
    fireEvent.click(within(artApproved1).getByRole('button', { name: /Confirm: withdraw notice/i }))
    fireEvent.click(within(artApproved2).getByRole('button', { name: /Hold to withdraw notice/i }))
    fireEvent.click(within(artApproved2).getByRole('button', { name: /Confirm: withdraw notice/i }))
    fireEvent.click(within(artDraft1).getByRole('button', { name: /Hold to save instruction/i }))
    fireEvent.click(within(artDraft1).getByRole('button', { name: /Confirm: save instruction/i }))

    // Sign out before any POST settles
    rerender(<SeatMemoryScope><RouteHost mounted seat={null} /></SeatMemoryScope>)
    expect(screen.getByText(/Asking is free; acting signs your name/i)).toBeTruthy()

    // Settle while signed out: 200 OK on NOTICE_APPROVED and NOTICE_DRAFT, 422 on NOTICE_APPROVED_2
    await act(async () => {
      withdrawDef.resolve(json({ notice_id: NOTICE_APPROVED, state: 'withdrawn', held_rows_withdrawn: 0 }, 200))
      withdrawRefusedDef.resolve(json({ detail: 'stale pre-signout refusal' }, 422))
      instDef.resolve(json({ notice_id: NOTICE_DRAFT, instruction: 'Sealed instruction line before sign-out', typed_by: 'ops-coordinator' }, 200))
      await Promise.resolve()
      await Promise.resolve()
      await Promise.resolve()
    })

    // Re-sign in as SEAT_A (Session 2)
    rerender(<SeatMemoryScope><RouteHost mounted seat={SEAT_A} /></SeatMemoryScope>)
    const withdrawSec2 = await screen.findByRole('region', { name: 'Withdraw approved notice' })
    const artApproved1After = withdrawSec2.querySelector(`[data-notice-id="${NOTICE_APPROVED}"]`) as HTMLElement
    const artApproved2After = withdrawSec2.querySelector(`[data-notice-id="${NOTICE_APPROVED_2}"]`) as HTMLElement
    const instSec2 = screen.getByRole('region', { name: 'Draft instruction line' })
    const artDraft1After = instSec2.querySelector(`[data-notice-id="${NOTICE_DRAFT}"]`) as HTMLElement

    // Accepted acts cleared their sealed drafts and remain disarmed
    expect((within(artApproved1After).getByRole('textbox') as HTMLInputElement).value).toBe('')
    expect((within(artApproved1After).getByRole('button', { name: /Hold to withdraw notice/i }) as HTMLButtonElement).disabled).toBe(true)
    expect((within(artDraft1After).getByRole('textbox') as HTMLInputElement).value).toBe('')
    expect((within(artDraft1After).getByRole('button', { name: /Hold to save instruction/i }) as HTMLButtonElement).disabled).toBe(true)

    // Positive control: refused act (422) preserves unsent draft words across sign-out
    expect((within(artApproved2After).getByRole('textbox') as HTMLInputElement).value).toBe('Unsent refused withdrawal reason')

    // Session 2 DOM receives zero stale banners or refusals
    expect(screen.queryByRole('status')).toBeNull()
    expect(container.querySelectorAll('.escrefused, .refused')).toHaveLength(0)
    expect(screen.queryByText(/stale pre-signout refusal/i)).toBeNull()
    expect(screen.queryByText(new RegExp(`Notice withdrawn \\(${NOTICE_APPROVED}\\)`, 'i'))).toBeNull()
    expect(screen.queryByText(new RegExp(`Instruction line saved for ${NOTICE_DRAFT}`, 'i'))).toBeNull()
  })

  it('[R2 hardening D3] Confirm button rejects modified and repeated Enter/Space keyboard chords while allowing unmodified non-repeat activation', async () => {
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

    render(<CardNoticeActions cardId={CARD_A} seat={SEAT_A} />)
    const sec = await screen.findByRole('region', { name: 'Withdraw approved notice' })
    fireEvent.change(within(sec).getByRole('textbox'), {
      target: { value: 'Confirm keyboard chord guard' },
    })
    fireEvent.click(within(sec).getByRole('button', { name: /Hold to withdraw notice/i }))
    const confirmBtn = within(sec).getByRole('button', { name: /Confirm: withdraw notice/i })

    // Modified Enter/Space keydown and keyup are prevented without committing
    const shiftEnterDown = new KeyboardEvent('keydown', { key: 'Enter', shiftKey: true, bubbles: true, cancelable: true })
    const shiftEnterUp = new KeyboardEvent('keyup', { key: 'Enter', shiftKey: true, bubbles: true, cancelable: true })
    const ctrlSpaceDown = new KeyboardEvent('keydown', { key: ' ', code: 'Space', ctrlKey: true, bubbles: true, cancelable: true })
    const ctrlSpaceUp = new KeyboardEvent('keyup', { key: ' ', code: 'Space', ctrlKey: true, bubbles: true, cancelable: true })
    const altSpaceDown = new KeyboardEvent('keydown', { key: '\u00a0', code: 'Space', altKey: true, bubbles: true, cancelable: true })
    const altSpaceUp = new KeyboardEvent('keyup', { key: '\u00a0', code: 'Space', altKey: true, bubbles: true, cancelable: true })
    const metaEnterDown = new KeyboardEvent('keydown', { key: 'Enter', metaKey: true, bubbles: true, cancelable: true })
    const metaEnterUp = new KeyboardEvent('keyup', { key: 'Enter', metaKey: true, bubbles: true, cancelable: true })

    // Repeated Enter/Space keydown are prevented without committing
    const repeatEnterDown = new KeyboardEvent('keydown', { key: 'Enter', repeat: true, bubbles: true, cancelable: true })
    const repeatSpaceDown = new KeyboardEvent('keydown', { key: ' ', code: 'Space', repeat: true, bubbles: true, cancelable: true })

    act(() => {
      confirmBtn.dispatchEvent(shiftEnterDown)
      confirmBtn.dispatchEvent(shiftEnterUp)
      confirmBtn.dispatchEvent(ctrlSpaceDown)
      confirmBtn.dispatchEvent(ctrlSpaceUp)
      confirmBtn.dispatchEvent(altSpaceDown)
      confirmBtn.dispatchEvent(altSpaceUp)
      confirmBtn.dispatchEvent(metaEnterDown)
      confirmBtn.dispatchEvent(metaEnterUp)
      confirmBtn.dispatchEvent(repeatEnterDown)
      confirmBtn.dispatchEvent(repeatSpaceDown)
    })

    expect(shiftEnterDown.defaultPrevented).toBe(true)
    expect(shiftEnterUp.defaultPrevented).toBe(true)
    expect(ctrlSpaceDown.defaultPrevented).toBe(true)
    expect(ctrlSpaceUp.defaultPrevented).toBe(true)
    expect(altSpaceDown.defaultPrevented).toBe(true)
    expect(altSpaceUp.defaultPrevented).toBe(true)
    expect(metaEnterDown.defaultPrevented).toBe(true)
    expect(metaEnterUp.defaultPrevented).toBe(true)
    expect(repeatEnterDown.defaultPrevented).toBe(true)
    expect(repeatSpaceDown.defaultPrevented).toBe(true)
    expect(postCount).toBe(0)

    // Positive control 1: unmodified non-repeat Enter activates Confirm once (preventing native duplicate click)
    const plainEnterDown = new KeyboardEvent('keydown', { key: 'Enter', repeat: false, bubbles: true, cancelable: true })
    await act(async () => {
      confirmBtn.dispatchEvent(plainEnterDown)
      await Promise.resolve()
      await Promise.resolve()
    })
    expect(plainEnterDown.defaultPrevented).toBe(true)
    await waitFor(() => expect(postCount).toBe(1))
    await waitFor(() => {
      expect(within(sec).queryByRole('button', { name: /Confirm: withdraw notice/i })).toBeNull()
    })

    // Positive control 2: unmodified non-repeat Space keydown+keyup activates Confirm once
    fireEvent.click(within(sec).getByRole('button', { name: /Hold to withdraw notice/i }))
    const confirmBtn2 = within(sec).getByRole('button', { name: /Confirm: withdraw notice/i })
    const plainSpaceDown = new KeyboardEvent('keydown', { key: ' ', code: 'Space', repeat: false, bubbles: true, cancelable: true })
    const plainSpaceUp = new KeyboardEvent('keyup', { key: ' ', code: 'Space', bubbles: true, cancelable: true })
    await act(async () => {
      confirmBtn2.dispatchEvent(plainSpaceDown)
      confirmBtn2.dispatchEvent(plainSpaceUp)
      await Promise.resolve()
      await Promise.resolve()
    })
    expect(plainSpaceDown.defaultPrevented).toBe(true)
    expect(plainSpaceUp.defaultPrevented).toBe(true)
    await waitFor(() => expect(postCount).toBe(2))
  })

  it('[R3 pre-attack F1a] SEAT_A 900ms touch hold -> .actrow pointerup -> switch to SEAT_B suppresses delayed compat click within 450ms, while >450ms and off-button release open confirmstep', async () => {
    vi.useFakeTimers()
    let postDef = deferred<Response>()
    let postCount = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (url.endsWith('/notices')) return json({ card_id: CARD_A, notices: [makeNotice(NOTICE_DRAFT, 'draft', 'Hold at south gate')] })
      if (url.endsWith(`/notices/${NOTICE_DRAFT}/instruction`) && init?.method === 'POST') {
        postCount += 1
        return postDef.promise
      }
      return json({ detail: 'unexpected' }, 500)
    })

    const { rerender } = render(
      <SeatMemoryScope>
        <RouteHost mounted seat={SEAT_A} />
      </SeatMemoryScope>,
    )
    await act(async () => { await Promise.resolve(); await Promise.resolve(); await Promise.resolve() })

    const instSecA = screen.getByRole('region', { name: 'Draft instruction line' })
    const clearBtnA = within(instSecA).getByRole('button', { name: /Hold to clear instruction/i }) as HTMLButtonElement
    const actrowA = clearBtnA.closest('.actrow') as HTMLElement
    vi.spyOn(clearBtnA, 'getBoundingClientRect').mockReturnValue({
      left: 100, top: 100, right: 260, bottom: 144, width: 160, height: 44, x: 100, y: 100,
      toJSON: () => ({}),
    } as DOMRect)

    // 1. SEAT_A 900ms touch hold commits -> disabled -> pointerup on .actrow at (150, 120)
    act(() => {
      clearBtnA.dispatchEvent(makePointerEvent('pointerdown', { pointerId: 1, pointerType: 'touch', clientX: 150, clientY: 120 }))
    })
    await act(async () => { vi.advanceTimersByTime(HOLD_MS); await Promise.resolve() })
    expect(postCount).toBe(1)
    expect(clearBtnA.disabled).toBe(true)
    act(() => {
      actrowA.dispatchEvent(makePointerEvent('pointerup', { pointerId: 1, pointerType: 'touch', clientX: 150, clientY: 120 }))
    })

    // 2. Switch to SEAT_B and let SEAT_B /notices settle fast
    rerender(
      <SeatMemoryScope>
        <RouteHost mounted seat={SEAT_B} />
      </SeatMemoryScope>,
    )
    await act(async () => { await Promise.resolve(); await Promise.resolve(); await Promise.resolve() })

    const instSecB = screen.getByRole('region', { name: 'Draft instruction line' })
    const clearBtnB = within(instSecB).getByRole('button', { name: /Hold to clear instruction/i }) as HTMLButtonElement

    // 3. Delayed touch compat click (+50ms <= 450ms) MUST NOT open .confirmstep on SEAT_B
    await act(async () => { vi.advanceTimersByTime(50) })
    fireEvent.click(clearBtnB)
    expect(within(instSecB).queryByRole('button', { name: /Confirm: clear instruction/i })).toBeNull()

    // 4. Positive control: fresh intentional click after >450ms opens .confirmstep
    await act(async () => { vi.advanceTimersByTime(500) })
    fireEvent.click(clearBtnB)
    expect(within(instSecB).queryByRole('button', { name: /Confirm: clear instruction/i })).not.toBeNull()
    fireEvent.click(within(instSecB).getByRole('button', { name: /Cancel/i }))

    // 5. Positive control: off-button release at (10, 10) before seat switch clears suppression immediately
    const firstPostDef = postDef
    await act(async () => {
      firstPostDef.resolve(json({ detail: 'refused' }, 422))
      await Promise.resolve(); await Promise.resolve(); await Promise.resolve()
    })
    postDef = deferred<Response>()
    vi.spyOn(clearBtnB, 'getBoundingClientRect').mockReturnValue({
      left: 100, top: 100, right: 260, bottom: 144, width: 160, height: 44, x: 100, y: 100,
      toJSON: () => ({}),
    } as DOMRect)
    act(() => {
      clearBtnB.dispatchEvent(makePointerEvent('pointerdown', { pointerId: 2, pointerType: 'touch', clientX: 150, clientY: 120 }))
    })
    await act(async () => { vi.advanceTimersByTime(HOLD_MS); await Promise.resolve() })
    expect(postCount).toBe(2)
    act(() => {
      document.body.dispatchEvent(makePointerEvent('pointerup', { pointerId: 2, pointerType: 'touch', clientX: 10, clientY: 10 }))
    })
    rerender(
      <SeatMemoryScope>
        <RouteHost mounted seat={SEAT_A} />
      </SeatMemoryScope>,
    )
    await act(async () => { await Promise.resolve(); await Promise.resolve(); await Promise.resolve() })
    await act(async () => { vi.advanceTimersByTime(50) })
    const instSecA2 = screen.getByRole('region', { name: 'Draft instruction line' })
    const clearBtnA2 = within(instSecA2).getByRole('button', { name: /Hold to clear instruction/i }) as HTMLButtonElement
    expect(clearBtnA2.disabled).toBe(false)
    fireEvent.click(clearBtnA2)
    expect(within(instSecA2).queryByRole('button', { name: /Confirm: clear instruction/i })).not.toBeNull()
  })

  it('[R3 pre-attack F1b] same-seat fast 200 OK + fast GET /notices remount preserves 450ms compat click suppression, while >450ms click opens confirmstep', async () => {
    vi.useFakeTimers()
    let postDef = deferred<Response>()
    let postCount = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (url.endsWith('/notices')) return json({ card_id: CARD_A, notices: [makeNotice(NOTICE_DRAFT, 'draft', 'Initial note')] })
      if (url.endsWith(`/notices/${NOTICE_DRAFT}/instruction`) && init?.method === 'POST') {
        postCount += 1
        return postDef.promise
      }
      return json({ detail: 'unexpected' }, 500)
    })

    render(<CardNoticeActions cardId={CARD_A} seat={SEAT_A} />)
    await act(async () => { await Promise.resolve(); await Promise.resolve(); await Promise.resolve() })

    const instSec = screen.getByRole('region', { name: 'Draft instruction line' })
    const clearBtn = within(instSec).getByRole('button', { name: /Hold to clear instruction/i }) as HTMLButtonElement
    const actrow = clearBtn.closest('.actrow') as HTMLElement
    vi.spyOn(clearBtn, 'getBoundingClientRect').mockReturnValue({
      left: 100, top: 100, right: 260, bottom: 144, width: 160, height: 44, x: 100, y: 100,
      toJSON: () => ({}),
    } as DOMRect)

    // 1. 900ms touch hold commits -> pointerup on .actrow at (150, 120) -> fast 200 OK + fast GET /notices remount
    act(() => {
      clearBtn.dispatchEvent(makePointerEvent('pointerdown', { pointerId: 1, pointerType: 'touch', clientX: 150, clientY: 120 }))
    })
    await act(async () => { vi.advanceTimersByTime(HOLD_MS); await Promise.resolve() })
    expect(postCount).toBe(1)
    act(() => {
      actrow.dispatchEvent(makePointerEvent('pointerup', { pointerId: 1, pointerType: 'touch', clientX: 150, clientY: 120 }))
    })
    await act(async () => {
      postDef.resolve(json({ notice_id: NOTICE_DRAFT, instruction: null, typed_by: 'ops-coordinator' }, 200))
      await Promise.resolve(); await Promise.resolve(); await Promise.resolve(); await Promise.resolve()
    })

    const instSecAfter = screen.getByRole('region', { name: 'Draft instruction line' })
    const clearBtnAfter = within(instSecAfter).getByRole('button', { name: /Hold to clear instruction/i }) as HTMLButtonElement
    expect(clearBtnAfter).not.toBe(clearBtn)

    // 2. Delayed compat click (+40ms <= 450ms) after remount MUST NOT open .confirmstep
    await act(async () => { vi.advanceTimersByTime(40) })
    fireEvent.click(clearBtnAfter)
    expect(within(instSecAfter).queryByRole('button', { name: /Confirm: clear instruction/i })).toBeNull()

    // 3. Positive control: fresh intentional click after >450ms opens .confirmstep
    await act(async () => { vi.advanceTimersByTime(500) })
    fireEvent.click(clearBtnAfter)
    expect(within(instSecAfter).queryByRole('button', { name: /Confirm: clear instruction/i })).not.toBeNull()
  })

  it('[R3 pre-attack F1c] fast 422 + draftKey mutation inside 450ms preserves compat click suppression, while >450ms click opens confirmstep', async () => {
    vi.useFakeTimers()
    const postDef = deferred<Response>()
    let postCount = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (url.endsWith('/notices')) return json({ card_id: CARD_A, notices: [makeNotice(NOTICE_DRAFT, 'draft', 'Initial note')] })
      if (url.endsWith(`/notices/${NOTICE_DRAFT}/instruction`) && init?.method === 'POST') {
        postCount += 1
        return postDef.promise
      }
      return json({ detail: 'unexpected' }, 500)
    })

    render(<CardNoticeActions cardId={CARD_A} seat={SEAT_A} />)
    await act(async () => { await Promise.resolve(); await Promise.resolve(); await Promise.resolve() })

    const instSec = screen.getByRole('region', { name: 'Draft instruction line' })
    const clearBtn = within(instSec).getByRole('button', { name: /Hold to clear instruction/i }) as HTMLButtonElement
    const actrow = clearBtn.closest('.actrow') as HTMLElement
    vi.spyOn(clearBtn, 'getBoundingClientRect').mockReturnValue({
      left: 100, top: 100, right: 260, bottom: 144, width: 160, height: 44, x: 100, y: 100,
      toJSON: () => ({}),
    } as DOMRect)

    // 1. 900ms touch hold commits -> pointerup on .actrow at (150, 120) -> fast 422
    act(() => {
      clearBtn.dispatchEvent(makePointerEvent('pointerdown', { pointerId: 1, pointerType: 'touch', clientX: 150, clientY: 120 }))
    })
    await act(async () => { vi.advanceTimersByTime(HOLD_MS); await Promise.resolve() })
    expect(postCount).toBe(1)
    act(() => {
      actrow.dispatchEvent(makePointerEvent('pointerup', { pointerId: 1, pointerType: 'touch', clientX: 150, clientY: 120 }))
    })
    await act(async () => {
      postDef.resolve(json({ detail: 'clearing rejected' }, 422))
      await Promise.resolve(); await Promise.resolve(); await Promise.resolve()
    })

    // 2. draftKey mutates inside 450ms via textbox change
    fireEvent.change(within(instSec).getByRole('textbox'), { target: { value: 'Edited after 422' } })

    // 3. Delayed compat click (+40ms <= 450ms) MUST NOT open .confirmstep
    await act(async () => { vi.advanceTimersByTime(40) })
    fireEvent.click(clearBtn)
    expect(within(instSec).queryByRole('button', { name: /Confirm: clear instruction/i })).toBeNull()

    // 4. Positive control: fresh intentional click after >450ms opens .confirmstep
    await act(async () => { vi.advanceTimersByTime(500) })
    fireEvent.click(clearBtn)
    expect(within(instSec).queryByRole('button', { name: /Confirm: clear instruction/i })).not.toBeNull()
  })

  it('[R3 pre-attack F2] stray touchcancel on document.body does not dismiss keyboard-opened confirmstep, while active touch cancel and contextmenu still dismiss', async () => {
    vi.spyOn(globalThis, 'fetch').mockResolvedValue(
      json({ card_id: CARD_A, notices: [makeNotice(NOTICE_APPROVED, 'approved')] }),
    )

    render(<CardNoticeActions cardId={CARD_A} seat={SEAT_A} />)
    const sec = await screen.findByRole('region', { name: 'Withdraw approved notice' })
    fireEvent.change(within(sec).getByRole('textbox'), { target: { value: 'Touchcancel isolation check' } })
    const holdBtn = within(sec).getByRole('button', { name: /Hold to withdraw notice/i })

    // 1. Open .confirmstep via keyboard Enter -> stray touchcancel on document.body MUST NOT dismiss it
    fireEvent.keyDown(holdBtn, { key: 'Enter' })
    expect(within(sec).queryByRole('button', { name: /Confirm: withdraw notice/i })).not.toBeNull()
    act(() => {
      document.body.dispatchEvent(new Event('touchcancel', { bubbles: true, cancelable: true }))
    })
    expect(within(sec).queryByRole('button', { name: /Confirm: withdraw notice/i })).not.toBeNull()

    // 2. contextmenu on document.body still dismisses keyboard-opened .confirmstep
    act(() => {
      document.body.dispatchEvent(new MouseEvent('contextmenu', { bubbles: true, cancelable: true }))
    })
    expect(within(sec).queryByRole('button', { name: /Confirm: withdraw notice/i })).toBeNull()

    // 3. Preserves [R3-F3]: pointerdown inside .confirmstep + Safari blur + touchcancel DOES dismiss it
    fireEvent.click(holdBtn)
    const confirmBtn = within(sec).getByRole('button', { name: /Confirm: withdraw notice/i })
    const step = confirmBtn.closest('.confirmstep') as HTMLElement
    act(() => {
      confirmBtn.dispatchEvent(makePointerEvent('pointerdown', { pointerId: 1, pointerType: 'touch' }))
      fireEvent.blur(step, { relatedTarget: null })
      document.body.dispatchEvent(new Event('touchcancel', { bubbles: true, cancelable: true }))
    })
    expect(within(sec).queryByRole('button', { name: /Confirm: withdraw notice/i })).toBeNull()
  })

  it('[R3 pre-attack F3] holdBtn prevents default on modified Enter/NumpadEnter/Space/Alt+Space/Spacebar chords without arming or opening, and Confirm guards NumpadEnter', async () => {
    vi.useFakeTimers()
    let postCount = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (url.endsWith('/notices')) return json({ card_id: CARD_A, notices: [makeNotice(NOTICE_APPROVED, 'approved')] })
      if (init?.method === 'POST') {
        postCount += 1
        return json({ detail: 'refused' }, 422)
      }
      return json({ detail: 'unexpected' }, 500)
    })

    render(<CardNoticeActions cardId={CARD_A} seat={SEAT_A} />)
    await act(async () => { await Promise.resolve(); await Promise.resolve(); await Promise.resolve() })

    const sec = screen.getByRole('region', { name: 'Withdraw approved notice' })
    fireEvent.change(within(sec).getByRole('textbox'), { target: { value: 'HoldBtn modified chord guard' } })
    const holdBtn = within(sec).getByRole('button', { name: /Hold to withdraw notice/i })

    const shiftEnterDown = new KeyboardEvent('keydown', { key: 'Enter', shiftKey: true, bubbles: true, cancelable: true })
    const shiftEnterUp = new KeyboardEvent('keyup', { key: 'Enter', shiftKey: true, bubbles: true, cancelable: true })
    const ctrlNumpadDown = new KeyboardEvent('keydown', { key: 'Enter', code: 'NumpadEnter', ctrlKey: true, bubbles: true, cancelable: true })
    const ctrlNumpadUp = new KeyboardEvent('keyup', { key: 'Enter', code: 'NumpadEnter', ctrlKey: true, bubbles: true, cancelable: true })
    const metaSpaceDown = new KeyboardEvent('keydown', { key: ' ', code: 'Space', metaKey: true, bubbles: true, cancelable: true })
    const metaSpaceUp = new KeyboardEvent('keyup', { key: ' ', code: 'Space', metaKey: true, bubbles: true, cancelable: true })
    const altSpaceDown = new KeyboardEvent('keydown', { key: '\u00a0', code: 'Space', altKey: true, bubbles: true, cancelable: true })
    const altSpaceUp = new KeyboardEvent('keyup', { key: '\u00a0', code: 'Space', altKey: true, bubbles: true, cancelable: true })
    const shiftSpacebarDown = new KeyboardEvent('keydown', { key: 'Spacebar', shiftKey: true, bubbles: true, cancelable: true })

    act(() => {
      holdBtn.dispatchEvent(shiftEnterDown)
      holdBtn.dispatchEvent(shiftEnterUp)
      holdBtn.dispatchEvent(ctrlNumpadDown)
      holdBtn.dispatchEvent(ctrlNumpadUp)
      holdBtn.dispatchEvent(metaSpaceDown)
      holdBtn.dispatchEvent(metaSpaceUp)
      holdBtn.dispatchEvent(altSpaceDown)
      holdBtn.dispatchEvent(altSpaceUp)
      holdBtn.dispatchEvent(shiftSpacebarDown)
    })

    expect(shiftEnterDown.defaultPrevented).toBe(true)
    expect(shiftEnterUp.defaultPrevented).toBe(true)
    expect(ctrlNumpadDown.defaultPrevented).toBe(true)
    expect(ctrlNumpadUp.defaultPrevented).toBe(true)
    expect(metaSpaceDown.defaultPrevented).toBe(true)
    expect(metaSpaceUp.defaultPrevented).toBe(true)
    expect(altSpaceDown.defaultPrevented).toBe(true)
    expect(altSpaceUp.defaultPrevented).toBe(true)
    expect(shiftSpacebarDown.defaultPrevented).toBe(true)
    expect(within(sec).queryByRole('button', { name: /Confirm: withdraw notice/i })).toBeNull()

    await act(async () => { vi.advanceTimersByTime(HOLD_MS); await Promise.resolve() })
    expect(postCount).toBe(0)

    // Positive control: plain NumpadEnter opens .confirmstep, and Confirm guards modified/repeated NumpadEnter
    const plainNumpadDown = new KeyboardEvent('keydown', { key: 'Enter', code: 'NumpadEnter', bubbles: true, cancelable: true })
    act(() => { holdBtn.dispatchEvent(plainNumpadDown) })
    expect(plainNumpadDown.defaultPrevented).toBe(true)
    const confirmBtn = within(sec).getByRole('button', { name: /Confirm: withdraw notice/i })
    const confirmModNumpadDown = new KeyboardEvent('keydown', { key: 'Unidentified', code: 'NumpadEnter', ctrlKey: true, bubbles: true, cancelable: true })
    const confirmModNumpadUp = new KeyboardEvent('keyup', { key: 'Unidentified', code: 'NumpadEnter', ctrlKey: true, bubbles: true, cancelable: true })
    const confirmRepeatNumpadDown = new KeyboardEvent('keydown', { key: 'Unidentified', code: 'NumpadEnter', repeat: true, bubbles: true, cancelable: true })
    act(() => {
      confirmBtn.dispatchEvent(confirmModNumpadDown)
      confirmBtn.dispatchEvent(confirmModNumpadUp)
      confirmBtn.dispatchEvent(confirmRepeatNumpadDown)
    })
    expect(confirmModNumpadDown.defaultPrevented).toBe(true)
    expect(confirmModNumpadUp.defaultPrevented).toBe(true)
    expect(confirmRepeatNumpadDown.defaultPrevented).toBe(true)
  })
})

describe('PR 3837 R3 regressions — shared holdToSign v2 invariants on CardNoticeActions', () => {
  it('R3-1: preserves startRect across >4px layout shift into watchPointerRelease so releasing at original coordinates suppresses trailing touch click', async () => {
    vi.useFakeTimers()
    let postCount = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (url.endsWith('/notices')) return json({ card_id: CARD_A, notices: [makeNotice(NOTICE_APPROVED, 'approved')] })
      if (url.endsWith(`/notices/${NOTICE_APPROVED}/withdraw`) && init?.method === 'POST') {
        postCount += 1
        return json({ detail: 'refused' }, 422)
      }
      return json({ detail: 'unexpected' }, 500)
    })

    render(<CardNoticeActions cardId={CARD_A} seat={SEAT_A} />)
    await act(async () => { await Promise.resolve(); await Promise.resolve(); await Promise.resolve() })

    const sec = screen.getByRole('region', { name: 'Withdraw approved notice' })
    fireEvent.change(within(sec).getByRole('textbox'), { target: { value: 'Layout shift startRect witness' } })
    const holdBtn = within(sec).getByRole('button', { name: /Hold to withdraw notice/i })
    let rectTop = 100
    vi.spyOn(holdBtn, 'getBoundingClientRect').mockImplementation(() => ({
      left: 100, top: rectTop, right: 260, bottom: rectTop + 44, width: 160, height: 44, x: 100, y: rectTop,
      toJSON: () => ({}),
    } as DOMRect))

    // Start touch hold at original rect (100..144)
    act(() => {
      holdBtn.dispatchEvent(makePointerEvent('pointerdown', { pointerId: 1, pointerType: 'touch', clientX: 150, clientY: 120 }))
    })
    await act(async () => { vi.advanceTimersByTime(300) })

    // Shift layout by +80px (>4px) and let onHoldComplete abort into watchPointerRelease preserving startRect
    rectTop = 180
    await act(async () => { vi.advanceTimersByTime(HOLD_MS); await Promise.resolve() })
    expect(postCount).toBe(0)

    // Finger lifts at the ORIGINAL startRect coordinates (150, 120) — now outside shifted rect (180..224)
    // under W3C implicit touch pointer capture (target remains holdBtn)
    act(() => {
      holdBtn.dispatchEvent(makePointerEvent('pointerup', { pointerId: 1, pointerType: 'touch', clientX: 150, clientY: 120 }))
    })

    // Trailing touch compat click within 450ms MUST be swallowed (startRect recognized on-control release)
    await act(async () => { vi.advanceTimersByTime(60) })
    fireEvent.click(holdBtn)
    expect(within(sec).queryByRole('button', { name: /Confirm: withdraw notice/i })).toBeNull()

    // Positive control: dragging far off both startRect and shifted rect to (10, 10) clears suppression
    rectTop = 100
    act(() => {
      holdBtn.dispatchEvent(makePointerEvent('pointerdown', { pointerId: 2, pointerType: 'touch', clientX: 150, clientY: 120 }))
    })
    rectTop = 180
    await act(async () => { vi.advanceTimersByTime(HOLD_MS); await Promise.resolve() })
    expect(postCount).toBe(0)
    act(() => {
      holdBtn.dispatchEvent(makePointerEvent('pointerup', { pointerId: 2, pointerType: 'touch', clientX: 10, clientY: 10 }))
    })
    fireEvent.click(holdBtn)
    expect(within(sec).queryByRole('button', { name: /Confirm: withdraw notice/i })).not.toBeNull()
  })

  it('R3-2: mouse and pen holds resist palm touchcancel and touch holds resist secondary-finger multi-touch hijack', async () => {
    vi.useFakeTimers()
    let postCount = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (url.endsWith('/notices')) return json({ card_id: CARD_A, notices: [makeNotice(NOTICE_APPROVED, 'approved')] })
      if (url.endsWith(`/notices/${NOTICE_APPROVED}/withdraw`) && init?.method === 'POST') {
        postCount += 1
        return json({ detail: 'refused' }, 422)
      }
      return json({ detail: 'unexpected' }, 500)
    })

    const makeTouch = (identifier: number, clientX: number, clientY: number): Touch => ({
      identifier,
      clientX,
      clientY,
      screenX: clientX,
      screenY: clientY,
      pageX: clientX,
      pageY: clientY,
      radiusX: 1,
      radiusY: 1,
      rotationAngle: 0,
      force: 1,
      target: document.body,
    } as Touch)

    const dispatchTouch = (
      target: EventTarget,
      type: 'touchstart' | 'touchend' | 'touchcancel',
      changedTouches: Touch[],
      touches: Touch[],
    ) => {
      const ev = new Event(type, { bubbles: true, cancelable: true }) as TouchEvent
      Object.defineProperty(ev, 'changedTouches', { value: changedTouches })
      Object.defineProperty(ev, 'touches', { value: touches })
      target.dispatchEvent(ev)
    }

    render(<CardNoticeActions cardId={CARD_A} seat={SEAT_A} />)
    await act(async () => { await Promise.resolve(); await Promise.resolve(); await Promise.resolve() })

    const sec = screen.getByRole('region', { name: 'Withdraw approved notice' })
    fireEvent.change(within(sec).getByRole('textbox'), { target: { value: 'Mouse pen and multitouch immunity' } })
    const holdBtn = within(sec).getByRole('button', { name: /Hold to withdraw notice/i })
    vi.spyOn(holdBtn, 'getBoundingClientRect').mockReturnValue({
      left: 100, top: 100, right: 260, bottom: 144, width: 160, height: 44, x: 100, y: 100,
      toJSON: () => ({}),
    } as DOMRect)

    // 1. Mouse hold ignores palm touchcancel and secondary touch pointerdown
    act(() => {
      holdBtn.dispatchEvent(makePointerEvent('pointerdown', { pointerId: 10, pointerType: 'mouse', clientX: 150, clientY: 120 }))
    })
    await act(async () => { vi.advanceTimersByTime(300) })
    act(() => {
      document.body.dispatchEvent(new Event('touchcancel', { bubbles: true }))
      dispatchTouch(document.body, 'touchcancel', [makeTouch(99, 10, 10)], [])
      holdBtn.dispatchEvent(makePointerEvent('pointerdown', { pointerId: 20, pointerType: 'touch', isPrimary: false, clientX: 155, clientY: 120 }))
    })
    await act(async () => { vi.advanceTimersByTime(HOLD_MS); await Promise.resolve(); await Promise.resolve() })
    expect(postCount).toBe(1)

    // Mouse post-commit watch also ignores palm touchcancel until mouse pointerup releases it
    act(() => {
      document.body.dispatchEvent(new Event('touchcancel', { bubbles: true }))
      fireEvent.click(holdBtn)
    })
    expect(within(sec).queryByRole('button', { name: /Confirm: withdraw notice/i })).toBeNull()
    act(() => {
      holdBtn.dispatchEvent(makePointerEvent('pointerup', { pointerId: 10, pointerType: 'mouse', clientX: 10, clientY: 10 }))
    })

    // 2. Pen hold ignores palm touchcancel mid-hold and commits at 900ms
    act(() => {
      holdBtn.dispatchEvent(makePointerEvent('pointerdown', { pointerId: 11, pointerType: 'pen', clientX: 150, clientY: 120 }))
    })
    await act(async () => { vi.advanceTimersByTime(300) })
    act(() => {
      document.body.dispatchEvent(new Event('touchcancel', { bubbles: true }))
      dispatchTouch(document.body, 'touchcancel', [makeTouch(98, 20, 20)], [])
    })
    await act(async () => { vi.advanceTimersByTime(HOLD_MS); await Promise.resolve(); await Promise.resolve() })
    expect(postCount).toBe(2)
    act(() => {
      holdBtn.dispatchEvent(makePointerEvent('pointerup', { pointerId: 11, pointerType: 'pen', clientX: 10, clientY: 10 }))
    })

    // 3. Touch hold ignores secondary-finger touchend/touchcancel hijack while primary touch stays down
    const tPrimary = makeTouch(1, 150, 120)
    const tSecondary = makeTouch(2, 155, 120)
    act(() => {
      dispatchTouch(holdBtn, 'touchstart', [tPrimary], [tPrimary])
      holdBtn.dispatchEvent(makePointerEvent('pointerdown', { pointerId: 30, pointerType: 'touch', clientX: 150, clientY: 120 }))
    })
    await act(async () => { vi.advanceTimersByTime(300) })
    act(() => {
      dispatchTouch(holdBtn, 'touchstart', [tSecondary], [tPrimary, tSecondary])
      dispatchTouch(document.body, 'touchend', [tSecondary], [tPrimary])
      dispatchTouch(document.body, 'touchcancel', [tSecondary], [tPrimary])
    })
    await act(async () => { vi.advanceTimersByTime(HOLD_MS); await Promise.resolve(); await Promise.resolve() })
    expect(postCount).toBe(3)
    act(() => {
      dispatchTouch(holdBtn, 'touchend', [tPrimary], [])
    })
  })

  it('R3-3: abandons watchPointerRelease on blur/pagehide/popstate/visibilitychange(hidden) with zero listener leaks and preserves holdToSignStore across full panel remount', async () => {
    vi.useFakeTimers()
    let postCount = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (url.endsWith('/notices')) return json({ card_id: CARD_A, notices: [makeNotice(NOTICE_DRAFT, 'draft', 'Hold north gate')] })
      if (url.endsWith(`/notices/${NOTICE_DRAFT}/instruction`) && init?.method === 'POST') {
        postCount += 1
        return json({ notice_id: NOTICE_DRAFT, instruction: null, typed_by: SEAT_A.display_name })
      }
      return json({ detail: 'unexpected' }, 500)
    })

    const activeWin = trackWindowListeners([
      'pointerup', 'pointercancel', 'touchend', 'touchcancel', 'contextmenu', 'blur', 'pagehide', 'popstate',
    ])
    const holdStore = createHoldToSignStore()
    const { rerender, unmount } = render(
      <CardNoticeActions cardId={CARD_A} seat={SEAT_A} holdToSignStore={holdStore} />,
    )
    await act(async () => { await Promise.resolve(); await Promise.resolve(); await Promise.resolve() })

    const instSec = screen.getByRole('region', { name: 'Draft instruction line' })
    const clearBtn = within(instSec).getByRole('button', { name: /Hold to clear instruction/i })
    vi.spyOn(clearBtn, 'getBoundingClientRect').mockReturnValue({
      left: 100, top: 100, right: 260, bottom: 144, width: 160, height: 44, x: 100, y: 100,
      toJSON: () => ({}),
    } as DOMRect)

    const abandonCases: Array<{ pointerId: number; fire: () => void }> = [
      { pointerId: 101, fire: () => { window.dispatchEvent(new Event('blur')) } },
      { pointerId: 102, fire: () => { window.dispatchEvent(new Event('pagehide')) } },
      { pointerId: 103, fire: () => { window.dispatchEvent(new Event('popstate')) } },
      {
        pointerId: 104,
        fire: () => {
          Object.defineProperty(document, 'visibilityState', { value: 'visible', configurable: true })
          Object.defineProperty(document, 'hidden', { value: false, configurable: true })
          document.dispatchEvent(new Event('visibilitychange'))
          expect(activeWin.size).toBeGreaterThan(0)
          Object.defineProperty(document, 'visibilityState', { value: 'hidden', configurable: true })
          Object.defineProperty(document, 'hidden', { value: true, configurable: true })
          document.dispatchEvent(new Event('visibilitychange'))
          Object.defineProperty(document, 'visibilityState', { value: 'visible', configurable: true })
          Object.defineProperty(document, 'hidden', { value: false, configurable: true })
        },
      },
    ]

    for (const sc of abandonCases) {
      act(() => {
        clearBtn.dispatchEvent(makePointerEvent('pointerdown', { pointerId: sc.pointerId, pointerType: 'mouse', clientX: 150, clientY: 120 }))
      })
      await act(async () => { vi.advanceTimersByTime(300) })
      act(() => {
        clearBtn.dispatchEvent(makePointerEvent('pointerout', { pointerId: sc.pointerId, pointerType: 'mouse', clientX: 10, clientY: 10 }))
      })
      expect(activeWin.size).toBeGreaterThan(0)

      act(() => { sc.fire() })
      expect(activeWin.size).toBe(0)

      // Bare assistive click immediately opens .confirmstep (no permanent lockout)
      fireEvent.click(clearBtn)
      expect(within(instSec).queryByRole('button', { name: /Confirm: clear instruction/i })).not.toBeNull()
      fireEvent.click(within(instSec).getByRole('button', { name: /Cancel/i }))
    }

    // Full panel unmount/remount across ConsoleShell-style <SessionRead> seat switch preserves holdToSignStore watch
    act(() => {
      clearBtn.dispatchEvent(makePointerEvent('pointerdown', { pointerId: 200, pointerType: 'touch', clientX: 150, clientY: 120 }))
    })
    await act(async () => { vi.advanceTimersByTime(HOLD_MS); await Promise.resolve(); await Promise.resolve() })
    expect(postCount).toBe(1)

    // Unmount whole CardNoticeActions while finger is still down, then remount under SEAT_B sharing holdStore
    rerender(<div data-testid="switched" />)
    rerender(<CardNoticeActions key="seat-b" cardId={CARD_A} seat={SEAT_B} holdToSignStore={holdStore} />)
    await act(async () => { await Promise.resolve(); await Promise.resolve(); await Promise.resolve() })

    const instSecB = screen.getByRole('region', { name: 'Draft instruction line' })
    const clearBtnB = within(instSecB).getByRole('button', { name: /Hold to clear instruction/i })
    vi.spyOn(clearBtnB, 'getBoundingClientRect').mockReturnValue({
      left: 100, top: 100, right: 260, bottom: 144, width: 160, height: 44, x: 100, y: 100,
      toJSON: () => ({}),
    } as DOMRect)

    // Finger lifts on remounted panel and trailing touch click within 450ms is swallowed
    act(() => {
      clearBtnB.dispatchEvent(makePointerEvent('pointerup', { pointerId: 200, pointerType: 'touch', clientX: 150, clientY: 120 }))
    })
    await act(async () => { vi.advanceTimersByTime(50) })
    fireEvent.click(clearBtnB)
    expect(within(instSecB).queryByRole('button', { name: /Confirm: clear instruction/i })).toBeNull()

    unmount()
    holdStore.dispose()
    expect(activeWin.size).toBe(0)
  })

  it('[R1 P1-4] persists 403 and 503 refusals across unmount/remount when notice disappears on re-read', async () => {
    const withdrawPost = deferred<Response>()
    const instPost = deferred<Response>()
    let gets = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      const method = init?.method || 'GET'
      if (method === 'GET' && url === `/api/console/cards/${CARD_A}/notices`) {
        gets += 1
        if (gets === 1) {
          return json({
            card_id: CARD_A,
            notices: [makeNotice(NOTICE_APPROVED, 'approved'), makeNotice(NOTICE_DRAFT, 'draft')],
          })
        }
        return json({ card_id: CARD_A, notices: [] })
      }
      if (method === 'POST' && url.endsWith(`/${NOTICE_APPROVED}/withdraw`)) {
        return withdrawPost.promise
      }
      if (method === 'POST' && url.endsWith(`/${NOTICE_DRAFT}/instruction`)) {
        return instPost.promise
      }
      throw new Error(`unexpected ${method} ${url}`)
    })

    const view = render(<RouteHost mounted />)
    const withdrawSec = await screen.findByRole('region', { name: 'Withdraw approved notice' })
    const instSec = screen.getByRole('region', { name: 'Draft instruction line' })

    fireEvent.change(within(withdrawSec).getByRole('textbox'), { target: { value: 'Withdrawing after correction.' } })
    fireEvent.keyDown(within(withdrawSec).getByRole('button', { name: /Hold to withdraw notice/i }), { key: 'Enter' })
    fireEvent.click(within(withdrawSec).getByRole('button', { name: /Confirm: withdraw notice/i }))

    fireEvent.change(within(instSec).getByRole('textbox'), { target: { value: 'Use north stair exit.' } })
    fireEvent.keyDown(within(instSec).getByRole('button', { name: /Hold to save instruction/i }), { key: 'Enter' })
    fireEvent.click(within(instSec).getByRole('button', { name: /Confirm: save instruction/i }))

    // Unmount while BOTH 403 and 503 POSTs are in flight
    view.rerender(<RouteHost mounted={false} />)
    await act(async () => {
      withdrawPost.resolve(json({ detail: 'Seat lacks withdraw permission.' }, 403))
      instPost.resolve(json({ detail: 'Notice store unavailable.' }, 503))
      await Promise.resolve()
      await Promise.resolve()
    })

    // Remount -> both notices are gone, BOTH persisted 403 & 503 refusals must still be visible!
    view.rerender(<RouteHost mounted />)
    await waitFor(() => expect(gets).toBeGreaterThanOrEqual(2))
    await waitFor(() => {
      expect(view.container.textContent).toContain('Seat lacks withdraw permission.')
      expect(view.container.textContent).toContain('Notice store unavailable.')
    })
  })
})
