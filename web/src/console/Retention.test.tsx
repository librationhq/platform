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
    fireEvent.click(within(section).getByRole('button', { name: /Hold to propose schedule/i }))
    fireEvent.click(within(section).getByRole('button', { name: /Confirm: propose schedule/i }))
    await waitFor(() =>
      expect(calls.some((c) => c.method === 'POST' && c.url === '/api/console/retention/policies/proposals')).toBe(
        true,
      ),
    )

    // 2. Co-sign peer proposal (includes expected_commitment)
    fireEvent.change(within(section).getByLabelText(/Why you co-sign this proposal/i), {
      target: { value: 'Verified institutional retention requirement' },
    })
    fireEvent.click(within(section).getByRole('button', { name: /Hold to co-sign/i }))
    fireEvent.click(within(section).getByRole('button', { name: /Confirm: co-sign/i }))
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
    fireEvent.click(within(section).getByRole('button', { name: /Hold to refuse/i }))
    fireEvent.click(within(section).getByRole('button', { name: /Confirm: refuse/i }))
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
    fireEvent.click(within(section).getByRole('button', { name: /Hold to revoke/i }))
    fireEvent.click(within(section).getByRole('button', { name: /Confirm: revoke/i }))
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
    fireEvent.click(within(section).getByRole('button', { name: /Hold to place legal hold/i }))
    fireEvent.click(within(section).getByRole('button', { name: /Confirm: place legal hold/i }))
    await waitFor(() =>
      expect(calls.some((c) => c.method === 'POST' && c.url === '/api/console/retention/legal-holds')).toBe(true),
    )

    // 6. Lift legal hold
    fireEvent.change(within(section).getByLabelText(/Why this legal hold is lifted/i), {
      target: { value: 'Preservation order concluded' },
    })
    fireEvent.click(within(section).getByRole('button', { name: /Hold to lift legal hold/i }))
    fireEvent.click(within(section).getByRole('button', { name: /Confirm: lift legal hold/i }))
    await waitFor(() =>
      expect(calls.some((c) => c.method === 'POST' && c.url === `/api/console/retention/legal-holds/${HOLD_1}/lift`)).toBe(
        true,
      ),
    )

    // 7. Pause clock
    const pauseReasons = within(section).getAllByLabelText(/Why this clock is paused/i)
    fireEvent.change(pauseReasons[0], { target: { value: 'Active discovery review' } })
    const pauseButtons = within(section).getAllByRole('button', { name: /Hold to pause clock/i })
    fireEvent.click(pauseButtons[0])
    fireEvent.click(within(section).getByRole('button', { name: /Confirm: pause clock/i }))
    await waitFor(() =>
      expect(calls.some((c) => c.method === 'POST' && c.url === `/api/console/retention/clocks/${CLOCK_1}/pause`)).toBe(
        true,
      ),
    )

    // 8. Resume manual pause
    fireEvent.change(within(section).getByLabelText(/Why this clock is resumed/i), {
      target: { value: 'Discovery review complete' },
    })
    fireEvent.click(within(section).getByRole('button', { name: /Hold to resume clock/i }))
    fireEvent.click(within(section).getByRole('button', { name: /Confirm: resume clock/i }))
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
    fireEvent.click(screen.getByRole('button', { name: /Hold to lift legal hold/i }))
    fireEvent.click(screen.getByRole('button', { name: /Confirm: lift legal hold/i }))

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

    // Window blur cancels an active hold before HOLD_MS
    fireEvent.change(reasonInput, { target: { value: 'Blur abort check' } })
    fireEvent.pointerDown(holdBtn, { button: 0, pointerId: 3, isPrimary: true })
    fireEvent(window, new Event('blur'))
    await act(async () => {
      vi.advanceTimersByTime(HOLD_MS)
      await Promise.resolve()
    })
    expect(postCount).toBe(1)

    // Order-B: short click opens .confirmstep; rapid pointer double-tap (<450ms at same point) is ignored!
    fireEvent.click(holdBtn, { detail: 1, clientX: 120, clientY: 120 })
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
})
