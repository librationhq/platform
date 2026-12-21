import { act, cleanup, fireEvent, render, screen, waitFor, within } from '@testing-library/react'
import { afterEach, describe, expect, it, vi } from 'vitest'

import { HOLD_MS, Retention, type RetentionListing } from './Retention'
import { Drafts, SeatMemoryScope, useSeatMemory } from './session'

const SEAT_DEAN = { handle: 'dean-rivera', display_name: 'Dean Rivera' }
const SEAT_SHIELD = { handle: 'shield-officer', display_name: 'Shield Officer' }
const PROPOSAL_1 = '00000000-0000-4000-8000-000000000101'
const POLICY_1 = '00000000-0000-4000-8000-000000000201'
const HOLD_1 = '00000000-0000-4000-8000-000000000301'
const CLOCK_1 = '00000000-0000-4000-8000-000000000401'
const CLOCK_2 = '00000000-0000-4000-8000-000000000402'
const PAUSE_MANUAL = '00000000-0000-4000-8000-000000000501'
const PAUSE_WORKER = '00000000-0000-4000-8000-000000000502'
const CARD_1 = '00000000-0000-4000-8000-000000000601'
const COMMIT_HEX = 'a'.repeat(64)

function jsonResponse(body: unknown, status = 200) {
  return new Response(JSON.stringify(body), {
    status,
    headers: { 'Content-Type': 'application/json' },
  })
}

function sampleListing(overrides: Partial<RetentionListing> = {}): RetentionListing {
  return {
    active_policy: {
      policy_id: POLICY_1,
      data_class: 'report_content',
      policy_ref: 'meridian-30d-v1',
      retention_seconds: 2592000,
      established_by: 'dean-rivera',
      established_at: '2026-12-10T10:00:00+00:00',
      superseded_at: null,
      superseded_by: null,
      co_signed_by: 'shield-officer',
      proposal_id: PROPOSAL_1,
    },
    policy_history: [],
    pending_proposals: [
      {
        proposal_id: PROPOSAL_1,
        data_class: 'report_content',
        policy_ref: 'meridian-90d-v2',
        retention_seconds: 7776000,
        action_commitment: COMMIT_HEX,
        state: 'pending',
        proposed_by: 'dean-rivera',
        proposal_reason: 'Adopt 90-day schedule',
        proposed_at: '2026-12-20T12:00:00+00:00',
        ttl_seconds: 86400,
        expires_at: '2026-12-21T12:00:00+00:00',
        co_signed_by: null,
        co_sign_reason: null,
        co_signed_at: null,
        decided_by: null,
        decision_reason: null,
        decided_at: null,
        resulting_policy_id: null,
      },
    ],
    legal_holds: [
      {
        hold_id: HOLD_1,
        scope: { kind: 'card', card_id: CARD_1 },
        placed_by: 'shield-officer',
        placed_at: '2026-12-15T09:00:00+00:00',
        lifted_at: null,
      },
    ],
    clocks: [
      {
        clock_id: CLOCK_1,
        card_id: CARD_1,
        report_id: '00000000-0000-4000-8000-000000000701',
        subject_ref: 'report:00000000-0000-4000-8000-000000000701',
        data_class: 'report_content',
        policy_ref: 'meridian-30d-v1',
        state: 'paused',
        expires_at: '2027-01-10T10:00:00+00:00',
        shredded: false,
        open_pauses: [
          {
            pause_id: PAUSE_MANUAL,
            cause: 'discovery',
            paused_by: 'dean-rivera',
            paused_at: '2026-12-18T11:00:00+00:00',
            is_worker_pause: false,
          },
        ],
      },
      {
        clock_id: CLOCK_2,
        card_id: CARD_1,
        report_id: '00000000-0000-4000-8000-000000000702',
        subject_ref: 'report:00000000-0000-4000-8000-000000000702',
        data_class: 'report_content',
        policy_ref: 'meridian-30d-v1',
        state: 'paused',
        expires_at: '2027-01-12T10:00:00+00:00',
        shredded: false,
        open_pauses: [
          {
            pause_id: PAUSE_WORKER,
            cause: 'hold',
            paused_by: 'worker.retention',
            paused_at: '2026-12-19T08:00:00+00:00',
            is_worker_pause: true,
          },
        ],
      },
    ],
    can_manage_policy: true,
    can_manage_holds: true,
    ...overrides,
  }
}

function Scoped({ seat, show = true }: { seat: { handle: string; display_name?: string } | null; show?: boolean }) {
  const drafts = useSeatMemory(seat ? seat.handle : null)
  return (
    <Drafts.Provider value={drafts}>
      {show ? <Retention seat={seat} /> : null}
    </Drafts.Provider>
  )
}

function renderRetention(seat: { handle: string; display_name?: string } | null) {
  return render(
    <SeatMemoryScope>
      <Scoped seat={seat} />
    </SeatMemoryScope>,
  )
}

afterEach(() => {
  vi.useRealTimers()
  cleanup()
  vi.restoreAllMocks()
})

/** Drive a genuine keyboard Enter -> Tab -> Enter confirmation ceremony. */
function confirmViaKeyboard(holdBtn: HTMLElement, confirmMatcher: RegExp, container?: HTMLElement) {
  fireEvent.keyDown(holdBtn, { key: 'Enter' })
  const confirmBtn = container
    ? within(container).getByRole('button', { name: confirmMatcher })
    : screen.getByRole('button', { name: confirmMatcher })
  const confirmGroup = confirmBtn.closest('.confirmstep') as HTMLElement
  fireEvent.keyDown(confirmGroup, { key: 'Tab' })
  fireEvent.focus(confirmBtn)
  fireEvent.keyDown(confirmBtn, { key: 'Enter' })
  fireEvent.click(confirmBtn, { clientX: 0, clientY: 0 })
}

describe('Retention panel (issue 3743)', () => {
  it('silently hides on 403 and fails closed without false calm on 500 or malformed JSON', async () => {
    vi.spyOn(globalThis, 'fetch').mockResolvedValueOnce(jsonResponse({ detail: 'forbidden' }, 403))
    const { container, unmount } = renderRetention(SEAT_DEAN)
    await waitFor(() => expect(globalThis.fetch).toHaveBeenCalledWith('/api/console/retention'))
    expect(container.querySelector('section.holds')).toBeNull()
    unmount()

    vi.spyOn(globalThis, 'fetch').mockResolvedValueOnce(jsonResponse({ detail: 'boom' }, 500))
    renderRetention(SEAT_DEAN)
    await screen.findByText(/could not be read/i)
    expect(screen.queryByText(/No active retention schedule/i)).toBeNull()
  })

  it('renders F5 DRAFT mark, active policy, self-co-sign disabled note, and worker-pause read-only', async () => {
    vi.spyOn(globalThis, 'fetch').mockResolvedValue(jsonResponse(sampleListing()))
    renderRetention(SEAT_DEAN)
    const section = await screen.findByRole('region', { name: 'Retention and legal holds' })
    expect(within(section).getAllByText('DRAFT, not locked')).toHaveLength(1)
    expect(within(section).getAllByText('meridian-30d-v1').length).toBeGreaterThanOrEqual(1)
    expect(
      within(section).getByText(
        'Proposed by your seat — a second distinct authorized operator must co-sign or refuse.',
      ),
    ).toBeTruthy()
    // Self-proposer cannot see co-sign or refuse buttons for own proposal
    expect(within(section).queryByRole('button', { name: /Hold to co-sign/i })).toBeNull()
    expect(within(section).queryByRole('button', { name: /Hold to refuse/i })).toBeNull()
    // Proposer can still revoke own pending proposal
    expect(within(section).getByRole('button', { name: /Hold to revoke/i })).toBeTruthy()
    // Worker pause is marked read-only and has no resume button on CLOCK_2
    expect(within(section).getByText(/Worker-managed pause/i)).toBeTruthy()
    const resumeButtons = within(section).getAllByRole('button', { name: /Hold to resume/i })
    expect(resumeButtons).toHaveLength(1)
  })

  it('drives propose, co-sign, refuse, revoke, place/lift hold, and pause/resume clock', async () => {
    const calls: Array<{ url: string; method: string; body: unknown }> = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      const method = init?.method ?? 'GET'
      const body = init?.body ? JSON.parse(String(init.body)) : null
      calls.push({ url, method, body })
      if (method === 'GET') return jsonResponse(sampleListing())
      return jsonResponse({ ok: true })
    })

    renderRetention(SEAT_SHIELD)
    const section = await screen.findByRole('region', { name: 'Retention and legal holds' })

    // 1. Propose policy
    fireEvent.change(within(section).getByLabelText(/Policy reference/i), { target: { value: 'meridian-180d-v3' } })
    fireEvent.change(within(section).getByLabelText(/Retention duration/i), { target: { value: '15552000' } })
    fireEvent.change(within(section).getByLabelText(/Why this schedule is proposed/i), {
      target: { value: 'Board ratified 180d schedule' },
    })
    confirmViaKeyboard(
      within(section).getByRole('button', { name: /Hold to propose schedule/i }),
      /Confirm: propose schedule/i,
      section,
    )
    await waitFor(() =>
      expect(calls.some((c) => c.method === 'POST' && c.url === '/api/console/retention/policies/proposals')).toBe(
        true,
      ),
    )

    // 2. Co-sign peer proposal (includes expected_commitment)
    fireEvent.change(within(section).getByLabelText(/Why you co-sign this proposal/i), {
      target: { value: 'Verified institutional retention requirement' },
    })
    confirmViaKeyboard(
      within(section).getByRole('button', { name: /Hold to co-sign/i }),
      /Confirm: co-sign/i,
      section,
    )
    await waitFor(() =>
      expect(
        calls.some(
          (c) =>
            c.method === 'POST'
            && c.url === `/api/console/retention/policies/proposals/${PROPOSAL_1}/co-sign`
            && (c.body as { expected_commitment?: string })?.expected_commitment === COMMIT_HEX,
        ),
      ).toBe(true),
    )

    // 3. Refuse peer proposal
    fireEvent.change(within(section).getByLabelText(/Why you refuse this proposal/i), {
      target: { value: 'Duration too short for audit policy' },
    })
    confirmViaKeyboard(
      within(section).getByRole('button', { name: /Hold to refuse/i }),
      /Confirm: refuse/i,
      section,
    )
    await waitFor(() =>
      expect(
        calls.some(
          (c) => c.method === 'POST' && c.url === `/api/console/retention/policies/proposals/${PROPOSAL_1}/refuse`,
        ),
      ).toBe(true),
    )

    // 4. Revoke proposal
    fireEvent.change(within(section).getByLabelText(/Why you revoke this proposal/i), {
      target: { value: 'Superseded by corrected draft' },
    })
    confirmViaKeyboard(
      within(section).getByRole('button', { name: /Hold to revoke/i }),
      /Confirm: revoke/i,
      section,
    )
    await waitFor(() =>
      expect(
        calls.some(
          (c) => c.method === 'POST' && c.url === `/api/console/retention/policies/proposals/${PROPOSAL_1}/revoke`,
        ),
      ).toBe(true),
    )

    // 5. Place legal hold (tenant scope)
    fireEvent.change(within(section).getByLabelText(/Hold scope kind/i), { target: { value: 'tenant' } })
    fireEvent.change(within(section).getByLabelText(/Why this legal hold is placed/i), {
      target: { value: 'Preservation notice received' },
    })
    confirmViaKeyboard(
      within(section).getByRole('button', { name: /Hold to place legal hold/i }),
      /Confirm: place legal hold/i,
      section,
    )
    await waitFor(() =>
      expect(calls.some((c) => c.method === 'POST' && c.url === '/api/console/retention/legal-holds')).toBe(true),
    )

    // 6. Lift legal hold
    fireEvent.change(within(section).getByLabelText(/Why this legal hold is lifted/i), {
      target: { value: 'Preservation order concluded' },
    })
    confirmViaKeyboard(
      within(section).getByRole('button', { name: /Hold to lift legal hold/i }),
      /Confirm: lift legal hold/i,
      section,
    )
    await waitFor(() =>
      expect(calls.some((c) => c.method === 'POST' && c.url === `/api/console/retention/legal-holds/${HOLD_1}/lift`)).toBe(
        true,
      ),
    )

    // 7. Pause clock
    const pauseReasons = within(section).getAllByLabelText(/Why this clock is paused/i)
    fireEvent.change(pauseReasons[0], { target: { value: 'Active discovery review' } })
    const pauseButtons = within(section).getAllByRole('button', { name: /Hold to pause clock/i })
    confirmViaKeyboard(pauseButtons[0], /Confirm: pause clock/i, section)
    await waitFor(() =>
      expect(calls.some((c) => c.method === 'POST' && c.url === `/api/console/retention/clocks/${CLOCK_1}/pause`)).toBe(
        true,
      ),
    )

    // 8. Resume manual pause
    fireEvent.change(within(section).getByLabelText(/Why this clock is resumed/i), {
      target: { value: 'Discovery review complete' },
    })
    confirmViaKeyboard(
      within(section).getByRole('button', { name: /Hold to resume clock/i }),
      /Confirm: resume clock/i,
      section,
    )
    await waitFor(() =>
      expect(calls.some((c) => c.method === 'POST' && c.url === `/api/console/retention/clocks/${CLOCK_1}/resume`)).toBe(
        true,
      ),
    )
  })

  it('prevents 1-frame cross-seat leak on seat switch and calls markActed across unmount', async () => {
    let resolveLift!: (r: Response) => void
    let getCount = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation((input, init) => {
      const url = String(input)
      if ((init?.method ?? 'GET') === 'POST' && url.endsWith('/lift')) {
        return new Promise<Response>((res) => { resolveLift = res })
      }
      getCount += 1
      return Promise.resolve(jsonResponse(sampleListing()))
    })

    const { rerender, container } = render(
      <SeatMemoryScope>
        <Scoped seat={SEAT_SHIELD} show />
      </SeatMemoryScope>,
    )
    await screen.findByRole('region', { name: 'Retention and legal holds' })

    // Seat switch: synchronous render-phase reset clears previous seat's data immediately (0 frames leaked)
    rerender(
      <SeatMemoryScope>
        <Scoped seat={SEAT_DEAN} show />
      </SeatMemoryScope>,
    )
    expect(container.querySelector('section.holds')).toBeNull()
    await screen.findByRole('region', { name: 'Retention and legal holds' })

    // Cross-mount markActed: start POST, unmount while in flight, resolve POST, remount -> triggers fresh GET
    fireEvent.change(screen.getByLabelText(/Why this legal hold is lifted/i), {
      target: { value: 'Closed while navigating away' },
    })
    confirmViaKeyboard(
      screen.getByRole('button', { name: /Hold to lift legal hold/i }),
      /Confirm: lift legal hold/i,
    )

    const getsBeforeUnmount = getCount
    rerender(
      <SeatMemoryScope>
        <Scoped seat={SEAT_DEAN} show={false} />
      </SeatMemoryScope>,
    )
    await act(async () => {
      resolveLift(jsonResponse({ hold_id: HOLD_1 }))
      await Promise.resolve()
    })

    rerender(
      <SeatMemoryScope>
        <Scoped seat={SEAT_DEAN} show />
      </SeatMemoryScope>,
    )
    await waitFor(() => expect(getCount).toBeGreaterThan(getsBeforeUnmount))
  })

  it('hardens HoldToSign against Order-A/B, secondary pointer, window blur, and rapid confirm double-tap', async () => {
    let postCount = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (_input, init) => {
      if ((init?.method ?? 'GET') === 'POST') {
        postCount += 1
        return jsonResponse({ hold_id: HOLD_1 })
      }
      return jsonResponse(sampleListing())
    })

    renderRetention(SEAT_SHIELD)
    await screen.findByRole('region', { name: 'Retention and legal holds' })

    const reasonInput = screen.getByLabelText(/Why this legal hold is lifted/i)
    fireEvent.change(reasonInput, { target: { value: 'Order-A and confirmstep guard check' } })
    const holdBtn = screen.getByRole('button', { name: /Hold to lift legal hold/i })

    vi.useFakeTimers()

    // Order-A: primary pointer holds for full HOLD_MS -> commits once; trailing click opens NO confirmstep
    fireEvent.pointerDown(holdBtn, { button: 0, pointerId: 1, isPrimary: true })
    // Secondary pointer leave must NOT cancel primary hold
    fireEvent.pointerLeave(holdBtn, { pointerId: 2, isPrimary: false })
    await act(async () => {
      vi.advanceTimersByTime(HOLD_MS)
      await Promise.resolve()
    })
    fireEvent.pointerUp(holdBtn, { button: 0, pointerId: 1, isPrimary: true })
    fireEvent.click(holdBtn, { detail: 1, clientX: 100, clientY: 100 })
    expect(postCount).toBe(1)
    expect(screen.queryByRole('button', { name: /Confirm: lift legal hold/i })).toBeNull()

    // Window blur cancels an active hold before HOLD_MS (re-query live controls after Order-A refresh)
    await act(async () => {
      await Promise.resolve()
      await Promise.resolve()
    })
    const liveReasonInput = screen.getByLabelText(/Why this legal hold is lifted/i)
    const liveHoldBtn = screen.getByRole('button', { name: /Hold to lift legal hold/i })
    fireEvent.change(liveReasonInput, { target: { value: 'Blur abort check' } })
    fireEvent.pointerDown(liveHoldBtn, { button: 0, pointerId: 3, isPrimary: true })
    fireEvent(window, new Event('blur'))
    await act(async () => {
      vi.advanceTimersByTime(HOLD_MS)
      await Promise.resolve()
    })
    expect(postCount).toBe(1)

    // Order-B: short click opens .confirmstep; rapid pointer double-tap (<450ms at same point) is ignored!
    fireEvent.click(liveHoldBtn, { detail: 1, clientX: 120, clientY: 120 })
    const confirmBtn = screen.getByRole('button', { name: /Confirm: lift legal hold/i })
    fireEvent.click(confirmBtn, { detail: 1, clientX: 125, clientY: 125 })
    expect(postCount).toBe(1)

    // After 450ms dwell and deliberate click, Confirm commits cleanly
    await act(async () => {
      vi.advanceTimersByTime(HOLD_MS)
      await Promise.resolve()
    })
    fireEvent.click(confirmBtn, { detail: 1, clientX: 200, clientY: 200 })
    await act(async () => {
      await Promise.resolve()
    })
    expect(postCount).toBe(2)
  })

  it('R2 P0-4 & P1-4: window pointerup/move aborts active hold, sync draftKey bails, right-button pointerup does not abort', async () => {
    let postCount = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (_input, init) => {
      if ((init?.method ?? 'GET') === 'POST') {
        postCount += 1
        return jsonResponse({ hold_id: HOLD_1 })
      }
      return jsonResponse(sampleListing())
    })

    renderRetention(SEAT_SHIELD)
    await screen.findByRole('region', { name: 'Retention and legal holds' })
    const reasonInput = screen.getByLabelText(/Why this legal hold is lifted/i)
    fireEvent.change(reasonInput, { target: { value: 'Window abort check' } })
    const holdBtn = screen.getByRole('button', { name: /Hold to lift legal hold/i })

    vi.spyOn(holdBtn, 'getBoundingClientRect').mockReturnValue({
      left: 100, top: 100, right: 200, bottom: 140, width: 100, height: 40, x: 100, y: 100, toJSON: () => ({}),
    })

    vi.useFakeTimers()

    // P0-4a: window pointerup outside button aborts active 900ms hold
    fireEvent.pointerDown(holdBtn, { button: 0, pointerType: 'mouse', pointerId: 10, isPrimary: true, clientX: 150, clientY: 120 })
    fireEvent(window, new MouseEvent('pointerup', { bubbles: true, button: 0, clientX: 10, clientY: 10 }))
    await act(async () => {
      vi.advanceTimersByTime(HOLD_MS)
      await Promise.resolve()
    })
    expect(postCount).toBe(0)

    // P0-4b: window pointermove outside button rect aborts active 900ms hold
    fireEvent.pointerDown(holdBtn, { button: 0, pointerType: 'mouse', pointerId: 11, isPrimary: true, clientX: 150, clientY: 120 })
    fireEvent(window, new MouseEvent('pointermove', { bubbles: true, clientX: 400, clientY: 400 }))
    await act(async () => {
      vi.advanceTimersByTime(HOLD_MS)
      await Promise.resolve()
    })
    expect(postCount).toBe(0)

    // P1-4: right-button mouse pointerup (button: 2) during left-button hold (button: 0) does NOT abort hold
    fireEvent.pointerDown(holdBtn, { button: 0, pointerType: 'mouse', pointerId: 12, isPrimary: true, clientX: 150, clientY: 120 })
    fireEvent.pointerUp(holdBtn, { button: 2, pointerType: 'mouse', pointerId: 12, isPrimary: true, clientX: 150, clientY: 120 })
    await act(async () => {
      vi.advanceTimersByTime(HOLD_MS)
      await Promise.resolve()
    })
    expect(postCount).toBe(1)
  })

  it('R2 P0-5 & P1-3: confirmstep blocks 2nd & 3rd stationary taps, blocks (0,0) pointer tap, survives non-Node blur', async () => {
    let postCount = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (_input, init) => {
      if ((init?.method ?? 'GET') === 'POST') {
        postCount += 1
        return jsonResponse({ hold_id: HOLD_1 })
      }
      return jsonResponse(sampleListing())
    })

    renderRetention(SEAT_SHIELD)
    await screen.findByRole('region', { name: 'Retention and legal holds' })
    const reasonInput = screen.getByLabelText(/Why this legal hold is lifted/i)
    fireEvent.change(reasonInput, { target: { value: 'Confirmstep multi-tap guard' } })
    const holdBtn = screen.getByRole('button', { name: /Hold to lift legal hold/i })

    vi.useFakeTimers()

    // Open confirmstep via pointer tap at (120, 120)
    fireEvent.click(holdBtn, { detail: 1, clientX: 120, clientY: 120 })
    const confirmBtn = screen.getByRole('button', { name: /Confirm: lift legal hold/i })
    const confirmGroup = confirmBtn.closest('.confirmstep') as HTMLElement

    // P1-3: non-Node EventTarget (window) relatedTarget on blur must not throw
    const nonNodeBlur = new FocusEvent('focusout', { bubbles: true })
    Object.defineProperty(nonNodeBlur, 'relatedTarget', { value: window })
    expect(() => {
      fireEvent(confirmGroup, nonNodeBlur)
    }).not.toThrow()

    // Re-open confirmstep at (120, 120)
    fireEvent.click(holdBtn, { detail: 1, clientX: 120, clientY: 120 })
    const confirmBtn2 = screen.getByRole('button', { name: /Confirm: lift legal hold/i })

    // Advance past 450ms dwell; 2nd AND 3rd stationary taps at same spot MUST STILL be blocked!
    await act(async () => {
      vi.advanceTimersByTime(HOLD_MS)
      await Promise.resolve()
    })
    fireEvent.click(confirmBtn2, { detail: 1, clientX: 122, clientY: 122 })
    fireEvent.click(confirmBtn2, { detail: 1, clientX: 121, clientY: 121 })
    expect(postCount).toBe(0)

    // P0-5: pointer tap at (0,0) right after open must NOT bypass dwell guard as bare AT click!
    fireEvent.click(screen.getByRole('button', { name: /Cancel/i }))
    fireEvent.click(holdBtn, { detail: 1, clientX: 120, clientY: 120 })
    const confirmBtn3 = screen.getByRole('button', { name: /Confirm: lift legal hold/i })
    fireEvent.pointerDown(confirmBtn3, { button: 0, pointerType: 'touch', pointerId: 21, isPrimary: true, clientX: 0, clientY: 0 })
    fireEvent.pointerUp(confirmBtn3, { button: 0, pointerType: 'touch', pointerId: 21, isPrimary: true, clientX: 0, clientY: 0 })
    fireEvent.click(confirmBtn3, { detail: 1, clientX: 0, clientY: 0 })
    expect(postCount).toBe(0)

    // After dwell + distinct pointer position >24px away, Confirm commits cleanly
    await act(async () => {
      vi.advanceTimersByTime(HOLD_MS)
      await Promise.resolve()
    })
    fireEvent.pointerDown(confirmBtn3, { button: 0, pointerType: 'mouse', pointerId: 22, isPrimary: true, clientX: 250, clientY: 250 })
    fireEvent.pointerUp(confirmBtn3, { button: 0, pointerType: 'mouse', pointerId: 22, isPrimary: true, clientX: 250, clientY: 250 })
    fireEvent.click(confirmBtn3, { detail: 1, clientX: 250, clientY: 250 })
    await act(async () => {
      await Promise.resolve()
    })
    expect(postCount).toBe(1)
  })

  it('R2 P0-6 & P1-6: hides false calm and disables stale buttons while follow-up GET is in flight, refreshes on 409, and persists refusal across unmount', async () => {
    let getCalls = 0
    let resolveFollowUpGet!: (r: Response) => void
    let resolveRefusalPost!: (r: Response) => void
    let mode: 'success-hold-get' | 'conflict-409' | 'unmount-409' = 'success-hold-get'

    vi.spyOn(globalThis, 'fetch').mockImplementation((_input, init) => {
      if ((init?.method ?? 'GET') === 'POST') {
        if (mode === 'conflict-409') {
          return Promise.resolve(jsonResponse({ detail: 'conflict' }, 409))
        }
        if (mode === 'unmount-409') {
          return new Promise<Response>((res) => { resolveRefusalPost = res })
        }
        return Promise.resolve(jsonResponse({ ok: true }))
      }
      getCalls += 1
      if (getCalls === 1) {
        return Promise.resolve(jsonResponse(sampleListing({ active_policy: null })))
      }
      if (mode === 'success-hold-get' && getCalls === 2) {
        return new Promise<Response>((res) => { resolveFollowUpGet = res })
      }
      return Promise.resolve(jsonResponse(sampleListing()))
    })

    const { rerender } = render(
      <SeatMemoryScope>
        <Scoped seat={SEAT_SHIELD} show />
      </SeatMemoryScope>,
    )
    await screen.findByText(/No active retention schedule established yet/i)

    // P0-6: co-sign succeeds, follow-up GET is pending -> NO false calm & stale buttons disabled!
    fireEvent.change(screen.getByLabelText(/Why you co-sign this proposal/i), {
      target: { value: 'Approving first schedule' },
    })
    confirmViaKeyboard(
      screen.getByRole('button', { name: /Hold to co-sign/i }),
      /Confirm: co-sign/i,
    )
    await waitFor(() => expect(getCalls).toBe(2))
    expect(screen.queryByText(/No active retention schedule established yet/i)).toBeNull()
    expect(screen.queryByRole('button', { name: /Hold to co-sign/i })).toBeNull()

    await act(async () => {
      resolveFollowUpGet(jsonResponse(sampleListing()))
      await Promise.resolve()
    })
    await screen.findByRole('button', { name: /Refresh/i })

    // P1-6a: 409 conflict automatically triggers follow-up GET
    mode = 'conflict-409'
    const getsBefore409 = getCalls
    fireEvent.change(screen.getByLabelText(/Why this legal hold is lifted/i), {
      target: { value: 'Stale lift conflict' },
    })
    confirmViaKeyboard(
      screen.getByRole('button', { name: /Hold to lift legal hold/i }),
      /Confirm: lift legal hold/i,
    )
    await waitFor(() => expect(getCalls).toBeGreaterThan(getsBefore409))

    // P1-6b: 409 settling while unmounted persists refusal into SeatMemoryScope for remount!
    mode = 'unmount-409'
    fireEvent.change(screen.getByLabelText(/Why this legal hold is lifted/i), {
      target: { value: 'Unmount refusal check' },
    })
    confirmViaKeyboard(
      screen.getByRole('button', { name: /Hold to lift legal hold/i }),
      /Confirm: lift legal hold/i,
    )
    rerender(
      <SeatMemoryScope>
        <Scoped seat={SEAT_SHIELD} show={false} />
      </SeatMemoryScope>,
    )
    await act(async () => {
      resolveRefusalPost(jsonResponse({ detail: 'conflict' }, 409))
      await Promise.resolve()
    })
    mode = 'conflict-409'
    rerender(
      <SeatMemoryScope>
        <Scoped seat={SEAT_SHIELD} show />
      </SeatMemoryScope>,
    )
    await screen.findByText(/conflicts with the current state/i)
  })

  it('R2 P1-5: fails closed on malformed GET payloads (missing scope.card_id, non-integer retention_seconds, unredacted person without person_ref)', async () => {
    const malformedPayloads = [
      sampleListing({
        legal_holds: [
          { hold_id: HOLD_1, scope: { kind: 'card' } as unknown as { kind: 'card'; card_id: string }, placed_by: 'shield-officer', placed_at: '2026-12-15T09:00:00+00:00', lifted_at: null },
        ],
      }),
      sampleListing({
        active_policy: { ...sampleListing().active_policy!, retention_seconds: 12.5 },
      }),
      sampleListing({
        legal_holds: [
          { hold_id: HOLD_1, scope: { kind: 'person', person_ref_redacted: false }, placed_by: 'shield-officer', placed_at: '2026-12-15T09:00:00+00:00', lifted_at: null },
        ],
      }),
    ]
    for (const payload of malformedPayloads) {
      vi.spyOn(globalThis, 'fetch').mockResolvedValueOnce(jsonResponse(payload))
      const { unmount } = renderRetention(SEAT_SHIELD)
      await screen.findByText(/could not be read/i)
      expect(screen.queryByText(/undefined/i)).toBeNull()
      unmount()
      vi.restoreAllMocks()
    }
  })

  it('R3 P0-R2-2: blocks unknown-origin (0,0) clicks on Hold & Confirm while allowing Enter -> Tab -> Enter', async () => {
    let postCount = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (_input, init) => {
      if ((init?.method ?? 'GET') === 'POST') {
        postCount += 1
        return jsonResponse({ hold_id: HOLD_1 })
      }
      return jsonResponse(sampleListing())
    })

    renderRetention(SEAT_SHIELD)
    await screen.findByRole('region', { name: 'Retention and legal holds' })
    fireEvent.change(screen.getByLabelText(/Why this legal hold is lifted/i), {
      target: { value: 'Unknown origin 0,0 guard test' },
    })
    const holdBtn = screen.getByRole('button', { name: /Hold to lift legal hold/i })

    vi.useFakeTimers()

    // 1A: Non-keyboard click on Hold at (0,0) must arm dwell & stale-aim
    fireEvent.click(holdBtn, { clientX: 0, clientY: 0 })
    const confirm1 = screen.getByRole('button', { name: /Confirm: lift legal hold/i })
    fireEvent.click(confirm1, { clientX: 0, clientY: 0 })
    expect(postCount).toBe(0)

    // 1B: Pointer tap opens confirmstep at (120,120); bare Confirm click at (0,0)
    // WITHOUT pointerDown or keyboard activation is blocked during dwell AND stale-aim
    fireEvent.click(screen.getByRole('button', { name: /Cancel/i }))
    fireEvent.click(holdBtn, { clientX: 120, clientY: 120 })
    const confirm2 = screen.getByRole('button', { name: /Confirm: lift legal hold/i })
    fireEvent.click(confirm2, { clientX: 0, clientY: 0 })
    expect(postCount).toBe(0)
    await act(async () => {
      vi.advanceTimersByTime(500)
      await Promise.resolve()
    })
    fireEvent.click(confirm2, { clientX: 0, clientY: 0 })
    expect(postCount).toBe(0)

    // Genuine keyboard path: Enter on Hold -> Tab -> Focus Confirm -> Enter + click commits
    fireEvent.click(screen.getByRole('button', { name: /Cancel/i }))
    fireEvent.keyDown(holdBtn, { key: 'Enter' })
    const confirm3 = screen.getByRole('button', { name: /Confirm: lift legal hold/i })
    const confirmGroup = confirm3.closest('.confirmstep') as HTMLElement
    fireEvent.keyDown(confirmGroup, { key: 'Tab' })
    fireEvent.focus(confirm3)
    fireEvent.keyDown(confirm3, { key: 'Enter' })
    fireEvent.click(confirm3, { clientX: 0, clientY: 0 })
    await act(async () => {
      await Promise.resolve()
    })
    expect(postCount).toBe(1)
  })

  it('R3 P0-R2-3: prevents permanent Confirm deadlock on 5-frame drag-resize (2A) & 2px height-only resize (2B) while blocking rapid former-Cancel taps', async () => {
    let postCount = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (_input, init) => {
      if ((init?.method ?? 'GET') === 'POST') {
        postCount += 1
        return jsonResponse({ hold_id: HOLD_1 })
      }
      return jsonResponse(sampleListing())
    })

    const mkRect = (left: number, top: number, right: number, bottom: number): DOMRect => ({
      left,
      top,
      right,
      bottom,
      width: right - left,
      height: bottom - top,
      x: left,
      y: top,
      toJSON: () => ({}),
    })

    renderRetention(SEAT_SHIELD)
    await screen.findByRole('region', { name: 'Retention and legal holds' })
    fireEvent.change(screen.getByLabelText(/Why this legal hold is lifted/i), {
      target: { value: 'Drag resize and 2px reflow check' },
    })

    vi.useFakeTimers()

    // 2A: 5-frame continuous drag-resize moving Cancel across Confirm's center (150, 120)
    const hold1 = screen.getByRole('button', { name: /Hold to lift legal hold/i })
    fireEvent.click(hold1, { clientX: 50, clientY: 50 })
    const confirm1 = screen.getByRole('button', { name: /Confirm: lift legal hold/i })
    const cancel1 = screen.getByRole('button', { name: /Cancel/i })
    let cancelBox = mkRect(200, 100, 280, 140)
    let confirmBox = mkRect(100, 100, 200, 140)
    vi.spyOn(cancel1, 'getBoundingClientRect').mockImplementation(() => cancelBox)
    vi.spyOn(confirm1, 'getBoundingClientRect').mockImplementation(() => confirmBox)
    // Establish baseline initial rect after mocking
    fireEvent(window, new Event('resize'))
    for (const left of [180, 160, 140, 120]) {
      await act(async () => {
        vi.advanceTimersByTime(50)
      })
      cancelBox = mkRect(left, 100, left + 80, 140)
      fireEvent(window, new Event('resize'))
    }
    // 10s later, deliberate click on Confirm center (150, 120) MUST NOT deadlock
    await act(async () => {
      vi.advanceTimersByTime(10_000)
      await Promise.resolve()
    })
    fireEvent.pointerDown(confirm1, { button: 0, pointerType: 'mouse', pointerId: 31, isPrimary: true, clientX: 150, clientY: 120 })
    fireEvent.pointerUp(confirm1, { button: 0, pointerType: 'mouse', pointerId: 31, isPrimary: true, clientX: 150, clientY: 120 })
    fireEvent.click(confirm1, { clientX: 150, clientY: 120 })
    await act(async () => {
      await Promise.resolve()
      await Promise.resolve()
    })
    expect(postCount).toBe(1)

    // 2B: 2px height-only resize must NEVER arm 12px slop over Confirm's right edge (108, 120)
    fireEvent.change(screen.getByLabelText(/Why this legal hold is lifted/i), {
      target: { value: 'Two px height reflow check' },
    })
    const hold2 = screen.getByRole('button', { name: /Hold to lift legal hold/i })
    fireEvent.click(hold2, { clientX: 50, clientY: 50 })
    const confirm2 = screen.getByRole('button', { name: /Confirm: lift legal hold/i })
    const cancel2 = screen.getByRole('button', { name: /Cancel/i })
    cancelBox = mkRect(118, 100, 200, 140)
    confirmBox = mkRect(20, 100, 112, 140)
    vi.spyOn(cancel2, 'getBoundingClientRect').mockImplementation(() => cancelBox)
    vi.spyOn(confirm2, 'getBoundingClientRect').mockImplementation(() => confirmBox)
    fireEvent(window, new Event('resize'))
    await act(async () => {
      vi.advanceTimersByTime(600)
    })
    cancelBox = mkRect(118, 100, 200, 142)
    fireEvent(window, new Event('resize'))
    fireEvent.pointerDown(confirm2, { button: 0, pointerType: 'mouse', pointerId: 32, isPrimary: true, clientX: 108, clientY: 120 })
    fireEvent.pointerUp(confirm2, { button: 0, pointerType: 'mouse', pointerId: 32, isPrimary: true, clientX: 108, clientY: 120 })
    fireEvent.click(confirm2, { clientX: 108, clientY: 120 })
    await act(async () => {
      await Promise.resolve()
      await Promise.resolve()
    })
    expect(postCount).toBe(2)

    // Genuine former-Cancel protection: 1st/2nd/3rd rapid stationary taps right after shift stay BLOCKED;
    // deliberate click 10s later succeeds
    fireEvent.change(screen.getByLabelText(/Why this legal hold is lifted/i), {
      target: { value: 'Rapid former cancel tap guard' },
    })
    const hold3 = screen.getByRole('button', { name: /Hold to lift legal hold/i })
    fireEvent.click(hold3, { clientX: 50, clientY: 50 })
    const confirm3 = screen.getByRole('button', { name: /Confirm: lift legal hold/i })
    const cancel3 = screen.getByRole('button', { name: /Cancel/i })
    cancelBox = mkRect(200, 100, 280, 140)
    confirmBox = mkRect(100, 100, 190, 140)
    vi.spyOn(cancel3, 'getBoundingClientRect').mockImplementation(() => cancelBox)
    vi.spyOn(confirm3, 'getBoundingClientRect').mockImplementation(() => confirmBox)
    fireEvent(window, new Event('resize'))
    await act(async () => {
      vi.advanceTimersByTime(600)
    })
    // Shift Cancel away and move Confirm directly onto Cancel's old spot (200..280, 100..140)
    cancelBox = mkRect(20, 180, 100, 220)
    confirmBox = mkRect(200, 100, 280, 140)
    fireEvent(window, new Event('resize'))
    for (const dt of [50, 250, 300]) {
      await act(async () => {
        vi.advanceTimersByTime(dt)
      })
      fireEvent.pointerDown(confirm3, { button: 0, pointerType: 'touch', pointerId: 33, isPrimary: true, clientX: 240, clientY: 120 })
      fireEvent.pointerUp(confirm3, { button: 0, pointerType: 'touch', pointerId: 33, isPrimary: true, clientX: 240, clientY: 120 })
      fireEvent.click(confirm3, { clientX: 240, clientY: 120 })
    }
    expect(postCount).toBe(2)

    await act(async () => {
      vi.advanceTimersByTime(10_000)
      await Promise.resolve()
    })
    fireEvent.pointerDown(confirm3, { button: 0, pointerType: 'touch', pointerId: 34, isPrimary: true, clientX: 240, clientY: 120 })
    fireEvent.pointerUp(confirm3, { button: 0, pointerType: 'touch', pointerId: 34, isPrimary: true, clientX: 240, clientY: 120 })
    fireEvent.click(confirm3, { clientX: 240, clientY: 120 })
    await act(async () => {
      await Promise.resolve()
      await Promise.resolve()
    })
    expect(postCount).toBe(3)
  })

  it('R3 P1-R2-1: ArrowDown does not latch keyboard focus clearing for hesitant touch onFocus', async () => {
    let postCount = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (_input, init) => {
      if ((init?.method ?? 'GET') === 'POST') {
        postCount += 1
        return jsonResponse({ hold_id: HOLD_1 })
      }
      return jsonResponse(sampleListing())
    })

    renderRetention(SEAT_SHIELD)
    await screen.findByRole('region', { name: 'Retention and legal holds' })
    fireEvent.change(screen.getByLabelText(/Why this legal hold is lifted/i), {
      target: { value: 'ArrowDown touch focus guard' },
    })
    const holdBtn = screen.getByRole('button', { name: /Hold to lift legal hold/i })

    vi.useFakeTimers()

    fireEvent.click(holdBtn, { clientX: 120, clientY: 120 })
    const confirmBtn = screen.getByRole('button', { name: /Confirm: lift legal hold/i })
    const confirmGroup = confirmBtn.closest('.confirmstep') as HTMLElement
    // ArrowDown must NOT arm Tab focus guard clearing
    fireEvent.keyDown(confirmGroup, { key: 'ArrowDown' })
    await act(async () => {
      vi.advanceTimersByTime(10)
    })
    fireEvent.focus(confirmBtn)
    await act(async () => {
      vi.advanceTimersByTime(10)
    })
    fireEvent.click(confirmBtn, { clientX: 122, clientY: 122 })
    expect(postCount).toBe(0)
  })

  it('R3 P1-R2-2: contextMenu during long-press suppresses trailing click within 450ms TTL', async () => {
    vi.spyOn(globalThis, 'fetch').mockResolvedValue(jsonResponse(sampleListing()))

    renderRetention(SEAT_SHIELD)
    await screen.findByRole('region', { name: 'Retention and legal holds' })
    fireEvent.change(screen.getByLabelText(/Why this legal hold is lifted/i), {
      target: { value: 'Context menu trailing click guard' },
    })
    const holdBtn = screen.getByRole('button', { name: /Hold to lift legal hold/i })

    vi.useFakeTimers()

    fireEvent.pointerDown(holdBtn, { button: 0, pointerType: 'touch', pointerId: 40, isPrimary: true, clientX: 120, clientY: 120 })
    await act(async () => {
      vi.advanceTimersByTime(200)
    })
    fireEvent.contextMenu(holdBtn)
    await act(async () => {
      vi.advanceTimersByTime(50)
    })
    fireEvent.pointerUp(holdBtn, { button: 0, pointerType: 'touch', pointerId: 40, isPrimary: true, clientX: 120, clientY: 120 })
    fireEvent.click(holdBtn, { clientX: 120, clientY: 120 })
    expect(screen.queryByRole('button', { name: /Confirm: lift legal hold/i })).toBeNull()

    // After 450ms TTL expires, deliberate click opens .confirmstep cleanly
    await act(async () => {
      vi.advanceTimersByTime(500)
    })
    fireEvent.click(holdBtn, { clientX: 120, clientY: 120 })
    expect(screen.getByRole('button', { name: /Confirm: lift legal hold/i })).toBeTruthy()
  })

  it('R3 P1-R2-3: 409 auto-refresh lands focus on status banner and manual Refresh preserves focus (never document.body)', async () => {
    let getCalls = 0
    let resolve409Get!: (r: Response) => void
    let resolveManualGet!: (r: Response) => void

    vi.spyOn(globalThis, 'fetch').mockImplementation((_input, init) => {
      if ((init?.method ?? 'GET') === 'POST') {
        return Promise.resolve(jsonResponse({ detail: 'conflict' }, 409))
      }
      getCalls += 1
      if (getCalls === 1) return Promise.resolve(jsonResponse(sampleListing()))
      if (getCalls === 2) return new Promise<Response>((res) => { resolve409Get = res })
      return new Promise<Response>((res) => { resolveManualGet = res })
    })

    renderRetention(SEAT_SHIELD)
    await screen.findByRole('region', { name: 'Retention and legal holds' })

    // Trigger 409 conflict via keyboard confirmation so focus starts inside .confirmstep
    fireEvent.change(screen.getByLabelText(/Why this legal hold is lifted/i), {
      target: { value: 'Conflict focus landing test' },
    })
    const holdBtn = screen.getByRole('button', { name: /Hold to lift legal hold/i })
    fireEvent.keyDown(holdBtn, { key: 'Enter' })
    const confirmBtn = screen.getByRole('button', { name: /Confirm: lift legal hold/i })
    confirmBtn.focus()
    fireEvent.keyDown(confirmBtn, { key: 'Enter' })
    fireEvent.click(confirmBtn, { clientX: 0, clientY: 0 })

    await waitFor(() => expect(getCalls).toBe(2))
    await act(async () => {
      resolve409Get(jsonResponse(sampleListing()))
      await Promise.resolve()
    })
    const statusBanner = await screen.findByText(/conflicts with the current state/i)
    await waitFor(() => expect(document.activeElement).toBe(statusBanner))

    // Manual Refresh preserves focus on Refresh button during AND after refresh (never document.body)
    const refreshBtn = screen.getByRole('button', { name: /Refresh/i })
    refreshBtn.focus()
    expect(document.activeElement).toBe(refreshBtn)
    fireEvent.click(refreshBtn)
    await waitFor(() => expect(getCalls).toBe(3))
    expect(document.activeElement).toBe(refreshBtn)
    await act(async () => {
      resolveManualGet(jsonResponse(sampleListing()))
      await Promise.resolve()
    })
    await screen.findByRole('button', { name: /Hold to lift legal hold/i })
    expect(document.activeElement).toBe(refreshBtn)
  })

  it('R4 P1-R3-1: R3-ATTACK-BURST-1 (separate shift + 40ms scroll) and R3-ATTACK-BURST-2 (drag across Confirm -> 10ms blocked, 10s succeeds)', async () => {
    let postCount = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (_input, init) => {
      if ((init?.method ?? 'GET') === 'POST') {
        postCount += 1
        return jsonResponse({ hold_id: HOLD_1 })
      }
      return jsonResponse(sampleListing())
    })

    const mkRect = (left: number, top: number, right: number, bottom: number): DOMRect => ({
      left,
      top,
      right,
      bottom,
      width: right - left,
      height: bottom - top,
      x: left,
      y: top,
      toJSON: () => ({}),
    })

    renderRetention(SEAT_SHIELD)
    await screen.findByRole('region', { name: 'Retention and legal holds' })
    fireEvent.change(screen.getByLabelText(/Why this legal hold is lifted/i), {
      target: { value: 'Burst attack witness test' },
    })

    vi.useFakeTimers()

    // R3-ATTACK-BURST-1: 5px benign separate shift -> 40ms later scroll jumps Confirm into Cancel's box -> 10ms tap MUST be blocked!
    const hold1 = screen.getByRole('button', { name: /Hold to lift legal hold/i })
    fireEvent.click(hold1, { clientX: 10, clientY: 10 })
    const confirm1 = screen.getByRole('button', { name: /Confirm: lift legal hold/i })
    const cancel1 = screen.getByRole('button', { name: /Cancel/i })
    let cancelBox = mkRect(200, 100, 280, 140)
    let confirmBox = mkRect(20, 100, 112, 140)
    vi.spyOn(cancel1, 'getBoundingClientRect').mockImplementation(() => cancelBox)
    vi.spyOn(confirm1, 'getBoundingClientRect').mockImplementation(() => confirmBox)
    fireEvent(window, new Event('resize'))
    await act(async () => {
      vi.advanceTimersByTime(600)
    })
    // Benign 5px separate shift of Cancel while Confirm is stationary and separate
    cancelBox = mkRect(205, 100, 285, 140)
    fireEvent(window, new Event('resize'))
    await act(async () => {
      vi.advanceTimersByTime(40)
    })
    // 40ms later: scroll jumps Cancel away and puts Confirm directly onto Cancel's box (205..285)
    cancelBox = mkRect(20, 180, 100, 220)
    confirmBox = mkRect(205, 100, 285, 140)
    fireEvent(window, new Event('scroll'))
    await act(async () => {
      vi.advanceTimersByTime(10)
    })
    fireEvent.pointerDown(confirm1, { button: 0, pointerType: 'touch', pointerId: 51, isPrimary: true, clientX: 245, clientY: 120 })
    fireEvent.pointerUp(confirm1, { button: 0, pointerType: 'touch', pointerId: 51, isPrimary: true, clientX: 245, clientY: 120 })
    fireEvent.click(confirm1, { clientX: 245, clientY: 120 })
    expect(postCount).toBe(0)

    // R3-ATTACK-BURST-2: continuous drag-resize from separate across Confirm -> 10ms tap blocked, 10s later succeeds
    fireEvent.click(cancel1)
    fireEvent.click(hold1, { clientX: 10, clientY: 10 })
    const confirm2 = screen.getByRole('button', { name: /Confirm: lift legal hold/i })
    const cancel2 = screen.getByRole('button', { name: /Cancel/i })
    cancelBox = mkRect(210, 100, 290, 140)
    confirmBox = mkRect(100, 100, 200, 140)
    vi.spyOn(cancel2, 'getBoundingClientRect').mockImplementation(() => cancelBox)
    vi.spyOn(confirm2, 'getBoundingClientRect').mockImplementation(() => confirmBox)
    fireEvent(window, new Event('resize'))
    await act(async () => {
      vi.advanceTimersByTime(600)
    })
    for (const left of [180, 160, 140, 20]) {
      await act(async () => {
        vi.advanceTimersByTime(50)
      })
      cancelBox = mkRect(left, 100, left + 80, 140)
      fireEvent(window, new Event('resize'))
    }
    // 10ms after Cancel just vacated Confirm's center (150, 120): tap MUST be blocked!
    await act(async () => {
      vi.advanceTimersByTime(10)
    })
    fireEvent.pointerDown(confirm2, { button: 0, pointerType: 'touch', pointerId: 52, isPrimary: true, clientX: 150, clientY: 120 })
    fireEvent.pointerUp(confirm2, { button: 0, pointerType: 'touch', pointerId: 52, isPrimary: true, clientX: 150, clientY: 120 })
    fireEvent.click(confirm2, { clientX: 150, clientY: 120 })
    expect(postCount).toBe(0)

    // 10s later: deliberate click on Confirm's center (150, 120) MUST succeed (zero deadlock!)
    await act(async () => {
      vi.advanceTimersByTime(10_000)
      await Promise.resolve()
    })
    fireEvent.pointerDown(confirm2, { button: 0, pointerType: 'touch', pointerId: 53, isPrimary: true, clientX: 150, clientY: 120 })
    fireEvent.pointerUp(confirm2, { button: 0, pointerType: 'touch', pointerId: 53, isPrimary: true, clientX: 150, clientY: 120 })
    fireEvent.click(confirm2, { clientX: 150, clientY: 120 })
    await act(async () => {
      await Promise.resolve()
      await Promise.resolve()
    })
    expect(postCount).toBe(1)
  })

  it('F1 & F2: gates stale controls during in-flight re-read and preserves 200 OK confirmation & 409 refusal on failed/403 follow-up GET', async () => {
    let getCount = 0
    let getMode: 'ok' | 'deferred' | 'fail-500' | 'fail-network' | 'fail-403' = 'ok'
    let postStatus = 200
    let resolveDeferredGet!: (r: Response) => void
    let resolveUnmountedPost!: (r: Response) => void
    let deferPost = false

    vi.spyOn(globalThis, 'fetch').mockImplementation((_input, init) => {
      if ((init?.method ?? 'GET') === 'POST') {
        if (deferPost) {
          return new Promise<Response>((res) => { resolveUnmountedPost = res })
        }
        return Promise.resolve(jsonResponse(postStatus === 200 ? { hold_id: HOLD_1 } : { detail: 'conflict' }, postStatus))
      }
      getCount += 1
      if (getMode === 'deferred') {
        return new Promise<Response>((res) => { resolveDeferredGet = res })
      }
      if (getMode === 'fail-500') {
        return Promise.resolve(jsonResponse({ detail: 'db down' }, 500))
      }
      if (getMode === 'fail-network') {
        return Promise.reject(new TypeError('network offline'))
      }
      if (getMode === 'fail-403') {
        return Promise.resolve(jsonResponse({ detail: 'forbidden' }, 403))
      }
      return Promise.resolve(jsonResponse(sampleListing()))
    })

    const { rerender, container, unmount } = render(
      <SeatMemoryScope>
        <Scoped seat={SEAT_SHIELD} show />
      </SeatMemoryScope>,
    )
    await screen.findByRole('region', { name: 'Retention and legal holds' })

    // F1: 200 OK with follow-up GET in flight -> confirmation visible, ZERO stale pre-act controls rendered alongside it
    getMode = 'deferred'
    fireEvent.change(screen.getByLabelText(/Why this legal hold is lifted/i), {
      target: { value: 'Hold concluded under order' },
    })
    confirmViaKeyboard(
      screen.getByRole('button', { name: /Hold to lift legal hold/i }),
      /Confirm: lift legal hold/i,
    )
    await waitFor(() => expect(getCount).toBe(2))
    expect(screen.getByText(new RegExp(`Lifted legal hold ${HOLD_1}`))).toBeTruthy()
    expect(screen.getByText(/Refreshing institutional retention schedules/i)).toBeTruthy()
    expect(screen.queryByRole('button', { name: /Hold to lift legal hold/i })).toBeNull()
    expect(screen.queryByRole('button', { name: /Hold to propose schedule/i })).toBeNull()
    expect(screen.queryByRole('button', { name: /Hold to co-sign/i })).toBeNull()

    // F2a: follow-up GET settles with 500 -> 200 OK confirmation STILL survives alongside read-failure notice
    await act(async () => {
      resolveDeferredGet(jsonResponse({ detail: 'server error' }, 500))
      await Promise.resolve()
    })
    await screen.findByText(/could not be read from the server/i)
    expect(screen.getByText(new RegExp(`Lifted legal hold ${HOLD_1}`))).toBeTruthy()
    expect(screen.queryByRole('button', { name: /Hold to lift legal hold/i })).toBeNull()

    // Recover via manual Refresh
    getMode = 'ok'
    fireEvent.click(screen.getByRole('button', { name: /Refresh/i }))
    await screen.findByRole('button', { name: /Hold to lift legal hold/i })

    // F2b: 200 OK followed by 403 follow-up GET -> early-return hidden path MUST NOT erase confirmed 200 OK notice!
    getMode = 'fail-403'
    fireEvent.change(screen.getByLabelText(/Why this legal hold is lifted/i), {
      target: { value: 'Lifted before role change' },
    })
    confirmViaKeyboard(
      screen.getByRole('button', { name: /Hold to lift legal hold/i }),
      /Confirm: lift legal hold/i,
    )
    await screen.findByText(/could not be read from the server/i)
    expect(screen.getByText(new RegExp(`Lifted legal hold ${HOLD_1}`))).toBeTruthy()
    expect(screen.queryByRole('button', { name: /Hold to lift legal hold/i })).toBeNull()

    // Recover via manual Refresh
    getMode = 'ok'
    fireEvent.click(screen.getByRole('button', { name: /Refresh/i }))
    await screen.findByRole('button', { name: /Hold to lift legal hold/i })

    // F2c: 409 conflict followed by network-rejected follow-up GET -> 409 refusal banner survives
    postStatus = 409
    getMode = 'fail-network'
    fireEvent.change(screen.getByLabelText(/Why this legal hold is lifted/i), {
      target: { value: 'Conflict then offline' },
    })
    confirmViaKeyboard(
      screen.getByRole('button', { name: /Hold to lift legal hold/i }),
      /Confirm: lift legal hold/i,
    )
    await screen.findByText(/could not be read from the server/i)
    expect(screen.getByText(/conflicts with the current state/i)).toBeTruthy()
    expect(screen.queryByRole('button', { name: /Hold to lift legal hold/i })).toBeNull()

    // Recover via manual Refresh
    getMode = 'ok'
    fireEvent.click(screen.getByRole('button', { name: /Refresh/i }))
    await screen.findByRole('button', { name: /Hold to lift legal hold/i })

    // F2d: 409 conflict followed by 403 follow-up GET -> 409 refusal banner MUST NOT be erased!
    postStatus = 409
    getMode = 'fail-403'
    fireEvent.change(screen.getByLabelText(/Why this legal hold is lifted/i), {
      target: { value: 'Conflict then 403' },
    })
    confirmViaKeyboard(
      screen.getByRole('button', { name: /Hold to lift legal hold/i }),
      /Confirm: lift legal hold/i,
    )
    await screen.findByText(/could not be read from the server/i)
    expect(screen.getByText(/conflicts with the current state/i)).toBeTruthy()
    expect(screen.queryByRole('button', { name: /Hold to lift legal hold/i })).toBeNull()

    // Seat switch from SEAT_SHIELD (with active said) to SEAT_DEAN -> ZERO 1-frame cross-seat leak!
    getMode = 'deferred'
    rerender(
      <SeatMemoryScope>
        <Scoped seat={SEAT_DEAN} show />
      </SeatMemoryScope>,
    )
    expect(container.querySelector('section.holds')).toBeNull()
    expect(screen.queryByText(/conflicts with the current state/i)).toBeNull()
    await act(async () => {
      resolveDeferredGet(jsonResponse(sampleListing()))
      await Promise.resolve()
    })
    await screen.findByRole('region', { name: 'Retention and legal holds' })

    // F2e: Remount after unmounted 200 OK while fresh GET is in flight -> confirmation visible immediately, zero stale controls
    postStatus = 200
    deferPost = true
    fireEvent.change(screen.getByLabelText(/Why this legal hold is lifted/i), {
      target: { value: 'Unmounted confirm survival' },
    })
    confirmViaKeyboard(
      screen.getByRole('button', { name: /Hold to lift legal hold/i }),
      /Confirm: lift legal hold/i,
    )
    rerender(
      <SeatMemoryScope>
        <Scoped seat={SEAT_DEAN} show={false} />
      </SeatMemoryScope>,
    )
    await act(async () => {
      resolveUnmountedPost(jsonResponse({ hold_id: HOLD_1 }, 200))
      await Promise.resolve()
    })
    deferPost = false
    getMode = 'deferred'
    rerender(
      <SeatMemoryScope>
        <Scoped seat={SEAT_DEAN} show />
      </SeatMemoryScope>,
    )
    expect(screen.getByText(new RegExp(`Lifted legal hold ${HOLD_1}`))).toBeTruthy()
    expect(screen.getByText(/Refreshing institutional retention schedules/i)).toBeTruthy()
    expect(screen.queryByRole('button', { name: /Hold to lift legal hold/i })).toBeNull()

    await act(async () => {
      resolveDeferredGet(jsonResponse(sampleListing({ legal_holds: [] })))
      await Promise.resolve()
    })
    await screen.findByText(/No active legal holds visible to this seat/i)
    expect(screen.getByText(new RegExp(`Lifted legal hold ${HOLD_1}`))).toBeTruthy()
    unmount()
  })

  it('F3: pointer-release after >450ms POST refusal (422/500) never opens .confirmstep while subsequent fresh assistive click opens .confirmstep', async () => {
    let resolvePost!: (r: Response) => void
    let postCount = 0

    vi.spyOn(globalThis, 'fetch').mockImplementation((_input, init) => {
      if ((init?.method ?? 'GET') === 'POST') {
        postCount += 1
        return new Promise<Response>((res) => { resolvePost = res })
      }
      return Promise.resolve(jsonResponse(sampleListing()))
    })

    const winAdd = vi.spyOn(window, 'addEventListener')
    const winRemove = vi.spyOn(window, 'removeEventListener')
    const docAdd = vi.spyOn(document, 'addEventListener')
    const docRemove = vi.spyOn(document, 'removeEventListener')

    const standingListeners = (type: string) => {
      let total = 0
      for (const [add, rem] of [[winAdd, winRemove], [docAdd, docRemove]] as const) {
        const removed = rem.mock.calls.filter(([t]) => t === type).map(([, fn]) => fn)
        total += add.mock.calls.filter(([t]) => t === type).filter(([, fn]) => {
          const idx = removed.indexOf(fn)
          if (idx !== -1) removed.splice(idx, 1)
          return idx === -1
        }).length
      }
      return total
    }

    const { unmount } = renderRetention(SEAT_SHIELD)
    await screen.findByRole('region', { name: 'Retention and legal holds' })
    fireEvent.change(screen.getByLabelText(/Why this legal hold is lifted/i), {
      target: { value: 'Slow refusal release guard check' },
    })
    const holdBtn = screen.getByRole('button', { name: /Hold to lift legal hold/i })

    vi.useFakeTimers()

    // Case 1: >450ms (700ms) 422 refusal — button drops ready=false (sending=true) and fires element blur,
    // then re-arms after 700ms; releasing completed 900ms hold MUST NOT open .confirmstep!
    fireEvent.pointerDown(holdBtn, { button: 0, pointerType: 'mouse', pointerId: 71, isPrimary: true })
    await act(async () => {
      vi.advanceTimersByTime(HOLD_MS)
      await Promise.resolve()
    })
    expect(postCount).toBe(1)
    // Simulate browser blurring focused button when disabled={true}
    fireEvent.blur(holdBtn)
    // Secondary pointer up while committed primary pointer is still held must NOT clear primary tracking
    fireEvent(window, Object.assign(new MouseEvent('pointerup', { bubbles: true, button: 0 }), {
      pointerId: 72, isPrimary: false,
    }))
    // Advance >450ms (700ms) while POST is in flight, then settle with 422
    await act(async () => {
      vi.advanceTimersByTime(700)
      resolvePost(jsonResponse({ detail: 'invalid reason' }, 422))
      await Promise.resolve()
      await Promise.resolve()
    })
    expect((holdBtn as HTMLButtonElement).disabled).toBe(false)
    // Release the completed 900ms hold on the re-armed button -> trailing click MUST NOT open .confirmstep!
    fireEvent.pointerUp(holdBtn, { button: 0, pointerType: 'mouse', pointerId: 71, isPrimary: true })
    fireEvent.click(holdBtn, { detail: 1, clientX: 120, clientY: 120 })
    expect(screen.queryByRole('button', { name: /Confirm: lift legal hold/i })).toBeNull()
    expect(standingListeners('pointerup')).toBe(0)
    expect(standingListeners('pointercancel')).toBe(0)

    // Subsequent fresh assistive click (zero-origin bare click) MUST immediately open .confirmstep!
    fireEvent.click(holdBtn, { detail: 0, clientX: 0, clientY: 0 })
    expect(screen.getByRole('button', { name: /Confirm: lift legal hold/i })).toBeTruthy()
    fireEvent.click(screen.getByRole('button', { name: /Cancel/i }))

    // Case 2: >450ms (900ms) 500 refusal — pointer released OFF button (window pointerup) ->
    // watcher cleans up AND immediate fresh assistive click opens .confirmstep!
    fireEvent.pointerDown(holdBtn, { button: 0, pointerType: 'mouse', pointerId: 73, isPrimary: true })
    await act(async () => {
      vi.advanceTimersByTime(HOLD_MS)
      await Promise.resolve()
    })
    expect(postCount).toBe(2)
    await act(async () => {
      vi.advanceTimersByTime(900)
      resolvePost(jsonResponse({ detail: 'internal error' }, 500))
      await Promise.resolve()
      await Promise.resolve()
    })
    fireEvent(document.body, Object.assign(new MouseEvent('pointerup', { bubbles: true, button: 0 }), {
      pointerId: 73, isPrimary: true,
    }))
    expect(standingListeners('pointerup')).toBe(0)
    expect(standingListeners('pointercancel')).toBe(0)
    fireEvent.click(holdBtn, { detail: 0, clientX: 0, clientY: 0 })
    expect(screen.getByRole('button', { name: /Confirm: lift legal hold/i })).toBeTruthy()
    fireEvent.click(screen.getByRole('button', { name: /Cancel/i }))

    // Case 3: pointercancel while awaiting release after 600ms 500 refusal -> cleans up & fresh click works
    fireEvent.pointerDown(holdBtn, { button: 0, pointerType: 'touch', pointerId: 74, isPrimary: true })
    await act(async () => {
      vi.advanceTimersByTime(HOLD_MS)
      await Promise.resolve()
    })
    expect(postCount).toBe(3)
    await act(async () => {
      vi.advanceTimersByTime(600)
      resolvePost(jsonResponse({ detail: 'boom' }, 500))
      await Promise.resolve()
      await Promise.resolve()
    })
    fireEvent(window, Object.assign(new Event('pointercancel', { bubbles: true }), {
      pointerId: 74, isPrimary: true,
    }))
    expect(standingListeners('pointerup')).toBe(0)
    expect(standingListeners('pointercancel')).toBe(0)
    fireEvent.click(holdBtn, { detail: 0, clientX: 0, clientY: 0 })
    expect(screen.getByRole('button', { name: /Confirm: lift legal hold/i })).toBeTruthy()
    fireEvent.click(screen.getByRole('button', { name: /Cancel/i }))

    // Case 4: pointer released ON button while still disabled during in-flight POST ->
    // once 600ms 422 settles, fresh assistive click immediately opens .confirmstep!
    fireEvent.pointerDown(holdBtn, { button: 0, pointerType: 'mouse', pointerId: 75, isPrimary: true })
    await act(async () => {
      vi.advanceTimersByTime(HOLD_MS)
      await Promise.resolve()
    })
    expect(postCount).toBe(4)
    expect((holdBtn as HTMLButtonElement).disabled).toBe(true)
    fireEvent(holdBtn, Object.assign(new MouseEvent('pointerup', { bubbles: true, button: 0 }), {
      pointerId: 75, isPrimary: true,
    }))
    expect(standingListeners('pointerup')).toBe(0)
    await act(async () => {
      vi.advanceTimersByTime(600)
      resolvePost(jsonResponse({ detail: 'invalid' }, 422))
      await Promise.resolve()
      await Promise.resolve()
    })
    fireEvent.click(holdBtn, { detail: 0, clientX: 0, clientY: 0 })
    expect(screen.getByRole('button', { name: /Confirm: lift legal hold/i })).toBeTruthy()
    unmount()
    expect(standingListeners('pointerup')).toBe(0)
    expect(standingListeners('pointercancel')).toBe(0)
  })

  it('F4: cancels armed 900ms hold on visibilitychange, pagehide, popstate, capture scroll, and resize with deterministic cleanup', async () => {
    let postCount = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (_input, init) => {
      if ((init?.method ?? 'GET') === 'POST') {
        postCount += 1
        return jsonResponse({ hold_id: HOLD_1 })
      }
      return jsonResponse(sampleListing())
    })

    const winAdd = vi.spyOn(window, 'addEventListener')
    const winRemove = vi.spyOn(window, 'removeEventListener')
    const docAdd = vi.spyOn(document, 'addEventListener')
    const docRemove = vi.spyOn(document, 'removeEventListener')

    const standingListeners = (type: string) => {
      let total = 0
      for (const [add, rem] of [[winAdd, winRemove], [docAdd, docRemove]] as const) {
        const removed = rem.mock.calls.filter(([t]) => t === type).map(([, fn]) => fn)
        total += add.mock.calls.filter(([t]) => t === type).filter(([, fn]) => {
          const idx = removed.indexOf(fn)
          if (idx !== -1) removed.splice(idx, 1)
          return idx === -1
        }).length
      }
      return total
    }

    const trackedTypes = ['visibilitychange', 'pagehide', 'popstate', 'scroll', 'resize', 'blur', 'pointerup', 'pointercancel', 'pointermove']
    const assertZeroListeners = () => {
      for (const t of trackedTypes) {
        expect(standingListeners(t), `leaked ${t} listener`).toBe(0)
      }
    }

    const { container, unmount } = renderRetention(SEAT_SHIELD)
    await screen.findByRole('region', { name: 'Retention and legal holds' })
    fireEvent.change(screen.getByLabelText(/Why this legal hold is lifted/i), {
      target: { value: 'Viewport and navigation hold abort check' },
    })
    const holdBtn = screen.getByRole('button', { name: /Hold to lift legal hold/i })

    // Idle state must carry zero global listeners
    assertZeroListeners()

    vi.useFakeTimers()

    const scrollHost = container.querySelector('section.holds') as HTMLElement

    const cancelScenarios: Array<[string, () => void, () => void]> = [
      [
        'visibilitychange (visibilityState=hidden even if document.hidden=false)',
        () => {
          Object.defineProperty(document, 'hidden', { configurable: true, value: false })
          Object.defineProperty(document, 'visibilityState', { configurable: true, value: 'hidden' })
          document.dispatchEvent(new Event('visibilitychange'))
        },
        () => {
          Object.defineProperty(document, 'hidden', { configurable: true, value: false })
          Object.defineProperty(document, 'visibilityState', { configurable: true, value: 'visible' })
        },
      ],
      [
        'pagehide',
        () => { window.dispatchEvent(new Event('pagehide')) },
        () => {},
      ],
      [
        'popstate',
        () => { window.dispatchEvent(new PopStateEvent('popstate')) },
        () => {},
      ],
      [
        'capture scroll on descendant container',
        () => { scrollHost.dispatchEvent(new Event('scroll', { bubbles: false })) },
        () => {},
      ],
      [
        'resize',
        () => { window.dispatchEvent(new Event('resize')) },
        () => {},
      ],
    ]

    // Pointer holds: visibilitychange/pagehide immediately clear all listeners;
    // popstate/scroll/resize clear active-hold listeners immediately and arm the
    // R2-F4 pointer-release watcher until the held pointer lifts (0 listeners after release).
    let pid = 80
    for (const [name, trigger, restore] of cancelScenarios) {
      pid += 1
      fireEvent.pointerDown(holdBtn, { button: 0, pointerType: 'mouse', pointerId: pid, isPrimary: true })
      expect(holdBtn.className, `should be holding before ${name}`).toContain('holding')
      await act(async () => {
        vi.advanceTimersByTime(400)
      })
      act(() => { trigger() })
      restore()
      expect(holdBtn.className, `should cancel holding on ${name}`).not.toContain('holding')
      if (name === 'visibilitychange (hidden)' || name === 'pagehide') {
        assertZeroListeners()
      } else {
        expect(standingListeners('scroll'), `leaked scroll listener after ${name}`).toBe(0)
        expect(standingListeners('resize'), `leaked resize listener after ${name}`).toBe(0)
        expect(standingListeners('pointermove'), `leaked pointermove listener after ${name}`).toBe(0)
        expect(standingListeners('blur'), `leaked blur listener after ${name}`).toBe(0)
        fireEvent.pointerUp(holdBtn, { pointerId: pid, isPrimary: true })
        assertZeroListeners()
      }
      await act(async () => {
        vi.advanceTimersByTime(HOLD_MS)
        await Promise.resolve()
      })
      expect(postCount, `must not commit after ${name}`).toBe(0)
    }

    // Spacebar holds: also cancelled by pagehide, popstate, capture scroll, resize, visibilitychange
    for (const [name, trigger, restore] of cancelScenarios) {
      fireEvent.keyDown(holdBtn, { key: ' ' })
      expect(holdBtn.className, `Space should be holding before ${name}`).toContain('holding')
      await act(async () => {
        vi.advanceTimersByTime(400)
      })
      act(() => { trigger() })
      restore()
      expect(holdBtn.className, `Space should cancel holding on ${name}`).not.toContain('holding')
      assertZeroListeners()
      await act(async () => {
        vi.advanceTimersByTime(HOLD_MS)
        await Promise.resolve()
      })
      expect(postCount, `Space hold must not commit after ${name}`).toBe(0)
    }

    // Negative control: visibilitychange while visible does NOT cancel an active hold, and unmount cleans up
    Object.defineProperty(document, 'hidden', { configurable: true, value: false })
    Object.defineProperty(document, 'visibilityState', { configurable: true, value: 'visible' })
    fireEvent.pointerDown(holdBtn, { button: 0, pointerType: 'mouse', pointerId: 99, isPrimary: true })
    act(() => { document.dispatchEvent(new Event('visibilitychange')) })
    expect(holdBtn.className).toContain('holding')
    // Unmount mid-hold cleans up timer and all listeners deterministically
    unmount()
    assertZeroListeners()
    await act(async () => {
      vi.advanceTimersByTime(HOLD_MS)
      await Promise.resolve()
    })
    expect(postCount).toBe(0)
  })

  it('[R2-F2] persists 200 OK confirmation and 409 stale refusal across issue 941 route unmount/remount inside SeatMemoryScope, survives 500 re-read, and clears after healthy unmount or seat switch', async () => {
    let resolvePost!: (r: Response) => void
    let holdOpen = true
    let failReads = false

    vi.spyOn(globalThis, 'fetch').mockImplementation((input, init) => {
      const url = String(input)
      if (init?.method === 'POST' && url.includes(`/legal-holds/${HOLD_1}/lift`)) {
        return new Promise<Response>((res) => { resolvePost = res })
      }
      if (url === '/api/console/retention') {
        if (failReads) return Promise.resolve(jsonResponse({ detail: 'retention read down' }, 500))
        return Promise.resolve(jsonResponse(sampleListing({
          legal_holds: holdOpen ? sampleListing().legal_holds : [],
        })))
      }
      throw new Error(`unexpected ${url}`)
    })

    function ScopedHost({ mounted, seat = SEAT_SHIELD }: { mounted: boolean; seat?: typeof SEAT_SHIELD }) {
      const store = useSeatMemory(seat.handle)
      return (
        <Drafts.Provider value={store}>
          <main className="console">
            {mounted ? <Retention seat={seat} /> : <p>away</p>}
          </main>
        </Drafts.Provider>
      )
    }

    // Part A: 409 settling while unmounted hydrates on remount after hold disappears, then clears after healthy unmount
    const viewA = render(<SeatMemoryScope><ScopedHost mounted /></SeatMemoryScope>)
    const liftReason = await screen.findByLabelText(/Why this legal hold is lifted/i)
    fireEvent.change(liftReason, { target: { value: 'Hold superseded by court order.' } })
    fireEvent.keyDown(screen.getByRole('button', { name: /Hold to lift legal hold/i }), { key: 'Enter' })
    fireEvent.click(screen.getByRole('button', { name: /Confirm: lift legal hold/i }))

    viewA.rerender(<SeatMemoryScope><ScopedHost mounted={false} /></SeatMemoryScope>)
    holdOpen = false
    await act(async () => {
      resolvePost(jsonResponse({ detail: 'already lifted' }, 409))
      await Promise.resolve()
      await Promise.resolve()
    })

    viewA.rerender(<SeatMemoryScope><ScopedHost mounted /></SeatMemoryScope>)
    expect(await screen.findByText(/^Active retention schedule$/)).toBeTruthy()
    expect(screen.getByText(/conflicts with the current state/i)).toBeTruthy()

    // Unmount AFTER healthy settled read clears presented banner
    viewA.rerender(<SeatMemoryScope><ScopedHost mounted={false} /></SeatMemoryScope>)
    viewA.rerender(<SeatMemoryScope><ScopedHost mounted /></SeatMemoryScope>)
    await screen.findByText(/^Active retention schedule$/)
    expect(screen.queryByText(/conflicts with the current state/i)).toBeNull()
    viewA.unmount()

    // Part B: 200 OK settling while unmounted survives failed 500 follow-up GET and clears on seat switch
    holdOpen = true
    failReads = false
    const viewB = render(<SeatMemoryScope><ScopedHost mounted /></SeatMemoryScope>)
    const liftReason2 = await screen.findByLabelText(/Why this legal hold is lifted/i)
    fireEvent.change(liftReason2, { target: { value: 'Lifting hold before 500 read.' } })
    fireEvent.keyDown(screen.getByRole('button', { name: /Hold to lift legal hold/i }), { key: 'Enter' })
    fireEvent.click(screen.getByRole('button', { name: /Confirm: lift legal hold/i }))

    viewB.rerender(<SeatMemoryScope><ScopedHost mounted={false} /></SeatMemoryScope>)
    failReads = true
    await act(async () => {
      resolvePost(jsonResponse({ hold_id: HOLD_1 }, 200))
      await Promise.resolve()
      await Promise.resolve()
    })

    viewB.rerender(<SeatMemoryScope><ScopedHost mounted /></SeatMemoryScope>)
    expect(await screen.findByText(/could not be read from the server/i)).toBeTruthy()
    expect(screen.getByText(new RegExp(`Lifted legal hold ${HOLD_1}`, 'i'))).toBeTruthy()

    // Unmount during 500 read keeps banner alive across remount
    viewB.rerender(<SeatMemoryScope><ScopedHost mounted={false} /></SeatMemoryScope>)
    viewB.rerender(<SeatMemoryScope><ScopedHost mounted /></SeatMemoryScope>)
    expect(await screen.findByText(new RegExp(`Lifted legal hold ${HOLD_1}`, 'i'))).toBeTruthy()

    // Seat switch clears banner immediately
    failReads = false
    viewB.rerender(<SeatMemoryScope><ScopedHost mounted seat={SEAT_DEAN} /></SeatMemoryScope>)
    expect(viewB.container.textContent).not.toContain(`Lifted legal hold ${HOLD_1}`)
  })

  it('[R2-F3] visibilitychange (hidden) and pagehide during in-flight pointer-committed POST leak 0 listeners and allow immediate bare assistive click', async () => {
    const writes: Array<(r: Response) => void> = []
    vi.spyOn(globalThis, 'fetch').mockImplementation((input, init) => {
      const url = String(input)
      if (init?.method === 'POST') {
        return new Promise<Response>((res) => { writes.push(res) })
      }
      if (url === '/api/console/retention') return Promise.resolve(jsonResponse(sampleListing()))
      throw new Error(`unexpected ${url}`)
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
        id = ids.get(fn as object) || 0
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

    renderRetention(SEAT_SHIELD)
    const liftReason = await screen.findByLabelText(/Why this legal hold is lifted/i)
    fireEvent.change(liftReason, { target: { value: 'Testing R2-F3 tab hide.' } })
    const holdBtn = screen.getByRole('button', { name: /Hold to lift legal hold/i }) as HTMLButtonElement

    vi.useFakeTimers()
    for (const [idx, mode] of (['visibilitychange', 'pagehide'] as const).entries()) {
      fireEvent.pointerDown(holdBtn, { button: 0, pointerType: 'mouse', pointerId: 30 + idx, isPrimary: true })
      await act(async () => {
        vi.advanceTimersByTime(HOLD_MS)
        await Promise.resolve()
      })
      expect(activeWin.size).toBe(2)

      if (mode === 'visibilitychange') {
        Object.defineProperty(document, 'hidden', { configurable: true, value: true })
        Object.defineProperty(document, 'visibilityState', { configurable: true, value: 'hidden' })
        act(() => { document.dispatchEvent(new Event('visibilitychange')) })
        Object.defineProperty(document, 'hidden', { configurable: true, value: false })
        Object.defineProperty(document, 'visibilityState', { configurable: true, value: 'visible' })
      } else {
        act(() => { window.dispatchEvent(new Event('pagehide')) })
      }
      expect(activeWin.size).toBe(0)

      await act(async () => {
        vi.advanceTimersByTime(600)
        writes[idx](jsonResponse({ detail: 'refused' }, 422))
        await Promise.resolve()
        await Promise.resolve()
      })
      expect(holdBtn.disabled).toBe(false)
      expect(activeWin.size).toBe(0)

      // Bare issue 961 assistive click opens .confirmstep immediately
      fireEvent.click(holdBtn, { detail: 0, clientX: 0, clientY: 0 })
      expect(screen.getByRole('button', { name: /Confirm: lift legal hold/i })).toBeTruthy()
      fireEvent.click(screen.getByRole('button', { name: /Cancel/i }))
      expect(screen.queryByRole('button', { name: /Confirm: lift legal hold/i })).toBeNull()
    }
  })

  it('[R2-F4] mid-hold abort (scroll, resize, visualViewport, popstate, contextmenu, blur) suppresses trailing click when pointer releases >450ms later, while fresh tap opens confirmstep', async () => {
    vi.spyOn(globalThis, 'fetch').mockImplementation((input) => {
      if (String(input) === '/api/console/retention') return Promise.resolve(jsonResponse(sampleListing()))
      throw new Error(`unexpected ${String(input)}`)
    })

    const vvTarget = new EventTarget()
    const origVv = Object.getOwnPropertyDescriptor(window, 'visualViewport')
    Object.defineProperty(window, 'visualViewport', { configurable: true, value: vvTarget })

    try {
      renderRetention(SEAT_SHIELD)
      const liftReason = await screen.findByLabelText(/Why this legal hold is lifted/i)
      fireEvent.change(liftReason, { target: { value: 'Testing R2-F4 mid-hold abort release.' } })
      const holdBtn = screen.getByRole('button', { name: /Hold to lift legal hold/i })

      vi.useFakeTimers()
      const aborts: Array<[string, () => void]> = [
        ['scroll', () => { window.dispatchEvent(new Event('scroll')) }],
        ['resize', () => { window.dispatchEvent(new Event('resize')) }],
        ['visualViewport.resize', () => { vvTarget.dispatchEvent(new Event('resize')) }],
        ['visualViewport.scroll', () => { vvTarget.dispatchEvent(new Event('scroll')) }],
        ['popstate', () => { window.dispatchEvent(new PopStateEvent('popstate')) }],
        ['contextmenu', () => { fireEvent.contextMenu(holdBtn) }],
        ['blur', () => { fireEvent.blur(holdBtn) }],
      ]

      for (const [idx, [label, trigger]] of aborts.entries()) {
        const pid = 90 + idx
        fireEvent.pointerDown(holdBtn, { button: 0, pointerType: 'mouse', pointerId: pid, isPrimary: true, clientX: 20, clientY: 20 })
        act(() => { vi.advanceTimersByTime(200) })
        act(() => { trigger() })
        expect(holdBtn.className, `${label} must cancel hold`).not.toContain('holding')

        act(() => { vi.advanceTimersByTime(650) })
        fireEvent.pointerUp(holdBtn, { button: 0, pointerType: 'mouse', pointerId: pid, isPrimary: true, clientX: 20, clientY: 20 })
        fireEvent.click(holdBtn, { clientX: 20, clientY: 20, detail: 1 })
        expect(screen.queryByRole('button', { name: /Confirm: lift legal hold/i }), `${label} trailing click`).toBeNull()

        fireEvent.pointerDown(holdBtn, { button: 0, pointerType: 'mouse', pointerId: pid + 100, isPrimary: true, clientX: 20, clientY: 20 })
        act(() => { vi.advanceTimersByTime(40) })
        fireEvent.pointerUp(holdBtn, { button: 0, pointerType: 'mouse', pointerId: pid + 100, isPrimary: true, clientX: 20, clientY: 20 })
        fireEvent.click(holdBtn, { clientX: 20, clientY: 20, detail: 1 })
        expect(screen.getByRole('button', { name: /Confirm: lift legal hold/i }), `${label} fresh tap`).toBeTruthy()
        fireEvent.click(screen.getByRole('button', { name: /Cancel/i }))
      }
    } finally {
      if (origVv) Object.defineProperty(window, 'visualViewport', origVv)
      else delete (window as unknown as Record<string, unknown>).visualViewport
    }
  })
})
