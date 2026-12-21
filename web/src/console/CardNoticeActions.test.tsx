import { act, cleanup, fireEvent, render, screen, waitFor, within } from '@testing-library/react'
import axe from 'axe-core'
import { afterEach, describe, expect, it, vi } from 'vitest'

import { CardNoticeActions, HOLD_MS } from './CardNoticeActions'
import type { CardNotice } from './CaseRoom'
import { ConsoleShell } from './ConsoleShell'
import type { CardLedger } from './Ledger'
import { Drafts, SeatMemoryScope, useActed, useSeatMemory, useSeatSession } from './session'

const CARD_ID = '11111111-2222-4333-8444-555555555555'
const APPROVED_NOTICE_ID = '22222222-2222-4333-8444-555555555501'
const DRAFT_NOTICE_ID = '22222222-2222-4333-8444-555555555502'
const PENDING_NOTICE_ID = '22222222-2222-4333-8444-555555555503'
const ACTIVE_NOTICE_ID = '22222222-2222-4333-8444-555555555504'
const EVENT_REPORT_ID = '33333333-2222-4333-8444-555555555501'
const EVENT_NOTICE_ID = '33333333-2222-4333-8444-555555555502'
const EVENT_CORRECTION_ID = '33333333-2222-4333-8444-555555555503'
const NEW_CORRECTION_ID = '33333333-2222-4333-8444-555555555599'
const CONFESSION_NOTICE_ID = '44444444-2222-4333-8444-555555555501'

const SEAT = {
  handle: 'dean-rivera',
  display_name: 'Dean Rivera',
}

const AT = '2026-12-20T16:00:00Z'

function json(body: unknown, status = 200): Response {
  return new Response(JSON.stringify(body), {
    status,
    headers: { 'Content-Type': 'application/json' },
  })
}

function makeNotice(
  notice_id: string,
  state: string,
  instruction: string | null = null,
): CardNotice {
  return {
    notice_id,
    state,
    owner_ref: 'ops-lead',
    urgency: 'urgent',
    harm_correction: false,
    expiry: '2026-12-21T20:00:00Z',
    approval: state === 'approved' || state === 'notice_active'
      ? { approver_ref: 'ops-lead', reason: 'Verified with facilities desk', approved_at: AT }
      : null,
    recipient_count: 42,
    deliveries: [],
    confession: null,
    words: {
      source: state === 'approved' || state === 'notice_active' ? 'signed_artifact' : 'notice_columns',
      body: 'Campus notice about Cadwell Commons.',
      refusal: null,
      instruction,
    },
  }
}

function makeLedger(includeCorrection = true): CardLedger {
  const entries: CardLedger['entries'] = [
    {
      event_id: EVENT_REPORT_ID,
      seq: 1,
      literal: 'report.received',
      actor_type: 'human',
      actor_ref: null,
      actor_kind: 'member',
      recorded_at: AT,
    },
    {
      event_id: EVENT_NOTICE_ID,
      seq: 2,
      literal: 'notice.approved',
      actor_type: 'human',
      actor_ref: 'ops-lead',
      actor_kind: 'seat',
      recorded_at: AT,
    },
  ]
  if (includeCorrection) {
    entries.push({
      event_id: EVENT_CORRECTION_ID,
      seq: 3,
      literal: 'correction.issued',
      actor_type: 'human',
      actor_ref: 'dean-rivera',
      actor_kind: 'seat',
      recorded_at: AT,
    })
  }
  return {
    card_id: CARD_ID,
    entries,
    chain: {
      entries: entries.length,
      breaks: 0,
      first_break: null,
      at: AT,
      checked: ['canonical', 'chain'],
      unchecked: ['merkle', 'timestamp', 'coverage'],
    },
  }
}

function makeLateDisposition(base = 'resolved') {
  return {
    card_id: CARD_ID,
    base,
    applicable: base === 'active',
    holds: {
      card_id: CARD_ID,
      overlay: 'none',
      live_overlays: ['engaged', 'contact_attempted'],
      unserved: [],
      in_flight: [],
      open_tasks: [],
      correction_holds: [],
      rest_holds: [],
    },
    audiences: [],
    work_orders: [],
    last_inch: [],
    capabilities: {
      finalizer: 'unavailable',
      reporter_return: 'unavailable',
      acceptance_transfer: 'unavailable',
      appeal: 'report_door',
      late_proof: 'not_evaluated',
      same_human_evaluation: 'not_evaluated',
    },
  }
}

type PostCall = { url: string; method: string; body: unknown }

type WireOpts = {
  notices?: CardNotice[] | Response
  ledger?: CardLedger | Response
  lateDisposition?: unknown | Response
  onPost?: (url: string, body: unknown) => Response | Promise<Response>
}

function mockWire(opts: WireOpts = {}) {
  const gets: string[] = []
  const posts: PostCall[] = []
  const defaultNotices = [
    makeNotice(APPROVED_NOTICE_ID, 'approved'),
    makeNotice(DRAFT_NOTICE_ID, 'draft', 'Use Hargrove Hall north door.'),
    makeNotice(PENDING_NOTICE_ID, 'pending_approval', null),
    makeNotice(ACTIVE_NOTICE_ID, 'notice_active'),
  ]
  const spy = vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
    const url = String(input)
    const method = init?.method ?? 'GET'
    if (method === 'POST') {
      const parsed = init?.body ? JSON.parse(String(init.body)) : undefined
      posts.push({ url, method, body: parsed })
      if (opts.onPost) return opts.onPost(url, parsed)
      return json({ ok: true }, 200)
    }
    gets.push(url)
    if (url === `/api/console/cards/${CARD_ID}/notices`) {
      if (opts.notices instanceof Response) return opts.notices.clone()
      return json({ card_id: CARD_ID, notices: opts.notices ?? defaultNotices })
    }
    if (url === `/api/console/cards/${CARD_ID}/ledger`) {
      if (opts.ledger instanceof Response) return opts.ledger.clone()
      return json(opts.ledger ?? makeLedger(true))
    }
    if (url === `/api/console/cards/${CARD_ID}/late-disposition`) {
      if (opts.lateDisposition instanceof Response) return opts.lateDisposition.clone()
      return json(opts.lateDisposition ?? makeLateDisposition('resolved'))
    }
    return json({ detail: `unhandled ${url}` }, 404)
  })
  return { gets, posts, spy }
}

function SeatHarness({
  seatKey = 't-1|op-1|dean-rivera',
  show = true,
  cardId = CARD_ID,
}: {
  seatKey?: string
  show?: boolean
  cardId?: string
}) {
  const drafts = useSeatMemory(seatKey)
  return (
    <Drafts.Provider value={drafts}>
      {show ? <CardNoticeActions cardId={cardId} seat={SEAT} /> : <p>away</p>}
    </Drafts.Provider>
  )
}

async function holdPointer(btn: HTMLElement, ms = HOLD_MS) {
  vi.useFakeTimers({ shouldAdvanceTime: false })
  try {
    fireEvent.pointerDown(btn, { button: 0 })
    await act(async () => {
      await vi.advanceTimersByTimeAsync(ms)
    })
    fireEvent.pointerUp(btn)
  } finally {
    vi.useRealTimers()
  }
}

afterEach(() => {
  cleanup()
  vi.useRealTimers()
  vi.restoreAllMocks()
})

describe('CardNoticeActions — F5 header, clock, and layout invariants', () => {
  it('declares HOLD_MS = 900, renders F5 DRAFT mark once, uses data-safety-motion rings, and has zero inline styles', async () => {
    expect(HOLD_MS).toBe(900)
    mockWire()
    const { container } = render(
      <main className="console">
        <CardNoticeActions cardId={CARD_ID} seat={SEAT} />
      </main>,
    )
    await screen.findByText('DRAFT, not locked')
    expect(screen.getAllByText('DRAFT, not locked')).toHaveLength(1)
    const rings = container.querySelectorAll('.holdring[data-safety-motion][aria-hidden="true"]')
    expect(rings.length).toBeGreaterThanOrEqual(5)
    expect(container.querySelectorAll('[style]')).toHaveLength(0)
  })
})

describe('Control 1 — Withdraw approved notice', () => {
  it('shows only approved notices, refuses ZWSP/blank reason, cancels early hold, and posts strict { reason } after 900ms hold', async () => {
    const wire = mockWire({
      onPost: () => json({
        notice_id: APPROVED_NOTICE_ID,
        state: 'withdrawn',
        held_rows_withdrawn: 0,
        superseded_approval_id: '55555555-2222-4333-8444-555555555501',
      }),
    })
    render(
      <main className="console">
        <CardNoticeActions cardId={CARD_ID} seat={SEAT} />
      </main>,
    )

    const withdrawCard = await screen.findByRole('region', { name: 'Withdraw approved notice' })
    expect(withdrawCard.textContent).toContain(APPROVED_NOTICE_ID)
    expect(withdrawCard.textContent).not.toContain(DRAFT_NOTICE_ID)
    expect(withdrawCard.textContent).not.toContain(ACTIVE_NOTICE_ID)

    const reasonInput = within(withdrawCard).getByLabelText(/Why this approved notice is withdrawn/i) as HTMLInputElement
    const holdBtn = within(withdrawCard).getByRole('button', { name: /Hold to withdraw notice/i }) as HTMLButtonElement

    expect(holdBtn.disabled).toBe(true)

    // Invisible characters MUST NOT arm the button
    for (const invisible of ['   ', '\u200b', '\u200d', '\ufeff']) {
      fireEvent.change(reasonInput, { target: { value: invisible } })
      expect(holdBtn.disabled, `armed on ${JSON.stringify(invisible)}`).toBe(true)
    }

    fireEvent.change(reasonInput, { target: { value: 'Facilities confirmed false alarm before dispatch' } })
    expect(holdBtn.disabled).toBe(false)

    // Early release, pointerLeave, pointerCancel, blur, Space keyUp cancel hold
    vi.useFakeTimers({ shouldAdvanceTime: false })
    fireEvent.pointerDown(holdBtn, { button: 0 })
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS - 100) })
    fireEvent.pointerUp(holdBtn)
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS) })
    expect(wire.posts).toHaveLength(0)

    fireEvent.pointerDown(holdBtn, { button: 0 })
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS - 200) })
    fireEvent.pointerLeave(holdBtn)
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS) })
    expect(wire.posts).toHaveLength(0)

    fireEvent.pointerDown(holdBtn, { button: 0 })
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS - 200) })
    fireEvent.pointerCancel(holdBtn)
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS) })
    expect(wire.posts).toHaveLength(0)

    fireEvent.keyDown(holdBtn, { key: ' ' })
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS - 200) })
    fireEvent.blur(holdBtn)
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS) })
    expect(wire.posts).toHaveLength(0)
    vi.useRealTimers()

    // Full 900ms hold commits exact payload
    await holdPointer(holdBtn, HOLD_MS)
    await waitFor(() => expect(wire.posts).toHaveLength(1))
    expect(wire.posts[0]).toEqual({
      url: `/api/console/notices/${APPROVED_NOTICE_ID}/withdraw`,
      method: 'POST',
      body: { reason: 'Facilities confirmed false alarm before dispatch' },
    })
    await waitFor(() => {
      const freshCard = screen.getByRole('region', { name: 'Withdraw approved notice' })
      const freshInput = within(freshCard).getByLabelText(/Why this approved notice is withdrawn/i) as HTMLInputElement
      expect(freshInput.value).toBe('')
    })
    expect(screen.getByText(/Notice withdrawn/i)).toBeTruthy()
  })

  it('preserves draft and surfaces 409 / 422 / 403 refusals cleanly without blank banners', async () => {
    let call = 0
    mockWire({
      onPost: () => {
        call += 1
        if (call === 1) return json({ detail: 'notice is already dispatching' }, 409)
        if (call === 2) return json({ detail: '\u200b' }, 422)
        return json({ detail: { code: 'shield_seat', message: 'shield seat may not withdraw notices' } }, 403)
      },
    })
    render(
      <main className="console">
        <CardNoticeActions cardId={CARD_ID} seat={SEAT} />
      </main>,
    )

    const withdrawCard = await screen.findByRole('region', { name: 'Withdraw approved notice' })
    const reasonInput = within(withdrawCard).getByLabelText(/Why this approved notice is withdrawn/i) as HTMLInputElement
    const holdBtn = within(withdrawCard).getByRole('button', { name: /Hold to withdraw notice/i }) as HTMLButtonElement

    fireEvent.change(reasonInput, { target: { value: 'Wrong campus wing listed' } })
    await holdPointer(holdBtn, HOLD_MS)
    await waitFor(() => {
      const freshCard = screen.getByRole('region', { name: 'Withdraw approved notice' })
      expect(within(freshCard).getByRole('status').textContent).toContain('notice is already dispatching')
    })
    const withdrawCardAfter409 = screen.getByRole('region', { name: 'Withdraw approved notice' })
    const reasonInputAfter409 = within(withdrawCardAfter409).getByLabelText(/Why this approved notice is withdrawn/i) as HTMLInputElement
    const holdBtnAfter409 = within(withdrawCardAfter409).getByRole('button', { name: /Hold to withdraw notice/i }) as HTMLButtonElement
    // Draft preserved on 409!
    expect(reasonInputAfter409.value).toBe('Wrong campus wing listed')

    // Typing clears stale refusal immediately
    fireEvent.change(reasonInputAfter409, { target: { value: 'Wrong campus wing listed — updated' } })
    expect(within(withdrawCardAfter409).queryByRole('status')).toBeNull()

    // Blank/invisible 422 detail falls back to honest visible refusal (DON'T 6)
    await holdPointer(holdBtnAfter409, HOLD_MS)
    await waitFor(() => {
      expect(within(withdrawCardAfter409).getByRole('status').textContent).toContain('(422)')
    })
    expect(reasonInputAfter409.value).toBe('Wrong campus wing listed — updated')

    // Structured 403 detail.message surfaced verbatim
    await holdPointer(holdBtnAfter409, HOLD_MS)
    await waitFor(() => {
      expect(within(withdrawCardAfter409).getByRole('status').textContent).toContain('shield seat may not withdraw notices')
    })
    expect(reasonInputAfter409.value).toBe('Wrong campus wing listed — updated')
  })
})

describe('Control 2 — Draft instruction line', () => {
  it('shows draft & pending_approval notices only, saves a visible line, and clears with explicit confirmation { line: null }', async () => {
    const wire = mockWire({
      onPost: (_url, body) => {
        const b = body as { line: string | null }
        return json({ notice_id: DRAFT_NOTICE_ID, instruction: b.line, typed_by: SEAT.handle })
      },
    })
    render(
      <main className="console">
        <CardNoticeActions cardId={CARD_ID} seat={SEAT} />
      </main>,
    )

    const instCard = await screen.findByRole('region', { name: 'Draft instruction line' })
    expect(instCard.textContent).toContain(DRAFT_NOTICE_ID)
    expect(instCard.textContent).toContain(PENDING_NOTICE_ID)
    expect(instCard.textContent).not.toContain(APPROVED_NOTICE_ID)
    expect(instCard.textContent).not.toContain(ACTIVE_NOTICE_ID)

    const draftRow = instCard.querySelector(`[data-notice-id="${DRAFT_NOTICE_ID}"]`) as HTMLElement
    expect(draftRow).toBeTruthy()
    expect(draftRow.textContent).toContain('Use Hargrove Hall north door.')

    const lineInput = within(draftRow).getByLabelText(/Operator instruction line/i) as HTMLInputElement
    const saveBtn = within(draftRow).getByRole('button', { name: /Hold to save instruction/i }) as HTMLButtonElement
    expect(saveBtn.disabled).toBe(true)

    // ZWSP must not arm save
    fireEvent.change(lineInput, { target: { value: '\u200b' } })
    expect(saveBtn.disabled).toBe(true)

    fireEvent.change(lineInput, { target: { value: 'Avoid the east walkway until facilities clears the line.' } })
    expect(saveBtn.disabled).toBe(false)

    // Save via hold
    await holdPointer(saveBtn, HOLD_MS)
    await waitFor(() => expect(wire.posts).toHaveLength(1))
    expect(wire.posts[0]).toEqual({
      url: `/api/console/notices/${DRAFT_NOTICE_ID}/instruction`,
      method: 'POST',
      body: { line: 'Avoid the east walkway until facilities clears the line.' },
    })
    await waitFor(() => {
      const freshInstCard = screen.getByRole('region', { name: 'Draft instruction line' })
      const freshDraftRow = freshInstCard.querySelector(`[data-notice-id="${DRAFT_NOTICE_ID}"]`) as HTMLElement
      expect(freshDraftRow).toBeTruthy()
      const freshLineInput = within(freshDraftRow).getByLabelText(/Operator instruction line/i) as HTMLInputElement
      expect(freshLineInput.value).toBe('')
    })

    // Clear with explicit confirmation step (click -> Confirm)
    const freshInstCard = screen.getByRole('region', { name: 'Draft instruction line' })
    const freshDraftRow = freshInstCard.querySelector(`[data-notice-id="${DRAFT_NOTICE_ID}"]`) as HTMLElement
    const clearBtn = within(freshDraftRow).getByRole('button', { name: /Hold to clear instruction/i })
    fireEvent.click(clearBtn)
    const confirmClear = within(freshDraftRow).getByRole('button', { name: /Confirm: clear instruction/i })
    fireEvent.click(confirmClear)

    await waitFor(() => expect(wire.posts).toHaveLength(2))
    expect(wire.posts[1]).toEqual({
      url: `/api/console/notices/${DRAFT_NOTICE_ID}/instruction`,
      method: 'POST',
      body: { line: null },
    })
  })

  it('surfaces 422 PII refusal and 409 already-approved refusal while preserving typed line', async () => {
    let call = 0
    mockWire({
      onPost: () => {
        call += 1
        if (call === 1) return json({ detail: 'person data detected in the operator typed line: phone' }, 422)
        return json({ detail: 'cannot change notice content after approval' }, 409)
      },
    })
    render(
      <main className="console">
        <CardNoticeActions cardId={CARD_ID} seat={SEAT} />
      </main>,
    )

    const instCard = await screen.findByRole('region', { name: 'Draft instruction line' })
    const draftRow = instCard.querySelector(`[data-notice-id="${DRAFT_NOTICE_ID}"]`) as HTMLElement
    const lineInput = within(draftRow).getByLabelText(/Operator instruction line/i) as HTMLInputElement
    const saveBtn = within(draftRow).getByRole('button', { name: /Hold to save instruction/i })

    fireEvent.change(lineInput, { target: { value: 'Call campus desk 555-0199 for escort' } })
    await holdPointer(saveBtn, HOLD_MS)
    await waitFor(() => {
      expect(within(draftRow).getByRole('status').textContent).toContain('person data detected')
    })
    expect(lineInput.value).toBe('Call campus desk 555-0199 for escort')

    await holdPointer(saveBtn, HOLD_MS)
    await waitFor(() => {
      const freshInstCard = screen.getByRole('region', { name: 'Draft instruction line' })
      const freshDraftRow = freshInstCard.querySelector(`[data-notice-id="${DRAFT_NOTICE_ID}"]`) as HTMLElement
      expect(within(freshDraftRow).getByRole('status').textContent).toContain('cannot change notice content after approval')
    })
    const freshInstCard = screen.getByRole('region', { name: 'Draft instruction line' })
    const freshDraftRow = freshInstCard.querySelector(`[data-notice-id="${DRAFT_NOTICE_ID}"]`) as HTMLElement
    const freshLineInput = within(freshDraftRow).getByLabelText(/Operator instruction line/i) as HTMLInputElement
    expect(freshLineInput.value).toBe('Call campus desk 555-0199 for escort')
  })
})

describe('Control 3 & 4 — Record correction & Open confession notice handoff', () => {
  it('refuses ZWSP reason, validates UUID/member refs, posts strict correction payload, displays returned event_id, and prefills Confession', async () => {
    const wire = mockWire({
      onPost: (url) => {
        if (url.endsWith('/corrections')) {
          return json({
            event_id: NEW_CORRECTION_ID,
            staged: true,
            harm_correction: true,
            issued_by: SEAT.handle,
          })
        }
        return json({
          notice_id: CONFESSION_NOTICE_ID,
          state: 'approved',
          approved_by: SEAT.handle,
          authorized_by: SEAT.handle,
        })
      },
    })
    render(
      <main className="console">
        <CardNoticeActions cardId={CARD_ID} seat={SEAT} />
      </main>,
    )

    const corrCard = await screen.findByRole('region', { name: 'Record correction' })
    expect(screen.getByRole('region', { name: 'Open confession notice' })).toBeTruthy()

    const eventSelect = within(corrCard).getByLabelText(/Select sealed event/i)
    const eventInput = within(corrCard).getByLabelText(/Corrected event ID/i) as HTMLInputElement
    const noticeSelect = within(corrCard).getByLabelText(/Corrected notice/i) as HTMLSelectElement
    const harmedInput = within(corrCard).getByLabelText(/Harmed recipient refs/i) as HTMLInputElement
    const reasonInput = within(corrCard).getByLabelText(/Why the record is being corrected/i) as HTMLInputElement
    const corrHold = within(corrCard).getByRole('button', { name: /Hold to record correction/i }) as HTMLButtonElement

    expect(corrHold.disabled).toBe(true)

    fireEvent.change(eventSelect, { target: { value: EVENT_NOTICE_ID } })
    expect(eventInput.value).toBe(EVENT_NOTICE_ID)

    fireEvent.change(noticeSelect, { target: { value: ACTIVE_NOTICE_ID } })
    fireEvent.change(harmedInput, { target: { value: 'member-cadwell-01, member-cadwell-02' } })

    // ZWSP reason stays disarmed
    fireEvent.change(reasonInput, { target: { value: '\u200b' } })
    expect(corrHold.disabled).toBe(true)

    fireEvent.change(reasonInput, { target: { value: 'Earlier guidance named the wrong shelter wing' } })
    expect(corrHold.disabled).toBe(false)

    // Invalid harmed ref (>64 chars) disarms and warns
    fireEvent.change(harmedInput, { target: { value: 'x'.repeat(65) } })
    expect(corrHold.disabled).toBe(true)

    fireEvent.change(harmedInput, { target: { value: 'member-cadwell-01, member-cadwell-02' } })
    expect(corrHold.disabled).toBe(false)

    await holdPointer(corrHold, HOLD_MS)
    await waitFor(() => expect(wire.posts).toHaveLength(1))
    expect(wire.posts[0]).toEqual({
      url: `/api/console/cards/${CARD_ID}/corrections`,
      method: 'POST',
      body: {
        reason: 'Earlier guidance named the wrong shelter wing',
        corrects_event_id: EVENT_NOTICE_ID,
        corrects_notice_id: ACTIVE_NOTICE_ID,
        harmed_recipients: ['member-cadwell-01', 'member-cadwell-02'],
      },
    })

    // Returned event_id displayed AND prefilled into Confession below!
    await waitFor(() => {
      expect(screen.getByText(new RegExp(NEW_CORRECTION_ID))).toBeTruthy()
      const settledConf = screen.getByRole('region', { name: 'Open confession notice' })
      const input = within(settledConf).getByLabelText(/Correction event ID/i) as HTMLInputElement
      expect(input.value).toBe(NEW_CORRECTION_ID)
    })
    const settledCorrCard = screen.getByRole('region', { name: 'Record correction' })
    const settledReasonInput = within(settledCorrCard).getByLabelText(/Why the record is being corrected/i) as HTMLInputElement
    expect(settledReasonInput.value).toBe('')

    // Control 4: Open confession notice — naive timestamp refused client-side, tz-aware accepted
    const settledConfCard = screen.getByRole('region', { name: 'Open confession notice' })
    const expiryInput = within(settledConfCard).getByLabelText(/Confession expiry/i) as HTMLInputElement
    const confHold = within(settledConfCard).getByRole('button', { name: /Hold to authorize confession/i }) as HTMLButtonElement
    expect(confHold.disabled).toBe(true)

    // Naive timestamp (no Z or offset) must stay disarmed and explain why
    fireEvent.change(expiryInput, { target: { value: '2026-12-22T18:00:00' } })
    expect(confHold.disabled).toBe(true)
    expect(settledConfCard.textContent).toMatch(/timezone offset/i)

    // TZ-aware timestamp arms HoldToSign
    fireEvent.change(expiryInput, { target: { value: '2026-12-22T18:00:00+00:00' } })
    expect(confHold.disabled).toBe(false)

    await holdPointer(confHold, HOLD_MS)
    await waitFor(() => expect(wire.posts).toHaveLength(2))
    expect(wire.posts[1]).toEqual({
      url: `/api/console/cards/${CARD_ID}/confessions`,
      method: 'POST',
      body: {
        correction_event_id: NEW_CORRECTION_ID,
        expiry: '2026-12-22T18:00:00+00:00',
      },
    })
    // Strict: NO reason key sent to /confessions
    expect(Object.keys(wire.posts[1].body as Record<string, unknown>).sort()).toEqual([
      'correction_event_id',
      'expiry',
    ])
    await waitFor(() => {
      const freshConfCard = screen.getByRole('region', { name: 'Open confession notice' })
      const freshConfEvent = within(freshConfCard).getByLabelText(/Correction event ID/i) as HTMLInputElement
      const freshExpiry = within(freshConfCard).getByLabelText(/Confession expiry/i) as HTMLInputElement
      expect(freshConfEvent.value).toBe('')
      expect(freshExpiry.value).toBe('')
    })
    expect(screen.getByText(new RegExp(CONFESSION_NOTICE_ID))).toBeTruthy()
  })

  it('handles staging-only correction response honestly without inventing event_id, and surfaces 422/409 confession refusals', async () => {
    let confCalls = 0
    mockWire({
      onPost: (url) => {
        if (url.endsWith('/corrections')) {
          return json({ staged: true, harm_correction: true, issued_by: SEAT.handle })
        }
        confCalls += 1
        if (confCalls === 1) {
          return json({ detail: 'a confession expiry cannot already have passed' }, 422)
        }
        return json({ detail: 'this correction has already been confessed' }, 409)
      },
    })
    render(
      <main className="console">
        <CardNoticeActions cardId={CARD_ID} seat={SEAT} />
      </main>,
    )

    const corrCard = await screen.findByRole('region', { name: 'Record correction' })
    fireEvent.change(within(corrCard).getByLabelText(/Corrected event ID/i), {
      target: { value: EVENT_REPORT_ID },
    })
    fireEvent.change(within(corrCard).getByLabelText(/Why the record is being corrected/i), {
      target: { value: 'Staging check correction' },
    })
    await holdPointer(within(corrCard).getByRole('button', { name: /Hold to record correction/i }), HOLD_MS)
    await waitFor(() => {
      expect(screen.getByText(/Correction staged by dean-rivera/i)).toBeTruthy()
    })

    // Confession 422 & 409 preserve drafts
    const confCard = await screen.findByRole('region', { name: 'Open confession notice' })
    const confSelect = within(confCard).getByLabelText(/Select folded correction/i)
    const confEventInput = within(confCard).getByLabelText(/Correction event ID/i) as HTMLInputElement
    const expiryInput = within(confCard).getByLabelText(/Confession expiry/i) as HTMLInputElement
    const confHold = within(confCard).getByRole('button', { name: /Hold to authorize confession/i })

    fireEvent.change(confSelect, { target: { value: EVENT_CORRECTION_ID } })
    expect(confEventInput.value).toBe(EVENT_CORRECTION_ID)
    fireEvent.change(expiryInput, { target: { value: '2026-01-01T00:00:00Z' } })

    await holdPointer(confHold, HOLD_MS)
    await waitFor(() => {
      expect(within(confCard).getByRole('status').textContent).toContain('cannot already have passed')
    })
    expect(confEventInput.value).toBe(EVENT_CORRECTION_ID)
    expect(expiryInput.value).toBe('2026-01-01T00:00:00Z')

    fireEvent.change(expiryInput, { target: { value: '2026-12-23T00:00:00Z' } })
    await holdPointer(confHold, HOLD_MS)
    await waitFor(() => {
      const freshConfCard = screen.getByRole('region', { name: 'Open confession notice' })
      expect(within(freshConfCard).getByRole('status').textContent).toContain('already been confessed')
    })
    const freshConfCard = screen.getByRole('region', { name: 'Open confession notice' })
    const freshConfEventInput = within(freshConfCard).getByLabelText(/Correction event ID/i) as HTMLInputElement
    const freshExpiryInput = within(freshConfCard).getByLabelText(/Confession expiry/i) as HTMLInputElement
    expect(freshConfEventInput.value).toBe(EVENT_CORRECTION_ID)
    expect(freshExpiryInput.value).toBe('2026-12-23T00:00:00Z')
  })
})

describe('Control 5 — Reopen terminal card', () => {
  it('arms for terminal cards with visible reason, refuses ZWSP, and posts strict { reason } on 900ms hold', async () => {
    const wire = mockWire({
      lateDisposition: makeLateDisposition('closed_unverified'),
      onPost: () => json({
        card_id: CARD_ID,
        base: 'reopened_for_correction',
        prior_terminal: 'closed_unverified',
        reopened_by: SEAT.handle,
      }),
    })
    render(
      <main className="console">
        <CardNoticeActions cardId={CARD_ID} seat={SEAT} />
      </main>,
    )

    const reopenCard = await screen.findByRole('region', { name: 'Reopen terminal card' })
    expect(reopenCard.textContent).toContain('closed_unverified')

    const reasonInput = within(reopenCard).getByLabelText(/Why this closed card must be reopened/i) as HTMLInputElement
    const holdBtn = within(reopenCard).getByRole('button', { name: /Hold to reopen card/i }) as HTMLButtonElement

    expect(holdBtn.disabled).toBe(true)
    fireEvent.change(reasonInput, { target: { value: '\u200b' } })
    expect(holdBtn.disabled).toBe(true)

    fireEvent.change(reasonInput, { target: { value: 'New harm report linked to earlier notice' } })
    expect(holdBtn.disabled).toBe(false)

    await holdPointer(holdBtn, HOLD_MS)
    await waitFor(() => expect(wire.posts).toHaveLength(1))
    expect(wire.posts[0]).toEqual({
      url: `/api/console/cards/${CARD_ID}/reopen`,
      method: 'POST',
      body: { reason: 'New harm report linked to earlier notice' },
    })
    await waitFor(() => {
      const freshReopenCard = screen.getByRole('region', { name: 'Reopen terminal card' })
      const freshInput = within(freshReopenCard).getByLabelText(/Why this closed card must be reopened/i) as HTMLInputElement
      expect(freshInput.value).toBe('')
    })
    expect(screen.getByText(/Card reopened for correction/i)).toBeTruthy()
  })

  it('withholds reopen control when card is confirmed active', async () => {
    mockWire({ lateDisposition: makeLateDisposition('active') })
    render(
      <main className="console">
        <CardNoticeActions cardId={CARD_ID} seat={SEAT} />
      </main>,
    )

    const reopenCard = await screen.findByRole('region', { name: 'Reopen terminal card' })
    expect(reopenCard.textContent).toContain('active')
    expect(within(reopenCard).queryByRole('button', { name: /Hold to reopen card/i })).toBeNull()
  })

  it('surfaces 409 cleanly and keeps draft when card state preflight is unavailable (404)', async () => {
    mockWire({
      lateDisposition: json({ detail: 'not found' }, 404),
      onPost: () => json({ detail: "card is 'active': reopens only from terminal states" }, 409),
    })
    render(
      <main className="console">
        <CardNoticeActions cardId={CARD_ID} seat={SEAT} />
      </main>,
    )

    const reopenCard = await screen.findByRole('region', { name: 'Reopen terminal card' })
    const reasonInput = within(reopenCard).getByLabelText(/Why this closed card must be reopened/i) as HTMLInputElement
    const holdBtn = within(reopenCard).getByRole('button', { name: /Hold to reopen card/i })

    fireEvent.change(reasonInput, { target: { value: 'Checking reopen refusal' } })
    await holdPointer(holdBtn, HOLD_MS)
    await waitFor(() => {
      const freshReopenCard = screen.getByRole('region', { name: 'Reopen terminal card' })
      expect(within(freshReopenCard).getByRole('status').textContent).toContain("card is 'active'")
    })
    const freshReopenCard = screen.getByRole('region', { name: 'Reopen terminal card' })
    const freshReasonInput = within(freshReopenCard).getByLabelText(/Why this closed card must be reopened/i) as HTMLInputElement
    expect(freshReasonInput.value).toBe('Checking reopen refusal')
  })
})

describe('Degradation, seat memory, unmount safety, and collapsed disclosure', () => {
  it('degrades cleanly on 403 shield seat and 404 missing card without showing fake controls', async () => {
    mockWire({
      notices: json({ detail: 'shield seats may not read card notices' }, 403),
      ledger: json({ detail: 'shield seats may not read card ledger' }, 403),
      lateDisposition: json({ detail: 'shield seats may not read late disposition' }, 403),
    })
    const view403 = render(
      <main className="console">
        <CardNoticeActions cardId={CARD_ID} seat={SEAT} />
      </main>,
    )
    await waitFor(() => {
      expect(view403.container.textContent).toContain('shield seats may not read')
    })
    expect(view403.container.querySelectorAll('.signhold')).toHaveLength(0)
    view403.unmount()

    vi.restoreAllMocks()
    mockWire({
      notices: json({ detail: 'no card readable from this seat' }, 404),
      ledger: json({ detail: 'no card readable from this seat' }, 404),
      lateDisposition: json({ detail: 'no card readable from this seat' }, 404),
    })
    const view404 = render(
      <main className="console">
        <CardNoticeActions cardId={CARD_ID} seat={SEAT} />
      </main>,
    )
    await waitFor(() => {
      expect(view404.container.textContent).toContain('no card readable from this seat')
    })
    expect(view404.container.querySelectorAll('.signhold')).toHaveLength(0)
  })

  it('persists useDraft across remount after 409 refusal and clears only on 2xx success', async () => {
    let status = 409
    mockWire({
      onPost: () => (status === 409
        ? json({ detail: 'conflict while withdrawing' }, 409)
        : json({ notice_id: APPROVED_NOTICE_ID, state: 'withdrawn' }, 200)),
    })

    const { rerender } = render(
      <SeatMemoryScope>
        <main className="console">
          <SeatHarness show />
        </main>
      </SeatMemoryScope>,
    )

    const withdrawCard1 = await screen.findByRole('region', { name: 'Withdraw approved notice' })
    const input1 = within(withdrawCard1).getByLabelText(/Why this approved notice is withdrawn/i) as HTMLInputElement
    fireEvent.change(input1, { target: { value: 'Hold draft across remount' } })
    await holdPointer(within(withdrawCard1).getByRole('button', { name: /Hold to withdraw notice/i }), HOLD_MS)
    await waitFor(() => {
      const freshCard = screen.getByRole('region', { name: 'Withdraw approved notice' })
      expect(within(freshCard).getByRole('status').textContent).toContain('conflict while withdrawing')
    })

    // Unmount and remount inside SeatMemoryScope — unsent draft must come back
    rerender(
      <SeatMemoryScope>
        <main className="console">
          <SeatHarness show={false} />
        </main>
      </SeatMemoryScope>,
    )
    rerender(
      <SeatMemoryScope>
        <main className="console">
          <SeatHarness show />
        </main>
      </SeatMemoryScope>,
    )

    const withdrawCard2 = await screen.findByRole('region', { name: 'Withdraw approved notice' })
    const input2 = within(withdrawCard2).getByLabelText(/Why this approved notice is withdrawn/i) as HTMLInputElement
    expect(input2.value).toBe('Hold draft across remount')

    // Now succeed 200 — draft MUST be cleared in seat memory
    status = 200
    await holdPointer(within(withdrawCard2).getByRole('button', { name: /Hold to withdraw notice/i }), HOLD_MS)
    await waitFor(() => {
      const freshCard = screen.getByRole('region', { name: 'Withdraw approved notice' })
      const freshInput = within(freshCard).getByLabelText(/Why this approved notice is withdrawn/i) as HTMLInputElement
      expect(freshInput.value).toBe('')
    })

    rerender(
      <SeatMemoryScope>
        <main className="console">
          <SeatHarness show={false} />
        </main>
      </SeatMemoryScope>,
    )
    rerender(
      <SeatMemoryScope>
        <main className="console">
          <SeatHarness show />
        </main>
      </SeatMemoryScope>,
    )
    const withdrawCard3 = await screen.findByRole('region', { name: 'Withdraw approved notice' })
    const input3 = within(withdrawCard3).getByLabelText(/Why this approved notice is withdrawn/i) as HTMLInputElement
    expect(input3.value).toBe('')
  })

  it('never fires on unmount during active hold and never double-fires while sending', async () => {
    let resolvePost!: (r: Response) => void
    const wire = mockWire({
      onPost: () => new Promise<Response>((resolve) => { resolvePost = resolve }),
    })

    const { unmount } = render(
      <main className="console">
        <CardNoticeActions cardId={CARD_ID} seat={SEAT} />
      </main>,
    )
    const withdrawCard = await screen.findByRole('region', { name: 'Withdraw approved notice' })
    fireEvent.change(within(withdrawCard).getByLabelText(/Why this approved notice is withdrawn/i), {
      target: { value: 'Unmount mid-hold check' },
    })
    const holdBtn = within(withdrawCard).getByRole('button', { name: /Hold to withdraw notice/i })

    vi.useFakeTimers({ shouldAdvanceTime: false })
    fireEvent.pointerDown(holdBtn, { button: 0 })
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS - 300) })
    unmount()
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS * 2) })
    vi.useRealTimers()
    expect(wire.posts).toHaveLength(0)

    // Single-flight check while in-flight
    render(
      <main className="console">
        <CardNoticeActions cardId={CARD_ID} seat={SEAT} />
      </main>,
    )
    const withdrawCard2 = await screen.findByRole('region', { name: 'Withdraw approved notice' })
    fireEvent.change(within(withdrawCard2).getByLabelText(/Why this approved notice is withdrawn/i), {
      target: { value: 'Single flight check' },
    })
    const holdBtn2 = within(withdrawCard2).getByRole('button', { name: /Hold to withdraw notice/i }) as HTMLButtonElement
    await holdPointer(holdBtn2, HOLD_MS)
    await waitFor(() => expect(wire.posts).toHaveLength(1))
    expect(holdBtn2.disabled).toBe(true)

    await holdPointer(holdBtn2, HOLD_MS)
    expect(wire.posts).toHaveLength(1)

    await act(async () => {
      resolvePost(json({ notice_id: APPROVED_NOTICE_ID, state: 'withdrawn' }))
    })
  })

  it('defers fetches when mounted collapsed and loads all 5 controls once opened', async () => {
    const wire = mockWire()
    const { container } = render(
      <main className="console">
        <CardNoticeActions cardId={CARD_ID} seat={SEAT} collapsed />
      </main>,
    )
    expect(wire.gets).toHaveLength(0)
    const details = container.querySelector('details') as HTMLDetailsElement
    expect(details).toBeTruthy()
    expect(details.open).toBe(false)

    details.open = true
    fireEvent(details, new Event('toggle'))

    await screen.findByRole('region', { name: 'Withdraw approved notice' })
    expect(screen.getByRole('region', { name: 'Draft instruction line' })).toBeTruthy()
    expect(screen.getByRole('region', { name: 'Record correction' })).toBeTruthy()
    expect(screen.getByRole('region', { name: 'Open confession notice' })).toBeTruthy()
    expect(screen.getByRole('region', { name: 'Reopen terminal card' })).toBeTruthy()
    expect(wire.gets).toContain(`/api/console/cards/${CARD_ID}/notices`)
    expect(wire.gets).toContain(`/api/console/cards/${CARD_ID}/ledger`)
  })

  it('degrades gracefully when notices returns 404 (no notices drafted) while ledger returns 200, and when seat is null', async () => {
    mockWire({ notices: json({ detail: 'no notice yet' }, 404) })
    const { rerender, container } = render(
      <main className="console">
        <CardNoticeActions cardId={CARD_ID} seat={SEAT} />
      </main>,
    )
    const withdrawCard = await screen.findByRole('region', { name: 'Withdraw approved notice' })
    expect(withdrawCard.textContent).toContain('No approved notices on this card to withdraw.')
    expect(screen.getByRole('region', { name: 'Record correction' })).toBeTruthy()
    expect(screen.getByRole('region', { name: 'Open confession notice' })).toBeTruthy()
    expect(screen.getByRole('region', { name: 'Reopen terminal card' })).toBeTruthy()

    rerender(
      <main className="console">
        <CardNoticeActions cardId={CARD_ID} seat={null} />
      </main>,
    )
    expect(container.textContent).toContain('Sign in to act on this card.')
    expect(container.querySelectorAll('.signhold')).toHaveLength(0)
  })

  it('recovers from transient 500 read failure via Refresh and resets status across card switch', async () => {
    const OTHER_CARD = '99999999-2222-4333-8444-555555555555'
    let fail = true
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (init?.method === 'POST') {
        return json({ event_id: NEW_CORRECTION_ID, staged: true, harm_correction: true, issued_by: SEAT.handle })
      }
      if (fail) return json({ detail: 'temporary store failure' }, 500)
      if (url.endsWith('/notices')) return json({ card_id: url.includes(OTHER_CARD) ? OTHER_CARD : CARD_ID, notices: [] })
      if (url.endsWith('/ledger')) return json({ ...makeLedger(true), card_id: url.includes(OTHER_CARD) ? OTHER_CARD : CARD_ID })
      if (url.endsWith('/late-disposition')) return json(makeLateDisposition('resolved'))
      return json({ detail: 'not found' }, 404)
    })

    const { rerender } = render(
      <main className="console">
        <CardNoticeActions cardId={CARD_ID} seat={SEAT} />
      </main>,
    )
    const refreshBtn = await screen.findByRole('button', { name: 'Refresh' })
    fail = false
    fireEvent.click(refreshBtn)

    const corrCard = await screen.findByRole('region', { name: 'Record correction' })
    fireEvent.change(within(corrCard).getByLabelText(/Corrected event ID/i), {
      target: { value: EVENT_REPORT_ID },
    })
    fireEvent.change(within(corrCard).getByLabelText(/Why the record is being corrected/i), {
      target: { value: 'Card 1 correction' },
    })
    await holdPointer(within(corrCard).getByRole('button', { name: /Hold to record correction/i }), HOLD_MS)
    await screen.findByText(new RegExp(NEW_CORRECTION_ID))

    // Switch cardId: stale status and handoff must clear cleanly
    rerender(
      <main className="console">
        <CardNoticeActions cardId={OTHER_CARD} seat={SEAT} />
      </main>,
    )
    await screen.findByRole('region', { name: 'Open confession notice' })
    expect(screen.queryByText(new RegExp(NEW_CORRECTION_ID))).toBeNull()
    const confInput = within(screen.getByRole('region', { name: 'Open confession notice' }))
      .getByLabelText(/Correction event ID/i) as HTMLInputElement
    expect(confInput.value).toBe('')
  })

  it('passes axe-core accessibility audit when open and when collapsed', async () => {
    mockWire()
    const { container, unmount } = render(
      <main className="console">
        <CardNoticeActions cardId={CARD_ID} seat={SEAT} />
      </main>,
    )
    await screen.findByRole('region', { name: 'Withdraw approved notice' })
    const openResult = await axe.run(container, { resultTypes: ['violations'] })
    expect(openResult.violations.map((v) => `${v.id}: ${v.help}`)).toEqual([])
    unmount()

    const collapsedView = render(
      <main className="console">
        <CardNoticeActions cardId={CARD_ID} seat={SEAT} collapsed />
      </main>,
    )
    const collapsedResult = await axe.run(collapsedView.container, { resultTypes: ['violations'] })
    expect(collapsedResult.violations.map((v) => `${v.id}: ${v.help}`)).toEqual([])
  })

  it('mounts inside ConsoleShell below CaseRoom and refreshes CaseRoom after a withdrawal', async () => {
    window.history.replaceState({}, '', `/console?card=${CARD_ID}`)
    let withdrawn = false
    let noticeGets = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (init?.method === 'POST' && url === `/api/console/notices/${APPROVED_NOTICE_ID}/withdraw`) {
        withdrawn = true
        return json({ notice_id: APPROVED_NOTICE_ID, state: 'withdrawn', held_rows_withdrawn: 0 })
      }
      if (url.endsWith('/session/whoami')) {
        return json({
          operator_id: 'op-1',
          handle: SEAT.handle,
          display_name: SEAT.display_name,
          tenant_id: 't-1',
          seat: 'Meridian Ridge University (synthetic) · Dean Rivera',
        })
      }
      if (url.endsWith('/send-posture/serious-event')) {
        return json({
          active: false, campus_wide_active: false, automation_suspended: false, episodes: [],
          this_seat: { posture_scope: 'campus_wide', may_activate_campus_wide: true, allowed_zones: [] },
        })
      }
      if (url.endsWith('/send-posture')) {
        return json({ sends_open: true, frozen_for_campus: false, thrown_by: null, reason: null, at: null, last_beat_at: null })
      }
      if (url.endsWith('/beat-alarm')) {
        return json({ page_id: null, raised_at: null, delivery: null, seat_ref: null, hold_scope: null, acknowledged_by: null, acknowledged_at: null, observer_looked_at: null })
      }
      if (url.endsWith('/escalations')) return json({ escalations: [] })
      if (url.endsWith('/quarantine')) return json({ quarantined: [] })
      if (url.endsWith('/queue')) {
        return json({ rows: [], total: 0, assist_banner: null, backlog: { waiting: 0, waiting_tripwire: 0, oldest_enqueued_at: null, waiting_deferred: 0 } })
      }
      if (url.endsWith('/dispatch')) return json({ pages: [], assignments: [], follow_ups: [] })
      if (url.endsWith('/record-requests')) return json({ detail: 'not shield' }, 403)
      if (url.endsWith('/appeals')) return json({ appeals: [] })
      if (url === `/api/console/cards/${CARD_ID}/notices`) {
        noticeGets += 1
        return json({
          card_id: CARD_ID,
          notices: [makeNotice(APPROVED_NOTICE_ID, withdrawn ? 'withdrawn' : 'approved')],
        })
      }
      if (url === `/api/console/cards/${CARD_ID}/holds`) {
        return json({ card_id: CARD_ID, overlay: 'none', live_overlays: [], unserved: [], in_flight: [], open_tasks: [], correction_holds: [], rest_holds: [] })
      }
      if (url === `/api/console/cards/${CARD_ID}/late-disposition`) return json(makeLateDisposition('resolved'))
      if (url === `/api/console/cards/${CARD_ID}/ledger`) return json(makeLedger(true))
      return json({ detail: `unhandled ${url}` }, 404)
    })

    const { container } = render(
      <SeatMemoryScope>
        <ConsoleShell />
      </SeatMemoryScope>,
    )

    await waitFor(() => expect(container.querySelector('section.caseroom')).toBeTruthy())
    const actionsSection = container.querySelector('section[aria-label="Card and notice actions"]') as HTMLElement
    expect(actionsSection).toBeTruthy()
    const details = actionsSection.querySelector('details') as HTMLDetailsElement
    details.open = true
    fireEvent(details, new Event('toggle'))

    const withdrawCard = await within(actionsSection).findByRole('region', { name: 'Withdraw approved notice' })
    const getsBefore = noticeGets
    fireEvent.change(within(withdrawCard).getByLabelText(/Why this approved notice is withdrawn/i), {
      target: { value: 'Withdrawn before wire send' },
    })
    await holdPointer(within(withdrawCard).getByRole('button', { name: /Hold to withdraw notice/i }), HOLD_MS)

    await waitFor(() => {
      expect(noticeGets).toBeGreaterThan(getsBefore)
      const freshWithdrawCard = within(actionsSection).getByRole('region', { name: 'Withdraw approved notice' })
      expect(within(freshWithdrawCard).getByText(/No approved notices on this card to withdraw\./)).toBeTruthy()
    })
    window.history.replaceState({}, '', '/')
  })

  // ── Round 2 Attacker Regression Tests (P0 + 6 P1 + 5 P2) ─────────────────

  it('[P0] shows amber refusal + Refresh (never calm zero) when /notices fails while /ledger succeeds', async () => {
    let noticesFail = true
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input) => {
      const url = String(input)
      if (url === `/api/console/cards/${CARD_ID}/notices`) {
        if (noticesFail) return json({ detail: 'notices store unavailable' }, 500)
        return json({ card_id: CARD_ID, notices: [makeNotice(APPROVED_NOTICE_ID, 'approved')] })
      }
      if (url === `/api/console/cards/${CARD_ID}/ledger`) return json(makeLedger(true))
      if (url === `/api/console/cards/${CARD_ID}/late-disposition`) return json(makeLateDisposition('resolved'))
      return json({ detail: `unhandled ${url}` }, 404)
    })

    render(
      <main className="console">
        <CardNoticeActions cardId={CARD_ID} seat={SEAT} />
      </main>,
    )

    const withdrawCard = await screen.findByRole('region', { name: 'Withdraw approved notice' })
    const instCard = screen.getByRole('region', { name: 'Draft instruction line' })
    const corrCard = screen.getByRole('region', { name: 'Record correction' })

    expect(withdrawCard.textContent).not.toContain('No approved notices on this card to withdraw.')
    expect(instCard.textContent).not.toContain('No draft or pending-approval notices on this card.')
    expect(withdrawCard.querySelector('.escrefused')?.textContent).toContain('notices store unavailable')
    expect(instCard.querySelector('.escrefused')?.textContent).toContain('notices store unavailable')
    expect(corrCard.querySelector('.escrefused')?.textContent).toContain('notices store unavailable')

    noticesFail = false
    fireEvent.click(within(withdrawCard).getByRole('button', { name: 'Refresh' }))

    await waitFor(() => {
      const freshWithdrawCard = screen.getByRole('region', { name: 'Withdraw approved notice' })
      expect(freshWithdrawCard.textContent).toContain(APPROVED_NOTICE_ID)
    })
  })

  it('[P0] shows amber refusal + Refresh in Controls 3 & 4 when /ledger fails while /notices succeeds', async () => {
    let ledgerFail = true
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input) => {
      const url = String(input)
      if (url === `/api/console/cards/${CARD_ID}/notices`) {
        return json({ card_id: CARD_ID, notices: [makeNotice(APPROVED_NOTICE_ID, 'approved')] })
      }
      if (url === `/api/console/cards/${CARD_ID}/ledger`) {
        if (ledgerFail) return json({ detail: 'ledger reader unavailable' }, 500)
        return json(makeLedger(true))
      }
      if (url === `/api/console/cards/${CARD_ID}/late-disposition`) return json(makeLateDisposition('resolved'))
      return json({ detail: `unhandled ${url}` }, 404)
    })

    render(
      <main className="console">
        <CardNoticeActions cardId={CARD_ID} seat={SEAT} />
      </main>,
    )

    const corrCard = await screen.findByRole('region', { name: 'Record correction' })
    const confCard = screen.getByRole('region', { name: 'Open confession notice' })

    expect(corrCard.querySelector('.escrefused')?.textContent).toContain('ledger reader unavailable')
    expect(confCard.querySelector('.escrefused')?.textContent).toContain('ledger reader unavailable')
    expect(within(corrCard).getByRole('button', { name: 'Refresh' })).toBeTruthy()
    expect(within(confCard).getByRole('button', { name: 'Refresh' })).toBeTruthy()

    ledgerFail = false
    fireEvent.click(within(confCard).getByRole('button', { name: 'Refresh' }))

    await waitFor(() => {
      const freshConfCard = screen.getByRole('region', { name: 'Open confession notice' })
      expect(within(freshConfCard).getByLabelText(/Select folded correction/i)).toBeTruthy()
    })
  })

  it('[P1] cancels open confirmstep and active hold immediately when draft input changes', async () => {
    const wire = mockWire()
    render(
      <main className="console">
        <CardNoticeActions cardId={CARD_ID} seat={SEAT} />
      </main>,
    )

    // 1. Withdraw: open confirmstep, then edit reason -> confirmstep closes!
    const withdrawCard = await screen.findByRole('region', { name: 'Withdraw approved notice' })
    const withdrawInput = within(withdrawCard).getByLabelText(/Why this approved notice is withdrawn/i)
    fireEvent.change(withdrawInput, { target: { value: 'Initial withdrawal reason' } })
    const withdrawHold = within(withdrawCard).getByRole('button', { name: /Hold to withdraw notice/i })
    fireEvent.click(withdrawHold)
    expect(within(withdrawCard).getByRole('button', { name: /Confirm: withdraw notice/i })).toBeTruthy()
    fireEvent.change(withdrawInput, { target: { value: 'Edited withdrawal reason' } })
    expect(within(withdrawCard).queryByRole('button', { name: /Confirm: withdraw notice/i })).toBeNull()

    // 2. Active hold timer cancelled when draft input changes mid-hold
    vi.useFakeTimers()
    fireEvent.pointerDown(withdrawHold, { button: 0 })
    await act(async () => { vi.advanceTimersByTime(450) })
    fireEvent.change(withdrawInput, { target: { value: 'Edited mid-hold' } })
    await act(async () => { vi.advanceTimersByTime(HOLD_MS) })
    expect(wire.posts).toHaveLength(0)
    vi.useRealTimers()

    // 3. Correction: changing any field (e.g. harmedRaw) closes confirmstep
    const corrCard = screen.getByRole('region', { name: 'Record correction' })
    fireEvent.change(within(corrCard).getByLabelText(/Corrected event ID/i), {
      target: { value: EVENT_REPORT_ID },
    })
    fireEvent.change(within(corrCard).getByLabelText(/Why the record is being corrected/i), {
      target: { value: 'Correction reason' },
    })
    fireEvent.click(within(corrCard).getByRole('button', { name: /Hold to record correction/i }))
    expect(within(corrCard).getByRole('button', { name: /Confirm: record correction/i })).toBeTruthy()
    fireEvent.change(within(corrCard).getByLabelText(/Harmed recipient refs/i), {
      target: { value: 'member-west-01' },
    })
    expect(within(corrCard).queryByRole('button', { name: /Confirm: record correction/i })).toBeNull()

    // 4. Confession: changing expiry closes confirmstep
    const confCard = screen.getByRole('region', { name: 'Open confession notice' })
    fireEvent.change(within(confCard).getByLabelText(/Correction event ID/i), {
      target: { value: EVENT_CORRECTION_ID },
    })
    fireEvent.change(within(confCard).getByLabelText(/Confession expiry/i), {
      target: { value: '2026-12-22T18:00:00Z' },
    })
    fireEvent.click(within(confCard).getByRole('button', { name: /Hold to authorize confession/i }))
    expect(within(confCard).getByRole('button', { name: /Confirm: authorize confession/i })).toBeTruthy()
    fireEvent.change(within(confCard).getByLabelText(/Confession expiry/i), {
      target: { value: '2026-12-23T18:00:00Z' },
    })
    expect(within(confCard).queryByRole('button', { name: /Confirm: authorize confession/i })).toBeNull()

    // 5. Reopen: changing reason closes confirmstep
    const reopenCard = screen.getByRole('region', { name: 'Reopen terminal card' })
    const reopenInput = within(reopenCard).getByLabelText(/Why this closed card must be reopened/i)
    fireEvent.change(reopenInput, { target: { value: 'Initial reopen reason' } })
    fireEvent.click(within(reopenCard).getByRole('button', { name: /Hold to reopen card/i }))
    expect(within(reopenCard).getByRole('button', { name: /Confirm: reopen card/i })).toBeTruthy()
    fireEvent.change(reopenInput, { target: { value: 'Edited reopen reason' } })
    expect(within(reopenCard).queryByRole('button', { name: /Confirm: reopen card/i })).toBeNull()
  })

  it('[P1] refreshes on sibling CaseRoom/Holds acts, via header Refresh, and on 409 stale refusal without dropping the refusal sentence', async () => {
    let phase = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (init?.method === 'POST' && url.endsWith('/withdraw')) {
        phase = 2
        return json({ detail: 'notice was already withdrawn by another seat' }, 409)
      }
      if (url === `/api/console/cards/${CARD_ID}/notices`) {
        if (phase === 0) return json({ card_id: CARD_ID, notices: [] })
        if (phase === 1) return json({ card_id: CARD_ID, notices: [makeNotice(APPROVED_NOTICE_ID, 'approved')] })
        return json({ card_id: CARD_ID, notices: [makeNotice(APPROVED_NOTICE_ID, 'withdrawn')] })
      }
      if (url === `/api/console/cards/${CARD_ID}/ledger`) return json(makeLedger(true))
      if (url === `/api/console/cards/${CARD_ID}/late-disposition`) return json(makeLateDisposition('resolved'))
      return json({ detail: `unhandled ${url}` }, 404)
    })

    function SiblingBridge() {
      const drafts = useSeatMemory('t-1|op-sibling|dean-rivera')
      return (
        <Drafts.Provider value={drafts}>
          <SiblingInner />
        </Drafts.Provider>
      )
    }

    function SiblingInner() {
      const [, markCaseRoom] = useActed(`caseroom:${CARD_ID}`)
      const [, markHolds] = useActed(`holds:${CARD_ID}`)
      return (
        <main className="console">
          <button type="button" onClick={() => { phase = 1; markCaseRoom() }}>
            Simulate CaseRoom approve
          </button>
          <button type="button" onClick={() => { markHolds() }}>
            Simulate Holds act
          </button>
          <CardNoticeActions cardId={CARD_ID} seat={SEAT} />
        </main>
      )
    }

    render(
      <SeatMemoryScope>
        <SiblingBridge />
      </SeatMemoryScope>,
    )

    const withdrawCard = await screen.findByRole('region', { name: 'Withdraw approved notice' })
    expect(withdrawCard.textContent).toContain('No approved notices on this card to withdraw.')
    // Header Refresh button exists when loaded
    const headerRefresh = screen.getByRole('button', { name: 'Refresh' })
    expect(headerRefresh).toBeTruthy()

    // Sibling CaseRoom act bumps caseroom:${CARD_ID} -> CardNoticeActions refreshes automatically
    fireEvent.click(screen.getByRole('button', { name: 'Simulate CaseRoom approve' }))
    await waitFor(() => {
      const freshWithdrawCard = screen.getByRole('region', { name: 'Withdraw approved notice' })
      expect(freshWithdrawCard.textContent).toContain(APPROVED_NOTICE_ID)
    })

    // Sibling Holds act and header Refresh both trigger fresh reads without losing layout
    fireEvent.click(screen.getByRole('button', { name: 'Simulate Holds act' }))
    const freshHeaderRefresh = await screen.findByRole('button', { name: 'Refresh' })
    fireEvent.click(freshHeaderRefresh)
    await waitFor(() => {
      const freshWithdrawCard = screen.getByRole('region', { name: 'Withdraw approved notice' })
      expect(freshWithdrawCard.textContent).toContain(APPROVED_NOTICE_ID)
    })

    // 409 refusal triggers refresh; notice unmounts, refusal stays visible!
    const liveWithdrawCard = screen.getByRole('region', { name: 'Withdraw approved notice' })
    fireEvent.change(within(liveWithdrawCard).getByLabelText(/Why this approved notice is withdrawn/i), {
      target: { value: 'Stale withdrawal attempt' },
    })
    await holdPointer(within(liveWithdrawCard).getByRole('button', { name: /Hold to withdraw notice/i }), HOLD_MS)

    await waitFor(() => {
      const settledWithdrawCard = screen.getByRole('region', { name: 'Withdraw approved notice' })
      expect(settledWithdrawCard.textContent).toContain('No approved notices on this card to withdraw.')
      expect(settledWithdrawCard.textContent).toContain('notice was already withdrawn by another seat')
    })
  })

  it('[P1] shows stale unlisted corrects_notice_id explicitly in select and allows clearing it to null', async () => {
    const STALE_NOTICE_ID = '22222222-2222-4333-8444-555555555599'
    const wire = mockWire({
      notices: [makeNotice(APPROVED_NOTICE_ID, 'approved')],
      onPost: () => json({ staged: true, harm_correction: false, issued_by: SEAT.handle }),
    })

    let seeded = false
    function SeededDraftHarness() {
      const drafts = useSeatMemory('t-1|op-stale|dean-rivera')
      if (drafts && !seeded) {
        seeded = true
        drafts.set(`cna:corr-notice:${CARD_ID}`, STALE_NOTICE_ID)
      }
      return (
        <Drafts.Provider value={drafts}>
          <main className="console">
            <CardNoticeActions cardId={CARD_ID} seat={SEAT} />
          </main>
        </Drafts.Provider>
      )
    }

    render(<SeededDraftHarness />)
    const corrCard = await screen.findByRole('region', { name: 'Record correction' })
    const noticeSelect = within(corrCard).getByLabelText(/Corrected notice/i) as HTMLSelectElement

    // Must NOT hide stale UUID behind "None"!
    expect(noticeSelect.value).toBe(STALE_NOTICE_ID)
    expect(noticeSelect.selectedOptions[0]?.textContent).toContain(STALE_NOTICE_ID)

    // Operator can visibly clear it back to None and submit null
    fireEvent.change(noticeSelect, { target: { value: '' } })
    expect(noticeSelect.value).toBe('')
    fireEvent.change(within(corrCard).getByLabelText(/Corrected event ID/i), {
      target: { value: EVENT_REPORT_ID },
    })
    fireEvent.change(within(corrCard).getByLabelText(/Why the record is being corrected/i), {
      target: { value: 'Cleared stale notice before signing' },
    })
    await holdPointer(within(corrCard).getByRole('button', { name: /Hold to record correction/i }), HOLD_MS)

    await waitFor(() => expect(wire.posts).toHaveLength(1))
    expect(wire.posts[0].body).toEqual({
      reason: 'Cleared stale notice before signing',
      corrects_event_id: EVENT_REPORT_ID,
      corrects_notice_id: null,
      harmed_recipients: [],
    })
  })

  it('[P1] consumes correction handoffEventId once so collapse/reopen never clobbers edited correctionEventId', async () => {
    mockWire({
      onPost: () => json({
        event_id: NEW_CORRECTION_ID,
        staged: true,
        harm_correction: true,
        issued_by: SEAT.handle,
      }),
    })

    function CollapsedDraftHarness() {
      const drafts = useSeatMemory('t-1|op-handoff|dean-rivera')
      return (
        <Drafts.Provider value={drafts}>
          <main className="console">
            <CardNoticeActions cardId={CARD_ID} seat={SEAT} collapsed />
          </main>
        </Drafts.Provider>
      )
    }

    const { container } = render(<CollapsedDraftHarness />)
    const details = container.querySelector('details') as HTMLDetailsElement
    details.open = true
    fireEvent(details, new Event('toggle'))

    const corrCard = await screen.findByRole('region', { name: 'Record correction' })
    fireEvent.change(within(corrCard).getByLabelText(/Corrected event ID/i), {
      target: { value: EVENT_REPORT_ID },
    })
    fireEvent.change(within(corrCard).getByLabelText(/Why the record is being corrected/i), {
      target: { value: 'Trigger handoff' },
    })
    await holdPointer(within(corrCard).getByRole('button', { name: /Hold to record correction/i }), HOLD_MS)

    const confCard = screen.getByRole('region', { name: 'Open confession notice' })
    const confEventInput = within(confCard).getByLabelText(/Correction event ID/i) as HTMLInputElement
    await waitFor(() => expect(confEventInput.value).toBe(NEW_CORRECTION_ID))

    // Operator manually edits correctionEventId
    fireEvent.change(confEventInput, { target: { value: EVENT_CORRECTION_ID } })
    expect(confEventInput.value).toBe(EVENT_CORRECTION_ID)

    // Collapse and reopen <details> -> edited value MUST survive!
    details.open = false
    fireEvent(details, new Event('toggle'))
    details.open = true
    fireEvent(details, new Event('toggle'))

    const confCard2 = await screen.findByRole('region', { name: 'Open confession notice' })
    const confEventInput2 = within(confCard2).getByLabelText(/Correction event ID/i) as HTMLInputElement
    expect(confEventInput2.value).toBe(EVENT_CORRECTION_ID)
  })

  it('[P1] gives multi-row withdraw and instruction inputs distinct accessible names containing notice_id', async () => {
    const SECOND_APPROVED_ID = '22222222-2222-4333-8444-555555555511'
    mockWire({
      notices: [
        makeNotice(APPROVED_NOTICE_ID, 'approved'),
        makeNotice(SECOND_APPROVED_ID, 'approved'),
        makeNotice(DRAFT_NOTICE_ID, 'draft'),
        makeNotice(PENDING_NOTICE_ID, 'pending_approval'),
      ],
    })

    render(
      <main className="console">
        <CardNoticeActions cardId={CARD_ID} seat={SEAT} />
      </main>,
    )

    const withdrawCard = await screen.findByRole('region', { name: 'Withdraw approved notice' })
    expect(
      within(withdrawCard).getByRole('textbox', {
        name: new RegExp(`${APPROVED_NOTICE_ID}.*Why this approved notice is withdrawn`, 'i'),
      }),
    ).toBeTruthy()
    expect(
      within(withdrawCard).getByRole('textbox', {
        name: new RegExp(`${SECOND_APPROVED_ID}.*Why this approved notice is withdrawn`, 'i'),
      }),
    ).toBeTruthy()

    const instCard = screen.getByRole('region', { name: 'Draft instruction line' })
    expect(
      within(instCard).getByRole('textbox', {
        name: new RegExp(`${DRAFT_NOTICE_ID}.*Operator instruction line`, 'i'),
      }),
    ).toBeTruthy()
    expect(
      within(instCard).getByRole('textbox', {
        name: new RegExp(`${PENDING_NOTICE_ID}.*Operator instruction line`, 'i'),
      }),
    ).toBeTruthy()
  })

  it('[P1] handles touch compat click after 900ms hold + pointerleave, cancel drain, and never latches across disabled state', async () => {
    let postResult = 422
    mockWire({
      onPost: () => (postResult === 422
        ? json({ detail: 'still busy' }, 422)
        : json({ notice_id: APPROVED_NOTICE_ID, state: 'withdrawn' }, 200)),
    })

    render(
      <main className="console">
        <CardNoticeActions cardId={CARD_ID} seat={SEAT} />
      </main>,
    )

    const withdrawCard = await screen.findByRole('region', { name: 'Withdraw approved notice' })
    const reasonInput = within(withdrawCard).getByLabelText(/Why this approved notice is withdrawn/i)
    const holdBtn = within(withdrawCard).getByRole('button', { name: /Hold to withdraw notice/i }) as HTMLButtonElement
    fireEvent.change(reasonInput, { target: { value: 'Touch hold test' } })

    vi.useFakeTimers()
    // 1. Completed 900ms touch hold -> fast 422 -> pointerUp -> pointerLeave -> delayed compat click (200ms)
    fireEvent.pointerDown(holdBtn, { button: 0 })
    await act(async () => { vi.advanceTimersByTime(HOLD_MS) })
    await act(async () => { await Promise.resolve() })
    fireEvent.pointerUp(holdBtn)
    fireEvent.pointerLeave(holdBtn)
    await act(async () => { vi.advanceTimersByTime(200) })
    fireEvent.click(holdBtn)
    expect(within(withdrawCard).queryByRole('button', { name: /Confirm: withdraw notice/i })).toBeNull()

    // 2. After 450ms drain expires (or on fresh pointerDown), a fresh deliberate tap opens confirmstep!
    await act(async () => { vi.advanceTimersByTime(300) })
    fireEvent.pointerDown(holdBtn, { button: 0 })
    await act(async () => { vi.advanceTimersByTime(40) })
    fireEvent.pointerUp(holdBtn)
    fireEvent.pointerLeave(holdBtn)
    fireEvent.click(holdBtn)
    expect(within(withdrawCard).getByRole('button', { name: /Confirm: withdraw notice/i })).toBeTruthy()
    fireEvent.click(within(withdrawCard).getByRole('button', { name: /Cancel/i }))

    // 3. Aborted hold (pointerLeave mid-hold) drains trailing compat click within 450ms
    fireEvent.pointerDown(holdBtn, { button: 0 })
    await act(async () => { vi.advanceTimersByTime(300) })
    fireEvent.pointerLeave(holdBtn)
    await act(async () => { vi.advanceTimersByTime(100) })
    fireEvent.click(holdBtn)
    expect(within(withdrawCard).queryByRole('button', { name: /Confirm: withdraw notice/i })).toBeNull()

    // 4. Latched-flag bug: hold completes -> input cleared (button disabled before pointerUp/click)
    //    -> re-armed -> fresh tap MUST open confirmstep immediately!
    fireEvent.pointerDown(holdBtn, { button: 0 })
    await act(async () => { vi.advanceTimersByTime(HOLD_MS) })
    await act(async () => { await Promise.resolve() })
    fireEvent.change(reasonInput, { target: { value: '' } })
    expect(holdBtn.disabled).toBe(true)
    fireEvent.change(reasonInput, { target: { value: 'Fresh reason after disable' } })
    expect(holdBtn.disabled).toBe(false)
    fireEvent.pointerDown(holdBtn, { button: 0 })
    await act(async () => { vi.advanceTimersByTime(30) })
    fireEvent.pointerUp(holdBtn)
    fireEvent.click(holdBtn)
    expect(within(withdrawCard).getByRole('button', { name: /Confirm: withdraw notice/i })).toBeTruthy()
    vi.useRealTimers()
    postResult = 200
  })

  it('[P2] rejects impossible rollover ISO dates, comma-only harmed refs, >500 harmed refs, and wires aria-invalid/aria-describedby', async () => {
    mockWire()
    render(
      <main className="console">
        <CardNoticeActions cardId={CARD_ID} seat={SEAT} />
      </main>,
    )

    // Rollover calendar dates rejected in Confession
    const confCard = await screen.findByRole('region', { name: 'Open confession notice' })
    const confEventInput = within(confCard).getByLabelText(/Correction event ID/i)
    const expiryInput = within(confCard).getByLabelText(/Confession expiry/i)
    const confHold = within(confCard).getByRole('button', { name: /Hold to authorize confession/i }) as HTMLButtonElement

    fireEvent.change(confEventInput, { target: { value: 'not-a-uuid' } })
    expect(confEventInput.getAttribute('aria-invalid')).toBe('true')
    const confEventHintId = confEventInput.getAttribute('aria-describedby')
    expect(confEventHintId).toBeTruthy()
    expect(document.getElementById(confEventHintId!)?.className).toBe('sehint')

    fireEvent.change(confEventInput, { target: { value: EVENT_CORRECTION_ID } })
    expect(confEventInput.getAttribute('aria-invalid')).toBeNull()

    for (const badIso of [
      '2026-02-30T18:00:00Z',
      '2026-02-29T18:00:00Z',
      '2026-04-31T18:00:00Z',
      '2026-12-22T24:00:00Z',
      '2026-12-22T18:00:00+25:00',
    ]) {
      fireEvent.change(expiryInput, { target: { value: badIso } })
      expect(confHold.disabled).toBe(true)
      expect(expiryInput.getAttribute('aria-invalid')).toBe('true')
      const hintId = expiryInput.getAttribute('aria-describedby')
      expect(hintId).toBeTruthy()
      expect(document.getElementById(hintId!)?.className).toBe('sehint')
    }
    // Leap day 2028 and valid timezone offset accepted
    fireEvent.change(expiryInput, { target: { value: '2028-02-29T18:00:00+05:30' } })
    expect(confHold.disabled).toBe(false)
    expect(expiryInput.getAttribute('aria-invalid')).toBeNull()

    // Comma-only harmedRaw & >500 harmed refs rejected in Correction
    const corrCard = screen.getByRole('region', { name: 'Record correction' })
    const corrEventInput = within(corrCard).getByLabelText(/Corrected event ID/i)
    const harmedInput = within(corrCard).getByLabelText(/Harmed recipient refs/i)
    const corrReasonInput = within(corrCard).getByLabelText(/Why the record is being corrected/i)
    const corrHold = within(corrCard).getByRole('button', { name: /Hold to record correction/i }) as HTMLButtonElement

    fireEvent.change(corrEventInput, { target: { value: 'bad-id' } })
    expect(corrEventInput.getAttribute('aria-invalid')).toBe('true')
    const corrEventHintId = corrEventInput.getAttribute('aria-describedby')
    expect(corrEventHintId && document.getElementById(corrEventHintId)?.className).toBe('sehint')

    fireEvent.change(corrEventInput, { target: { value: EVENT_REPORT_ID } })
    fireEvent.change(corrReasonInput, { target: { value: 'Valid reason' } })
    expect(corrHold.disabled).toBe(false)

    for (const badHarmed of [',', ', ,', Array.from({ length: 501 }, (_, i) => `m-${i}`).join(',')]) {
      fireEvent.change(harmedInput, { target: { value: badHarmed } })
      expect(corrHold.disabled).toBe(true)
      expect(harmedInput.getAttribute('aria-invalid')).toBe('true')
      const harmedHintId = harmedInput.getAttribute('aria-describedby')
      expect(harmedHintId && document.getElementById(harmedHintId)?.className).toBe('sehint')
    }
  })

  it('[P2] surfaces visible fallback refusal when network fetch throws empty or invisible Error.message', async () => {
    let rejectWith: Error = new Error('')
    mockWire({
      onPost: async () => { throw rejectWith },
    })

    render(
      <main className="console">
        <CardNoticeActions cardId={CARD_ID} seat={SEAT} />
      </main>,
    )

    const withdrawCard = await screen.findByRole('region', { name: 'Withdraw approved notice' })
    fireEvent.change(within(withdrawCard).getByLabelText(/Why this approved notice is withdrawn/i), {
      target: { value: 'Network failure test' },
    })
    await holdPointer(within(withdrawCard).getByRole('button', { name: /Hold to withdraw notice/i }), HOLD_MS)

    await waitFor(() => {
      const status = within(withdrawCard).getByRole('status')
      expect(status.textContent).toContain('the withdrawal was refused')
    })

    rejectWith = new Error('\u200b')
    await holdPointer(within(withdrawCard).getByRole('button', { name: /Hold to withdraw notice/i }), HOLD_MS)
    await waitFor(() => {
      const status = within(withdrawCard).getByRole('status')
      expect(status.textContent).toContain('the withdrawal was refused')
    })
  })

  it('[P2] cancels active hold timer synchronously in openStep() and keeps confirmstep alive for Safari Confirm clicks', async () => {
    const wire = mockWire({
      onPost: () => json({ notice_id: APPROVED_NOTICE_ID, state: 'withdrawn' }),
    })
    render(
      <main className="console">
        <CardNoticeActions cardId={CARD_ID} seat={SEAT} />
      </main>,
    )

    const withdrawCard = await screen.findByRole('region', { name: 'Withdraw approved notice' })
    fireEvent.change(within(withdrawCard).getByLabelText(/Why this approved notice is withdrawn/i), {
      target: { value: 'Confirm step safety test' },
    })
    const holdBtn = within(withdrawCard).getByRole('button', { name: /Hold to withdraw notice/i })

    // 1. Start Space hold, then press Enter mid-hold -> hold timer MUST cancel synchronously
    vi.useFakeTimers()
    fireEvent.keyDown(holdBtn, { key: ' ' })
    await act(async () => { vi.advanceTimersByTime(450) })
    fireEvent.keyDown(holdBtn, { key: 'Enter' })
    await act(async () => { vi.advanceTimersByTime(HOLD_MS) })
    expect(wire.posts).toHaveLength(0)
    vi.useRealTimers()

    // 2. Outside blur (relatedTarget: null without mousedown inside confirmstep) closes confirmstep
    const step0 = withdrawCard.querySelector('.confirmstep') as HTMLElement
    expect(step0).toBeTruthy()
    fireEvent.blur(step0, { relatedTarget: null })
    expect(withdrawCard.querySelector('.confirmstep')).toBeNull()

    // 3. macOS Safari Confirm click: mouseDown inside confirmstep -> blur(relatedTarget: null) -> click Confirm
    fireEvent.click(holdBtn)
    const step = withdrawCard.querySelector('.confirmstep') as HTMLElement
    expect(step).toBeTruthy()
    const confirmBtn = within(withdrawCard).getByRole('button', { name: /Confirm: withdraw notice/i })
    fireEvent.mouseDown(confirmBtn)
    fireEvent.blur(step, { relatedTarget: null })
    expect(withdrawCard.querySelector('.confirmstep')).toBeTruthy()
    fireEvent.click(confirmBtn)

    await waitFor(() => expect(wire.posts).toHaveLength(1))
  })
})

describe('Wave 3747 v2 — proactive HoldToSign, confirmstep, and banner isolation invariants', () => {
  it('enforces multi-touch/palm rejection, button filtering, pointercancel button -1, outside dismiss, and window Escape/blur on HoldToSign and confirmstep', async () => {
    const wire = mockWire({
      onPost: () => json({ notice_id: APPROVED_NOTICE_ID, state: 'withdrawn', held_rows_withdrawn: 0 }),
    })

    render(
      <main className="console">
        <button type="button">Outside control</button>
        <CardNoticeActions cardId={CARD_ID} seat={SEAT} />
      </main>,
    )

    const withdrawCard = await screen.findByRole('region', { name: 'Withdraw approved notice' })
    const reasonInput = within(withdrawCard).getByLabelText(/Why this approved notice is withdrawn/i)
    const holdBtn = within(withdrawCard).getByRole('button', { name: /Hold to withdraw notice/i })
    const outsideBtn = screen.getByRole('button', { name: 'Outside control' })
    fireEvent.change(reasonInput, { target: { value: 'Pointer hardening check' } })

    vi.useFakeTimers()

    // 1. Secondary touch (isPrimary: false, pointerType: 'touch') and right-click (button: 2) must not arm hold
    fireEvent.pointerDown(holdBtn, { button: 0, pointerId: 2, pointerType: 'touch', isPrimary: false })
    await act(async () => { vi.advanceTimersByTime(HOLD_MS) })
    expect(wire.posts).toHaveLength(0)

    fireEvent.pointerDown(holdBtn, { button: 2, pointerId: 3, pointerType: 'mouse', isPrimary: true })
    await act(async () => { vi.advanceTimersByTime(HOLD_MS) })
    expect(wire.posts).toHaveLength(0)

    // 2. Synthetic default pointer ({ pointerType: '', pointerId: 0, isPrimary: false }) starts hold,
    //    and pointercancel with button: -1 cancels cleanly without swallowing immediate assistive click
    const defaultDown = new PointerEvent('pointerdown', {
      bubbles: true,
      button: 0,
      pointerType: '',
      pointerId: 0,
      isPrimary: false,
    })
    act(() => { holdBtn.dispatchEvent(defaultDown) })
    await act(async () => { vi.advanceTimersByTime(300) })
    const cancelEv = new PointerEvent('pointercancel', {
      bubbles: true,
      button: -1,
      pointerType: '',
      pointerId: 0,
      isPrimary: false,
    })
    act(() => { holdBtn.dispatchEvent(cancelEv) })
    await act(async () => { vi.advanceTimersByTime(HOLD_MS) })
    expect(wire.posts).toHaveLength(0)

    // Assistive click immediately after pointercancel opens confirmstep
    fireEvent.click(holdBtn)
    const step = withdrawCard.querySelector('.confirmstep') as HTMLElement
    expect(step).toBeTruthy()

    // 3. Secondary touch and right-click outside confirmstep do not dismiss it
    const palmOutside = new PointerEvent('pointerdown', {
      bubbles: true,
      button: 0,
      pointerType: 'touch',
      pointerId: 9,
      isPrimary: false,
    })
    act(() => { outsideBtn.dispatchEvent(palmOutside) })
    expect(withdrawCard.querySelector('.confirmstep')).toBeTruthy()

    const rightOutside = new PointerEvent('pointerdown', {
      bubbles: true,
      button: 2,
      pointerType: 'mouse',
      pointerId: 10,
      isPrimary: true,
    })
    act(() => { outsideBtn.dispatchEvent(rightOutside) })
    expect(withdrawCard.querySelector('.confirmstep')).toBeTruthy()

    // 4. Primary pointer active inside confirmstep ignores mismatched pointerId cancel and clears on matching pointercancel (button: -1)
    const confirmBtn = within(withdrawCard).getByRole('button', { name: /Confirm: withdraw notice/i })
    fireEvent.pointerDown(confirmBtn, { button: 0, pointerId: 5, pointerType: 'touch', isPrimary: true })
    act(() => {
      window.dispatchEvent(new PointerEvent('pointercancel', {
        bubbles: true,
        button: -1,
        pointerId: 6,
        pointerType: 'touch',
        isPrimary: true,
      }))
    })
    fireEvent.blur(step, { relatedTarget: null })
    expect(withdrawCard.querySelector('.confirmstep')).toBeTruthy()

    act(() => {
      window.dispatchEvent(new PointerEvent('pointercancel', {
        bubbles: true,
        button: -1,
        pointerId: 5,
        pointerType: 'touch',
        isPrimary: true,
      }))
    })
    fireEvent.blur(step, { relatedTarget: null })
    expect(withdrawCard.querySelector('.confirmstep')).toBeNull()

    // 5. Primary outside pointerdown dismisses confirmstep
    fireEvent.click(holdBtn)
    expect(withdrawCard.querySelector('.confirmstep')).toBeTruthy()
    act(() => {
      outsideBtn.dispatchEvent(new PointerEvent('pointerdown', {
        bubbles: true,
        button: 0,
        pointerType: 'mouse',
        pointerId: 11,
        isPrimary: true,
      }))
    })
    expect(withdrawCard.querySelector('.confirmstep')).toBeNull()

    // 6. Outside focusin dismisses confirmstep
    fireEvent.click(holdBtn)
    expect(withdrawCard.querySelector('.confirmstep')).toBeTruthy()
    act(() => {
      outsideBtn.focus()
      outsideBtn.dispatchEvent(new FocusEvent('focusin', { bubbles: true }))
    })
    expect(withdrawCard.querySelector('.confirmstep')).toBeNull()

    // 7. Window Escape dismisses confirmstep and returns focus to trigger button
    fireEvent.click(holdBtn)
    expect(withdrawCard.querySelector('.confirmstep')).toBeTruthy()
    act(() => {
      window.dispatchEvent(new KeyboardEvent('keydown', { key: 'Escape', bubbles: true, cancelable: true }))
    })
    expect(withdrawCard.querySelector('.confirmstep')).toBeNull()
    expect(document.activeElement).toBe(holdBtn)

    // 8. Window blur dismisses confirmstep
    fireEvent.click(holdBtn)
    expect(withdrawCard.querySelector('.confirmstep')).toBeTruthy()
    act(() => {
      window.dispatchEvent(new Event('blur'))
    })
    expect(withdrawCard.querySelector('.confirmstep')).toBeNull()

    vi.useRealTimers()
  })

  it('tears down active hold and open confirmstep on seat switch or sign-out and isolates banners across seats', async () => {
    const OTHER_SEAT = { handle: 'duty-officer', display_name: 'Duty Officer' }
    const SECOND_APPROVED_ID = '22222222-2222-4333-8444-555555555512'
    let withdrawOneDone = false

    const wire = mockWire({
      notices: [
        makeNotice(APPROVED_NOTICE_ID, 'approved'),
        makeNotice(SECOND_APPROVED_ID, 'approved'),
      ],
      onPost: (url) => {
        if (url.includes(APPROVED_NOTICE_ID)) {
          withdrawOneDone = true
          return json({ detail: 'notice one is already dispatching' }, 409)
        }
        return json({ notice_id: SECOND_APPROVED_ID, state: 'withdrawn', held_rows_withdrawn: 0 })
      },
    })

    // First verify seat switch cancels active hold and closes confirmstep
    const { rerender } = render(
      <SeatMemoryScope>
        <main className="console">
          <CardNoticeActions cardId={CARD_ID} seat={SEAT} />
        </main>
      </SeatMemoryScope>,
    )

    const withdrawCard = await screen.findByRole('region', { name: 'Withdraw approved notice' })
    const rowOne = withdrawCard.querySelector(`article[data-notice-id="${APPROVED_NOTICE_ID}"]`) as HTMLElement
    const rowTwo = withdrawCard.querySelector(`article[data-notice-id="${SECOND_APPROVED_ID}"]`) as HTMLElement
    fireEvent.change(within(rowOne).getByRole('textbox'), { target: { value: 'Mid-hold seat switch check' } })
    const holdOne = within(rowOne).getByRole('button', { name: /Hold to withdraw notice/i })

    vi.useFakeTimers()
    fireEvent.pointerDown(holdOne, { button: 0, pointerId: 1 })
    await act(async () => { vi.advanceTimersByTime(450) })

    // Switch seat mid-hold: active timer must cancel cleanly with 0 POSTs
    rerender(
      <SeatMemoryScope>
        <main className="console">
          <CardNoticeActions cardId={CARD_ID} seat={OTHER_SEAT} />
        </main>
      </SeatMemoryScope>,
    )
    await act(async () => { vi.advanceTimersByTime(HOLD_MS) })
    expect(wire.posts).toHaveLength(0)
    vi.useRealTimers()

    // Switch back to SEAT, produce a 409 on Notice 1 while Notice 2 input is edited:
    // Notice 2 edits must NEVER clear Notice 1's refusal banner, and seat switch must isolate it.
    rerender(
      <SeatMemoryScope>
        <main className="console">
          <CardNoticeActions cardId={CARD_ID} seat={SEAT} />
        </main>
      </SeatMemoryScope>,
    )
    const freshWithdraw = await screen.findByRole('region', { name: 'Withdraw approved notice' })
    const freshRowOne = freshWithdraw.querySelector(`article[data-notice-id="${APPROVED_NOTICE_ID}"]`) as HTMLElement
    const freshRowTwo = freshWithdraw.querySelector(`article[data-notice-id="${SECOND_APPROVED_ID}"]`) as HTMLElement
    expect(freshRowTwo).toBeTruthy()

    fireEvent.change(within(freshRowOne).getByRole('textbox'), { target: { value: 'Recall notice one' } })
    fireEvent.click(within(freshRowOne).getByRole('button', { name: /Hold to withdraw notice/i }))
    fireEvent.click(within(freshRowOne).getByRole('button', { name: /Confirm: withdraw notice/i }))

    await waitFor(() => expect(withdrawOneDone).toBe(true))
    await waitFor(() => {
      expect(screen.getByText(/notice one is already dispatching/i)).toBeTruthy()
    })

    // Editing Notice 2's draft does not wipe Notice 1's refusal
    const freshWithdrawAfter = screen.getByRole('region', { name: 'Withdraw approved notice' })
    const rowTwoAfter = freshWithdrawAfter.querySelector(`article[data-notice-id="${SECOND_APPROVED_ID}"]`) as HTMLElement
    fireEvent.change(within(rowTwoAfter).getByRole('textbox'), { target: { value: 'Separate reason for notice two' } })
    expect(screen.getByText(/notice one is already dispatching/i)).toBeTruthy()

    // Switching seat to OTHER_SEAT wipes SEAT's banners cleanly
    rerender(
      <SeatMemoryScope>
        <main className="console">
          <CardNoticeActions cardId={CARD_ID} seat={OTHER_SEAT} />
        </main>
      </SeatMemoryScope>,
    )
    await screen.findByRole('region', { name: 'Withdraw approved notice' })
    expect(screen.queryByText(/notice one is already dispatching/i)).toBeNull()
    expect(rowTwo).toBeTruthy()
  })

  it('preserves a newly arrived concurrent banner across route unmount while dismissing an already-presented sibling banner', async () => {
    const SECOND_APPROVED_ID = '22222222-2222-4333-8444-555555555513'
    let resolveSecondPost!: (r: Response) => void
    let resolveReadRound3!: (r: Response) => void
    let noticeReads = 0
    let stateOne = 'approved'
    let stateTwo = 'approved'

    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (init?.method === 'POST') {
        if (url.includes(APPROVED_NOTICE_ID)) {
          stateOne = 'withdrawn'
          return json({ notice_id: APPROVED_NOTICE_ID, state: 'withdrawn', held_rows_withdrawn: 0 })
        }
        if (url.includes(SECOND_APPROVED_ID)) {
          return new Promise<Response>((res) => { resolveSecondPost = res })
        }
      }
      if (url === `/api/console/cards/${CARD_ID}/notices`) {
        noticeReads += 1
        if (noticeReads === 3) {
          return new Promise<Response>((res) => { resolveReadRound3 = res })
        }
        return json({
          card_id: CARD_ID,
          notices: [
            makeNotice(APPROVED_NOTICE_ID, stateOne),
            makeNotice(SECOND_APPROVED_ID, stateTwo),
          ],
        })
      }
      if (url === `/api/console/cards/${CARD_ID}/ledger`) return json(makeLedger(true))
      if (url === `/api/console/cards/${CARD_ID}/late-disposition`) return json(makeLateDisposition('active'))
      return json({ detail: `unhandled ${url}` }, 404)
    })

    const { rerender } = render(
      <SeatMemoryScope>
        <main className="console">
          <SeatHarness show />
        </main>
      </SeatMemoryScope>,
    )

    const withdrawCard = await screen.findByRole('region', { name: 'Withdraw approved notice' })
    const rowOne = withdrawCard.querySelector(`article[data-notice-id="${APPROVED_NOTICE_ID}"]`) as HTMLElement
    const rowTwo = withdrawCard.querySelector(`article[data-notice-id="${SECOND_APPROVED_ID}"]`) as HTMLElement

    fireEvent.change(within(rowOne).getByRole('textbox'), { target: { value: 'Withdraw one first' } })
    fireEvent.change(within(rowTwo).getByRole('textbox'), { target: { value: 'Withdraw two while one settles' } })

    // Start Notice 2 POST (stays in flight) and settle Notice 1 POST 200 OK
    fireEvent.click(within(rowTwo).getByRole('button', { name: /Hold to withdraw notice/i }))
    fireEvent.click(within(rowTwo).getByRole('button', { name: /Confirm: withdraw notice/i }))
    fireEvent.click(within(rowOne).getByRole('button', { name: /Hold to withdraw notice/i }))
    fireEvent.click(within(rowOne).getByRole('button', { name: /Confirm: withdraw notice/i }))

    // Banner for Notice 1 is presented on healthy settled read (round 2)
    await waitFor(() => {
      expect(screen.getByText(new RegExp(`Notice withdrawn \\(${APPROVED_NOTICE_ID}\\)`, 'i'))).toBeTruthy()
      expect(noticeReads).toBe(2)
    })

    // Notice 2 settles 409 (triggers round 3 read, which stays in flight -> Banner 2 is NOT yet presented)
    stateTwo = 'dispatching'
    await act(async () => {
      resolveSecondPost(json({ detail: 'notice two already entered dispatching' }, 409))
      await Promise.resolve()
      await Promise.resolve()
      await Promise.resolve()
    })
    await waitFor(() => expect(noticeReads).toBe(3))

    // Unmount before round 3 settles -> presented Banner 1 is dismissed, unpresented Banner 2 survives!
    rerender(
      <SeatMemoryScope>
        <main className="console">
          <SeatHarness show={false} />
        </main>
      </SeatMemoryScope>,
    )
    resolveReadRound3(json({
      card_id: CARD_ID,
      notices: [
        makeNotice(APPROVED_NOTICE_ID, 'withdrawn'),
        makeNotice(SECOND_APPROVED_ID, 'dispatching'),
      ],
    }))

    // Remount -> Banner 2 must appear, Banner 1 was already acknowledged and cleared!
    rerender(
      <SeatMemoryScope>
        <main className="console">
          <SeatHarness show />
        </main>
      </SeatMemoryScope>,
    )
    await waitFor(() => {
      expect(screen.getByText(/No approved notices on this card to withdraw/i)).toBeTruthy()
    })
    expect(screen.getByText(/notice two already entered dispatching/i)).toBeTruthy()
    expect(screen.queryByText(new RegExp(`Notice withdrawn \\(${APPROVED_NOTICE_ID}\\)`, 'i'))).toBeNull()
  })

  it('drops stale banners from an ended session via sessionGen so a late POST cannot poison a fresh session', async () => {
    let resolvePost!: (r: Response) => void
    let postCalls = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (init?.method === 'POST' && url.includes(APPROVED_NOTICE_ID)) {
        postCalls += 1
        return new Promise<Response>((res) => { resolvePost = res })
      }
      if (url === `/api/console/cards/${CARD_ID}/notices`) {
        return json({ card_id: CARD_ID, notices: [makeNotice(APPROVED_NOTICE_ID, 'approved')] })
      }
      if (url === `/api/console/cards/${CARD_ID}/ledger`) return json(makeLedger(true))
      if (url === `/api/console/cards/${CARD_ID}/late-disposition`) return json(makeLateDisposition('active'))
      return json({ detail: `unhandled ${url}` }, 404)
    })

    const noop = () => {}
    function SessionHost({ state }: { state: 'in' | 'out' }) {
      const { drafts } = useSeatSession(
        state === 'in' ? SEAT.handle : null,
        state,
        noop,
        noop,
        noop,
        noop,
        0,
      )
      return (
        <Drafts.Provider value={drafts}>
          <main className="console">
            {state === 'in' ? <CardNoticeActions cardId={CARD_ID} seat={SEAT} /> : <p>signed out</p>}
          </main>
        </Drafts.Provider>
      )
    }

    const { rerender } = render(
      <SeatMemoryScope>
        <SessionHost state="in" />
      </SeatMemoryScope>,
    )

    const withdrawCard = await screen.findByRole('region', { name: 'Withdraw approved notice' })
    fireEvent.change(within(withdrawCard).getByLabelText(/Why this approved notice is withdrawn/i), {
      target: { value: 'Session end isolation check' },
    })
    fireEvent.click(within(withdrawCard).getByRole('button', { name: /Hold to withdraw notice/i }))
    fireEvent.click(within(withdrawCard).getByRole('button', { name: /Confirm: withdraw notice/i }))
    await waitFor(() => expect(postCalls).toBe(1))

    // Operator signs out (bumps sessionGen and clears refusals), then signs back in
    rerender(
      <SeatMemoryScope>
        <SessionHost state="out" />
      </SeatMemoryScope>,
    )
    rerender(
      <SeatMemoryScope>
        <SessionHost state="in" />
      </SeatMemoryScope>,
    )
    await screen.findByRole('region', { name: 'Withdraw approved notice' })

    // Late 200 OK from the ended session settles: sessionGen guard must drop its banner cleanly
    await act(async () => {
      resolvePost(json({ notice_id: APPROVED_NOTICE_ID, state: 'withdrawn', held_rows_withdrawn: 0 }))
      await Promise.resolve()
      await Promise.resolve()
      await Promise.resolve()
    })

    await screen.findByRole('region', { name: 'Withdraw approved notice' })
    expect(screen.queryByText(new RegExp(`Notice withdrawn \\(${APPROVED_NOTICE_ID}\\)`, 'i'))).toBeNull()
  })
})

describe('Local attacker regressions (LOCAL-F1 through LOCAL-F5)', () => {
  it('LOCAL-F1: aborted mid-hold (>= 250ms and < 900ms) does not open .confirmstep while short tap (< 250ms) still opens it', async () => {
    const wire = mockWire({
      onPost: () => json({ notice_id: APPROVED_NOTICE_ID, state: 'withdrawn', held_rows_withdrawn: 0 }),
    })
    render(
      <main className="console">
        <CardNoticeActions cardId={CARD_ID} seat={SEAT} />
      </main>,
    )

    const withdrawCard = await screen.findByRole('region', { name: 'Withdraw approved notice' })
    fireEvent.change(within(withdrawCard).getByLabelText(/Why this approved notice is withdrawn/i), {
      target: { value: 'Aborted hold click suppression check' },
    })
    const holdBtn = within(withdrawCard).getByRole('button', { name: /Hold to withdraw notice/i })

    vi.useFakeTimers({ shouldAdvanceTime: false })
    try {
      // Mid-hold abort at 450ms + trailing click must NOT open .confirmstep
      fireEvent.pointerDown(holdBtn, { button: 0, pointerId: 1, pointerType: 'mouse', isPrimary: true })
      await act(async () => { await vi.advanceTimersByTimeAsync(450) })
      fireEvent.pointerUp(holdBtn, { button: 0, pointerId: 1, pointerType: 'mouse', isPrimary: true })
      fireEvent.click(holdBtn)
      expect(withdrawCard.querySelector('.confirmstep')).toBeNull()
      expect(wire.posts).toHaveLength(0)

      // Boundary abort at exact 250ms + trailing click must NOT open .confirmstep
      fireEvent.pointerDown(holdBtn, { button: 0, pointerId: 2, pointerType: 'mouse', isPrimary: true })
      await act(async () => { await vi.advanceTimersByTimeAsync(250) })
      fireEvent.pointerUp(holdBtn, { button: 0, pointerId: 2, pointerType: 'mouse', isPrimary: true })
      fireEvent.click(holdBtn)
      expect(withdrawCard.querySelector('.confirmstep')).toBeNull()
      expect(wire.posts).toHaveLength(0)

      // Short deliberate tap (< 250ms) MUST still open .confirmstep
      fireEvent.pointerDown(holdBtn, { button: 0, pointerId: 3, pointerType: 'mouse', isPrimary: true })
      await act(async () => { await vi.advanceTimersByTimeAsync(100) })
      fireEvent.pointerUp(holdBtn, { button: 0, pointerId: 3, pointerType: 'mouse', isPrimary: true })
      fireEvent.click(holdBtn)
      expect(withdrawCard.querySelector('.confirmstep')).toBeTruthy()
      expect(wire.posts).toHaveLength(0)
    } finally {
      vi.useRealTimers()
    }
  })

  it('LOCAL-F2a: layout shift > 4px during 900ms hold cancels commit and suppresses trailing click, while <= 4px jitter still commits', async () => {
    const wire = mockWire({
      onPost: () => json({ notice_id: APPROVED_NOTICE_ID, state: 'withdrawn', held_rows_withdrawn: 0 }),
    })
    render(
      <main className="console">
        <CardNoticeActions cardId={CARD_ID} seat={SEAT} />
      </main>,
    )

    const withdrawCard = await screen.findByRole('region', { name: 'Withdraw approved notice' })
    fireEvent.change(within(withdrawCard).getByLabelText(/Why this approved notice is withdrawn/i), {
      target: { value: 'Layout shift cancellation check' },
    })
    const holdBtn = within(withdrawCard).getByRole('button', { name: /Hold to withdraw notice/i })

    let box = { left: 100, top: 200, right: 300, bottom: 244, width: 200, height: 44 }
    vi.spyOn(holdBtn, 'getBoundingClientRect').mockImplementation(() => ({
      ...box,
      x: box.left,
      y: box.top,
      toJSON: () => ({}),
    }))

    let roCallback: ResizeObserverCallback | null = null
    const origResizeObserver = globalThis.ResizeObserver
    class MockResizeObserver {
      constructor(cb: ResizeObserverCallback) { roCallback = cb }
      observe() {}
      unobserve() {}
      disconnect() { roCallback = null }
    }
    globalThis.ResizeObserver = MockResizeObserver as unknown as typeof ResizeObserver

    vi.useFakeTimers({ shouldAdvanceTime: false })
    try {
      // 1. Silent layout shift (> 4px) caught on commit boundary with 0 POSTs and trailing click suppressed
      fireEvent.pointerDown(holdBtn, { button: 0, pointerId: 1, pointerType: 'mouse', isPrimary: true })
      await act(async () => { await vi.advanceTimersByTimeAsync(400) })
      box = { left: 100, top: 240, right: 300, bottom: 284, width: 200, height: 44 }
      await act(async () => { await vi.advanceTimersByTimeAsync(600) })
      expect(wire.posts).toHaveLength(0)
      fireEvent.pointerUp(holdBtn, { button: 0, pointerId: 1, pointerType: 'mouse', isPrimary: true })
      fireEvent.click(holdBtn)
      expect(withdrawCard.querySelector('.confirmstep')).toBeNull()

      // 2. ResizeObserver mid-hold shift (> 4px) immediately clears .holding and cancels commit
      box = { left: 100, top: 200, right: 300, bottom: 244, width: 200, height: 44 }
      fireEvent.pointerDown(holdBtn, { button: 0, pointerId: 2, pointerType: 'mouse', isPrimary: true })
      expect(holdBtn.classList.contains('holding')).toBe(true)
      await act(async () => { await vi.advanceTimersByTimeAsync(300) })
      box = { left: 100, top: 215, right: 300, bottom: 259, width: 200, height: 44 }
      act(() => {
        roCallback?.([], {} as ResizeObserver)
      })
      expect(holdBtn.classList.contains('holding')).toBe(false)
      await act(async () => { await vi.advanceTimersByTimeAsync(700) })
      expect(wire.posts).toHaveLength(0)
      fireEvent.pointerUp(holdBtn, { button: 0, pointerId: 2, pointerType: 'mouse', isPrimary: true })
      fireEvent.click(holdBtn)
      expect(withdrawCard.querySelector('.confirmstep')).toBeNull()

      // 3. Tiny <= 4px jitter (+3px) still commits normally
      box = { left: 100, top: 200, right: 300, bottom: 244, width: 200, height: 44 }
      fireEvent.pointerDown(holdBtn, { button: 0, pointerId: 3, pointerType: 'mouse', isPrimary: true })
      await act(async () => { await vi.advanceTimersByTimeAsync(400) })
      box = { left: 100, top: 203, right: 300, bottom: 247, width: 200, height: 44 }
      await act(async () => { await vi.advanceTimersByTimeAsync(500) })
      expect(wire.posts).toHaveLength(1)
    } finally {
      vi.useRealTimers()
      globalThis.ResizeObserver = origResizeObserver
    }
  })

  it('LOCAL-F2b: touch/pointer drag outside button bounds cancels 900ms hold without opening .confirmstep', async () => {
    const wire = mockWire({
      onPost: () => json({ notice_id: APPROVED_NOTICE_ID, state: 'withdrawn', held_rows_withdrawn: 0 }),
    })
    render(
      <main className="console">
        <CardNoticeActions cardId={CARD_ID} seat={SEAT} />
      </main>,
    )

    const withdrawCard = await screen.findByRole('region', { name: 'Withdraw approved notice' })
    fireEvent.change(within(withdrawCard).getByLabelText(/Why this approved notice is withdrawn/i), {
      target: { value: 'Pointer drag-off cancellation check' },
    })
    const holdBtn = within(withdrawCard).getByRole('button', { name: /Hold to withdraw notice/i })

    vi.spyOn(holdBtn, 'getBoundingClientRect').mockReturnValue({
      left: 100,
      top: 200,
      right: 300,
      bottom: 244,
      width: 200,
      height: 44,
      x: 100,
      y: 200,
      toJSON: () => ({}),
    })

    vi.useFakeTimers({ shouldAdvanceTime: false })
    try {
      // 1. Touch drag well outside bounds (+12px fuzz) cancels hold immediately
      fireEvent.pointerDown(holdBtn, {
        button: 0, pointerId: 7, pointerType: 'touch', isPrimary: true, clientX: 150, clientY: 220,
      })
      await act(async () => { await vi.advanceTimersByTimeAsync(300) })

      // Non-matching pointerId moving outside must be ignored
      act(() => {
        window.dispatchEvent(new PointerEvent('pointermove', {
          bubbles: true, pointerId: 99, pointerType: 'touch', isPrimary: true, clientX: 500, clientY: 500,
        }))
      })
      expect(holdBtn.classList.contains('holding')).toBe(true)

      // Matching touch pointer within 12px fuzz (244 + 8 = 252) stays holding
      act(() => {
        window.dispatchEvent(new PointerEvent('pointermove', {
          bubbles: true, pointerId: 7, pointerType: 'touch', isPrimary: true, clientX: 150, clientY: 252,
        }))
      })
      expect(holdBtn.classList.contains('holding')).toBe(true)

      // Matching touch pointer dragged outside (clientY: 320 > 244 + 12) aborts immediately
      act(() => {
        window.dispatchEvent(new PointerEvent('pointermove', {
          bubbles: true, pointerId: 7, pointerType: 'touch', isPrimary: true, clientX: 150, clientY: 320,
        }))
      })
      expect(holdBtn.classList.contains('holding')).toBe(false)
      await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS) })
      expect(wire.posts).toHaveLength(0)

      fireEvent.pointerUp(holdBtn, {
        button: 0, pointerId: 7, pointerType: 'touch', isPrimary: true, clientX: 150, clientY: 320,
      })
      fireEvent.click(holdBtn)
      expect(withdrawCard.querySelector('.confirmstep')).toBeNull()

      // 2. Mouse pointer drag outside exact bounds (0px fuzz: clientY: 250 > 244) aborts hold
      fireEvent.pointerDown(holdBtn, {
        button: 0, pointerId: 8, pointerType: 'mouse', isPrimary: true, clientX: 150, clientY: 220,
      })
      await act(async () => { await vi.advanceTimersByTimeAsync(200) })
      act(() => {
        window.dispatchEvent(new PointerEvent('pointermove', {
          bubbles: true, pointerId: 8, pointerType: 'mouse', isPrimary: true, clientX: 150, clientY: 250,
        }))
      })
      expect(holdBtn.classList.contains('holding')).toBe(false)
      await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS) })
      expect(wire.posts).toHaveLength(0)

      // 3. TouchMove outside bounds on button aborts hold
      fireEvent.pointerDown(holdBtn, {
        button: 0, pointerId: 9, pointerType: 'touch', isPrimary: true, clientX: 150, clientY: 220,
      })
      await act(async () => { await vi.advanceTimersByTimeAsync(200) })
      fireEvent.touchMove(holdBtn, { touches: [{ clientX: 150, clientY: 320 }] })
      expect(holdBtn.classList.contains('holding')).toBe(false)
      await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS) })
      expect(wire.posts).toHaveLength(0)
    } finally {
      vi.useRealTimers()
    }
  })

  it('LOCAL-F3a: element onBlur after hold commit settles does not detach watchPostCommitPointer while finger stays down', async () => {
    const wire = mockWire({
      onPost: () => json({ detail: 'refused for validation' }, 422),
    })
    render(
      <main className="console">
        <CardNoticeActions cardId={CARD_ID} seat={SEAT} />
      </main>,
    )

    const withdrawCard = await screen.findByRole('region', { name: 'Withdraw approved notice' })
    fireEvent.change(within(withdrawCard).getByLabelText(/Why this approved notice is withdrawn/i), {
      target: { value: 'Post-commit element blur check' },
    })
    const holdBtn = within(withdrawCard).getByRole('button', { name: /Hold to withdraw notice/i })

    vi.useFakeTimers({ shouldAdvanceTime: false })
    try {
      fireEvent.pointerDown(holdBtn, { button: 0, pointerId: 1, pointerType: 'touch', isPrimary: true })
      await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS) })
      // Flush POST settlement (422) so inFlight and sending return to false while pointer stays pressed
      await act(async () => {
        await Promise.resolve()
        await Promise.resolve()
        await Promise.resolve()
      })
      expect(wire.posts).toHaveLength(1)

      // Element blur fires while pointer is STILL held down, then > 450ms elapses before pointerup + click
      fireEvent.blur(holdBtn)
      await act(async () => { await vi.advanceTimersByTimeAsync(600) })

      fireEvent.pointerUp(holdBtn, { button: 0, pointerId: 1, pointerType: 'touch', isPrimary: true })
      fireEvent.click(holdBtn)
      expect(withdrawCard.querySelector('.confirmstep')).toBeNull()
    } finally {
      vi.useRealTimers()
    }
  })

  it('LOCAL-F3b: element onBlur after mid-hold scroll abort does not detach watchPostCommitPointer while finger stays down', async () => {
    const wire = mockWire({
      onPost: () => json({ notice_id: APPROVED_NOTICE_ID, state: 'withdrawn', held_rows_withdrawn: 0 }),
    })
    render(
      <main className="console">
        <CardNoticeActions cardId={CARD_ID} seat={SEAT} />
      </main>,
    )

    const withdrawCard = await screen.findByRole('region', { name: 'Withdraw approved notice' })
    fireEvent.change(within(withdrawCard).getByLabelText(/Why this approved notice is withdrawn/i), {
      target: { value: 'Post-abort element blur check' },
    })
    const holdBtn = within(withdrawCard).getByRole('button', { name: /Hold to withdraw notice/i })

    vi.useFakeTimers({ shouldAdvanceTime: false })
    try {
      fireEvent.pointerDown(holdBtn, { button: 0, pointerId: 2, pointerType: 'touch', isPrimary: true })
      await act(async () => { await vi.advanceTimersByTimeAsync(300) })
      act(() => { window.dispatchEvent(new Event('scroll')) })
      expect(holdBtn.classList.contains('holding')).toBe(false)

      // Element blur fires while pointer is STILL held down, then > 450ms elapses before release
      fireEvent.blur(holdBtn)
      await act(async () => { await vi.advanceTimersByTimeAsync(600) })

      fireEvent.pointerUp(holdBtn, { button: 0, pointerId: 2, pointerType: 'touch', isPrimary: true })
      fireEvent.click(holdBtn)
      expect(withdrawCard.querySelector('.confirmstep')).toBeNull()
      expect(wire.posts).toHaveLength(0)
    } finally {
      vi.useRealTimers()
    }
  })

  it('LOCAL-F4: modified pointerDown and click gestures (Ctrl/Meta/Shift/Alt) neither start a hold nor open .confirmstep', async () => {
    const wire = mockWire({
      onPost: () => json({ notice_id: APPROVED_NOTICE_ID, state: 'withdrawn', held_rows_withdrawn: 0 }),
    })
    render(
      <main className="console">
        <CardNoticeActions cardId={CARD_ID} seat={SEAT} />
      </main>,
    )

    const withdrawCard = await screen.findByRole('region', { name: 'Withdraw approved notice' })
    fireEvent.change(within(withdrawCard).getByLabelText(/Why this approved notice is withdrawn/i), {
      target: { value: 'Modifier gesture guard check' },
    })
    const holdBtn = within(withdrawCard).getByRole('button', { name: /Hold to withdraw notice/i })

    vi.useFakeTimers({ shouldAdvanceTime: false })
    try {
      for (const mod of [
        { ctrlKey: true },
        { metaKey: true },
        { shiftKey: true },
        { altKey: true },
      ]) {
        fireEvent.pointerDown(holdBtn, { button: 0, pointerId: 1, isPrimary: true, ...mod })
        expect(holdBtn.classList.contains('holding')).toBe(false)
        await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS) })
        expect(wire.posts).toHaveLength(0)

        fireEvent.click(holdBtn, mod)
        expect(withdrawCard.querySelector('.confirmstep')).toBeNull()
      }

      // Unmodified click still opens .confirmstep cleanly
      fireEvent.click(holdBtn)
      expect(withdrawCard.querySelector('.confirmstep')).toBeTruthy()
    } finally {
      vi.useRealTimers()
    }
  })

  it('LOCAL-F5a: non-harm correction (harm_correction: false) does not prefill or overwrite OpenConfessionAct', async () => {
    const wire = mockWire({
      onPost: (url) => {
        if (url.endsWith('/corrections')) {
          return json({
            event_id: NEW_CORRECTION_ID,
            staged: true,
            harm_correction: false,
            issued_by: SEAT.handle,
          })
        }
        return json({ ok: true })
      },
    })
    render(
      <main className="console">
        <CardNoticeActions cardId={CARD_ID} seat={SEAT} />
      </main>,
    )

    const confCard = await screen.findByRole('region', { name: 'Open confession notice' })
    const confEventInput = within(confCard).getByLabelText(/Correction event ID/i) as HTMLInputElement
    fireEvent.change(confEventInput, { target: { value: EVENT_CORRECTION_ID } })

    const corrCard = screen.getByRole('region', { name: 'Record correction' })
    fireEvent.change(within(corrCard).getByLabelText(/Corrected event ID/i), {
      target: { value: EVENT_NOTICE_ID },
    })
    fireEvent.change(within(corrCard).getByLabelText(/Why the record is being corrected/i), {
      target: { value: 'Typographical timestamp fix without recipient harm' },
    })
    fireEvent.click(within(corrCard).getByRole('button', { name: /Hold to record correction/i }))
    fireEvent.click(within(corrCard).getByRole('button', { name: /Confirm: record correction/i }))

    await waitFor(() => expect(wire.posts).toHaveLength(1))
    // Wait for the post-correction re-fetch to settle AND flush OpenConfessionAct effects
    await waitFor(() => {
      expect(wire.gets.length).toBeGreaterThanOrEqual(6)
      expect(screen.getByText(new RegExp(NEW_CORRECTION_ID))).toBeTruthy()
      expect(screen.getByRole('region', { name: 'Open confession notice' })).toBeTruthy()
    })
    await act(async () => {
      await Promise.resolve()
      await Promise.resolve()
    })
    const settledConfCard = screen.getByRole('region', { name: 'Open confession notice' })
    const settledConfInput = within(settledConfCard).getByLabelText(/Correction event ID/i) as HTMLInputElement
    expect(settledConfInput.value).toBe(EVENT_CORRECTION_ID)
    expect(settledConfInput.value).not.toBe(NEW_CORRECTION_ID)
    expect(screen.queryByText(/prefilled for confession below/i)).toBeNull()
  })

  it('LOCAL-F5b: harm correction settling while a prior confession POST is in flight waits until settlement and is not clobbered', async () => {
    let resolveConfession!: (r: Response) => void
    const wire = mockWire({
      onPost: (url) => {
        if (url.endsWith('/confessions')) {
          return new Promise<Response>((res) => { resolveConfession = res })
        }
        if (url.endsWith('/corrections')) {
          return json({
            event_id: NEW_CORRECTION_ID,
            staged: true,
            harm_correction: true,
            issued_by: SEAT.handle,
          })
        }
        return json({ ok: true })
      },
    })
    render(
      <main className="console">
        <CardNoticeActions cardId={CARD_ID} seat={SEAT} />
      </main>,
    )

    // 1. Start Confession A for EVENT_CORRECTION_ID (remains in flight)
    const confCard = await screen.findByRole('region', { name: 'Open confession notice' })
    fireEvent.change(within(confCard).getByLabelText(/Correction event ID/i), {
      target: { value: EVENT_CORRECTION_ID },
    })
    fireEvent.change(within(confCard).getByLabelText(/Confession expiry/i), {
      target: { value: '2026-12-22T18:00:00Z' },
    })
    fireEvent.click(within(confCard).getByRole('button', { name: /Hold to authorize confession/i }))
    fireEvent.click(within(confCard).getByRole('button', { name: /Confirm: authorize confession/i }))
    await waitFor(() => expect(wire.posts).toHaveLength(1))

    // 2. While Confession A is still in flight, submit Harm Correction B -> returns NEW_CORRECTION_ID
    const corrCard = screen.getByRole('region', { name: 'Record correction' })
    fireEvent.change(within(corrCard).getByLabelText(/Corrected event ID/i), {
      target: { value: EVENT_NOTICE_ID },
    })
    fireEvent.change(within(corrCard).getByLabelText(/Why the record is being corrected/i), {
      target: { value: 'Second harm correction arriving mid-confession' },
    })
    fireEvent.click(within(corrCard).getByRole('button', { name: /Hold to record correction/i }))
    fireEvent.click(within(corrCard).getByRole('button', { name: /Confirm: record correction/i }))
    await waitFor(() => expect(wire.posts).toHaveLength(2))
    await waitFor(() => {
      expect(screen.getByText(new RegExp(NEW_CORRECTION_ID))).toBeTruthy()
    })

    // 3. Now Confession A settles 200 OK; useAct clears Confession A's drafts, then deferred handoff prefills NEW_CORRECTION_ID
    await act(async () => {
      resolveConfession(json({
        notice_id: CONFESSION_NOTICE_ID,
        state: 'approved',
        approved_by: SEAT.handle,
        authorized_by: SEAT.handle,
      }))
      await Promise.resolve()
      await Promise.resolve()
      await Promise.resolve()
    })

    await waitFor(() => {
      expect(screen.getByText(new RegExp(CONFESSION_NOTICE_ID))).toBeTruthy()
      const settledConf = screen.getByRole('region', { name: 'Open confession notice' })
      const input = within(settledConf).getByLabelText(/Correction event ID/i) as HTMLInputElement
      expect(input.disabled).toBe(false)
      expect(input.value).toBe(NEW_CORRECTION_ID)
    })
  })
})
