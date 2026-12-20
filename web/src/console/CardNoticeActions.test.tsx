import { act, cleanup, fireEvent, render, screen, waitFor, within } from '@testing-library/react'
import axe from 'axe-core'
import { afterEach, describe, expect, it, vi } from 'vitest'

import { CardNoticeActions, HOLD_MS } from './CardNoticeActions'
import type { CardNotice } from './CaseRoom'
import { ConsoleShell } from './ConsoleShell'
import type { CardLedger } from './Ledger'
import { Drafts, SeatMemoryScope, useSeatMemory } from './session'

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
    await waitFor(() => expect(reasonInput.value).toBe(''))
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
      expect(within(withdrawCard).getByRole('status').textContent).toContain('notice is already dispatching')
    })
    // Draft preserved on 409!
    expect(reasonInput.value).toBe('Wrong campus wing listed')

    // Typing clears stale refusal immediately
    fireEvent.change(reasonInput, { target: { value: 'Wrong campus wing listed — updated' } })
    expect(within(withdrawCard).queryByRole('status')).toBeNull()

    // Blank/invisible 422 detail falls back to honest visible refusal (DON'T 6)
    await holdPointer(holdBtn, HOLD_MS)
    await waitFor(() => {
      expect(within(withdrawCard).getByRole('status').textContent).toContain('(422)')
    })
    expect(reasonInput.value).toBe('Wrong campus wing listed — updated')

    // Structured 403 detail.message surfaced verbatim
    await holdPointer(holdBtn, HOLD_MS)
    await waitFor(() => {
      expect(within(withdrawCard).getByRole('status').textContent).toContain('shield seat may not withdraw notices')
    })
    expect(reasonInput.value).toBe('Wrong campus wing listed — updated')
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
    await waitFor(() => expect(lineInput.value).toBe(''))

    // Clear with explicit confirmation step (click -> Confirm)
    const clearBtn = within(draftRow).getByRole('button', { name: /Hold to clear instruction/i })
    fireEvent.click(clearBtn)
    const confirmClear = within(draftRow).getByRole('button', { name: /Confirm: clear instruction/i })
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
      expect(within(draftRow).getByRole('status').textContent).toContain('cannot change notice content after approval')
    })
    expect(lineInput.value).toBe('Call campus desk 555-0199 for escort')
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
    const confCard = screen.getByRole('region', { name: 'Open confession notice' })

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
    })
    const confEventInput = within(confCard).getByLabelText(/Correction event ID/i) as HTMLInputElement
    expect(confEventInput.value).toBe(NEW_CORRECTION_ID)
    expect(reasonInput.value).toBe('')

    // Control 4: Open confession notice — naive timestamp refused client-side, tz-aware accepted
    const expiryInput = within(confCard).getByLabelText(/Confession expiry/i) as HTMLInputElement
    const confHold = within(confCard).getByRole('button', { name: /Hold to authorize confession/i }) as HTMLButtonElement
    expect(confHold.disabled).toBe(true)

    // Naive timestamp (no Z or offset) must stay disarmed and explain why
    fireEvent.change(expiryInput, { target: { value: '2026-12-22T18:00:00' } })
    expect(confHold.disabled).toBe(true)
    expect(confCard.textContent).toMatch(/timezone offset/i)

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
      expect(confEventInput.value).toBe('')
      expect(expiryInput.value).toBe('')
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
    const confCard = screen.getByRole('region', { name: 'Open confession notice' })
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
      expect(within(confCard).getByRole('status').textContent).toContain('already been confessed')
    })
    expect(confEventInput.value).toBe(EVENT_CORRECTION_ID)
    expect(expiryInput.value).toBe('2026-12-23T00:00:00Z')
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
    await waitFor(() => expect(reasonInput.value).toBe(''))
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
      expect(within(reopenCard).getByRole('status').textContent).toContain("card is 'active'")
    })
    expect(reasonInput.value).toBe('Checking reopen refusal')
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
      expect(within(withdrawCard1).getByRole('status').textContent).toContain('conflict while withdrawing')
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
    await waitFor(() => expect(input2.value).toBe(''))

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
      expect(within(withdrawCard).getByText(/No approved notices on this card to withdraw\./)).toBeTruthy()
    })
    window.history.replaceState({}, '', '/')
  })
})
