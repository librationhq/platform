/** Wave AL — `Dispatch.tsx` Journey B `p.attempts` + `ack_due` ISO fail-closed
 *  validation + issue 961 accessible two-separate-presses `.confirmstep` route.
 *
 *  Written RED-first against `d53b9ab8` before editing `Dispatch.tsx`.
 *  Fictional handles, ids, and timestamps only; clock is fixed via fake timers.
 */
import { act, cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react'
import axe from 'axe-core'
import { afterEach, describe, expect, it, vi } from 'vitest'

import { Dispatch, HOLD_MS } from './Dispatch'
import type { DispatchAssignment, DispatchAttempt, DispatchFollowUp, DispatchPage, OpenDispatch, Seat } from './Dispatch'
import { Drafts, SeatMemoryScope, useSeatMemory } from './session'

const NOW = new Date('2026-12-20T18:00:00.000Z')
const ago = (minutes: number) => new Date(NOW.getTime() - minutes * 60_000).toISOString()
const ahead = (minutes: number) => new Date(NOW.getTime() + minutes * 60_000).toISOString()

const SEAT_A: Seat = { handle: 'dean-rivera', display_name: 'Dean Rivera' }
const SEAT_B: Seat = { handle: 'ops-lead', display_name: 'Ops Lead' }

const PAGE_1 = 'cccccccc-0000-4000-8000-00000000a101'
const PAGE_2 = 'cccccccc-0000-4000-8000-00000000a102'
const ASSIGNMENT_MINE = 'dddddddd-0000-4000-8000-00000000a101'
const ASSIGNMENT_OTHER = 'dddddddd-0000-4000-8000-00000000a102'
const CARD_1 = 'eeeeeeee-0000-4000-8000-00000000a101'
const NOTICE_1 = 'ffffffff-0000-4000-8000-00000000a101'
const TASK_1 = 'aaaaaaaa-0000-4000-8000-00000000a101'
const HOLDING_1 = 'bbbbbbbb-0000-4000-8000-00000000a101'

function json(body: unknown, status = 200): Response {
  return new Response(JSON.stringify(body), {
    status,
    headers: { 'Content-Type': 'application/json' },
  })
}

function deferred<T>() {
  let resolve!: (value: T) => void
  let reject!: (reason?: unknown) => void
  const promise = new Promise<T>((res, rej) => { resolve = res; reject = rej })
  return { promise, resolve, reject }
}

function makePage(over: Partial<DispatchPage> = {}): DispatchPage {
  return {
    page_id: PAGE_1,
    subject_kind: 'restore_reach_high_need',
    subject_id: TASK_1,
    card_id: CARD_1,
    contact_ref: 'oncall-row-contact',
    channel: 'seam',
    sent_at: ago(30),
    ack_deadline: ahead(15),
    stale_sealed_at: null,
    manual_required_at: null,
    ...over,
  }
}

function makeAssignment(over: Partial<DispatchAssignment> = {}): DispatchAssignment {
  return {
    assignment_id: ASSIGNMENT_OTHER,
    card_id: CARD_1,
    assignee_ref: 'facilities-day',
    assigned_at: ago(20),
    ack_deadline: ahead(10),
    ...over,
  }
}

function makeFollowUp(over: Partial<DispatchFollowUp> = {}): DispatchFollowUp {
  return {
    task_id: TASK_1,
    notice_id: NOTICE_1,
    card_id: CARD_1,
    holding_id: HOLDING_1,
    held_by: SEAT_A.handle,
    held_since: ago(15),
    ack_due: ahead(15),
    ...over,
  }
}

function MemoryHostInner({ seat, children }: { seat: Seat | null; children: React.ReactNode }) {
  const store = useSeatMemory(seat ? `t-1|op-1|${seat.handle}` : null)
  return (
    <main className="console">
      <Drafts.Provider value={store}>{children}</Drafts.Provider>
    </main>
  )
}

function MemoryHost({ seat, children }: { seat: Seat | null; children: React.ReactNode }) {
  return (
    <SeatMemoryScope>
      <MemoryHostInner seat={seat}>{children}</MemoryHostInner>
    </SeatMemoryScope>
  )
}

function mockLane(
  body: unknown,
  onPost?: (url: string, parsedBody: unknown) => Promise<Response> | Response,
) {
  const posts: Array<{ url: string; body: unknown }> = []
  let getCount = 0
  vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
    const url = String(input)
    if (init?.method === 'POST') {
      const parsed = init.body ? JSON.parse(String(init.body)) : null
      posts.push({ url, body: parsed })
      if (onPost) return onPost(url, parsed)
      return json({}, 200)
    }
    getCount += 1
    return json(body, 200)
  })
  return { posts, getCount: () => getCount }
}

function setDocumentHidden(hidden: boolean) {
  Object.defineProperty(document, 'hidden', { configurable: true, value: hidden })
  Object.defineProperty(document, 'visibilityState', {
    configurable: true,
    value: hidden ? 'hidden' : 'visible',
  })
}

afterEach(() => {
  cleanup()
  setDocumentHidden(false)
  vi.useRealTimers()
  vi.restoreAllMocks()
})

describe('Journey B PageRow delivery attempts (issue 562)', () => {
  it('surfaces empty attempts honestly so a page row alone is never mistaken for a sent or acknowledged page', async () => {
    vi.useFakeTimers({ toFake: ['Date'] })
    vi.setSystemTime(NOW)

    mockLane({
      pages: [makePage({ attempts: [] })],
      assignments: [],
      follow_ups: [],
    })

    const { container } = render(
      <MemoryHost seat={SEAT_A}><Dispatch seat={SEAT_A} /></MemoryHost>,
    )
    const row = await waitFor(() => {
      const el = container.querySelector('.esc')
      expect(el).toBeTruthy()
      return el as HTMLElement
    })

    const attemptsBlock = row.querySelector('[data-page-attempts]')
    expect(attemptsBlock).toBeTruthy()
    expect(row.querySelector('.esckick')?.textContent).toBe('unanswered')
    expect(attemptsBlock?.textContent).toContain('no delivery attempt recorded')
    expect(attemptsBlock?.textContent).toContain('a page row alone sends nothing')
    expect(attemptsBlock?.textContent).not.toMatch(/\b(acknowledged|reached|told)\b/i)
  })

  it('renders all 4 closed attempt states, slots, try numbers, and roster seats in server order without conflating wire accept with human ack', async () => {
    vi.useFakeTimers({ toFake: ['Date'] })
    vi.setSystemTime(NOW)

    const attempts: DispatchAttempt[] = [
      {
        slot: 'primary',
        try_no: 1,
        state: 'unknown',
        seat_ref: 'roster-primary-rev1',
        created_at: ago(38),
        observed_at: ago(34),
      },
      {
        slot: 'primary',
        try_no: 2,
        state: 'refused',
        seat_ref: 'roster-primary-rev2',
        created_at: ago(30),
        observed_at: ago(29),
      },
      {
        slot: 'backup',
        try_no: 1,
        state: 'accepted',
        seat_ref: 'roster-backup-rev2',
        created_at: ago(20),
        observed_at: ago(19),
      },
      {
        slot: 'backup',
        try_no: 2,
        state: 'submitting',
        seat_ref: 'roster-backup-rev3',
        created_at: ago(4),
        observed_at: null,
      },
    ]

    mockLane({
      pages: [makePage({ attempts })],
      assignments: [],
      follow_ups: [],
    })

    const { container } = render(
      <MemoryHost seat={SEAT_A}><Dispatch seat={SEAT_A} /></MemoryHost>,
    )
    const row = await waitFor(() => {
      const el = container.querySelector('.esc')
      expect(el).toBeTruthy()
      return el as HTMLElement
    })

    const text = row.textContent ?? ''
    // Every attempt's roster seat (distinct from contact_ref) appears in exact server order
    const idx1 = text.indexOf('roster-primary-rev1')
    const idx2 = text.indexOf('roster-primary-rev2')
    const idx3 = text.indexOf('roster-backup-rev2')
    const idx4 = text.indexOf('roster-backup-rev3')
    expect(idx1).toBeGreaterThan(-1)
    expect(idx2).toBeGreaterThan(idx1)
    expect(idx3).toBeGreaterThan(idx2)
    expect(idx4).toBeGreaterThan(idx3)

    // Slots, try numbers, honest state distinctions, and ages are surfaced clearly
    expect(text).toContain('primary try 1')
    expect(text).toContain('primary try 2')
    expect(text).toContain('backup try 1')
    expect(text).toContain('backup try 2')
    expect(text).toContain('unknown')
    expect(text).toContain('may or may not have arrived')
    expect(text).toContain('refused')
    expect(text).toContain('nobody was told by this attempt')
    expect(text).toContain('accepted')
    expect(text).toContain('not human acknowledgment')
    expect(text).toContain('submitting')
    expect(text).toContain('no provider answer yet')
    expect(text).toContain('34m')
    expect(text).toContain('4m')

    // Page remains unanswered and still offers AckPageAct
    expect(row.querySelector('.esckick')?.textContent).toBe('unanswered')
    expect(row.querySelector(`#ack-page-${PAGE_1}`)).toBeTruthy()

    // WCAG 2.2 AA check clean on populated attempts row
    const axeResult = await axe.run(container, { resultTypes: ['violations'] })
    expect(axeResult.violations.map((v) => `${v.id}: ${v.help}`)).toEqual([])
  })

  it.each<[string, unknown]>([
    ['attempts is null', null],
    ['attempts is a string', 'accepted'],
    ['attempts contains null item', [null]],
    ['unknown attempt state', [{
      slot: 'primary', try_no: 1, state: 'delivered', seat_ref: 'oncall-night',
      created_at: ago(10), observed_at: ago(9),
    }]],
    ['unknown slot', [{
      slot: 'tertiary', try_no: 1, state: 'accepted', seat_ref: 'oncall-night',
      created_at: ago(10), observed_at: ago(9),
    }]],
    ['invalid try_no (3)', [{
      slot: 'primary', try_no: 3, state: 'accepted', seat_ref: 'oncall-night',
      created_at: ago(10), observed_at: ago(9),
    }]],
    ['string try_no ("1")', [{
      slot: 'primary', try_no: '1', state: 'accepted', seat_ref: 'oncall-night',
      created_at: ago(10), observed_at: ago(9),
    }]],
    ['invisible seat_ref', [{
      slot: 'primary', try_no: 1, state: 'accepted', seat_ref: '\u200b',
      created_at: ago(10), observed_at: ago(9),
    }]],
    ['invalid created_at ISO', [{
      slot: 'primary', try_no: 1, state: 'accepted', seat_ref: 'oncall-night',
      created_at: 'not-a-timestamp', observed_at: ago(9),
    }]],
    ['rollover calendar date in observed_at', [{
      slot: 'primary', try_no: 1, state: 'accepted', seat_ref: 'oncall-night',
      created_at: ago(10), observed_at: '2026-02-30T00:00:00Z',
    }]],
    ['0134 invariant: submitting with non-null observed_at', [{
      slot: 'primary', try_no: 1, state: 'submitting', seat_ref: 'oncall-night',
      created_at: ago(10), observed_at: ago(9),
    }]],
    ['0134 invariant: accepted with null observed_at', [{
      slot: 'primary', try_no: 1, state: 'accepted', seat_ref: 'oncall-night',
      created_at: ago(10), observed_at: null,
    }]],
    ['missing required field (observed_at omitted)', [{
      slot: 'primary', try_no: 1, state: 'submitting', seat_ref: 'oncall-night',
      created_at: ago(10),
    }]],
    ['duplicate (slot, try_no) pair', [
      {
        slot: 'primary', try_no: 1, state: 'unknown', seat_ref: 'oncall-night',
        created_at: ago(15), observed_at: ago(14),
      },
      {
        slot: 'primary', try_no: 1, state: 'accepted', seat_ref: 'oncall-night',
        created_at: ago(10), observed_at: ago(9),
      },
    ]],
  ])('fails closed whole when p.attempts is malformed: %s', async (_label, badAttempts) => {
    mockLane({
      pages: [{ ...makePage(), attempts: badAttempts }],
      assignments: [],
      follow_ups: [],
    })

    const { container } = render(
      <MemoryHost seat={SEAT_A}><Dispatch seat={SEAT_A} /></MemoryHost>,
    )
    await waitFor(() => expect(container.querySelector('.escrefused')).toBeTruthy())
    expect(container.querySelector('.escrefused')?.textContent).toBe(
      'the dispatch lane could not be read — the read answered with no record',
    )
    expect(container.querySelector('.esccard')).toBeNull()
    expect(container.querySelector('.esccalm')).toBeNull()
  })

  it.each(['not-a-date', '', '2026-02-30T00:00:00Z'])(
    'fails closed whole when follow-up carries invalid non-null ack_due %j while keeping valid FollowUpRow text unchanged',
    async (badAckDue) => {
      mockLane({
        pages: [],
        assignments: [],
        follow_ups: [makeFollowUp({ ack_due: badAckDue })],
      })

      const { container } = render(
        <MemoryHost seat={SEAT_A}><Dispatch seat={SEAT_A} /></MemoryHost>,
      )
      await waitFor(() => expect(container.querySelector('.escrefused')).toBeTruthy())
      expect(container.querySelector('.escrefused')?.textContent).toBe(
        'the dispatch lane could not be read — the read answered with no record',
      )
      expect(container.querySelector('.esccard')).toBeNull()
    },
  )
})

describe('issue 961 accessible two-separate-presses .confirmstep across all Dispatch acts', () => {
  it('supports Enter and short click -> .confirmstep (group focused, never Confirm) across all 6 Dispatch HoldToSign sites and commits via Confirm', async () => {
    const laneData: OpenDispatch = {
      pages: [makePage({
        manual_required_at: ago(5),
        attempts: [{
          slot: 'primary',
          try_no: 1,
          state: 'accepted',
          seat_ref: 'oncall-primary',
          created_at: ago(10),
          observed_at: ago(9),
        }],
      })],
      assignments: [
        makeAssignment({ assignment_id: ASSIGNMENT_MINE, assignee_ref: SEAT_A.handle }),
        makeAssignment({ assignment_id: ASSIGNMENT_OTHER, assignee_ref: 'facilities-day' }),
      ],
      follow_ups: [],
    }
    const { posts, getCount } = mockLane(laneData)

    const { container } = render(
      <MemoryHost seat={SEAT_A}><Dispatch seat={SEAT_A} /></MemoryHost>,
    )
    await waitFor(() => expect(container.querySelector(`#ack-page-${PAGE_1}`)).toBeTruthy())

    // Arm all gated acts
    fireEvent.change(screen.getByLabelText('Outcome of manual path'), { target: { value: 'attempted' } })
    fireEvent.change(container.querySelector(`#behalf-${ASSIGNMENT_OTHER}`)!, { target: { value: 'Radio confirmed.' } })
    fireEvent.change(container.querySelector(`#reseat-${ASSIGNMENT_OTHER}`)!, { target: { value: 'grounds-night' } })
    fireEvent.change(container.querySelector(`#rewhy-${ASSIGNMENT_OTHER}`)!, { target: { value: 'Shift handoff.' } })
    fireEvent.change(container.querySelector('#assign-card')!, { target: { value: CARD_1 } })
    fireEvent.change(container.querySelector('#assign-seat')!, { target: { value: 'facilities-day' } })

    const sites: Array<{
      findHold: () => HTMLButtonElement
      confirmLabel: string
      expectedUrl: string
      expectedBody: unknown
      expectRowNamed: boolean
    }> = [
      {
        findHold: () => container.querySelector<HTMLButtonElement>(`#ack-page-${PAGE_1}`)!,
        confirmLabel: 'Confirm: acknowledge the page',
        expectedUrl: `/api/console/pages/${PAGE_1}/acknowledge`,
        expectedBody: {},
        expectRowNamed: true,
      },
      {
        findHold: () => container.querySelector<HTMLButtonElement>(`#manual-hold-${PAGE_1}`)!,
        confirmLabel: 'Confirm: record manual path',
        expectedUrl: `/api/console/pages/${PAGE_1}/manual-fallback`,
        expectedBody: { outcome: 'attempted' },
        expectRowNamed: true,
      },
      {
        findHold: () => container.querySelector<HTMLButtonElement>(`#ack-assignment-${ASSIGNMENT_MINE}`)!,
        confirmLabel: 'Confirm: acknowledge the assignment',
        expectedUrl: `/api/console/assignments/${ASSIGNMENT_MINE}/acknowledge`,
        expectedBody: {},
        expectRowNamed: true,
      },
      {
        findHold: () => container.querySelector<HTMLButtonElement>(`#behalf-hold-${ASSIGNMENT_OTHER}`)!,
        confirmLabel: 'Confirm: close on their behalf',
        expectedUrl: `/api/console/assignments/${ASSIGNMENT_OTHER}/acknowledge-on-behalf`,
        expectedBody: { reason: 'Radio confirmed.' },
        expectRowNamed: true,
      },
      {
        findHold: () => container.querySelector<HTMLButtonElement>(`#reassign-hold-${ASSIGNMENT_OTHER}`)!,
        confirmLabel: 'Confirm: reassign',
        expectedUrl: `/api/console/assignments/${ASSIGNMENT_OTHER}/reassign`,
        expectedBody: { assignee_ref: 'grounds-night', ack_minutes: 30, reason: 'Shift handoff.' },
        expectRowNamed: true,
      },
      {
        findHold: () => [...container.querySelectorAll<HTMLButtonElement>('.signhold')]
          .find((el) => el.textContent?.includes('Hold to assign the case'))!,
        confirmLabel: 'Confirm: assign the case',
        expectedUrl: `/api/console/cards/${CARD_1}/assign`,
        expectedBody: { assignee_ref: 'facilities-day', ack_minutes: 30 },
        expectRowNamed: false,
      },
    ]

    vi.useFakeTimers({ now: NOW })

    for (let i = 0; i < sites.length; i += 1) {
      const site = sites[i]
      // Re-arm fields cleared by prior post if Assign/Reassign/OnBehalf/Manual ran
      if (site.expectedUrl.endsWith('/manual-fallback')) {
        fireEvent.change(screen.getByLabelText('Outcome of manual path'), { target: { value: 'attempted' } })
        await act(async () => { await vi.advanceTimersByTimeAsync(500) })
      }
      if (site.expectedUrl.endsWith('/acknowledge-on-behalf')) {
        fireEvent.change(container.querySelector(`#behalf-${ASSIGNMENT_OTHER}`)!, { target: { value: 'Radio confirmed.' } })
      }
      if (site.expectedUrl.endsWith('/reassign')) {
        fireEvent.change(container.querySelector(`#reseat-${ASSIGNMENT_OTHER}`)!, { target: { value: 'grounds-night' } })
        fireEvent.change(container.querySelector(`#rewhy-${ASSIGNMENT_OTHER}`)!, { target: { value: 'Shift handoff.' } })
      }
      if (site.expectedUrl.endsWith('/assign')) {
        fireEvent.change(container.querySelector('#assign-card')!, { target: { value: CARD_1 } })
        fireEvent.change(container.querySelector('#assign-seat')!, { target: { value: 'facilities-day' } })
      }

      const hold = site.findHold()
      expect(hold.disabled, site.confirmLabel).toBe(false)
      hold.focus()

      // Open via Enter on even indices, short browser click on odd indices
      if (i % 2 === 0) {
        fireEvent.keyDown(hold, { key: 'Enter' })
      } else {
        fireEvent.pointerDown(hold, { button: 0, clientX: 50, clientY: 50 })
        await act(async () => { await vi.advanceTimersByTimeAsync(40) })
        fireEvent.pointerUp(hold, { button: 0, clientX: 50, clientY: 50 })
        fireEvent.click(hold, { clientX: 50, clientY: 50 })
      }

      const actRow = hold.closest('.actrow')!
      const step = actRow.querySelector<HTMLElement>('.confirmstep')
      expect(step, `${site.confirmLabel}: confirmstep opened`).toBeTruthy()
      expect(step?.getAttribute('role')).toBe('group')
      expect(step?.getAttribute('tabindex')).toBe('-1')
      expect(document.activeElement, `${site.confirmLabel}: focus lands on group, never Confirm`).toBe(step)

      const confirmBtn = step!.querySelector<HTMLButtonElement>('button.fill')!
      const cancelBtn = step!.querySelector<HTMLButtonElement>('button.quiet')!
      expect(confirmBtn.textContent).toBe(site.confirmLabel)
      expect(cancelBtn.textContent).toBe('Cancel')
      expect(confirmBtn.disabled).toBe(false)
      expect(cancelBtn.disabled).toBe(false)

      if (site.expectRowNamed) {
        expect(step?.getAttribute('aria-labelledby')).toContain(confirmBtn.id)
        expect(confirmBtn.getAttribute('aria-labelledby')).toContain(confirmBtn.id)
        expect(step?.getAttribute('aria-describedby')).toBeTruthy()
        expect(confirmBtn.getAttribute('aria-describedby')).toBeTruthy()
      } else {
        expect(step?.getAttribute('aria-label')).toBe(site.confirmLabel)
        expect(step?.getAttribute('aria-describedby')).toBe('weight-assign')
      }

      // Pressing Enter on the focused group itself commits NOTHING
      fireEvent.keyDown(step!, { key: 'Enter' })
      expect(posts).toHaveLength(i)

      // Escape dismisses and returns focus to hold button
      fireEvent.keyDown(step!, { key: 'Escape' })
      expect(actRow.querySelector('.confirmstep')).toBeNull()
      expect(document.activeElement).toBe(hold)
      expect(posts).toHaveLength(i)

      // Reopen via Enter, check axe-core on first act, then Cancel returns focus
      fireEvent.keyDown(hold, { key: 'Enter' })
      const step2 = actRow.querySelector<HTMLElement>('.confirmstep')!
      if (i === 0) {
        vi.useRealTimers()
        const axeRes = await axe.run(container, { resultTypes: ['violations'] })
        expect(axeRes.violations.map((v) => `${v.id}: ${v.help}`)).toEqual([])
        vi.useFakeTimers({ now: NOW })
      }
      fireEvent.click(step2.querySelector<HTMLButtonElement>('button.quiet')!)
      expect(actRow.querySelector('.confirmstep')).toBeNull()
      expect(document.activeElement).toBe(hold)

      // Reopen via Enter, move past settle / keyboard-focus Confirm, and commit
      fireEvent.keyDown(hold, { key: 'Enter' })
      const step3 = actRow.querySelector<HTMLElement>('.confirmstep')!
      const confirmBtn3 = step3.querySelector<HTMLButtonElement>('button.fill')!
      const getsBefore = getCount()
      confirmBtn3.focus()
      fireEvent.click(confirmBtn3)
      await act(async () => {
        for (let k = 0; k < 6; k += 1) await Promise.resolve()
      })
      expect(posts).toHaveLength(i + 1)
      expect(posts[i]).toEqual({ url: site.expectedUrl, body: site.expectedBody })
      expect(getCount()).toBeGreaterThan(getsBefore)
    }
  })
})

describe('issue 961 and issue 3812 Wave AI hardening invariants on Dispatch HoldToSign', () => {
  it('PROBE-6 / SK-4: Enter during an active Space hold synchronously cancels the hold timer and opens .confirmstep with 0 POSTs', async () => {
    const { posts } = mockLane({
      pages: [makePage()],
      assignments: [],
      follow_ups: [],
    })
    const { container } = render(
      <MemoryHost seat={SEAT_A}><Dispatch seat={SEAT_A} /></MemoryHost>,
    )
    const ackBtn = await waitFor(() => {
      const el = container.querySelector<HTMLButtonElement>(`#ack-page-${PAGE_1}`)
      expect(el).toBeTruthy()
      return el!
    })

    vi.useFakeTimers({ now: NOW })
    ackBtn.focus()
    fireEvent.keyDown(ackBtn, { key: ' ' })
    expect(ackBtn.classList.contains('holding')).toBe(true)

    await act(async () => { await vi.advanceTimersByTimeAsync(400) })
    fireEvent.keyDown(ackBtn, { key: 'Enter' })
    expect(ackBtn.classList.contains('holding')).toBe(false)
    expect(container.querySelector('.confirmstep')).toBeTruthy()

    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS + 200) })
    expect(posts).toHaveLength(0)
  })

  it('enforces Enter/Space preventDefault() parity across modifiers and repeats, and stray Space keyup ignores an active pointer hold', async () => {
    const { posts } = mockLane({
      pages: [makePage()],
      assignments: [],
      follow_ups: [],
    })
    const { container } = render(
      <MemoryHost seat={SEAT_A}><Dispatch seat={SEAT_A} /></MemoryHost>,
    )
    const ackBtn = await waitFor(() => {
      const el = container.querySelector<HTMLButtonElement>(`#ack-page-${PAGE_1}`)
      expect(el).toBeTruthy()
      return el!
    })

    vi.useFakeTimers({ now: NOW })
    ackBtn.focus()

    // Repeat Enter & repeat Space: BOTH preventDefault, NEITHER acts
    const repEnter = new KeyboardEvent('keydown', { key: 'Enter', repeat: true, bubbles: true, cancelable: true })
    ackBtn.dispatchEvent(repEnter)
    expect(repEnter.defaultPrevented).toBe(true)
    expect(container.querySelector('.confirmstep')).toBeNull()

    const repSpace = new KeyboardEvent('keydown', { key: ' ', repeat: true, bubbles: true, cancelable: true })
    ackBtn.dispatchEvent(repSpace)
    expect(repSpace.defaultPrevented).toBe(true)
    expect(ackBtn.classList.contains('holding')).toBe(false)

    // Modified Enter & modified Space: NEITHER prevents default, NEITHER acts
    for (const mod of [{ ctrlKey: true }, { altKey: true }, { metaKey: true }, { shiftKey: true }]) {
      const modEnter = new KeyboardEvent('keydown', { key: 'Enter', bubbles: true, cancelable: true, ...mod })
      ackBtn.dispatchEvent(modEnter)
      expect(modEnter.defaultPrevented).toBe(false)
      expect(container.querySelector('.confirmstep')).toBeNull()

      const modSpace = new KeyboardEvent('keydown', { key: ' ', bubbles: true, cancelable: true, ...mod })
      ackBtn.dispatchEvent(modSpace)
      expect(modSpace.defaultPrevented).toBe(false)
      expect(ackBtn.classList.contains('holding')).toBe(false)
    }

    // Secondary pointer (isPrimary: false with pointerId) MUST be ignored
    fireEvent.pointerDown(ackBtn, { button: 0, pointerId: 99, isPrimary: false })
    expect(ackBtn.classList.contains('holding')).toBe(false)

    // Stray Space keyup MUST ignore an active pointer hold
    fireEvent.pointerDown(ackBtn, { button: 0, pointerId: 1, isPrimary: true })
    expect(ackBtn.classList.contains('holding')).toBe(true)
    await act(async () => { await vi.advanceTimersByTimeAsync(300) })
    fireEvent.keyUp(ackBtn, { key: ' ' })
    expect(ackBtn.classList.contains('holding')).toBe(true)
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS) })
    expect(posts).toHaveLength(1)
  })

  it('cancels active hold on >4px shift, touchCancel, pagehide, visibilitychange(hidden), and popstate, and closes idle .confirmstep on pagehide/visibilitychange/popstate', async () => {
    const { posts } = mockLane({
      pages: [makePage()],
      assignments: [],
      follow_ups: [],
    })
    const { container } = render(
      <MemoryHost seat={SEAT_A}><Dispatch seat={SEAT_A} /></MemoryHost>,
    )
    const ackBtn = await waitFor(() => {
      const el = container.querySelector<HTMLButtonElement>(`#ack-page-${PAGE_1}`)
      expect(el).toBeTruthy()
      return el!
    })

    vi.useFakeTimers({ now: NOW })

    // 1. >4px button shift during stationary touch cancels hold and suppresses trailing click
    let top = 120
    vi.spyOn(ackBtn, 'getBoundingClientRect').mockImplementation(() => ({
      x: 20, y: top, left: 20, top, right: 220, bottom: top + 44, width: 200, height: 44, toJSON: () => ({}),
    } as DOMRect))

    fireEvent.pointerDown(ackBtn, { button: 0, pointerId: 7, pointerType: 'touch', isPrimary: true, clientX: 60, clientY: 140 })
    expect(ackBtn.classList.contains('holding')).toBe(true)
    top = 126 // 6px shift (> 4px)
    fireEvent.touchMove(ackBtn)
    expect(ackBtn.classList.contains('holding')).toBe(false)
    fireEvent.pointerUp(ackBtn, { button: 0, pointerId: 7, pointerType: 'touch', isPrimary: true, clientX: 60, clientY: 140 })
    fireEvent.click(ackBtn, { clientX: 60, clientY: 140 })
    expect(container.querySelector('.confirmstep')).toBeNull()

    await act(async () => { await vi.advanceTimersByTimeAsync(500) })

    // 2. onTouchCancel cancels hold
    fireEvent.pointerDown(ackBtn, { button: 0, pointerId: 8, pointerType: 'touch', isPrimary: true, clientX: 60, clientY: 140 })
    expect(ackBtn.classList.contains('holding')).toBe(true)
    fireEvent.touchCancel(ackBtn)
    expect(ackBtn.classList.contains('holding')).toBe(false)

    await act(async () => { await vi.advanceTimersByTimeAsync(500) })

    // 3. pagehide, visibilitychange(hidden), and popstate cancel active hold AND close idle .confirmstep
    const navEvents: Array<[string, () => void]> = [
      ['pagehide', () => window.dispatchEvent(new Event('pagehide'))],
      ['visibilitychange', () => {
        setDocumentHidden(true)
        document.dispatchEvent(new Event('visibilitychange'))
        setDocumentHidden(false)
      }],
      ['popstate', () => window.dispatchEvent(new Event('popstate'))],
    ]
    for (const [label, fire] of navEvents) {
      fireEvent.pointerDown(ackBtn, { button: 0, pointerId: 9, isPrimary: true, clientX: 60, clientY: 140 })
      expect(ackBtn.classList.contains('holding'), `holding before ${label}`).toBe(true)
      act(() => { fire() })
      expect(ackBtn.classList.contains('holding'), `aborted by ${label}`).toBe(false)

      await act(async () => { await vi.advanceTimersByTimeAsync(500) })

      fireEvent.keyDown(ackBtn, { key: 'Enter' })
      expect(container.querySelector('.confirmstep'), `open before ${label}`).toBeTruthy()
      act(() => { fire() })
      expect(container.querySelector('.confirmstep'), `closed by ${label}`).toBeNull()
    }
    expect(posts).toHaveLength(0)
  })

  it('issue 3812 R2-F3: watchPostCommitPointer handles Order A, Order B (450ms suppress cleared on fresh pointerDown), and visibilitychange/pagehide teardown', async () => {
    let pending = deferred<Response>()
    const { posts } = mockLane(
      { pages: [makePage()], assignments: [], follow_ups: [] },
      () => pending.promise,
    )
    const { container } = render(
      <MemoryHost seat={SEAT_A}><Dispatch seat={SEAT_A} /></MemoryHost>,
    )
    const ackBtn = await waitFor(() => {
      const el = container.querySelector<HTMLButtonElement>(`#ack-page-${PAGE_1}`)
      expect(el).toBeTruthy()
      return el!
    })

    vi.useFakeTimers({ now: NOW })

    // Order A: pointer released while disabled in-flight -> bare AT click immediately opens .confirmstep after 503
    fireEvent.pointerDown(ackBtn, { button: 0, pointerId: 1, isPrimary: true })
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS) })
    expect(posts).toHaveLength(1)
    expect(ackBtn.disabled).toBe(true)
    fireEvent.pointerUp(ackBtn, { button: 0, pointerId: 1, isPrimary: true })
    await act(async () => {
      pending.resolve(json({ detail: 'Transient 503.' }, 503))
      for (let k = 0; k < 6; k += 1) await Promise.resolve()
    })
    expect(ackBtn.disabled).toBe(false)
    fireEvent.click(ackBtn)
    expect(container.querySelector('.confirmstep')).toBeTruthy()
    fireEvent.keyDown(container.querySelector('.confirmstep')!, { key: 'Escape' })

    // Order B: 503 re-enables button BEFORE pointer lifts -> release arms 450ms suppress -> trailing click swallowed,
    // fresh pointerDown clears suppress immediately
    pending = deferred<Response>()
    fireEvent.pointerDown(ackBtn, { button: 0, pointerId: 2, isPrimary: true, clientX: 40, clientY: 40 })
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS) })
    expect(posts).toHaveLength(2)
    await act(async () => {
      pending.resolve(json({ detail: 'Fast 503.' }, 503))
      for (let k = 0; k < 6; k += 1) await Promise.resolve()
    })
    expect(ackBtn.disabled).toBe(false)
    fireEvent.pointerUp(ackBtn, { button: 0, pointerId: 2, isPrimary: true, clientX: 40, clientY: 40 })
    fireEvent.click(ackBtn, { clientX: 40, clientY: 40 })
    expect(container.querySelector('.confirmstep')).toBeNull()

    // Fresh deliberate click clears suppression even within 450ms
    fireEvent.pointerDown(ackBtn, { button: 0, pointerId: 3, isPrimary: true, clientX: 40, clientY: 40 })
    await act(async () => { await vi.advanceTimersByTimeAsync(40) })
    fireEvent.pointerUp(ackBtn, { button: 0, pointerId: 3, isPrimary: true, clientX: 40, clientY: 40 })
    fireEvent.click(ackBtn, { clientX: 40, clientY: 40 })
    expect(container.querySelector('.confirmstep')).toBeTruthy()
    fireEvent.keyDown(container.querySelector('.confirmstep')!, { key: 'Escape' })

    // R2-F3: visibilitychange(hidden) and pagehide tear down post-commit pointer watcher
    for (const tear of ['visibilitychange', 'pagehide'] as const) {
      pending = deferred<Response>()
      fireEvent.pointerDown(ackBtn, { button: 0, pointerId: 4, isPrimary: true })
      await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS) })
      await act(async () => {
        pending.resolve(json({ detail: 'Fast 503.' }, 503))
        for (let k = 0; k < 6; k += 1) await Promise.resolve()
      })
      if (tear === 'visibilitychange') {
        act(() => {
          setDocumentHidden(true)
          document.dispatchEvent(new Event('visibilitychange'))
          setDocumentHidden(false)
        })
      } else {
        act(() => { window.dispatchEvent(new Event('pagehide')) })
      }
      // First bare AT click upon returning MUST open .confirmstep immediately
      fireEvent.click(ackBtn)
      expect(container.querySelector('.confirmstep'), `open after ${tear}`).toBeTruthy()
      fireEvent.keyDown(container.querySelector('.confirmstep')!, { key: 'Escape' })
    }
  })

  it('issue 3812 R2-F4: mid-hold pointer abort keeps release watcher so lifting 1000ms later still suppresses trailing compat click', async () => {
    mockLane({
      pages: [],
      assignments: [makeAssignment({ assignment_id: ASSIGNMENT_OTHER, assignee_ref: 'facilities-day' })],
      follow_ups: [],
    })
    const { container } = render(
      <MemoryHost seat={SEAT_A}><Dispatch seat={SEAT_A} /></MemoryHost>,
    )
    const behalfInput = await waitFor(() => {
      const el = container.querySelector<HTMLInputElement>(`#behalf-${ASSIGNMENT_OTHER}`)
      expect(el).toBeTruthy()
      return el!
    })
    const behalfHold = container.querySelector<HTMLButtonElement>(`#behalf-hold-${ASSIGNMENT_OTHER}`)!
    fireEvent.change(behalfInput, { target: { value: 'Initial reason.' } })

    vi.useFakeTimers({ now: NOW })
    fireEvent.pointerDown(behalfHold, { button: 0, pointerId: 11, isPrimary: true, clientX: 50, clientY: 50 })
    expect(behalfHold.classList.contains('holding')).toBe(true)

    // Mid-hold draftKey change aborts hold while finger remains down!
    await act(async () => { await vi.advanceTimersByTimeAsync(350) })
    fireEvent.change(behalfInput, { target: { value: 'Changed mid-hold.' } })
    expect(behalfHold.classList.contains('holding')).toBe(false)

    // Finger stays down 1000ms (well past 450ms cancelDrainUntil), then lifts -> trailing compat click MUST be swallowed!
    await act(async () => { await vi.advanceTimersByTimeAsync(1000) })
    fireEvent.pointerUp(behalfHold, { button: 0, pointerId: 11, isPrimary: true, clientX: 50, clientY: 50 })
    fireEvent.click(behalfHold, { clientX: 50, clientY: 50 })
    expect(container.querySelector('.confirmstep')).toBeNull()

    // Next deliberate short click opens .confirmstep cleanly
    fireEvent.pointerDown(behalfHold, { button: 0, pointerId: 12, isPrimary: true, clientX: 50, clientY: 50 })
    await act(async () => { await vi.advanceTimersByTimeAsync(40) })
    fireEvent.pointerUp(behalfHold, { button: 0, pointerId: 12, isPrimary: true, clientX: 50, clientY: 50 })
    fireEvent.click(behalfHold, { clientX: 50, clientY: 50 })
    expect(container.querySelector('.confirmstep')).toBeTruthy()
  })

  it('synchronous inFlightRef blocks rapid double-click on Confirm, keeps .confirmstep mounted mid-flight across Escape/Cancel/blur, and isolates direct SEAT_A -> SEAT_B switches', async () => {
    const firstFlight = deferred<Response>()
    let postNum = 0
    const { posts } = mockLane(
      { pages: [makePage({ page_id: PAGE_2 })], assignments: [], follow_ups: [] },
      () => {
        postNum += 1
        if (postNum === 1) return firstFlight.promise
        return json({}, 200)
      },
    )
    const { container, rerender } = render(
      <MemoryHost seat={SEAT_A}><Dispatch seat={SEAT_A} /></MemoryHost>,
    )
    const ackBtn = await waitFor(() => {
      const el = container.querySelector<HTMLButtonElement>(`#ack-page-${PAGE_2}`)
      expect(el).toBeTruthy()
      return el!
    })

    // 1. Open .confirmstep and double-click Confirm synchronously -> strictly 1 POST
    fireEvent.keyDown(ackBtn, { key: 'Enter' })
    const step = container.querySelector<HTMLElement>('.confirmstep')!
    const confirmBtn = step.querySelector<HTMLButtonElement>('button.fill')!
    const cancelBtn = step.querySelector<HTMLButtonElement>('button.quiet')!
    confirmBtn.focus()
    fireEvent.click(confirmBtn)
    fireEvent.click(confirmBtn)
    expect(posts).toHaveLength(1)

    // Mid-flight: Cancel disabled, Escape / Cancel / blur do NOT unmount .confirmstep
    await waitFor(() => expect(cancelBtn.disabled).toBe(true))
    fireEvent.keyDown(step, { key: 'Escape' })
    fireEvent.click(cancelBtn)
    fireEvent.blur(step, { relatedTarget: null })
    fireEvent.blur(step, { relatedTarget: document.body })
    expect(container.querySelector('.confirmstep')).toBeTruthy()

    // Direct SEAT_A -> SEAT_B switch on the EXACT SAME mounted HoldToSign instance while SEAT_A's POST is in flight:
    // immediately closes SEAT_A's .confirmstep; SEAT_B opens its own .confirmstep;
    // when SEAT_A's stale flight settles, it MUST NOT close SEAT_B's .confirmstep!
    rerender(<MemoryHost seat={SEAT_B}><Dispatch seat={SEAT_B} /></MemoryHost>)
    expect(ackBtn.isConnected).toBe(true)
    expect(container.querySelector('.confirmstep')).toBeNull()

    const ackBtnB = container.querySelector<HTMLButtonElement>(`#ack-page-${PAGE_2}`)!
    expect(ackBtnB).toBe(ackBtn)
    expect(ackBtnB.textContent).toContain(SEAT_B.display_name)
    fireEvent.keyDown(ackBtnB, { key: 'Enter' })
    const stepB = container.querySelector<HTMLElement>('.confirmstep')
    expect(stepB).toBeTruthy()
    expect(stepB?.textContent).toContain(SEAT_B.display_name)

    await act(async () => {
      firstFlight.resolve(json({ detail: 'Stale seat A 503.' }, 503))
      for (let k = 0; k < 6; k += 1) await Promise.resolve()
    })
    // SEAT_B's .confirmstep MUST still be open and focused!
    expect(container.querySelector('.confirmstep')).toBe(stepB)
    expect(document.activeElement).toBe(stepB)
  })
})

function setVisibilityStateOnly(state: 'hidden' | 'visible') {
  Object.defineProperty(document, 'hidden', { configurable: true, value: false })
  Object.defineProperty(document, 'visibilityState', { configurable: true, value: state })
}

function makeRect(top: number, left = 20, width = 200, height = 40): DOMRect {
  return {
    x: left,
    y: top,
    left,
    top,
    right: left + width,
    bottom: top + height,
    width,
    height,
    toJSON: () => ({}),
  } as DOMRect
}

describe('Round 2 regressions (P1-1 through P2-6)', () => {
  it('P1-1: isIsoInstant rejects impossible timezone offsets in attempts and follow_ups while accepting valid offsets', async () => {
    const badOffsets = [
      '2026-12-20 18:00:00+24:00',
      '2026-12-20 18:00:00+25:00',
      '2026-12-20 18:00:00+9999',
      '2026-12-20 18:00:00-25:00',
      '2026-12-20T18:00:00+24:00',
      '2026-12-20T18:00:00+25:00',
      '2026-12-20T18:00:00+9999',
      '2026-12-20T18:00:00-25:00',
      '2026-12-20T18:00:00+01:60',
      '2026-12-20T18:00:00-24:00',
    ]
    for (const badTs of badOffsets) {
      for (const payload of [
        {
          label: `attempt.created_at=${badTs}`,
          body: {
            pages: [makePage({
              attempts: [{
                slot: 'primary',
                try_no: 1,
                state: 'submitting',
                seat_ref: 'oncall-night',
                created_at: badTs,
                observed_at: null,
              }],
            })],
            assignments: [],
            follow_ups: [],
          },
        },
        {
          label: `attempt.observed_at=${badTs}`,
          body: {
            pages: [makePage({
              attempts: [{
                slot: 'primary',
                try_no: 1,
                state: 'accepted',
                seat_ref: 'oncall-night',
                created_at: ago(5),
                observed_at: badTs,
              }],
            })],
            assignments: [],
            follow_ups: [],
          },
        },
        {
          label: `follow_up.ack_due=${badTs}`,
          body: {
            pages: [],
            assignments: [],
            follow_ups: [makeFollowUp({ ack_due: badTs })],
          },
        },
      ]) {
        mockLane(payload.body)
        const { container } = render(
          <MemoryHost seat={SEAT_A}><Dispatch seat={SEAT_A} /></MemoryHost>,
        )
        const refused = await waitFor(() => {
          const el = container.querySelector('.escrefused')
          expect(el, payload.label).toBeTruthy()
          return el as HTMLElement
        })
        expect(refused.textContent, payload.label).toContain('the read answered with no record')
        cleanup()
        vi.restoreAllMocks()
      }
    }

    // Positive control: valid RFC 3339 offsets (+05:30, -04:00, +00:00, Z) pass cleanly.
    mockLane({
      pages: [makePage({
        attempts: [{
          slot: 'primary',
          try_no: 1,
          state: 'accepted',
          seat_ref: 'oncall-night',
          created_at: '2026-12-20T23:25:00+05:30',
          observed_at: '2026-12-20T14:00:00-04:00',
        }],
      })],
      assignments: [],
      follow_ups: [makeFollowUp({
        held_since: '2026-12-20T17:45:00+00:00',
        ack_due: '2026-12-20T18:15:00Z',
      })],
    })
    const { container } = render(
      <MemoryHost seat={SEAT_A}><Dispatch seat={SEAT_A} /></MemoryHost>,
    )
    await waitFor(() => expect(container.querySelector('[data-page-attempts]')).toBeTruthy())
    expect(container.querySelector('.escrefused')).toBeNull()
  })

  it('P1-2: isValidAttempt rejects visually blank, control-char, whitespace, or >64-char seat_ref per migration 0134', async () => {
    const badSeatRefs = [
      '\u2800',
      '\u3164',
      '\u034f',
      '\ufe00',
      '\u0301',
      'a\r\nb',
      'oncall\x00night',
      'seat name',
      'a'.repeat(65),
    ]
    for (const seatRef of badSeatRefs) {
      mockLane({
        pages: [makePage({
          attempts: [{
            slot: 'primary',
            try_no: 1,
            state: 'accepted',
            seat_ref: seatRef,
            created_at: ago(5),
            observed_at: ago(4),
          }],
        })],
        assignments: [],
        follow_ups: [],
      })
      const { container } = render(
        <MemoryHost seat={SEAT_A}><Dispatch seat={SEAT_A} /></MemoryHost>,
      )
      const refused = await waitFor(() => {
        const el = container.querySelector('.escrefused')
        expect(el, JSON.stringify(seatRef)).toBeTruthy()
        return el as HTMLElement
      })
      expect(refused.textContent, JSON.stringify(seatRef)).toContain('the read answered with no record')
      cleanup()
      vi.restoreAllMocks()
    }

    // Positive control: exact 64-char visible ASCII seat_ref passes cleanly.
    const valid64 = 'a'.repeat(64)
    mockLane({
      pages: [makePage({
        attempts: [{
          slot: 'primary',
          try_no: 1,
          state: 'accepted',
          seat_ref: valid64,
          created_at: ago(5),
          observed_at: ago(4),
        }],
      })],
      assignments: [],
      follow_ups: [],
    })
    const { container } = render(
      <MemoryHost seat={SEAT_A}><Dispatch seat={SEAT_A} /></MemoryHost>,
    )
    const block = await waitFor(() => {
      const el = container.querySelector('[data-page-attempts]')
      expect(el).toBeTruthy()
      return el as HTMLElement
    })
    expect(block.textContent).toContain(valid64)
  })

  it('P1-3: repeated Enter and Space keydown call preventDefault without clearing pointer watchers, suppressClickUntil, or displacedGuards', async () => {
    let pending = deferred<Response>()
    mockLane(
      { pages: [makePage({ page_id: PAGE_1, manual_required_at: ago(5) })], assignments: [], follow_ups: [] },
      () => pending.promise,
    )
    const { container } = render(
      <MemoryHost seat={SEAT_A}><Dispatch seat={SEAT_A} /></MemoryHost>,
    )
    const ackBtn = await waitFor(() => {
      const el = container.querySelector<HTMLButtonElement>(`#ack-page-${PAGE_1}`)
      expect(el).toBeTruthy()
      return el!
    })
    const manualSelect = container.querySelector<HTMLSelectElement>(`#manual-outcome-${PAGE_1}`)!
    const manualHold = container.querySelector<HTMLButtonElement>(`#manual-hold-${PAGE_1}`)!

    vi.useFakeTimers({ now: NOW })

    // 1. Post-commit pointer watcher + suppressClickUntil preserved across ev.repeat === true
    fireEvent.pointerDown(ackBtn, { button: 0, pointerId: 31, isPrimary: true, clientX: 40, clientY: 40 })
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS) })
    await act(async () => {
      pending.resolve(json({ detail: 'Fast 503.' }, 503))
      for (let k = 0; k < 6; k += 1) await Promise.resolve()
    })
    expect(ackBtn.disabled).toBe(false)

    const enterRep1 = new KeyboardEvent('keydown', { key: 'Enter', repeat: true, bubbles: true, cancelable: true })
    const spaceRep1 = new KeyboardEvent('keydown', { key: ' ', repeat: true, bubbles: true, cancelable: true })
    act(() => {
      ackBtn.dispatchEvent(enterRep1)
      ackBtn.dispatchEvent(spaceRep1)
    })
    expect(enterRep1.defaultPrevented).toBe(true)
    expect(spaceRep1.defaultPrevented).toBe(true)
    expect(container.querySelector('.confirmstep')).toBeNull()

    // Lift pointer 31 -> arms suppressClickUntil; repeated Enter/Space MUST NOT zero suppressClickUntil either!
    fireEvent.pointerUp(ackBtn, { button: 0, pointerId: 31, isPrimary: true, clientX: 40, clientY: 40 })
    const enterRep2 = new KeyboardEvent('keydown', { key: 'Enter', repeat: true, bubbles: true, cancelable: true })
    const spaceRep2 = new KeyboardEvent('keydown', { key: ' ', repeat: true, bubbles: true, cancelable: true })
    act(() => {
      ackBtn.dispatchEvent(enterRep2)
      ackBtn.dispatchEvent(spaceRep2)
    })
    expect(enterRep2.defaultPrevented).toBe(true)
    expect(spaceRep2.defaultPrevented).toBe(true)
    // Trailing compat click MUST STILL be swallowed!
    fireEvent.click(ackBtn, { clientX: 40, clientY: 40 })
    expect(container.querySelector('.confirmstep')).toBeNull()

    // 2. Aborted pointer release watcher preserved across ev.repeat === true
    fireEvent.change(manualSelect, { target: { value: 'reached' } })
    const reachedIn = container.querySelector<HTMLInputElement>(`#manual-reached-${PAGE_1}`)!
    fireEvent.change(reachedIn, { target: { value: 'oncall-1' } })
    await act(async () => { await vi.advanceTimersByTimeAsync(500) })

    fireEvent.pointerDown(manualHold, { button: 0, pointerId: 32, isPrimary: true, clientX: 50, clientY: 180 })
    expect(manualHold.classList.contains('holding')).toBe(true)
    await act(async () => { await vi.advanceTimersByTimeAsync(300) })
    fireEvent.change(reachedIn, { target: { value: 'oncall-2' } })
    expect(manualHold.classList.contains('holding')).toBe(false)

    act(() => {
      manualHold.dispatchEvent(new KeyboardEvent('keydown', { key: 'Enter', repeat: true, bubbles: true, cancelable: true }))
      manualHold.dispatchEvent(new KeyboardEvent('keydown', { key: ' ', repeat: true, bubbles: true, cancelable: true }))
    })
    await act(async () => { await vi.advanceTimersByTimeAsync(1000) })
    fireEvent.pointerUp(manualHold, { button: 0, pointerId: 32, isPrimary: true, clientX: 50, clientY: 180 })
    fireEvent.click(manualHold, { clientX: 50, clientY: 180 })
    expect(container.querySelector('.confirmstep')).toBeNull()

    // 3. Displaced field guard preserved across ev.repeat === true
    let holdTop = 160
    vi.spyOn(reachedIn, 'getBoundingClientRect').mockImplementation(() => makeRect(100))
    vi.spyOn(manualHold, 'getBoundingClientRect').mockImplementation(() => makeRect(holdTop))

    pending = deferred<Response>()
    fireEvent.keyDown(manualHold, { key: 'Enter' })
    const confirmBtn = container.querySelector<HTMLButtonElement>('.confirmstep button.fill')!
    confirmBtn.focus()
    fireEvent.click(confirmBtn)
    await act(async () => {
      pending.resolve(json({ detail: 'Manual refusal 503.' }, 503))
      for (let k = 0; k < 6; k += 1) await Promise.resolve()
    })
    // Simulate Hold button collapsing upward over the displaced Reached input rect
    holdTop = 100
    act(() => {
      manualHold.dispatchEvent(new KeyboardEvent('keydown', { key: 'Enter', repeat: true, bubbles: true, cancelable: true }))
      manualHold.dispatchEvent(new KeyboardEvent('keydown', { key: ' ', repeat: true, bubbles: true, cancelable: true }))
    })
    // Click over the displaced rect MUST STILL be blocked!
    fireEvent.click(manualHold, { clientX: 50, clientY: 120 })
    expect(container.querySelector('.confirmstep')).toBeNull()
  })

  it('P1-4: stale SEAT_A in-flight POST settlement after SEAT_A -> SEAT_B switch never mutates SEAT_B state across all 6 act handlers', async () => {
    // Part A: AssignAct (minutes + onActed) & ManualFallbackAct (keptReachedSlots + onActed + refusal) with MemoryHost
    const assignFlight = deferred<Response>()
    const manualFlight = deferred<Response>()
    const reassignFlight = deferred<Response>()
    const { getCount } = mockLane(
      {
        pages: [makePage({ page_id: PAGE_1, manual_required_at: ago(5) })],
        assignments: [makeAssignment({ assignment_id: ASSIGNMENT_OTHER, assignee_ref: 'facilities-day' })],
        follow_ups: [],
      },
      (url) => {
        if (url.endsWith('/assign')) return assignFlight.promise
        if (url.endsWith('/manual-fallback')) return manualFlight.promise
        if (url.endsWith('/reassign')) return reassignFlight.promise
        return json({}, 200)
      },
    )
    const { container, rerender } = render(
      <MemoryHost seat={SEAT_A}><Dispatch seat={SEAT_A} /></MemoryHost>,
    )
    const assignCard = await waitFor(() => {
      const el = container.querySelector<HTMLInputElement>('#assign-card')
      expect(el).toBeTruthy()
      return el!
    })
    const initialGets = getCount()

    // Start SEAT_A flights on AssignAct, ManualFallbackAct, and ReassignAct
    fireEvent.change(assignCard, { target: { value: CARD_1 } })
    fireEvent.change(container.querySelector<HTMLInputElement>('#assign-seat')!, { target: { value: 'oncall-night' } })
    fireEvent.change(container.querySelector<HTMLInputElement>('#assign-mins')!, { target: { value: '15' } })
    const assignHold = container.querySelector<HTMLInputElement>('#assign-card')!
      .closest('.escact')!.querySelector<HTMLButtonElement>('button.signhold')!
    fireEvent.keyDown(assignHold, { key: 'Enter' })
    const assignConfirm = container.querySelector<HTMLButtonElement>('.confirmstep button.fill')!
    assignConfirm.focus()
    fireEvent.click(assignConfirm)

    const manualSelect = container.querySelector<HTMLSelectElement>(`#manual-outcome-${PAGE_1}`)!
    fireEvent.change(manualSelect, { target: { value: 'reached' } })
    fireEvent.change(container.querySelector<HTMLInputElement>(`#manual-reached-${PAGE_1}`)!, { target: { value: 'oncall-a' } })
    const manualHold = container.querySelector<HTMLButtonElement>(`#manual-hold-${PAGE_1}`)!
    fireEvent.keyDown(manualHold, { key: 'Enter' })
    const manualConfirm = manualHold.closest('.actrow')!.querySelector<HTMLButtonElement>('.confirmstep button.fill')!
    manualConfirm.focus()
    fireEvent.click(manualConfirm)

    fireEvent.change(container.querySelector<HTMLInputElement>(`#reseat-${ASSIGNMENT_OTHER}`)!, { target: { value: 'backup-seat' } })
    fireEvent.change(container.querySelector<HTMLInputElement>(`#rewhy-${ASSIGNMENT_OTHER}`)!, { target: { value: 'Seat A handoff.' } })
    const reassignHold = container.querySelector<HTMLButtonElement>(`#reassign-hold-${ASSIGNMENT_OTHER}`)!
    fireEvent.keyDown(reassignHold, { key: 'Enter' })
    const reassignConfirm = reassignHold.closest('.actrow')!.querySelector<HTMLButtonElement>('.confirmstep button.fill')!
    reassignConfirm.focus()
    fireEvent.click(reassignConfirm)

    // Switch directly SEAT_A -> SEAT_B while all 3 flights are pending
    rerender(<MemoryHost seat={SEAT_B}><Dispatch seat={SEAT_B} /></MemoryHost>)

    // SEAT_B edits AssignAct minutes to '45' and populates ManualFallbackAct keptReachedSlots (Reached -> Unreachable)
    const assignMinsB = container.querySelector<HTMLInputElement>('#assign-mins')!
    fireEvent.change(assignMinsB, { target: { value: '45' } })
    expect(assignMinsB.value).toBe('45')

    const manualSelectB = container.querySelector<HTMLSelectElement>(`#manual-outcome-${PAGE_1}`)!
    fireEvent.change(manualSelectB, { target: { value: 'reached' } })
    expect(container.querySelector(`#manual-reached-${PAGE_1}`)).toBeTruthy()
    fireEvent.change(manualSelectB, { target: { value: 'unreachable' } })
    expect(container.querySelector(`#manual-reached-${PAGE_1}`)).toBeTruthy()

    // Resolve all 3 stale SEAT_A flights (200 OK)
    await act(async () => {
      assignFlight.resolve(json({}, 200))
      manualFlight.resolve(json({}, 200))
      reassignFlight.resolve(json({}, 200))
      for (let k = 0; k < 8; k += 1) await Promise.resolve()
    })

    // SEAT_B's minutes MUST remain '45', kept Reached input MUST remain mounted, and NO stale re-read happened!
    expect(assignMinsB.value).toBe('45')
    expect(container.querySelector(`#manual-reached-${PAGE_1}`)).toBeTruthy()
    expect(getCount()).toBe(initialGets)

    cleanup()
    vi.restoreAllMocks()

    // Part B: Standalone <Dispatch> (without Drafts.Provider) — stale SEAT_A 503 MUST NOT paint setRefused onto SEAT_B
    const ackPageFlight = deferred<Response>()
    const ackAssignFlight = deferred<Response>()
    const onBehalfFlight = deferred<Response>()
    const manualRefuseFlight = deferred<Response>()
    mockLane(
      {
        pages: [makePage({ page_id: PAGE_2, manual_required_at: ago(5) })],
        assignments: [
          makeAssignment({ assignment_id: ASSIGNMENT_MINE, assignee_ref: SEAT_A.handle }),
          makeAssignment({ assignment_id: ASSIGNMENT_OTHER, assignee_ref: 'facilities-day' }),
        ],
        follow_ups: [],
      },
      (url) => {
        if (url.endsWith(`/pages/${PAGE_2}/acknowledge`)) return ackPageFlight.promise
        if (url.endsWith(`/pages/${PAGE_2}/manual-fallback`)) return manualRefuseFlight.promise
        if (url.endsWith(`/assignments/${ASSIGNMENT_MINE}/acknowledge`)) return ackAssignFlight.promise
        if (url.endsWith(`/assignments/${ASSIGNMENT_OTHER}/acknowledge-on-behalf`)) return onBehalfFlight.promise
        return json({}, 200)
      },
    )
    const standalone = render(<Dispatch seat={SEAT_A} />)
    const ackPageBtn = await waitFor(() => {
      const el = standalone.container.querySelector<HTMLButtonElement>(`#ack-page-${PAGE_2}`)
      expect(el).toBeTruthy()
      return el!
    })
    // Trigger AckPageAct, ManualFallbackAct, AckAssignmentAct, OnBehalfAct as SEAT_A
    fireEvent.keyDown(ackPageBtn, { key: 'Enter' })
    const c1 = ackPageBtn.closest('.actrow')!.querySelector<HTMLButtonElement>('.confirmstep button.fill')!
    c1.focus()
    fireEvent.click(c1)

    fireEvent.change(standalone.container.querySelector<HTMLSelectElement>(`#manual-outcome-${PAGE_2}`)!, { target: { value: 'unreachable' } })
    const manBtn = standalone.container.querySelector<HTMLButtonElement>(`#manual-hold-${PAGE_2}`)!
    fireEvent.keyDown(manBtn, { key: 'Enter' })
    const c2 = manBtn.closest('.actrow')!.querySelector<HTMLButtonElement>('.confirmstep button.fill')!
    c2.focus()
    fireEvent.click(c2)

    const ackAssignBtn = standalone.container.querySelector<HTMLButtonElement>(`#ack-assignment-${ASSIGNMENT_MINE}`)!
    fireEvent.keyDown(ackAssignBtn, { key: 'Enter' })
    const c3 = ackAssignBtn.closest('.actrow')!.querySelector<HTMLButtonElement>('.confirmstep button.fill')!
    c3.focus()
    fireEvent.click(c3)

    fireEvent.change(standalone.container.querySelector<HTMLInputElement>(`#behalf-${ASSIGNMENT_OTHER}`)!, { target: { value: 'Seat A closing.' } })
    const behalfBtn = standalone.container.querySelector<HTMLButtonElement>(`#behalf-hold-${ASSIGNMENT_OTHER}`)!
    fireEvent.keyDown(behalfBtn, { key: 'Enter' })
    const c4 = behalfBtn.closest('.actrow')!.querySelector<HTMLButtonElement>('.confirmstep button.fill')!
    c4.focus()
    fireEvent.click(c4)

    // Switch directly SEAT_A -> SEAT_B without Drafts.Provider
    standalone.rerender(<Dispatch seat={SEAT_B} />)
    await act(async () => {
      ackPageFlight.resolve(json({ detail: 'Stale ack page 503.' }, 503))
      manualRefuseFlight.resolve(json({ detail: 'Stale manual 503.' }, 503))
      ackAssignFlight.resolve(json({ detail: 'Stale ack assign 503.' }, 503))
      onBehalfFlight.resolve(json({ detail: 'Stale on-behalf 503.' }, 503))
      for (let k = 0; k < 8; k += 1) await Promise.resolve()
    })
    expect(standalone.container.querySelectorAll('p.refused')).toHaveLength(0)
  })

  it('P1-5: still-down pointer release after rejected settle/drain press, seatEpoch switch, or Enter-cancelled hold never opens .confirmstep', async () => {
    mockLane({
      pages: [makePage({ page_id: PAGE_1, manual_required_at: ago(5) })],
      assignments: [],
      follow_ups: [],
    })
    const { container, rerender } = render(
      <MemoryHost seat={SEAT_A}><Dispatch seat={SEAT_A} /></MemoryHost>,
    )
    const ackBtn = await waitFor(() => {
      const el = container.querySelector<HTMLButtonElement>(`#ack-page-${PAGE_1}`)
      expect(el).toBeTruthy()
      return el!
    })
    const manualSelect = container.querySelector<HTMLSelectElement>(`#manual-outcome-${PAGE_1}`)!
    const manualHold = container.querySelector<HTMLButtonElement>(`#manual-hold-${PAGE_1}`)!

    vi.useFakeTimers({ now: NOW })

    // Path (a1): pointerDown rejected during settleUntil (Reached -> Unreachable), finger stays down 600ms, then lifts + trailing click
    fireEvent.change(manualSelect, { target: { value: 'reached' } })
    fireEvent.change(manualSelect, { target: { value: 'unreachable' } })
    await act(async () => { await vi.advanceTimersByTimeAsync(50) })
    fireEvent.pointerDown(manualHold, { button: 0, pointerId: 41, isPrimary: true, clientX: 50, clientY: 50 })
    expect(manualHold.classList.contains('holding')).toBe(false)
    await act(async () => { await vi.advanceTimersByTimeAsync(600) })
    fireEvent.pointerUp(manualHold, { button: 0, pointerId: 41, isPrimary: true, clientX: 50, clientY: 50 })
    fireEvent.click(manualHold, { clientX: 50, clientY: 50 })
    expect(container.querySelector('.confirmstep'), 'a1 settleUntil still-down release').toBeNull()

    // Positive control after (a1): fresh deliberate short click opens .confirmstep cleanly
    fireEvent.pointerDown(manualHold, { button: 0, pointerId: 42, isPrimary: true, clientX: 50, clientY: 50 })
    await act(async () => { await vi.advanceTimersByTimeAsync(40) })
    fireEvent.pointerUp(manualHold, { button: 0, pointerId: 42, isPrimary: true, clientX: 50, clientY: 50 })
    fireEvent.click(manualHold, { clientX: 50, clientY: 50 })
    expect(container.querySelector('.confirmstep'), 'a1 fresh click').toBeTruthy()
    fireEvent.keyDown(container.querySelector('.confirmstep')!, { key: 'Escape' })

    // Path (a2): pointerDown rejected during cancelDrainUntil (after Space release), finger stays down 600ms, then lifts + trailing click
    fireEvent.keyDown(ackBtn, { key: ' ' })
    await act(async () => { await vi.advanceTimersByTimeAsync(200) })
    fireEvent.keyUp(ackBtn, { key: ' ' })
    await act(async () => { await vi.advanceTimersByTimeAsync(50) })
    fireEvent.pointerDown(ackBtn, { button: 0, pointerId: 43, isPrimary: true, clientX: 40, clientY: 40 })
    expect(ackBtn.classList.contains('holding')).toBe(false)
    await act(async () => { await vi.advanceTimersByTimeAsync(600) })
    fireEvent.pointerUp(ackBtn, { button: 0, pointerId: 43, isPrimary: true, clientX: 40, clientY: 40 })
    fireEvent.click(ackBtn, { clientX: 40, clientY: 40 })
    expect(container.querySelector('.confirmstep'), 'a2 cancelDrainUntil still-down release').toBeNull()

    // Path (c): active pointer hold -> Enter opens .confirmstep (and blurs .signhold) -> Escape closes -> still-down finger lifts + trailing click
    act(() => { ackBtn.focus() })
    fireEvent.pointerDown(ackBtn, { button: 0, pointerId: 44, isPrimary: true, clientX: 40, clientY: 40 })
    expect(ackBtn.classList.contains('holding')).toBe(true)
    await act(async () => { await vi.advanceTimersByTimeAsync(250) })
    fireEvent.keyDown(ackBtn, { key: 'Enter' })
    const stepC = container.querySelector<HTMLElement>('.confirmstep')
    expect(stepC, 'c Enter opens .confirmstep').toBeTruthy()
    expect(document.activeElement).toBe(stepC)
    fireEvent.keyDown(stepC!, { key: 'Escape' })
    expect(container.querySelector('.confirmstep')).toBeNull()
    await act(async () => { await vi.advanceTimersByTimeAsync(600) })
    fireEvent.pointerUp(ackBtn, { button: 0, pointerId: 44, isPrimary: true, clientX: 40, clientY: 40 })
    fireEvent.click(ackBtn, { clientX: 40, clientY: 40 })
    expect(container.querySelector('.confirmstep'), 'c Enter-cancelled pointer release').toBeNull()

    // Path (b): active pointer hold on SEAT_A -> direct SEAT_A -> SEAT_B switch mid-hold -> still-down finger lifts 600ms later + trailing click
    fireEvent.pointerDown(ackBtn, { button: 0, pointerId: 45, isPrimary: true, clientX: 40, clientY: 40 })
    expect(ackBtn.classList.contains('holding')).toBe(true)
    await act(async () => { await vi.advanceTimersByTimeAsync(250) })
    rerender(<MemoryHost seat={SEAT_B}><Dispatch seat={SEAT_B} /></MemoryHost>)
    expect(ackBtn.isConnected).toBe(true)
    expect(ackBtn.classList.contains('holding')).toBe(false)
    await act(async () => { await vi.advanceTimersByTimeAsync(600) })
    fireEvent.pointerUp(ackBtn, { button: 0, pointerId: 45, isPrimary: true, clientX: 40, clientY: 40 })
    fireEvent.click(ackBtn, { clientX: 40, clientY: 40 })
    expect(container.querySelector('.confirmstep'), 'b seatEpoch mid-hold release').toBeNull()

    // Positive control after (b): fresh deliberate short click as SEAT_B opens .confirmstep cleanly
    fireEvent.pointerDown(ackBtn, { button: 0, pointerId: 46, isPrimary: true, clientX: 40, clientY: 40 })
    await act(async () => { await vi.advanceTimersByTimeAsync(40) })
    fireEvent.pointerUp(ackBtn, { button: 0, pointerId: 46, isPrimary: true, clientX: 40, clientY: 40 })
    fireEvent.click(ackBtn, { clientX: 40, clientY: 40 })
    expect(container.querySelector('.confirmstep'), 'b fresh click').toBeTruthy()
  })

  it('P2-openStep: Enter -> Escape while a rejected or post-commit pointer is still down keeps release suppression across pointer lift', async () => {
    const fastRefusal = deferred<Response>()
    mockLane(
      { pages: [makePage({ page_id: PAGE_1, manual_required_at: ago(5) })], assignments: [], follow_ups: [] },
      () => fastRefusal.promise,
    )
    const { container } = render(
      <MemoryHost seat={SEAT_A}><Dispatch seat={SEAT_A} /></MemoryHost>,
    )
    const ackBtn = await waitFor(() => {
      const el = container.querySelector<HTMLButtonElement>(`#ack-page-${PAGE_1}`)
      expect(el).toBeTruthy()
      return el!
    })
    const manualSelect = container.querySelector<HTMLSelectElement>(`#manual-outcome-${PAGE_1}`)!
    const manualHold = container.querySelector<HTMLButtonElement>(`#manual-hold-${PAGE_1}`)!

    vi.useFakeTimers({ now: NOW })

    // 1. Aborted/rejected pointer still down -> Enter -> Escape -> lift + trailing click -> 0 .confirmstep
    fireEvent.change(manualSelect, { target: { value: 'reached' } })
    fireEvent.change(manualSelect, { target: { value: 'unreachable' } })
    await act(async () => { await vi.advanceTimersByTimeAsync(50) })
    fireEvent.pointerDown(manualHold, { button: 0, pointerId: 61, isPrimary: true, clientX: 50, clientY: 50 })
    expect(manualHold.classList.contains('holding')).toBe(false)
    act(() => { manualHold.focus() })
    fireEvent.keyDown(manualHold, { key: 'Enter' })
    const step1 = container.querySelector<HTMLElement>('.confirmstep')
    expect(step1).toBeTruthy()
    fireEvent.keyDown(step1!, { key: 'Escape' })
    expect(container.querySelector('.confirmstep')).toBeNull()
    await act(async () => { await vi.advanceTimersByTimeAsync(600) })
    fireEvent.pointerUp(manualHold, { button: 0, pointerId: 61, isPrimary: true, clientX: 50, clientY: 50 })
    fireEvent.click(manualHold, { clientX: 50, clientY: 50 })
    expect(container.querySelector('.confirmstep'), 'aborted pointer carried across Enter -> Escape').toBeNull()

    // 2. Post-commit pointer still down after fast 503 -> Enter -> Escape -> lift + trailing click -> 0 .confirmstep
    fireEvent.pointerDown(ackBtn, { button: 0, pointerId: 62, isPrimary: true, clientX: 40, clientY: 40 })
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS) })
    await act(async () => {
      fastRefusal.resolve(json({ detail: 'Fast 503.' }, 503))
      for (let k = 0; k < 6; k += 1) await Promise.resolve()
    })
    expect(ackBtn.disabled).toBe(false)
    act(() => { ackBtn.focus() })
    fireEvent.keyDown(ackBtn, { key: 'Enter' })
    const step2 = container.querySelector<HTMLElement>('.confirmstep')
    expect(step2).toBeTruthy()
    fireEvent.keyDown(step2!, { key: 'Escape' })
    expect(container.querySelector('.confirmstep')).toBeNull()
    await act(async () => { await vi.advanceTimersByTimeAsync(600) })
    fireEvent.pointerUp(ackBtn, { button: 0, pointerId: 62, isPrimary: true, clientX: 40, clientY: 40 })
    fireEvent.click(ackBtn, { clientX: 40, clientY: 40 })
    expect(container.querySelector('.confirmstep'), 'post-commit pointer carried across Enter -> Escape').toBeNull()

    // Positive control: fresh deliberate short click opens .confirmstep cleanly
    fireEvent.pointerDown(ackBtn, { button: 0, pointerId: 63, isPrimary: true, clientX: 40, clientY: 40 })
    await act(async () => { await vi.advanceTimersByTimeAsync(40) })
    fireEvent.pointerUp(ackBtn, { button: 0, pointerId: 63, isPrimary: true, clientX: 40, clientY: 40 })
    fireEvent.click(ackBtn, { clientX: 40, clientY: 40 })
    expect(container.querySelector('.confirmstep'), 'fresh click after carryover').toBeTruthy()
  })

  it('P2-6: visibilitychange reacts to document.visibilityState === hidden even when document.hidden is false across all 5 handlers', async () => {
    let pending = deferred<Response>()
    const { posts } = mockLane(
      { pages: [makePage({ page_id: PAGE_1, manual_required_at: ago(5) })], assignments: [], follow_ups: [] },
      () => pending.promise,
    )
    const { container } = render(
      <MemoryHost seat={SEAT_A}><Dispatch seat={SEAT_A} /></MemoryHost>,
    )
    const ackBtn = await waitFor(() => {
      const el = container.querySelector<HTMLButtonElement>(`#ack-page-${PAGE_1}`)
      expect(el).toBeTruthy()
      return el!
    })
    const manualSelect = container.querySelector<HTMLSelectElement>(`#manual-outcome-${PAGE_1}`)!
    const manualHold = container.querySelector<HTMLButtonElement>(`#manual-hold-${PAGE_1}`)!

    vi.useFakeTimers({ now: NOW })

    // 1. Active hold cancels on visibilityState === 'hidden' (with document.hidden === false)
    fireEvent.pointerDown(ackBtn, { button: 0, pointerId: 51, isPrimary: true })
    expect(ackBtn.classList.contains('holding')).toBe(true)
    act(() => {
      setVisibilityStateOnly('hidden')
      document.dispatchEvent(new Event('visibilitychange'))
      setVisibilityStateOnly('visible')
    })
    expect(ackBtn.classList.contains('holding')).toBe(false)
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS + 100) })
    expect(posts).toHaveLength(0)

    // 2. Idle .confirmstep closes on visibilityState === 'hidden'
    fireEvent.keyDown(ackBtn, { key: 'Enter' })
    expect(container.querySelector('.confirmstep')).toBeTruthy()
    act(() => {
      setVisibilityStateOnly('hidden')
      document.dispatchEvent(new Event('visibilitychange'))
      setVisibilityStateOnly('visible')
    })
    expect(container.querySelector('.confirmstep')).toBeNull()

    // 3. Post-commit pointer watcher tears down on visibilityState === 'hidden'
    pending = deferred<Response>()
    fireEvent.pointerDown(ackBtn, { button: 0, pointerId: 52, isPrimary: true })
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS) })
    await act(async () => {
      pending.resolve(json({ detail: 'Fast 503.' }, 503))
      for (let k = 0; k < 6; k += 1) await Promise.resolve()
    })
    act(() => {
      setVisibilityStateOnly('hidden')
      document.dispatchEvent(new Event('visibilitychange'))
      setVisibilityStateOnly('visible')
    })
    fireEvent.click(ackBtn)
    expect(container.querySelector('.confirmstep'), 'post-commit watcher cleared').toBeTruthy()
    fireEvent.keyDown(container.querySelector('.confirmstep')!, { key: 'Escape' })

    // 4. Aborted pointer release watcher tears down on visibilityState === 'hidden'
    fireEvent.change(manualSelect, { target: { value: 'reached' } })
    const reachedIn = container.querySelector<HTMLInputElement>(`#manual-reached-${PAGE_1}`)!
    fireEvent.change(reachedIn, { target: { value: 'oncall-1' } })
    await act(async () => { await vi.advanceTimersByTimeAsync(500) })
    fireEvent.pointerDown(manualHold, { button: 0, pointerId: 53, isPrimary: true })
    await act(async () => { await vi.advanceTimersByTimeAsync(200) })
    fireEvent.change(reachedIn, { target: { value: 'oncall-2' } })
    await act(async () => { await vi.advanceTimersByTimeAsync(500) })
    act(() => {
      setVisibilityStateOnly('hidden')
      document.dispatchEvent(new Event('visibilitychange'))
      setVisibilityStateOnly('visible')
    })
    fireEvent.click(manualHold)
    expect(container.querySelector('.confirmstep'), 'aborted watcher cleared').toBeTruthy()
    fireEvent.keyDown(container.querySelector('.confirmstep')!, { key: 'Escape' })

    // 5. Displaced field guard tears down on visibilityState === 'hidden'
    let holdTop = 160
    vi.spyOn(reachedIn, 'getBoundingClientRect').mockImplementation(() => makeRect(100))
    vi.spyOn(manualHold, 'getBoundingClientRect').mockImplementation(() => makeRect(holdTop))
    pending = deferred<Response>()
    fireEvent.keyDown(manualHold, { key: 'Enter' })
    const confirmBtn = container.querySelector<HTMLButtonElement>('.confirmstep button.fill')!
    confirmBtn.focus()
    fireEvent.click(confirmBtn)
    await act(async () => {
      pending.resolve(json({ detail: 'Refused 503.' }, 503))
      for (let k = 0; k < 6; k += 1) await Promise.resolve()
    })
    holdTop = 100
    // Blocked while guard is active
    fireEvent.click(manualHold, { clientX: 50, clientY: 120 })
    expect(container.querySelector('.confirmstep')).toBeNull()
    // Cleared on visibilityState === 'hidden'
    act(() => {
      setVisibilityStateOnly('hidden')
      document.dispatchEvent(new Event('visibilitychange'))
      setVisibilityStateOnly('visible')
    })
    fireEvent.click(manualHold, { clientX: 50, clientY: 120 })
    expect(container.querySelector('.confirmstep'), 'displaced guard cleared').toBeTruthy()
  })
})
