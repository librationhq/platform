import { StrictMode } from 'react'
import { act, cleanup, fireEvent, render, screen, waitFor, within } from '@testing-library/react'
import { afterEach, describe, expect, it, vi } from 'vitest'

import { HOLD_MS, Retention, type RetentionListing } from './Retention'
import { Drafts, SeatMemoryScope, SessionEnds, useSeatMemory, useSeatSession } from './session'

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
    can_manage_person_holds: true,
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
    await waitFor(() => expect(globalThis.fetch).toHaveBeenCalledWith('/api/console/retention?clocks_after='))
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

  it('hardens HoldToSign against Order-A/B, secondary pointer, blur abort, and double-Enter guard', async () => {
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

    // Element blur cancels an active hold before HOLD_MS (re-query live controls after Order-A refresh)
    await act(async () => {
      await Promise.resolve()
      await Promise.resolve()
    })
    const liveReasonInput = screen.getByLabelText(/Why this legal hold is lifted/i)
    const liveHoldBtn = screen.getByRole('button', { name: /Hold to lift legal hold/i })
    fireEvent.change(liveReasonInput, { target: { value: 'Blur abort check' } })
    fireEvent.pointerDown(liveHoldBtn, { button: 0, pointerId: 3, isPrimary: true })
    fireEvent.blur(liveHoldBtn)
    await act(async () => {
      vi.advanceTimersByTime(HOLD_MS)
      await Promise.resolve()
    })
    fireEvent.pointerUp(liveHoldBtn, { button: 0, pointerId: 3, isPrimary: true })
    expect(postCount).toBe(1)

    // Order-B: Enter opens .confirmstep and focuses container (never Confirm), so second Enter commits nothing
    fireEvent.keyDown(liveHoldBtn, { key: 'Enter' })
    const confirmBtn = screen.getByRole('button', { name: /Confirm: lift legal hold/i })
    const confirmGroup = confirmBtn.closest('.confirmstep') as HTMLElement
    expect(document.activeElement).toBe(confirmGroup)
    expect(document.activeElement).not.toBe(confirmBtn)
    fireEvent.keyDown(confirmGroup, { key: 'Enter' })
    expect(postCount).toBe(1)

    // Deliberate Confirm click commits cleanly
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

  it('shared holdToSign v2: non-Node blur, draft edit / Escape / outside-click dismissal, modified-key rejection, and aborted-hold >=250ms suppression', async () => {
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
    fireEvent.change(reasonInput, { target: { value: 'Shared ceremony guard check' } })
    const holdBtn = screen.getByRole('button', { name: /Hold to lift legal hold/i })

    vi.useFakeTimers()

    // Modified and repeated Space/Enter keys never arm or open .confirmstep
    for (const bad of [
      { key: ' ', shiftKey: true },
      { key: ' ', repeat: true },
      { key: 'Enter', ctrlKey: true },
      { key: 'Enter', repeat: true },
    ]) {
      fireEvent.keyDown(holdBtn, bad)
    }
    expect(holdBtn.className).not.toContain('holding')
    expect(screen.queryByRole('button', { name: /Confirm: lift legal hold/i })).toBeNull()

    // Non-Node EventTarget (window) relatedTarget on blur must not throw and closes .confirmstep
    fireEvent.click(holdBtn, { detail: 1, clientX: 120, clientY: 120 })
    const confirmBtn = screen.getByRole('button', { name: /Confirm: lift legal hold/i })
    const confirmGroup = confirmBtn.closest('.confirmstep') as HTMLElement
    const nonNodeBlur = new FocusEvent('focusout', { bubbles: true })
    Object.defineProperty(nonNodeBlur, 'relatedTarget', { value: window })
    expect(() => {
      fireEvent(confirmGroup, nonNodeBlur)
    }).not.toThrow()
    expect(screen.queryByRole('button', { name: /Confirm: lift legal hold/i })).toBeNull()

    // Editing the reason draft immediately dismisses an open .confirmstep
    fireEvent.keyDown(holdBtn, { key: 'Enter' })
    expect(screen.getByRole('button', { name: /Confirm: lift legal hold/i })).toBeTruthy()
    fireEvent.change(reasonInput, { target: { value: 'Edited reason invalidates open step' } })
    expect(screen.queryByRole('button', { name: /Confirm: lift legal hold/i })).toBeNull()

    // Escape dismisses .confirmstep and restores focus to the Hold button
    fireEvent.keyDown(holdBtn, { key: 'Enter' })
    const confirmGroup2 = screen.getByRole('button', { name: /Confirm: lift legal hold/i }).closest('.confirmstep') as HTMLElement
    fireEvent.keyDown(confirmGroup2, { key: 'Escape' })
    expect(screen.queryByRole('button', { name: /Confirm: lift legal hold/i })).toBeNull()
    expect(document.activeElement).toBe(holdBtn)

    // Aborted hold >=250ms suppresses trailing click so .confirmstep does not open unasked
    fireEvent.pointerDown(holdBtn, { button: 0, pointerType: 'touch', pointerId: 21, isPrimary: true, clientX: 120, clientY: 120 })
    act(() => {
      vi.advanceTimersByTime(300)
    })
    fireEvent.pointerUp(holdBtn, { button: 0, pointerType: 'touch', pointerId: 21, isPrimary: true, clientX: 120, clientY: 120 })
    fireEvent.click(holdBtn, { detail: 1, clientX: 120, clientY: 120 })
    expect(screen.queryByRole('button', { name: /Confirm: lift legal hold/i })).toBeNull()
    expect(postCount).toBe(0)

    // Genuine short tap (<250ms) opens .confirmstep and Confirm commits cleanly
    fireEvent.pointerDown(holdBtn, { button: 0, pointerType: 'mouse', pointerId: 22, isPrimary: true, clientX: 120, clientY: 120 })
    act(() => {
      vi.advanceTimersByTime(40)
    })
    fireEvent.pointerUp(holdBtn, { button: 0, pointerType: 'mouse', pointerId: 22, isPrimary: true, clientX: 120, clientY: 120 })
    fireEvent.click(holdBtn, { detail: 1, clientX: 120, clientY: 120 })
    const confirmBtn3 = screen.getByRole('button', { name: /Confirm: lift legal hold/i })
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

  it('shared holdToSign v2 store: survives fast 200 OK re-read remount while touch stays down and works under React StrictMode', async () => {
    let postCount = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (_input, init) => {
      if ((init?.method ?? 'GET') === 'POST') {
        postCount += 1
        return jsonResponse({ hold_id: HOLD_1 })
      }
      return jsonResponse(sampleListing())
    })

    const { unmount } = render(
      <StrictMode>
        <SeatMemoryScope>
          <Scoped seat={SEAT_SHIELD} />
        </SeatMemoryScope>
      </StrictMode>,
    )
    await screen.findByRole('region', { name: 'Retention and legal holds' })
    const reasonInput = screen.getByLabelText(/Why this legal hold is lifted/i)
    fireEvent.change(reasonInput, { target: { value: 'Remount persistence under StrictMode' } })
    const holdBtn1 = screen.getByRole('button', { name: /Hold to lift legal hold/i })

    vi.useFakeTimers()

    // Touch hold commits -> fast 200 OK triggers reReadPending unmount & remount while finger is STILL down
    fireEvent.pointerDown(holdBtn1, { button: 0, pointerType: 'touch', pointerId: 31, isPrimary: true, clientX: 150, clientY: 220 })
    await act(async () => {
      vi.advanceTimersByTime(HOLD_MS)
      await Promise.resolve()
      await Promise.resolve()
      await Promise.resolve()
    })
    expect(postCount).toBe(1)

    // Re-enter reason on remounted LiftLegalHoldAct so Hold button is re-armed while finger is still down
    const remountedReason = screen.getByLabelText(/Why this legal hold is lifted/i)
    fireEvent.change(remountedReason, { target: { value: 'Second lift reason' } })
    const holdBtn2 = screen.getByRole('button', { name: /Hold to lift legal hold/i })
    expect(holdBtn2).not.toBe(holdBtn1)

    // Finger lifts on remounted button -> parent HoldToSignStore suppresses trailing compat click!
    fireEvent.pointerUp(holdBtn2, { button: 0, pointerType: 'touch', pointerId: 31, isPrimary: true, clientX: 150, clientY: 220 })
    act(() => {
      vi.advanceTimersByTime(100)
    })
    fireEvent.click(holdBtn2, { detail: 1, clientX: 150, clientY: 220 })
    expect(screen.queryByRole('button', { name: /Confirm: lift legal hold/i })).toBeNull()

    // Subsequent fresh click opens .confirmstep cleanly
    fireEvent.click(holdBtn2, { detail: 1, clientX: 150, clientY: 220 })
    expect(screen.getByRole('button', { name: /Confirm: lift legal hold/i })).toBeTruthy()
    unmount()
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

    // Case 3: pointercancel while awaiting touch release after 600ms 500 refusal -> cleans up watchers,
    // suppresses immediate trailing touch compat click within 450ms, and opens .confirmstep after window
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
    act(() => {
      vi.advanceTimersByTime(500)
    })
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
      if (name === 'visibilitychange (visibilityState=hidden even if document.hidden=false)' || name === 'pagehide' || name === 'popstate') {
        assertZeroListeners()
      } else {
        expect(standingListeners('scroll'), `leaked scroll listener after ${name}`).toBe(0)
        expect(standingListeners('resize'), `leaked resize listener after ${name}`).toBe(0)
        expect(standingListeners('pointermove'), `leaked pointermove listener after ${name}`).toBe(0)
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
      if (name === 'capture scroll on descendant container' || name === 'resize') {
        fireEvent.keyUp(window, { key: ' ' })
      }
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
      if (url === '/api/console/retention?clocks_after=') {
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
      if (url === '/api/console/retention?clocks_after=') return Promise.resolve(jsonResponse(sampleListing()))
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
      if (String(input) === '/api/console/retention?clocks_after=') return Promise.resolve(jsonResponse(sampleListing()))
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

      // Navigation abort (popstate): cancels hold immediately and suppresses same-frame trailing click
      fireEvent.pointerDown(holdBtn, { button: 0, pointerType: 'mouse', pointerId: 199, isPrimary: true, clientX: 20, clientY: 20 })
      act(() => { vi.advanceTimersByTime(200) })
      act(() => { window.dispatchEvent(new PopStateEvent('popstate')) })
      expect(holdBtn.className, 'popstate must cancel hold').not.toContain('holding')
      fireEvent.click(holdBtn, { clientX: 20, clientY: 20, detail: 1 })
      expect(screen.queryByRole('button', { name: /Confirm: lift legal hold/i }), 'popstate trailing click').toBeNull()
      fireEvent.click(holdBtn, { clientX: 20, clientY: 20, detail: 1 })
      expect(screen.getByRole('button', { name: /Confirm: lift legal hold/i }), 'popstate fresh tap').toBeTruthy()
      fireEvent.click(screen.getByRole('button', { name: /Cancel/i }))
    } finally {
      if (origVv) Object.defineProperty(window, 'visualViewport', origVv)
      else delete (window as unknown as Record<string, unknown>).visualViewport
    }
  })

  it('[P0-1] rejects traversal/whitespace/invisible/duplicate IDs in validListing and percent-encodes path IDs', async () => {
    const base = sampleListing()
    const badPayloads: Array<[string, RetentionListing]> = [
      ['dotdot hold_id', sampleListing({ legal_holds: [{ ...base.legal_holds[0], hold_id: '..' }] })],
      ['slash proposal_id', sampleListing({ pending_proposals: [{ ...base.pending_proposals[0], proposal_id: 'a/b' }] })],
      ['whitespace clock_id', sampleListing({ clocks: [{ ...base.clocks[0], clock_id: ' clock-1 ' }] })],
      ['invisible ZWSP policy_ref', sampleListing({ active_policy: { ...base.active_policy!, policy_ref: '\u200B' } })],
      ['invisible ZWSP hold_id', sampleListing({ legal_holds: [{ ...base.legal_holds[0], hold_id: '\u200B' }] })],
      ['duplicate hold_id', sampleListing({ legal_holds: [base.legal_holds[0], { ...base.legal_holds[0] }] })],
      ['duplicate pause_id', sampleListing({ clocks: [{ ...base.clocks[0], open_pauses: [base.clocks[0].open_pauses[0], { ...base.clocks[0].open_pauses[0] }] }] })],
    ]
    for (const [label, payload] of badPayloads) {
      vi.spyOn(globalThis, 'fetch').mockResolvedValueOnce(jsonResponse(payload))
      const { unmount } = renderRetention(SEAT_SHIELD)
      expect(await screen.findByText(/could not be read/i), label).toBeTruthy()
      unmount()
      vi.restoreAllMocks()
    }

    // Encodes interpolated path segment (e.g. '+' -> '%2B')
    const encodedUrls: string[] = []
    const plusHoldId = 'hold+plus-1'
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if ((init?.method ?? 'GET') === 'POST') {
        encodedUrls.push(url)
        return jsonResponse({ hold_id: plusHoldId })
      }
      return jsonResponse(sampleListing({
        legal_holds: [{ ...base.legal_holds[0], hold_id: plusHoldId }],
      }))
    })
    renderRetention(SEAT_SHIELD)
    await screen.findByRole('region', { name: 'Retention and legal holds' })
    fireEvent.change(screen.getByLabelText(/Why this legal hold is lifted/i), {
      target: { value: 'Verify URL encoding of path segment' },
    })
    confirmViaKeyboard(
      screen.getByRole('button', { name: /Hold to lift legal hold/i }),
      /Confirm: lift legal hold/i,
    )
    await waitFor(() => expect(encodedUrls).toEqual(['/api/console/retention/legal-holds/hold%2Bplus-1/lift']))
  })

  it('[P1-2] dual-mounted Retention panels emit unique scoped DOM IDs with zero collisions', async () => {
    vi.spyOn(globalThis, 'fetch').mockImplementation(async () => jsonResponse(sampleListing()))
    const { container } = render(
      <SeatMemoryScope>
        <div>
          <Scoped seat={SEAT_SHIELD} />
          <Scoped seat={SEAT_SHIELD} />
        </div>
      </SeatMemoryScope>,
    )
    await waitFor(() => {
      expect(screen.getAllByRole('region', { name: 'Retention and legal holds' })).toHaveLength(2)
    })
    const ids = Array.from(container.querySelectorAll('[id]')).map((el) => el.id)
    expect(ids.length).toBeGreaterThan(0)
    expect(new Set(ids).size).toBe(ids.length)
  })

  it('[P1-3] same-seat new DraftStore resets stale read and re-fetches, and cross-seat POST settlement is ignored', async () => {
    let getCount = 0
    let resolveSwapGet!: (r: Response) => void
    let resolveOldPost!: (r: Response) => void
    let mode: 'immediate' | 'defer-get' = 'immediate'
    vi.spyOn(globalThis, 'fetch').mockImplementation((_input, init) => {
      if ((init?.method ?? 'GET') === 'POST') {
        return new Promise<Response>((res) => { resolveOldPost = res })
      }
      getCount += 1
      if (mode === 'defer-get') {
        return new Promise<Response>((res) => { resolveSwapGet = res })
      }
      return Promise.resolve(jsonResponse(sampleListing()))
    })

    function DraftsHolder({
      seat,
      onStore,
    }: {
      seat: typeof SEAT_SHIELD
      onStore: (s: ReturnType<typeof useSeatMemory>) => void
    }) {
      const store = useSeatMemory(seat.handle)
      onStore(store)
      return null
    }

    let store1: ReturnType<typeof useSeatMemory> = null
    let store2: ReturnType<typeof useSeatMemory> = null
    const probe1 = render(
      <SeatMemoryScope>
        <DraftsHolder seat={SEAT_SHIELD} onStore={(s) => { store1 = s }} />
      </SeatMemoryScope>,
    )
    const probe2 = render(
      <SeatMemoryScope>
        <DraftsHolder seat={SEAT_SHIELD} onStore={(s) => { store2 = s }} />
      </SeatMemoryScope>,
    )
    expect(store1).not.toBeNull()
    expect(store2).not.toBeNull()
    expect(store2).not.toBe(store1)
    probe1.unmount()
    probe2.unmount()

    const { rerender, container } = render(
      <Drafts.Provider value={store1}>
        <Retention seat={SEAT_SHIELD} />
      </Drafts.Provider>,
    )
    await screen.findByRole('region', { name: 'Retention and legal holds' })
    expect(getCount).toBe(1)

    // Same mounted Retention & same seat handle, brand-new Drafts store -> MUST clear stale read immediately and trigger fresh GET!
    mode = 'defer-get'
    rerender(
      <Drafts.Provider value={store2}>
        <Retention seat={SEAT_SHIELD} />
      </Drafts.Provider>,
    )
    expect(container.querySelector('section.holds')).toBeNull()
    await waitFor(() => expect(getCount).toBe(2))

    await act(async () => {
      resolveSwapGet(jsonResponse(sampleListing()))
      await Promise.resolve()
    })
    await screen.findByRole('region', { name: 'Retention and legal holds' })

    // Cross-seat POST race: start POST as SEAT_SHIELD, switch to SEAT_DEAN while in flight (same mounted Retention), settle 409 -> must NOT leak refusal into SEAT_DEAN
    mode = 'immediate'
    fireEvent.change(screen.getByLabelText(/Why this legal hold is lifted/i), {
      target: { value: 'Cross-seat race test' },
    })
    confirmViaKeyboard(
      screen.getByRole('button', { name: /Hold to lift legal hold/i }),
      /Confirm: lift legal hold/i,
    )
    rerender(
      <Drafts.Provider value={null}>
        <Retention seat={SEAT_DEAN} />
      </Drafts.Provider>,
    )
    await screen.findByRole('region', { name: 'Retention and legal holds' })
    const getsAfterSwitch = getCount
    await act(async () => {
      resolveOldPost(jsonResponse({ detail: 'conflict' }, 409))
      await Promise.resolve()
      await Promise.resolve()
    })
    expect(screen.queryByText(/conflicts with the current state/i)).toBeNull()
    expect(getCount).toBe(getsAfterSwitch)
  })

  it('[P1-4] clicking Refresh into a failed read hands focus to the .escrefused status banner', async () => {
    let getCount = 0
    let resolveFailedGet!: (r: Response) => void
    vi.spyOn(globalThis, 'fetch').mockImplementation(() => {
      getCount += 1
      if (getCount === 1) return Promise.resolve(jsonResponse(sampleListing()))
      return new Promise<Response>((res) => { resolveFailedGet = res })
    })

    renderRetention(SEAT_SHIELD)
    await screen.findByRole('region', { name: 'Retention and legal holds' })

    const refreshBtn = screen.getByRole('button', { name: /Refresh/i })
    refreshBtn.focus()
    expect(document.activeElement).toBe(refreshBtn)
    fireEvent.click(refreshBtn)
    await waitFor(() => expect(getCount).toBe(2))

    await act(async () => {
      resolveFailedGet(jsonResponse({ detail: 'server error' }, 500))
      await Promise.resolve()
    })
    const failedBanner = await screen.findByText(/could not be read from the server/i)
    expect(failedBanner.getAttribute('tabindex')).toBe('-1')
    await waitFor(() => expect(document.activeElement).toBe(failedBanner))
  })

  it('[P0-1] gates person-scope hold option on can_manage_person_holds and resets selected scope on downgrade', async () => {
    let canManagePerson = false
    vi.spyOn(globalThis, 'fetch').mockImplementation(async () =>
      jsonResponse(sampleListing({ can_manage_person_holds: canManagePerson })),
    )

    // Approver seat (can_manage_person_holds: false) must NOT see "person" scope option
    const view = renderRetention(SEAT_DEAN)
    const section = await screen.findByRole('region', { name: 'Retention and legal holds' })
    const scopeSelect = within(section).getByLabelText(/Hold scope kind/i) as HTMLSelectElement
    expect(Array.from(scopeSelect.options).map((o) => o.value)).toEqual(['tenant', 'card', 'report'])
    view.unmount()

    // Shield seat (can_manage_person_holds: true) DOES see "person" scope option
    canManagePerson = true
    const view2 = renderRetention(SEAT_SHIELD)
    const section2 = await screen.findByRole('region', { name: 'Retention and legal holds' })
    const scopeSelect2 = within(section2).getByLabelText(/Hold scope kind/i) as HTMLSelectElement
    expect(Array.from(scopeSelect2.options).map((o) => o.value)).toEqual(['tenant', 'card', 'report', 'person'])
    fireEvent.change(scopeSelect2, { target: { value: 'person' } })
    expect(within(section2).getByLabelText(/Target person reference/i)).toBeTruthy()

    // Downgrade can_manage_person_holds -> false via Refresh: resets scope cleanly to "tenant"
    canManagePerson = false
    fireEvent.click(within(section2).getByRole('button', { name: /Refresh/i }))
    await waitFor(() => {
      const refreshedSelect = within(section2).getByLabelText(/Hold scope kind/i) as HTMLSelectElement
      expect(Array.from(refreshedSelect.options).map((o) => o.value)).toEqual(['tenant', 'card', 'report'])
      expect(refreshedSelect.value).toBe('tenant')
    })
    expect(within(section2).queryByLabelText(/Target person reference/i)).toBeNull()
    view2.unmount()

    // Missing can_manage_person_holds fails closed in validListing
    const rawMissing = { ...sampleListing() } as Record<string, unknown>
    delete rawMissing.can_manage_person_holds
    vi.spyOn(globalThis, 'fetch').mockResolvedValueOnce(jsonResponse(rawMissing))
    const view3 = renderRetention(SEAT_SHIELD)
    expect(await screen.findByText(/could not be read from the server/i)).toBeTruthy()
    view3.unmount()
  })

  it('[P1-7] isolates per-act refusals from sibling 200/edits, clears only 401 on clearAuthRefusals (live + cross-mount), and never styles refusals as .exportnote', async () => {
    const HOLD_2 = '00000000-0000-4000-8000-000000000302'
    const CARD_2 = '00000000-0000-4000-8000-000000000602'
    let holds = [
      ...sampleListing().legal_holds,
      {
        hold_id: HOLD_2,
        scope: { kind: 'card' as const, card_id: CARD_2 },
        placed_by: 'shield-officer',
        placed_at: '2026-12-16T09:00:00+00:00',
        lifted_at: null,
      },
    ]
    let proposals = sampleListing().pending_proposals
    const postHandlers: Record<string, () => Promise<Response>> = {}

    vi.spyOn(globalThis, 'fetch').mockImplementation((input, init) => {
      const url = String(input)
      if ((init?.method ?? 'GET') === 'POST') {
        const handler = postHandlers[url]
        if (handler) return handler()
        return Promise.resolve(jsonResponse({ ok: true }))
      }
      return Promise.resolve(jsonResponse(sampleListing({ legal_holds: holds, pending_proposals: proposals })))
    })

    let triggerClearAuth: (() => void) | null = null
    function SessionHost({ mounted }: { mounted: boolean }) {
      const session = useSeatSession(
        SEAT_SHIELD.handle,
        'in',
        () => {},
        () => {},
        () => {},
        () => {},
        0,
      )
      triggerClearAuth = () => session.clearAuthRefusals(session.sessionGen)
      return (
        <Drafts.Provider value={session.drafts}>
          {mounted ? <Retention seat={SEAT_SHIELD} /> : <p>away</p>}
        </Drafts.Provider>
      )
    }

    const view = render(
      <SeatMemoryScope>
        <SessionHost mounted />
      </SeatMemoryScope>,
    )
    const section = await screen.findByRole('region', { name: 'Retention and legal holds' })

    // 1. Trigger 422 refusal on HOLD_1 -> renders in .refused (NEVER .exportnote)
    postHandlers[`/api/console/retention/legal-holds/${HOLD_1}/lift`] = () =>
      Promise.resolve(jsonResponse({ detail: 'invalid' }, 422))
    const liftInputs = within(section).getAllByLabelText(/Why this legal hold is lifted/i)
    const liftButtons = within(section).getAllByRole('button', { name: /Hold to lift legal hold/i })
    fireEvent.change(liftInputs[0], { target: { value: 'Hold 1 lift attempt' } })
    confirmViaKeyboard(liftButtons[0], /Confirm: lift legal hold/i, section)
    const refused1 = await within(section).findByText(/Check the entered values/i)
    expect(refused1.className).toContain('refused')
    expect(refused1.className).not.toContain('exportnote')

    // 2. Sibling field edit on HOLD_2 must NOT clear HOLD_1 refusal
    fireEvent.change(liftInputs[1], { target: { value: 'Hold 2 sibling edit' } })
    expect(within(section).getByText(/Check the entered values/i)).toBeTruthy()

    // 3. Sibling 200 OK on HOLD_2 sets .exportnote and must NOT clear HOLD_1 refusal
    postHandlers[`/api/console/retention/legal-holds/${HOLD_2}/lift`] = () =>
      Promise.resolve(jsonResponse({ hold_id: HOLD_2 }, 200))
    confirmViaKeyboard(liftButtons[1], /Confirm: lift legal hold/i, section)
    const confirmedBanner = await within(section).findByText(new RegExp(`Lifted legal hold ${HOLD_2}`))
    expect(confirmedBanner.className).toContain('exportnote')
    const survived1 = await within(section).findByText(/Check the entered values/i)
    expect(survived1.className).toContain('refused')
    expect(survived1.className).not.toContain('exportnote')

    // 4. Live 401 -> clearAuthRefusals wipes ONLY the 401 refusal, preserving HOLD_1's 422 refusal
    postHandlers[`/api/console/retention/clocks/${CLOCK_1}/pause`] = () =>
      Promise.resolve(jsonResponse({ detail: 'session ended' }, 401))
    const pauseInputs = within(section).getAllByLabelText(/Why this clock is paused/i)
    const pauseButtons = within(section).getAllByRole('button', { name: /Hold to pause clock/i })
    fireEvent.change(pauseInputs[0], { target: { value: 'Pause hitting 401' } })
    confirmViaKeyboard(pauseButtons[0], /Confirm: pause clock/i, section)
    const authRefused = await within(section).findByText(/Your operator session ended/i)
    expect(authRefused.className).toContain('refused')
    expect(authRefused.className).not.toContain('exportnote')

    act(() => { triggerClearAuth?.() })
    await waitFor(() => expect(within(section).queryByText(/Your operator session ended/i)).toBeNull())
    expect(within(section).getByText(/Check the entered values/i)).toBeTruthy()

    // Editing HOLD_1's own field clears HOLD_1's own refusal cleanly
    const liveLiftInputs = within(section).getAllByLabelText(/Why this legal hold is lifted/i)
    fireEvent.change(liveLiftInputs[0], { target: { value: 'Corrected lift reason' } })
    expect(within(section).queryByText(/Check the entered values/i)).toBeNull()

    // 5. Cross-mount / disappeared-row 409 + 401: both surface in .escrefused (never .exportnote);
    //    clearAuthRefusals clears ONLY the 401 .escrefused while preserving the 409 .escrefused!
    let resolveUnmounted409!: (r: Response) => void
    let resolveUnmounted401!: (r: Response) => void
    postHandlers[`/api/console/retention/legal-holds/${HOLD_1}/lift`] = () =>
      new Promise<Response>((res) => { resolveUnmounted409 = res })
    postHandlers[`/api/console/retention/policies/proposals/${PROPOSAL_1}/co-sign`] = () =>
      new Promise<Response>((res) => { resolveUnmounted401 = res })

    const liveLiftButtons = within(section).getAllByRole('button', { name: /Hold to lift legal hold/i })
    confirmViaKeyboard(liveLiftButtons[0], /Confirm: lift legal hold/i, section)
    fireEvent.change(within(section).getByLabelText(/Why you co-sign this proposal/i), {
      target: { value: 'Co-sign hitting 401 while unmounted' },
    })
    confirmViaKeyboard(
      within(section).getByRole('button', { name: /Hold to co-sign/i }),
      /Confirm: co-sign/i,
      section,
    )

    view.rerender(<SeatMemoryScope><SessionHost mounted={false} /></SeatMemoryScope>)
    holds = []
    proposals = []
    await act(async () => {
      resolveUnmounted409(jsonResponse({ detail: 'conflict' }, 409))
      resolveUnmounted401(jsonResponse({ detail: 'unauthorized' }, 401))
      await Promise.resolve()
      await Promise.resolve()
    })

    view.rerender(<SeatMemoryScope><SessionHost mounted /></SeatMemoryScope>)
    const conflictBanner = await screen.findByText(/conflicts with the current state/i)
    const authBanner = await screen.findByText(/Your operator session ended/i)
    expect(conflictBanner.className).toContain('escrefused')
    expect(conflictBanner.className).not.toContain('exportnote')
    expect(authBanner.className).toContain('escrefused')
    expect(authBanner.className).not.toContain('exportnote')

    act(() => { triggerClearAuth?.() })
    await waitFor(() => expect(screen.queryByText(/Your operator session ended/i)).toBeNull())
    expect(screen.getByText(/conflicts with the current state/i)).toBeTruthy()
    view.unmount()
  })

  it('[P1-8] hides pause and resume controls on card-level clocks (report_id: null) and renders read-only note', async () => {
    const CARD_CLOCK = '00000000-0000-4000-8000-000000000499'
    const CARD_PAUSE = '00000000-0000-4000-8000-000000000599'
    vi.spyOn(globalThis, 'fetch').mockResolvedValue(
      jsonResponse(sampleListing({
        clocks: [
          {
            clock_id: CARD_CLOCK,
            card_id: CARD_1,
            report_id: null,
            subject_ref: `card:${CARD_1}`,
            data_class: 'card_metadata',
            policy_ref: 'meridian-30d-v1',
            state: 'paused',
            expires_at: '2027-01-15T10:00:00+00:00',
            shredded: false,
            open_pauses: [
              {
                pause_id: CARD_PAUSE,
                cause: 'hold',
                paused_by: 'dean-rivera',
                paused_at: '2026-12-18T11:00:00+00:00',
                is_worker_pause: false,
              },
            ],
          },
        ],
      })),
    )

    renderRetention(SEAT_SHIELD)
    const section = await screen.findByRole('region', { name: 'Retention and legal holds' })
    expect(
      within(section).getByText('Card-level clock — manual pause and resume apply only to report clocks.'),
    ).toBeTruthy()
    expect(within(section).queryByRole('button', { name: /Hold to pause clock/i })).toBeNull()
    expect(within(section).queryByRole('button', { name: /Hold to resume clock/i })).toBeNull()
  })

  it('[P1-9] gives every row input, select, and button distinct row-scoped accessible names including two open pauses on the same clock', async () => {
    const PAUSE_MANUAL_2 = '00000000-0000-4000-8000-000000000503'
    const base = sampleListing()
    vi.spyOn(globalThis, 'fetch').mockResolvedValue(
      jsonResponse(sampleListing({
        clocks: [
          {
            ...base.clocks[0],
            open_pauses: [
              base.clocks[0].open_pauses[0],
              {
                pause_id: PAUSE_MANUAL_2,
                cause: 'discovery',
                paused_by: 'dean-rivera',
                paused_at: '2026-12-18T11:00:00+00:00',
                is_worker_pause: false,
              },
            ],
          },
        ],
      })),
    )

    renderRetention(SEAT_SHIELD)
    const section = await screen.findByRole('region', { name: 'Retention and legal holds' })

    // Verify both open manual pauses on CLOCK_1 have distinct accessible names for both input and button
    const resumeInputs = within(section).getAllByRole('textbox', { name: /Why this clock is resumed/i })
    expect(resumeInputs).toHaveLength(2)
    const resumeButtons = within(section).getAllByRole('button', { name: /Hold to resume clock/i })
    expect(resumeButtons).toHaveLength(2)
    expect(within(section).getByRole('textbox', { name: new RegExp(PAUSE_MANUAL) })).toBe(resumeInputs[0])
    expect(within(section).getByRole('textbox', { name: new RegExp(PAUSE_MANUAL_2) })).toBe(resumeInputs[1])
    expect(within(section).getByRole('button', { name: new RegExp(PAUSE_MANUAL) })).toBe(resumeButtons[0])
    expect(within(section).getByRole('button', { name: new RegExp(PAUSE_MANUAL_2) })).toBe(resumeButtons[1])

    // Verify all 7 row input/select controls carry row-scoped accessible names
    expect(within(section).getByRole('textbox', { name: /meridian-90d-v2.*Why you co-sign this proposal/i })).toBeTruthy()
    expect(within(section).getByRole('textbox', { name: /meridian-90d-v2.*Why you refuse this proposal/i })).toBeTruthy()
    expect(within(section).getByRole('textbox', { name: /meridian-90d-v2.*Why you revoke this proposal/i })).toBeTruthy()
    expect(within(section).getByRole('textbox', { name: new RegExp(`${CARD_1}.*Why this legal hold is lifted`, 'i') })).toBeTruthy()
    expect(within(section).getByRole('combobox', { name: new RegExp(`${base.clocks[0].subject_ref}.*Pause cause`, 'i') })).toBeTruthy()
    expect(within(section).getByRole('textbox', { name: new RegExp(`${base.clocks[0].subject_ref}.*Why this clock is paused`, 'i') })).toBeTruthy()
  })

  it('[P1-10] pre-guards answer() across seat switch so stale 401 never triggers SessionEnds and stale 200 never clears new seat drafts', async () => {
    let resolvePost!: (r: Response) => void
    const onSessionEnds = vi.fn()
    vi.spyOn(globalThis, 'fetch').mockImplementation((_input, init) => {
      if ((init?.method ?? 'GET') === 'POST') {
        return new Promise<Response>((res) => { resolvePost = res })
      }
      return Promise.resolve(jsonResponse(sampleListing()))
    })

    // Case A: stale 401 across seat switch must NOT invoke SessionEnds on new seat
    const viewA = render(
      <SessionEnds.Provider value={onSessionEnds}>
        <Retention seat={SEAT_SHIELD} />
      </SessionEnds.Provider>,
    )
    await screen.findByRole('region', { name: 'Retention and legal holds' })
    fireEvent.change(screen.getByLabelText(/Why this legal hold is lifted/i), {
      target: { value: 'Old seat lift hitting 401' },
    })
    confirmViaKeyboard(
      screen.getByRole('button', { name: /Hold to lift legal hold/i }),
      /Confirm: lift legal hold/i,
    )
    viewA.rerender(
      <SessionEnds.Provider value={onSessionEnds}>
        <Retention seat={SEAT_DEAN} />
      </SessionEnds.Provider>,
    )
    await screen.findByRole('region', { name: 'Retention and legal holds' })
    await act(async () => {
      resolvePost(jsonResponse({ detail: 'expired' }, 401))
      await Promise.resolve()
      await Promise.resolve()
    })
    expect(onSessionEnds).not.toHaveBeenCalled()
    viewA.unmount()

    // Case B: stale 200 across seat switch must NOT wipe new seat's in-progress draft
    const viewB = render(
      <SessionEnds.Provider value={onSessionEnds}>
        <Retention seat={SEAT_SHIELD} />
      </SessionEnds.Provider>,
    )
    await screen.findByRole('region', { name: 'Retention and legal holds' })
    fireEvent.change(screen.getByLabelText(/Why this legal hold is lifted/i), {
      target: { value: 'Old seat lift hitting 200' },
    })
    confirmViaKeyboard(
      screen.getByRole('button', { name: /Hold to lift legal hold/i }),
      /Confirm: lift legal hold/i,
    )
    viewB.rerender(
      <SessionEnds.Provider value={onSessionEnds}>
        <Retention seat={SEAT_DEAN} />
      </SessionEnds.Provider>,
    )
    await screen.findByRole('region', { name: 'Retention and legal holds' })
    const newSeatInput = screen.getByLabelText(/Why this legal hold is lifted/i) as HTMLInputElement
    fireEvent.change(newSeatInput, { target: { value: 'New seat active draft' } })
    await act(async () => {
      resolvePost(jsonResponse({ hold_id: HOLD_1 }, 200))
      await Promise.resolve()
      await Promise.resolve()
    })
    expect((screen.getByLabelText(/Why this legal hold is lifted/i) as HTMLInputElement).value).toBe(
      'New seat active draft',
    )
    expect(screen.queryByText(new RegExp(`Lifted legal hold ${HOLD_1}`))).toBeNull()
    viewB.unmount()
  })

  it('[P2] handles colon-containing clock_id in isActFormMounted without double-rendering and focuses the newly arrived panel refusal', async () => {
    // Part 1: clock_id containing ':' must match mounted ResumeClockAct without duplicating into .escrefused
    const COLON_CLOCK = 'clock:colon:1'
    const COLON_PAUSE = 'pause:colon:1'
    const base = sampleListing()
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (_input, init) => {
      if ((init?.method ?? 'GET') === 'POST') {
        return jsonResponse({ detail: 'invalid' }, 422)
      }
      return jsonResponse(sampleListing({
        clocks: [
          {
            ...base.clocks[0],
            clock_id: COLON_CLOCK,
            open_pauses: [{ ...base.clocks[0].open_pauses[0], pause_id: COLON_PAUSE }],
          },
        ],
      }))
    })

    const view1 = renderRetention(SEAT_SHIELD)
    const section1 = await screen.findByRole('region', { name: 'Retention and legal holds' })
    fireEvent.change(within(section1).getByLabelText(/Why this clock is resumed/i), {
      target: { value: 'Colon ID resume check' },
    })
    confirmViaKeyboard(
      within(section1).getByRole('button', { name: /Hold to resume clock/i }),
      /Confirm: resume clock/i,
      section1,
    )
    await within(section1).findByText(/Check the entered values/i)
    expect(section1.querySelectorAll('.refused')).toHaveLength(1)
    expect(section1.querySelectorAll('.escrefused')).toHaveLength(0)
    view1.unmount()
    vi.restoreAllMocks()

    // Part 2: when an older panel refusal is already present, a newer disappeared-row refusal receives focus
    const HOLD_2 = '00000000-0000-4000-8000-000000000302'
    const CARD_2 = '00000000-0000-4000-8000-000000000602'
    let holds = [
      ...sampleListing().legal_holds,
      {
        hold_id: HOLD_2,
        scope: { kind: 'card' as const, card_id: CARD_2 },
        placed_by: 'shield-officer',
        placed_at: '2026-12-16T09:00:00+00:00',
        lifted_at: null,
      },
    ]
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if ((init?.method ?? 'GET') === 'POST') {
        if (url.includes(HOLD_1)) {
          holds = holds.filter((h) => h.hold_id !== HOLD_1)
          return jsonResponse({ detail: 'conflict' }, 409)
        }
        holds = holds.filter((h) => h.hold_id !== HOLD_2)
        return jsonResponse({ detail: 'not found' }, 404)
      }
      return jsonResponse(sampleListing({ legal_holds: holds }))
    })

    const view2 = renderRetention(SEAT_SHIELD)
    const section2 = await screen.findByRole('region', { name: 'Retention and legal holds' })

    // Older disappeared-row refusal (409 on HOLD_1)
    const liftInputs1 = within(section2).getAllByLabelText(/Why this legal hold is lifted/i)
    const liftBtns1 = within(section2).getAllByRole('button', { name: /Hold to lift legal hold/i })
    fireEvent.change(liftInputs1[0], { target: { value: 'First hold conflict' } })
    confirmViaKeyboard(liftBtns1[0], /Confirm: lift legal hold/i, section2)
    const olderRefusal = await within(section2).findByText(/conflicts with the current state/i)
    await waitFor(() => expect(document.activeElement).toBe(olderRefusal))

    // Newer disappeared-row refusal (404 on HOLD_2) -> focus MUST land on the newer 404 banner, not older 409!
    const liftInput2 = within(section2).getByLabelText(/Why this legal hold is lifted/i)
    const liftBtn2 = within(section2).getByRole('button', { name: /Hold to lift legal hold/i })
    fireEvent.change(liftInput2, { target: { value: 'Second hold vanished' } })
    confirmViaKeyboard(liftBtn2, /Confirm: lift legal hold/i, section2)
    const newerRefusal = await within(section2).findByText(/not readable from this seat/i)
    await waitFor(() => expect(document.activeElement).toBe(newerRefusal))
    expect(within(section2).getByText(/conflicts with the current state/i)).toBeTruthy()
    view2.unmount()
  })
})
