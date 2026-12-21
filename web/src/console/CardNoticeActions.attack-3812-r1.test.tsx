// PR 3812 Round 1 adversarial witness suite for CardNoticeActions.tsx.
// Fictional data only. Every failure holds its state open by construction
// (deferred promises or fake timers), never by machine speed.
import { act, cleanup, fireEvent, render, screen, waitFor, within } from '@testing-library/react'
import { afterEach, describe, expect, it, vi } from 'vitest'

import { CardNoticeActions, HOLD_MS, type Seat } from './CardNoticeActions'
import { Drafts, SeatMemoryScope, useActed, useSeatMemory } from './session'

const CARD_A = '11111111-1111-4111-8111-aaaa00003812'
const NOTICE_APPROVED = 'aaaaaaaa-1111-4111-8111-bbbb00003812'
const NOTICE_DRAFT = 'bbbbbbbb-1111-4111-8111-cccc00003812'
const EVENT_CORR = 'cccccccc-1111-4111-8111-dddd00003812'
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
      source: 'template',
      body: 'Campus notice about North Hall.',
      instruction: null,
      refusal: null,
    },
    approvable: false,
    unapprovable_reason: null,
    aggregate_cap_hold: null,
  }
}

function makeDraftNotice(id = NOTICE_DRAFT, instruction: string | null = 'Use East stairwell.') {
  return {
    notice_id: id,
    state: 'draft',
    owner_ref: 'duty-facilities',
    urgency: 'urgent',
    harm_correction: false,
    expiry: null,
    approval: null,
    recipient_count: 14,
    deliveries: [],
    confession: null,
    words: {
      source: 'template',
      body: 'Campus notice about North Hall.',
      instruction,
      refusal: null,
    },
    approvable: true,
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

function WithMemory({ seatHandle, children }: { seatHandle: string; children: React.ReactNode }) {
  const store = useSeatMemory(seatHandle)
  return <Drafts.Provider value={store}>{children}</Drafts.Provider>
}

afterEach(() => {
  cleanup()
  vi.useRealTimers()
  vi.restoreAllMocks()
})

describe('PR 3812 R1 blocking witnesses — CardNoticeActions', () => {
  it('[F1a] does not render withdrawn notice as approved beside withdrawal confirmation while follow-up re-read is in flight', async () => {
    let noticesReads = 0
    const secondNotices = deferred<Response>()
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (url.endsWith('/notices') && (!init?.method || init.method === 'GET')) {
        noticesReads += 1
        if (noticesReads === 1) return json({ card_id: CARD_A, notices: [makeApprovedNotice()] })
        return secondNotices.promise
      }
      if (url.endsWith('/ledger')) return json(makeLedger())
      if (url.endsWith('/late-disposition')) return json({ card_id: CARD_A, base: 'active' })
      if (url.endsWith(`/notices/${NOTICE_APPROVED}/withdraw`) && init?.method === 'POST') {
        return json({ notice_id: NOTICE_APPROVED, state: 'withdrawn', held_rows_withdrawn: 0 })
      }
      return json({ detail: 'unexpected' }, 500)
    })

    render(
      <SeatMemoryScope>
        <WithMemory seatHandle={SEAT.handle}>
          <CardNoticeActions cardId={CARD_A} seat={SEAT} />
        </WithMemory>
      </SeatMemoryScope>,
    )

    const withdrawSection = await screen.findByRole('region', { name: 'Withdraw approved notice' })
    fireEvent.change(within(withdrawSection).getByRole('textbox'), {
      target: { value: 'Wrong building named' },
    })
    fireEvent.click(within(withdrawSection).getByRole('button', { name: /Hold to withdraw notice/i }))
    fireEvent.click(within(withdrawSection).getByRole('button', { name: /Confirm: withdraw notice/i }))

    await waitFor(() => {
      expect(noticesReads).toBe(2)
    })

    // While the post-withdrawal re-read is in flight, the withdrawn notice must
    // not remain rendered as an approved notice beneath the confirmation banner.
    expect(document.querySelector(`article[data-notice-id="${NOTICE_APPROVED}"]`)).toBeNull()

    secondNotices.resolve(json({ card_id: CARD_A, notices: [makeApprovedNotice(NOTICE_APPROVED, 'withdrawn')] }))
    await waitFor(() => {
      expect(screen.getByText(/No approved notices on this card to withdraw/i)).toBeTruthy()
    })
  })

  it('[F1b] does not render "Card state: resolved (eligible to reopen)" beside reopen confirmation while follow-up re-read is in flight', async () => {
    let baseReads = 0
    const secondBase = deferred<Response>()
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (url.endsWith('/notices')) return json({ card_id: CARD_A, notices: [] })
      if (url.endsWith('/ledger')) return json(makeLedger())
      if (url.endsWith('/late-disposition')) {
        baseReads += 1
        if (baseReads === 1) return json({ card_id: CARD_A, base: 'resolved' })
        return secondBase.promise
      }
      if (url.endsWith(`/cards/${CARD_A}/reopen`) && init?.method === 'POST') {
        return json({
          card_id: CARD_A,
          base: 'reopened_for_correction',
          prior_terminal: 'resolved',
          reopened_by: SEAT.handle,
        })
      }
      return json({ detail: 'unexpected' }, 500)
    })

    render(
      <SeatMemoryScope>
        <WithMemory seatHandle={SEAT.handle}>
          <CardNoticeActions cardId={CARD_A} seat={SEAT} />
        </WithMemory>
      </SeatMemoryScope>,
    )

    const reopenSection = await screen.findByRole('region', { name: 'Reopen terminal card' })
    fireEvent.change(within(reopenSection).getByLabelText(/Why this closed card must be reopened/i), {
      target: { value: 'Wrong door named in prior notice' },
    })
    fireEvent.click(within(reopenSection).getByRole('button', { name: /Hold to reopen card/i }))
    fireEvent.click(within(reopenSection).getByRole('button', { name: /Confirm: reopen card/i }))

    await waitFor(() => {
      expect(baseReads).toBe(2)
    })

    expect(screen.queryByText(/Card state: resolved \(eligible to reopen/i)).toBeNull()

    secondBase.resolve(json({ card_id: CARD_A, base: 'reopened_for_correction' }))
    await waitFor(() => {
      expect(screen.getByText(/Card state is reopened_for_correction/i)).toBeTruthy()
    })
  })

  it('[F1c] gates editable notice controls while sibling CaseRoom re-read is in flight', async () => {
    let noticesReads = 0
    const secondNotices = deferred<Response>()
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input) => {
      const url = String(input)
      if (url.endsWith('/notices')) {
        noticesReads += 1
        if (noticesReads === 1) return json({ card_id: CARD_A, notices: [makeDraftNotice()] })
        return secondNotices.promise
      }
      if (url.endsWith('/ledger')) return json(makeLedger())
      if (url.endsWith('/late-disposition')) return json({ card_id: CARD_A, base: 'active' })
      return json({ detail: 'unexpected' }, 500)
    })

    function Harness() {
      const [, markCaseRoom] = useActed(`caseroom:${CARD_A}`)
      return (
        <>
          <button type="button" onClick={markCaseRoom}>Simulate CaseRoom Approve</button>
          <CardNoticeActions cardId={CARD_A} seat={SEAT} />
        </>
      )
    }

    render(
      <SeatMemoryScope>
        <WithMemory seatHandle={SEAT.handle}>
          <Harness />
        </WithMemory>
      </SeatMemoryScope>,
    )

    await screen.findByText(/Current instruction: Use East stairwell/i)
    fireEvent.click(screen.getByRole('button', { name: 'Simulate CaseRoom Approve' }))
    await waitFor(() => {
      expect(noticesReads).toBe(2)
    })

    expect(document.querySelector(`article[data-notice-id="${NOTICE_DRAFT}"]`)).toBeNull()
    await act(async () => {
      secondNotices.resolve(json({ card_id: CARD_A, notices: [makeApprovedNotice(NOTICE_DRAFT, 'approved')] }))
      await Promise.resolve()
      await Promise.resolve()
    })
  })

  it('[F2a] preserves confirmed 200 OK statusNotice when follow-up re-read fails (500 on notices and ledger)', async () => {
    let readRound = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (url.endsWith('/notices') && (!init?.method || init.method === 'GET')) {
        readRound += 1
        if (readRound === 1) return json({ card_id: CARD_A, notices: [makeApprovedNotice()] })
        return json({ detail: 'temporary upstream error' }, 500)
      }
      if (url.endsWith('/ledger')) {
        if (readRound <= 1) return json(makeLedger())
        return json({ detail: 'temporary upstream error' }, 500)
      }
      if (url.endsWith('/late-disposition')) return json({ card_id: CARD_A, base: 'active' })
      if (url.endsWith(`/notices/${NOTICE_APPROVED}/withdraw`) && init?.method === 'POST') {
        return json({ notice_id: NOTICE_APPROVED, state: 'withdrawn', held_rows_withdrawn: 0 })
      }
      return json({ detail: 'unexpected' }, 500)
    })

    render(
      <SeatMemoryScope>
        <WithMemory seatHandle={SEAT.handle}>
          <CardNoticeActions cardId={CARD_A} seat={SEAT} />
        </WithMemory>
      </SeatMemoryScope>,
    )

    const withdrawSection = await screen.findByRole('region', { name: 'Withdraw approved notice' })
    fireEvent.change(within(withdrawSection).getByRole('textbox'), {
      target: { value: 'Wrong floor listed' },
    })
    fireEvent.click(within(withdrawSection).getByRole('button', { name: /Hold to withdraw notice/i }))
    fireEvent.click(within(withdrawSection).getByRole('button', { name: /Confirm: withdraw notice/i }))

    await waitFor(() => {
      expect(screen.getByText(/temporary upstream error/i)).toBeTruthy()
    })
    expect(screen.getByText(new RegExp(`Notice withdrawn \\(${NOTICE_APPROVED}\\)`, 'i'))).toBeTruthy()
  })

  it('[F2b] preserves 409 stale refusal sentence when follow-up re-read fails (500 on notices and ledger)', async () => {
    let readRound = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (url.endsWith('/notices') && (!init?.method || init.method === 'GET')) {
        readRound += 1
        if (readRound === 1) return json({ card_id: CARD_A, notices: [makeApprovedNotice()] })
        return json({ detail: 'read store unavailable' }, 500)
      }
      if (url.endsWith('/ledger')) {
        if (readRound <= 1) return json(makeLedger())
        return json({ detail: 'read store unavailable' }, 500)
      }
      if (url.endsWith('/late-disposition')) return json({ card_id: CARD_A, base: 'active' })
      if (url.endsWith(`/notices/${NOTICE_APPROVED}/withdraw`) && init?.method === 'POST') {
        return json({ detail: 'notice is already dispatching and cannot be withdrawn' }, 409)
      }
      return json({ detail: 'unexpected' }, 500)
    })

    render(
      <SeatMemoryScope>
        <WithMemory seatHandle={SEAT.handle}>
          <CardNoticeActions cardId={CARD_A} seat={SEAT} />
        </WithMemory>
      </SeatMemoryScope>,
    )

    const withdrawSection = await screen.findByRole('region', { name: 'Withdraw approved notice' })
    fireEvent.change(within(withdrawSection).getByRole('textbox'), {
      target: { value: 'Wrong floor listed' },
    })
    fireEvent.click(within(withdrawSection).getByRole('button', { name: /Hold to withdraw notice/i }))
    fireEvent.click(within(withdrawSection).getByRole('button', { name: /Confirm: withdraw notice/i }))

    await waitFor(() => {
      expect(screen.getByText(/read store unavailable/i)).toBeTruthy()
    })
    expect(screen.getByText(/notice is already dispatching and cannot be withdrawn/i)).toBeTruthy()
  })

  it('[F3a] pointer hold commit on clear-instruction settling 500 after 450ms must not open confirmstep on pointer release', async () => {
    vi.useFakeTimers()
    const postDeferred = deferred<Response>()
    let postCount = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (url.endsWith('/notices') && (!init?.method || init.method === 'GET')) {
        return json({ card_id: CARD_A, notices: [makeDraftNotice()] })
      }
      if (url.endsWith('/ledger')) return json(makeLedger())
      if (url.endsWith('/late-disposition')) return json({ card_id: CARD_A, base: 'active' })
      if (url.endsWith(`/notices/${NOTICE_DRAFT}/instruction`) && init?.method === 'POST') {
        postCount += 1
        return postDeferred.promise
      }
      return json({ detail: 'unexpected' }, 500)
    })

    render(
      <SeatMemoryScope>
        <WithMemory seatHandle={SEAT.handle}>
          <CardNoticeActions cardId={CARD_A} seat={SEAT} />
        </WithMemory>
      </SeatMemoryScope>,
    )

    await act(async () => {
      await Promise.resolve()
      await Promise.resolve()
      await Promise.resolve()
    })

    const instSection = screen.getByRole('region', { name: 'Draft instruction line' })
    const clearBtn = within(instSection).getByRole('button', { name: /Hold to clear instruction/i })

    fireEvent.pointerDown(clearBtn, { button: 0, pointerId: 1 })
    await act(async () => {
      vi.advanceTimersByTime(HOLD_MS)
      await Promise.resolve()
    })
    expect(postCount).toBe(1)

    await act(async () => {
      vi.advanceTimersByTime(500)
      postDeferred.resolve(json({ detail: 'temporary upstream error' }, 500))
      await Promise.resolve()
      await Promise.resolve()
      await Promise.resolve()
    })

    fireEvent.pointerUp(clearBtn, { button: 0, pointerId: 1 })
    fireEvent.click(clearBtn)

    expect(within(instSection).queryByRole('button', { name: /Confirm: clear instruction/i })).toBeNull()
  })

  it('[F3b] pointer hold commit on withdraw settling 422 after 450ms must not open confirmstep on pointer release', async () => {
    vi.useFakeTimers()
    const postDeferred = deferred<Response>()
    let postCount = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (url.endsWith('/notices') && (!init?.method || init.method === 'GET')) {
        return json({ card_id: CARD_A, notices: [makeApprovedNotice()] })
      }
      if (url.endsWith('/ledger')) return json(makeLedger())
      if (url.endsWith('/late-disposition')) return json({ card_id: CARD_A, base: 'active' })
      if (url.endsWith(`/notices/${NOTICE_APPROVED}/withdraw`) && init?.method === 'POST') {
        postCount += 1
        return postDeferred.promise
      }
      return json({ detail: 'unexpected' }, 500)
    })

    render(
      <SeatMemoryScope>
        <WithMemory seatHandle={SEAT.handle}>
          <CardNoticeActions cardId={CARD_A} seat={SEAT} />
        </WithMemory>
      </SeatMemoryScope>,
    )

    await act(async () => {
      await Promise.resolve()
      await Promise.resolve()
      await Promise.resolve()
    })

    const withdrawSection = screen.getByRole('region', { name: 'Withdraw approved notice' })
    fireEvent.change(within(withdrawSection).getByRole('textbox'), {
      target: { value: 'Wrong floor listed' },
    })
    const holdBtn = within(withdrawSection).getByRole('button', { name: /Hold to withdraw notice/i })

    fireEvent.pointerDown(holdBtn, { button: 0, pointerId: 1 })
    await act(async () => {
      vi.advanceTimersByTime(HOLD_MS)
      await Promise.resolve()
    })
    expect(postCount).toBe(1)

    await act(async () => {
      vi.advanceTimersByTime(500)
      postDeferred.resolve(json({ detail: 'reason rejected by server check' }, 422))
      await Promise.resolve()
      await Promise.resolve()
      await Promise.resolve()
    })

    fireEvent.pointerUp(holdBtn, { button: 0, pointerId: 1 })
    fireEvent.click(holdBtn)

    expect(within(withdrawSection).queryByRole('button', { name: /Confirm: withdraw notice/i })).toBeNull()
  })

  it('[F4a] cancels active 900ms hold without committing when tab becomes hidden (visibilitychange)', async () => {
    vi.useFakeTimers()
    let postCount = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (url.endsWith('/notices')) return json({ card_id: CARD_A, notices: [makeApprovedNotice()] })
      if (url.endsWith('/ledger')) return json(makeLedger())
      if (url.endsWith('/late-disposition')) return json({ card_id: CARD_A, base: 'active' })
      if (url.endsWith(`/notices/${NOTICE_APPROVED}/withdraw`) && init?.method === 'POST') {
        postCount += 1
        return json({ notice_id: NOTICE_APPROVED, state: 'withdrawn', held_rows_withdrawn: 0 })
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
      target: { value: 'Wrong floor listed' },
    })
    const holdBtn = within(withdrawSection).getByRole('button', { name: /Hold to withdraw notice/i })

    fireEvent.pointerDown(holdBtn, { button: 0, pointerId: 1 })
    await act(async () => { vi.advanceTimersByTime(300) })

    Object.defineProperty(document, 'visibilityState', { value: 'hidden', configurable: true })
    act(() => {
      document.dispatchEvent(new Event('visibilitychange'))
    })

    await act(async () => {
      vi.advanceTimersByTime(HOLD_MS)
      await Promise.resolve()
    })

    Object.defineProperty(document, 'visibilityState', { value: 'visible', configurable: true })
    expect(postCount).toBe(0)
  })

  it('[F4b] cancels active 900ms hold without committing on viewport scroll or popstate', async () => {
    vi.useFakeTimers()
    let postCount = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (url.endsWith('/notices')) return json({ card_id: CARD_A, notices: [] })
      if (url.endsWith('/ledger')) return json(makeLedger())
      if (url.endsWith('/late-disposition')) return json({ card_id: CARD_A, base: 'resolved' })
      if (url.endsWith(`/cards/${CARD_A}/reopen`) && init?.method === 'POST') {
        postCount += 1
        return json({
          card_id: CARD_A,
          base: 'reopened_for_correction',
          prior_terminal: 'resolved',
          reopened_by: SEAT.handle,
        })
      }
      return json({ detail: 'unexpected' }, 500)
    })

    render(<CardNoticeActions cardId={CARD_A} seat={SEAT} />)
    await act(async () => {
      await Promise.resolve()
      await Promise.resolve()
      await Promise.resolve()
    })

    const reopenSection = screen.getByRole('region', { name: 'Reopen terminal card' })
    fireEvent.change(within(reopenSection).getByLabelText(/Why this closed card must be reopened/i), {
      target: { value: 'Need to issue correction' },
    })
    const holdBtn = within(reopenSection).getByRole('button', { name: /Hold to reopen card/i })

    fireEvent.pointerDown(holdBtn, { button: 0, pointerId: 1 })
    await act(async () => { vi.advanceTimersByTime(300) })
    act(() => {
      window.dispatchEvent(new Event('scroll'))
    })
    await act(async () => {
      vi.advanceTimersByTime(HOLD_MS)
      await Promise.resolve()
    })
    expect(postCount).toBe(0)

    fireEvent.pointerDown(holdBtn, { button: 0, pointerId: 2 })
    await act(async () => { vi.advanceTimersByTime(300) })
    act(() => {
      window.dispatchEvent(new PopStateEvent('popstate'))
    })
    await act(async () => {
      vi.advanceTimersByTime(HOLD_MS)
      await Promise.resolve()
    })
    expect(postCount).toBe(0)
  })
})
