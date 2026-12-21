/** Wave AG — Red-first witnesses for:
 *  1. Rendering all 4 previously silent hold classes in `Holds.tsx`:
 *     `correction_holds`, `rest_holds`, `ride_back`, and `alarm_waiting`
 *     (plus fail-closed runtime wire validation to amber admission).
 *  2. Founder-ruled issue 961 ("Two separate presses") accessible confirm-step
 *     alternative across ALL 5 hold-to-sign ceremonies in `Holds.tsx`:
 *     contact-attempted, handoff-confirmed, audience discharge, notice resolve,
 *     and stale-task resolve.
 *
 *  Fictional data only. Zero raw colour literals, zero inline styles, zero
 *  raw `setTimeout` delays outside `HOLD_MS` (`test_console_design.py`). */
import { act, cleanup, fireEvent, render, screen, waitFor, within } from '@testing-library/react'
import axe from 'axe-core'
import { afterEach, describe, expect, it, vi } from 'vitest'

import { DRAIN_MS, HOLD_MS, Holds } from './Holds'
import type { CardHolds, CorrectionHold, RestHold, RideBackHold, Seat } from './Holds'
import { Drafts, SeatMemoryScope, useSeatMemory } from './session'

const CARD = 'eeeeeeee-0000-4000-8000-000000000961'
const CARD_2 = 'eeeeeeee-0000-4000-8000-000000000962'
const NOTICE_1 = 'aaaaaaaa-0000-4000-8000-000000000961'
const NOTICE_2 = 'aaaaaaaa-0000-4000-8000-000000000962'
const CORR_1 = 'dddddddd-0000-4000-8000-000000000961'
const TASK_1 = 'bbbbbbbb-0000-4000-8000-000000000961'
const TASK_2 = 'bbbbbbbb-0000-4000-8000-000000000962'
const ASK_1 = 'cccccccc-0000-4000-8000-000000000961'
const ASK_2 = 'cccccccc-0000-4000-8000-000000000962'
const SEAT: Seat = { handle: 'dean-rivera', display_name: 'Dean Rivera' }

const WCAG_22_AA_TAGS = ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa']

function clearHolds(over: Record<string, unknown> = {}): Record<string, unknown> {
  return {
    card_id: CARD,
    overlay: 'none',
    live_overlays: ['contact_attempted', 'engaged'],
    unserved: [],
    in_flight: [],
    open_tasks: [],
    correction_holds: [],
    rest_holds: [],
    ride_back: [],
    alarm_waiting: false,
    ...over,
  }
}

function allFiveActsHolds(over: Partial<CardHolds> = {}): CardHolds {
  return {
    card_id: CARD,
    overlay: 'contact_attempted',
    live_overlays: ['contact_attempted', 'engaged'],
    unserved: [
      { audience_idx: 0, status: 'unserved' },
      { audience_idx: 1, status: 'unserved' },
    ],
    in_flight: [
      { notice_id: NOTICE_1, audience_idx: 2, state: 'notice_active' },
      { notice_id: NOTICE_2, audience_idx: 2, state: 'notice_active' },
    ],
    open_tasks: [
      { task_id: TASK_1, kind: 'waiting_card', opened_at: '2026-12-20T10:00:00.000Z' },
      { task_id: TASK_2, kind: 'waiting_card', opened_at: '2026-12-20T11:00:00.000Z' },
    ],
    correction_holds: [],
    rest_holds: [],
    ride_back: [],
    alarm_waiting: false,
    sms_only: true,
    attempt_open: true,
    ...over,
  }
}

function jsonResponse(body: unknown, status = 200): Response {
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

function makeRect(left: number, top: number, width = 180, height = 44): DOMRect {
  return {
    x: left,
    y: top,
    left,
    top,
    width,
    height,
    right: left + width,
    bottom: top + height,
    toJSON: () => ({}),
  } as DOMRect
}

async function flushMicrotasks() {
  for (let i = 0; i < 6; i += 1) {
    await Promise.resolve()
  }
}

function SeatDraftHarness({ seatHandle, children }: { seatHandle: string; children: React.ReactNode }) {
  const store = useSeatMemory(seatHandle)
  return <Drafts.Provider value={store}>{children}</Drafts.Provider>
}

async function mountRead(body: unknown, seat: Seat | null = SEAT) {
  vi.spyOn(globalThis, 'fetch').mockResolvedValue(jsonResponse(body))
  const view = render(
    <SeatMemoryScope>
      <SeatDraftHarness seatHandle={seat ? seat.handle : 'signed-out'}>
        <main className="console">
          <Holds cardId={CARD} seat={seat} />
        </main>
      </SeatDraftHarness>
    </SeatMemoryScope>,
  )
  await waitFor(() => expect(view.container.querySelector('section.holds')).toBeTruthy())
  return view
}

type RecordedPost = { url: string; body: unknown }

async function mountActs(
  body: CardHolds = allFiveActsHolds(),
  postHandler: (url: string, parsed: unknown) => Promise<Response> | Response = () => jsonResponse({}),
  seat: Seat | null = SEAT,
) {
  const posts: RecordedPost[] = []
  vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
    const url = String(input)
    if (init?.method === 'POST') {
      const parsed = init.body ? JSON.parse(String(init.body)) : null
      posts.push({ url, body: parsed })
      return postHandler(url, parsed)
    }
    return jsonResponse(body)
  })
  const view = render(
    <SeatMemoryScope>
      <SeatDraftHarness seatHandle={seat ? seat.handle : 'signed-out'}>
        <main className="console">
          <Holds cardId={CARD} seat={seat} />
        </main>
      </SeatDraftHarness>
    </SeatMemoryScope>,
  )
  await waitFor(() => expect(view.container.querySelector('section.holds')).toBeTruthy())
  return { ...view, posts }
}

async function expectWcag22AaClean(root: HTMLElement) {
  const result = await axe.run(root, {
    runOnly: { type: 'tag', values: WCAG_22_AA_TAGS },
    resultTypes: ['violations'],
  })
  expect(result.violations.map((v) => `${v.id}: ${v.help}`)).toEqual([])
}

function repeatedIds(root: HTMLElement): string[] {
  const counts = new Map<string, number>()
  for (const el of root.querySelectorAll('[id]')) {
    counts.set(el.id, (counts.get(el.id) || 0) + 1)
  }
  return [...counts.entries()].filter(([, n]) => n > 1).map(([id]) => id)
}

function holdButtonById(container: HTMLElement, reasonInputId: string): HTMLButtonElement {
  const input = container.querySelector<HTMLInputElement>(`#${reasonInputId}`)
  expect(input, `missing reason input #${reasonInputId}`).toBeTruthy()
  const btn = input!.closest('.escact')?.querySelector<HTMLButtonElement>('button.signhold')
  expect(btn, `missing hold button for #${reasonInputId}`).toBeTruthy()
  return btn!
}

function typeInReason(container: HTMLElement, reasonInputId: string, value: string): HTMLInputElement {
  const input = container.querySelector<HTMLInputElement>(`#${reasonInputId}`)!
  fireEvent.change(input, { target: { value } })
  return input
}

afterEach(() => {
  cleanup()
  vi.useRealTimers()
  vi.restoreAllMocks()
})

describe('Part 1 — all 4 previously silent hold classes render explicit, honest, zero-PII cards', () => {
  it('renders correction_holds with count + basis, reason, harmed count, and optional mono ids', async () => {
    const correctionHolds: CorrectionHold[] = [
      {
        correction_event_id: CORR_1,
        notice_id: NOTICE_1,
        reason: 'last_inch_open',
        people: 3,
      },
      {
        correction_event_id: null,
        notice_id: null,
        reason: 'reopen_not_sealed',
        people: 0,
      },
    ]
    const { container } = await mountRead(clearHolds({
      correction_holds: correctionHolds,
    }))
    expect(container.querySelector('.esccalm')).toBeNull()
    expect(container.querySelector('.escrefused')).toBeNull()
    const cards = container.querySelectorAll('.card.esccard')
    expect(cards).toHaveLength(1)
    const card = cards[0]
    expect(card.querySelector('.escwhat')?.textContent).toBe('2 correction holds')
    const rows = card.querySelectorAll('.esc')
    expect(rows).toHaveLength(2)

    expect(rows[0].textContent).toContain('last_inch_open')
    expect(rows[0].textContent).toContain('3 harmed')
    const row0Mono = [...rows[0].querySelectorAll('.mono')].map((el) => el.textContent)
    expect(row0Mono).toContain(NOTICE_1)
    expect(row0Mono).toContain(CORR_1)

    expect(rows[1].textContent).toContain('reopen_not_sealed')
    expect(rows[1].textContent).toContain('0 harmed')
    expect(rows[1].textContent).not.toContain('null')
    expect(rows[1].textContent).not.toContain('undefined')
    expect(container.textContent).not.toContain('Nothing holds this card open')

    await expectWcag22AaClean(container)
  })

  it('uses singular heading for 1 correction hold', async () => {
    const { container } = await mountRead(clearHolds({
      correction_holds: [
        {
          correction_event_id: CORR_1,
          notice_id: null,
          reason: 'awaiting_confession',
          people: 1,
        },
      ],
    }))
    expect(container.querySelector('.escwhat')?.textContent).toBe('1 correction hold')
    expect(container.textContent).toContain('1 harmed')
  })

  it('renders rest_holds with count + basis, notice_id, state, and reason in mono', async () => {
    const restHolds: RestHold[] = [
      { notice_id: NOTICE_1, state: 'withdrawn', reason: 'recall_in_flight' },
      { notice_id: NOTICE_2, state: 'pending_approval', reason: 'draft_armed' },
    ]
    const { container } = await mountRead(clearHolds({
      rest_holds: restHolds,
    }))
    expect(container.querySelector('.esccalm')).toBeNull()
    expect(container.querySelector('.escrefused')).toBeNull()
    const cards = container.querySelectorAll('.card.esccard')
    expect(cards).toHaveLength(1)
    const card = cards[0]
    expect(card.querySelector('.escwhat')?.textContent).toBe('2 rest holds')
    const rows = card.querySelectorAll('.esc')
    expect(rows).toHaveLength(2)

    const row0Mono = [...rows[0].querySelectorAll('.mono')].map((el) => el.textContent)
    expect(row0Mono).toContain(NOTICE_1)
    expect(row0Mono).toContain('withdrawn')
    expect(row0Mono).toContain('recall_in_flight')

    const row1Mono = [...rows[1].querySelectorAll('.mono')].map((el) => el.textContent)
    expect(row1Mono).toContain(NOTICE_2)
    expect(row1Mono).toContain('pending_approval')
    expect(row1Mono).toContain('draft_armed')
    expect(container.textContent).not.toContain('Nothing holds this card open')

    await expectWcag22AaClean(container)
  })

  it('uses singular heading for 1 rest hold', async () => {
    const { container } = await mountRead(clearHolds({
      rest_holds: [{ notice_id: NOTICE_1, state: 'rejected', reason: 'recall_in_flight' }],
    }))
    expect(container.querySelector('.escwhat')?.textContent).toBe('1 rest hold')
  })

  it('renders ride_back with count + basis, ask_id, state, optional answer/why, and formatted UTC timestamps', async () => {
    const rideBack: RideBackHold[] = [
      {
        ask_id: ASK_1,
        state: 'approved',
        answer: null,
        why: 'quiet_hours',
        unsent_until: '2026-12-22T08:15:00.000Z',
        window_ends_at: null,
      },
      {
        ask_id: ASK_2,
        state: 'answered',
        answer: 'no',
        why: null,
        unsent_until: null,
        window_ends_at: '2026-12-24T14:30:00.000Z',
      },
    ]
    const { container } = await mountRead(clearHolds({
      ride_back: rideBack,
    }))
    expect(container.querySelector('.esccalm')).toBeNull()
    expect(container.querySelector('.escrefused')).toBeNull()
    const cards = container.querySelectorAll('.card.esccard')
    expect(cards).toHaveLength(1)
    const card = cards[0]
    expect(card.querySelector('.escwhat')?.textContent).toBe('2 ride-back holds')
    const rows = card.querySelectorAll('.esc')
    expect(rows).toHaveLength(2)

    const row0Mono = [...rows[0].querySelectorAll('.mono')].map((el) => el.textContent)
    expect(row0Mono).toContain(ASK_1)
    expect(row0Mono).toContain('approved')
    expect(row0Mono).toContain('quiet_hours')
    expect(row0Mono).toContain('2026-12-22 08:15 UTC')
    expect(rows[0].textContent).not.toContain('null')
    expect(rows[0].textContent).not.toContain('Invalid Date')

    const row1Mono = [...rows[1].querySelectorAll('.mono')].map((el) => el.textContent)
    expect(row1Mono).toContain(ASK_2)
    expect(row1Mono).toContain('answered')
    expect(row1Mono).toContain('no')
    expect(row1Mono).toContain('2026-12-24 14:30 UTC')
    expect(rows[1].textContent).not.toContain('null')
    expect(rows[1].textContent).not.toContain('undefined')
    expect(container.textContent).not.toContain('Nothing holds this card open')

    await expectWcag22AaClean(container)
  })

  it('uses singular heading for 1 ride-back hold with all nullable fields null', async () => {
    const { container } = await mountRead(clearHolds({
      ride_back: [
        {
          ask_id: ASK_1,
          state: 'sending',
          answer: null,
          why: null,
          unsent_until: null,
          window_ends_at: null,
        },
      ],
    }))
    expect(container.querySelector('.escwhat')?.textContent).toBe('1 ride-back hold')
    expect(container.textContent).toContain(ASK_1)
    expect(container.textContent).not.toContain('null')
    expect(container.textContent).not.toContain('unsent until')
    expect(container.textContent).not.toContain('window ends')
  })

  it('renders alarm_waiting === true as an explicit amber attention card (never calm, never alarm breakage)', async () => {
    const { container } = await mountRead(clearHolds({ alarm_waiting: true }))
    expect(container.querySelector('.esccalm')).toBeNull()
    expect(container.querySelector('.escrefused')).toBeNull()
    expect(container.querySelector('.breakage')).toBeNull()
    const cards = container.querySelectorAll('.card.esccard')
    expect(cards).toHaveLength(1)
    expect(cards[0].querySelector('.esc.high')).toBeTruthy()
    expect(cards[0].textContent).toMatch(/alarm/i)
    expect(cards[0].textContent).toMatch(/intake queue/i)
    expect(cards[0].textContent).toMatch(/blocks closure/i)
    expect(cards[0].textContent).not.toContain('emergency overlay · the hold is live')
    expect(container.textContent).not.toContain('Nothing holds this card open')

    await expectWcag22AaClean(container)
  })

  it('renders all 4 previously silent hold classes together and passes axe-core WCAG 2.2 AA', async () => {
    const { container } = await mountRead(clearHolds({
      correction_holds: [
        { correction_event_id: CORR_1, notice_id: NOTICE_1, reason: 'last_inch_open', people: 2 },
      ],
      rest_holds: [
        { notice_id: NOTICE_2, state: 'withdrawn', reason: 'recall_in_flight' },
      ],
      ride_back: [
        {
          ask_id: ASK_1,
          state: 'sent',
          answer: null,
          why: null,
          unsent_until: null,
          window_ends_at: '2026-12-24T14:30:00.000Z',
        },
      ],
      alarm_waiting: true,
    }))
    expect(container.querySelector('.esccalm')).toBeNull()
    expect(container.querySelector('.escrefused')).toBeNull()
    expect(container.querySelectorAll('.card.esccard')).toHaveLength(4)
    expect(container.textContent).toContain('1 correction hold')
    expect(container.textContent).toContain('1 rest hold')
    expect(container.textContent).toContain('1 ride-back hold')
    expect(container.textContent).toContain('alarm_waiting')

    await expectWcag22AaClean(container)
  })

  it.each([
    ['correction_hold missing people', { correction_holds: [{ correction_event_id: null, notice_id: null, reason: 'last_inch_open' }] }],
    ['correction_hold negative people', { correction_holds: [{ correction_event_id: null, notice_id: null, reason: 'last_inch_open', people: -1 }] }],
    ['correction_hold non-integer people', { correction_holds: [{ correction_event_id: null, notice_id: null, reason: 'last_inch_open', people: 1.5 }] }],
    ['correction_hold empty reason', { correction_holds: [{ correction_event_id: null, notice_id: null, reason: '   ', people: 1 }] }],
    ['correction_hold non-string notice_id', { correction_holds: [{ correction_event_id: null, notice_id: 42, reason: 'last_inch_open', people: 1 }] }],
    ['correction_hold null element', { correction_holds: [null] }],
    ['rest_hold missing state', { rest_holds: [{ notice_id: NOTICE_1, reason: 'recall_in_flight' }] }],
    ['rest_hold empty notice_id', { rest_holds: [{ notice_id: '', state: 'withdrawn', reason: 'recall_in_flight' }] }],
    ['rest_hold null element', { rest_holds: [null] }],
    ['ride_back non-array', { ride_back: { ask_id: ASK_1 } }],
    ['ride_back missing ask_id', { ride_back: [{ state: 'sent', answer: null, why: null, unsent_until: null, window_ends_at: null }] }],
    ['ride_back non-string answer', { ride_back: [{ ask_id: ASK_1, state: 'answered', answer: 123, why: null, unsent_until: null, window_ends_at: null }] }],
    ['ride_back invalid window_ends_at timestamp', { ride_back: [{ ask_id: ASK_1, state: 'sent', answer: null, why: null, unsent_until: null, window_ends_at: 'not-a-timestamp' }] }],
    ['ride_back invalid unsent_until timestamp', { ride_back: [{ ask_id: ASK_1, state: 'approved', answer: null, why: null, unsent_until: 'bad-ts', window_ends_at: null }] }],
    ['alarm_waiting string "true"', { alarm_waiting: 'true' }],
    ['alarm_waiting numeric 1', { alarm_waiting: 1 }],
    ['alarm_waiting null', { alarm_waiting: null }],
    // P0-3: top-level card_id and element-level validators for incumbent hold lists
    ['missing card_id', { card_id: undefined }],
    ['blank card_id', { card_id: '' }],
    ['card_id zero-width space only', { card_id: '\u200b' }],
    ['unserved null element', { unserved: [null] }],
    ['unserved negative audience_idx', { unserved: [{ audience_idx: -1, status: 'unserved' }] }],
    ['in_flight null element', { in_flight: [null] }],
    ['in_flight missing state', { in_flight: [{ notice_id: NOTICE_1, audience_idx: 0 }] }],
    ['open_tasks null element', { open_tasks: [null] }],
    ['open_tasks rollover opened_at', { open_tasks: [{ task_id: TASK_1, kind: 'waiting_card', opened_at: '2026-02-31T00:00:00Z' }] }],
    ['aggregate_cap_holds null element', { aggregate_cap_holds: [null] }],
    ['aggregate_cap_holds invalid held_at', { aggregate_cap_holds: [{ notice_id: NOTICE_1, audience_idx: 0, state: 'approved', held_at: 'bad 1', cap: 150, combined_count: 160, window_seconds: 86400 }] }],
    ['aggregate_cap_holds non-integer cap', { aggregate_cap_holds: [{ notice_id: NOTICE_1, audience_idx: 0, state: 'approved', held_at: null, cap: 1.5, combined_count: 160, window_seconds: 86400 }] }],
    // P1-2: invisible glyph strings and unsafe integer people counts
    ['correction_hold zero-width space reason', { correction_holds: [{ correction_event_id: null, notice_id: null, reason: '\u200b', people: 1 }] }],
    ['correction_hold braille blank reason', { correction_holds: [{ correction_event_id: null, notice_id: null, reason: '\u2800', people: 1 }] }],
    ['correction_hold unsafe integer people 1e25', { correction_holds: [{ correction_event_id: null, notice_id: null, reason: 'last_inch_open', people: 1e25 }] }],
    ['rest_hold zero-width space state', { rest_holds: [{ notice_id: NOTICE_1, state: '\u200b', reason: 'recall_in_flight' }] }],
    // P1-3: strict RFC-3339 timestamps with explicit timezone and calendar check
    ['ride_back numeric string timestamp "1"', { ride_back: [{ ask_id: ASK_1, state: 'sent', answer: null, why: null, unsent_until: null, window_ends_at: '1' }] }],
    ['ride_back loose Date.parse timestamp "bad 1"', { ride_back: [{ ask_id: ASK_1, state: 'sent', answer: null, why: null, unsent_until: 'bad 1', window_ends_at: null }] }],
    ['ride_back rollover calendar date 2026-02-31T00:00:00Z', { ride_back: [{ ask_id: ASK_1, state: 'sent', answer: null, why: null, unsent_until: null, window_ends_at: '2026-02-31T00:00:00Z' }] }],
    ['ride_back timezone-naive ISO timestamp', { ride_back: [{ ask_id: ASK_1, state: 'sent', answer: null, why: null, unsent_until: '2026-12-22T08:15:00', window_ends_at: null }] }],
    ['ride_back out-of-range timezone offset', { ride_back: [{ ask_id: ASK_1, state: 'sent', answer: null, why: null, unsent_until: '2026-12-22T08:15:00+25:00', window_ends_at: null }] }],
  ])('fails closed to amber admission on malformed payload: %s', async (_label, badPatch) => {
    const { container } = await mountRead(clearHolds(badPatch))
    const refused = container.querySelector('.escrefused[role="status"]')
    expect(refused).toBeTruthy()
    expect(refused?.textContent).toContain('the read answered with no record')
    expect(container.querySelector('.esccalm')).toBeNull()
    expect(container.querySelector('.card.esccard')).toBeNull()
  })
})

describe('Part 2 — issue 961 "Two separate presses" on ALL 5 hold-to-sign ceremonies in Holds.tsx', () => {
  const CEREMONIES: Array<{
    name: string
    reasonInputId: string
    expectedUrl: string
    confirmText: string
    reason: string
  }> = [
    {
      name: 'OverlayRow contact-attempted',
      reasonInputId: `hold-attempt-${CARD}`,
      expectedUrl: `/api/console/cards/${CARD}/contact-attempted`,
      confirmText: 'Confirm: record your attempt',
      reason: 'Called campus safety desk; logged callback attempt',
    },
    {
      name: 'OverlayRow handoff-confirmed',
      reasonInputId: `hold-overlay-${CARD}`,
      expectedUrl: `/api/console/cards/${CARD}/handoff-confirmed`,
      confirmText: 'Confirm: confirm the handoff',
      reason: 'Dispatcher confirmed caller reached emergency line',
    },
    {
      name: 'AudienceRow discharge',
      reasonInputId: `hold-aud-${CARD}-0`,
      expectedUrl: `/api/console/cards/${CARD}/audiences/0/discharge`,
      confirmText: 'Confirm: discharge the obligation',
      reason: 'Wing unoccupied during scheduled inspection',
    },
    {
      name: 'NoticeRow resolve',
      reasonInputId: `hold-notice-${NOTICE_1}`,
      expectedUrl: `/api/console/notices/${NOTICE_1}/resolve`,
      confirmText: 'Confirm: resolve the notice',
      reason: 'Facilities confirmed stairwell reopened',
    },
    {
      name: 'TaskRow stale-resolve',
      reasonInputId: `hold-task-${TASK_1}`,
      expectedUrl: `/api/console/stale/${TASK_1}/resolve`,
      confirmText: 'Confirm: answer the clock',
      reason: 'Spoke with hall coordinator; work order active',
    },
  ]

  it.each(CEREMONIES)(
    '$name: 1st Enter opens Confirm/Cancel without submitting, 2nd Enter on group commits nothing, Confirm submits exact route & reason',
    async ({ reasonInputId, expectedUrl, confirmText, reason }) => {
      const { container, posts } = await mountActs()
      const btn = holdButtonById(container, reasonInputId)
      expect(btn.disabled).toBe(true)

      // Disarmed trigger opens nothing
      fireEvent.keyDown(btn, { key: 'Enter' })
      fireEvent.click(btn)
      expect(container.querySelector('.confirmstep')).toBeNull()

      typeInReason(container, reasonInputId, reason)
      expect(btn.disabled).toBe(false)

      // Repeated Enter and modified Enter open nothing
      fireEvent.keyDown(btn, { key: 'Enter', repeat: true })
      for (const mod of [{ ctrlKey: true }, { altKey: true }, { metaKey: true }, { shiftKey: true }]) {
        fireEvent.keyDown(btn, { key: 'Enter', ...mod })
      }
      expect(container.querySelector('.confirmstep')).toBeNull()

      // 1st Enter opens .confirmstep and focuses the group itself (never Confirm)
      fireEvent.keyDown(btn, { key: 'Enter' })
      const step = btn.closest('.actrow')!.querySelector<HTMLElement>('.confirmstep')
      expect(step).toBeTruthy()
      expect(step?.getAttribute('role')).toBe('group')
      expect(document.activeElement).toBe(step)
      expect(posts).toEqual([])

      // Pressing Enter again on the group commits nothing
      fireEvent.keyDown(step!, { key: 'Enter' })
      expect(posts).toEqual([])

      // Clicking Confirm submits exact POST route and verbatim reason (no actor handle)
      const confirmBtn = within(step!).getByRole('button', { name: new RegExp(confirmText) })
      fireEvent.click(confirmBtn)
      await waitFor(() => expect(posts).toHaveLength(1))
      expect(posts[0]).toEqual({ url: expectedUrl, body: { reason } })
      expect(JSON.stringify(posts[0].body)).not.toContain(SEAT.handle)
    },
  )

  it('short click opens .confirmstep without committing until Confirm is clicked', async () => {
    const { container, posts } = await mountActs()
    const inputId = `hold-aud-${CARD}-0`
    typeInReason(container, inputId, 'Short-click accessible verification')
    const btn = holdButtonById(container, inputId)

    fireEvent.click(btn)
    const step = btn.closest('.actrow')!.querySelector<HTMLElement>('.confirmstep')
    expect(step).toBeTruthy()
    expect(posts).toEqual([])

    fireEvent.click(within(step!).getByRole('button', { name: /Confirm: discharge the obligation/ }))
    await waitFor(() => expect(posts).toHaveLength(1))
    expect(posts[0]).toEqual({
      url: `/api/console/cards/${CARD}/audiences/0/discharge`,
      body: { reason: 'Short-click accessible verification' },
    })
  })

  it('handles Escape, Cancel, blur, draft edit, !ready, popstate, pagehide, cardId change, and sign-out cleanly', async () => {
    const posts: RecordedPost[] = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (init?.method === 'POST') {
        posts.push({ url, body: init.body ? JSON.parse(String(init.body)) : null })
        return jsonResponse({})
      }
      if (url.endsWith(`/cards/${CARD_2}/holds`)) {
        return jsonResponse(clearHolds({ card_id: CARD_2 }))
      }
      return jsonResponse(allFiveActsHolds())
    })

    function Host({ cardId, seat }: { cardId: string; seat: Seat | null }) {
      const store = useSeatMemory(seat ? seat.handle : 'signed-out')
      return (
        <Drafts.Provider value={store}>
          <main className="console">
            <Holds cardId={cardId} seat={seat} />
          </main>
        </Drafts.Provider>
      )
    }

    const view = render(
      <SeatMemoryScope>
        <Host cardId={CARD} seat={SEAT} />
      </SeatMemoryScope>,
    )
    const { container } = view
    await waitFor(() => expect(container.querySelector(`#hold-notice-${NOTICE_1}`)).toBeTruthy())

    const inputId = `hold-notice-${NOTICE_1}`
    const input = typeInReason(container, inputId, 'Confirmed restored')
    const btn = holdButtonById(container, inputId)

    // 1. Escape closes and restores focus to trigger
    fireEvent.keyDown(btn, { key: 'Enter' })
    const step1 = btn.closest('.actrow')!.querySelector<HTMLElement>('.confirmstep')!
    expect(document.activeElement).toBe(step1)
    fireEvent.keyDown(step1, { key: 'Escape' })
    expect(btn.closest('.actrow')!.querySelector('.confirmstep')).toBeNull()
    expect(document.activeElement).toBe(btn)

    // 2. Cancel closes and restores focus to trigger
    fireEvent.click(btn)
    const step2 = btn.closest('.actrow')!.querySelector<HTMLElement>('.confirmstep')!
    fireEvent.click(within(step2).getByRole('button', { name: 'Cancel' }))
    expect(btn.closest('.actrow')!.querySelector('.confirmstep')).toBeNull()
    expect(document.activeElement).toBe(btn)

    // 3. Blur leaving step closes WITHOUT moving focus back to trigger
    fireEvent.click(btn)
    const step3 = btn.closest('.actrow')!.querySelector<HTMLElement>('.confirmstep')!
    input.focus()
    fireEvent.blur(step3, { relatedTarget: input })
    expect(btn.closest('.actrow')!.querySelector('.confirmstep')).toBeNull()
    expect(document.activeElement).toBe(input)
    expect(document.activeElement).not.toBe(btn)

    // 4. Editing reason (valid draftKey change) cancels pending confirm
    fireEvent.click(btn)
    expect(btn.closest('.actrow')!.querySelector('.confirmstep')).toBeTruthy()
    fireEvent.change(input, { target: { value: 'Confirmed restored with updated log' } })
    expect(btn.closest('.actrow')!.querySelector('.confirmstep')).toBeNull()

    // 5. Clearing reason to ZWSP (!ready) cancels pending confirm
    fireEvent.click(btn)
    expect(btn.closest('.actrow')!.querySelector('.confirmstep')).toBeTruthy()
    fireEvent.change(input, { target: { value: '\u200b' } })
    expect(btn.closest('.actrow')!.querySelector('.confirmstep')).toBeNull()
    expect(btn.disabled).toBe(true)

    // Restore valid reason
    fireEvent.change(input, { target: { value: 'Confirmed restored again' } })

    // 6. popstate (Back) closes pending confirm
    fireEvent.click(btn)
    expect(btn.closest('.actrow')!.querySelector('.confirmstep')).toBeTruthy()
    act(() => { window.dispatchEvent(new PopStateEvent('popstate')) })
    expect(btn.closest('.actrow')!.querySelector('.confirmstep')).toBeNull()

    // 7. pagehide closes pending confirm
    fireEvent.click(btn)
    expect(btn.closest('.actrow')!.querySelector('.confirmstep')).toBeTruthy()
    act(() => { window.dispatchEvent(new Event('pagehide')) })
    expect(btn.closest('.actrow')!.querySelector('.confirmstep')).toBeNull()

    // 8. Sign-out (seat -> null) tears down pending confirm cleanly
    fireEvent.click(btn)
    expect(btn.closest('.actrow')!.querySelector('.confirmstep')).toBeTruthy()
    view.rerender(
      <SeatMemoryScope>
        <Host cardId={CARD} seat={null} />
      </SeatMemoryScope>,
    )
    expect(container.querySelector('.confirmstep')).toBeNull()
    expect(container.querySelector('.unsigned')).toBeTruthy()

    // Sign back in and verify cardId change tears down pending confirm cleanly
    view.rerender(
      <SeatMemoryScope>
        <Host cardId={CARD} seat={SEAT} />
      </SeatMemoryScope>,
    )
    await waitFor(() => expect(container.querySelector(`#${inputId}`)).toBeTruthy())
    typeInReason(container, inputId, 'Confirmed restored before card switch')
    fireEvent.click(holdButtonById(container, inputId))
    expect(container.querySelector('.confirmstep')).toBeTruthy()

    view.rerender(
      <SeatMemoryScope>
        <Host cardId={CARD_2} seat={SEAT} />
      </SeatMemoryScope>,
    )
    await waitFor(() => expect(container.querySelector('.esccalm')).toBeTruthy())
    expect(container.querySelector('.confirmstep')).toBeNull()
    expect(posts).toEqual([])
  })

  it('shares one useInFlight single-flight guard across hold & confirm paths and recovers focus on 409 refusal', async () => {
    const pending = deferred<Response>()
    const { container, posts } = await mountActs(allFiveActsHolds(), () => pending.promise)
    const inputId = `hold-task-${TASK_1}`
    const input = typeInReason(container, inputId, 'Checked hall log')
    const btn = holdButtonById(container, inputId)

    fireEvent.keyDown(btn, { key: 'Enter' })
    const step = btn.closest('.actrow')!.querySelector<HTMLElement>('.confirmstep')!
    const confirmBtn = within(step).getByRole('button', { name: /Confirm: answer the clock/ }) as HTMLButtonElement
    const cancelBtn = within(step).getByRole('button', { name: 'Cancel' }) as HTMLButtonElement

    confirmBtn.focus()
    fireEvent.click(confirmBtn)
    await waitFor(() => expect(posts).toHaveLength(1))

    // Every control for this act is disarmed while in flight
    expect(btn.disabled).toBe(true)
    expect(confirmBtn.disabled).toBe(true)
    expect(cancelBtn.disabled).toBe(true)
    expect(input.disabled).toBe(true)

    // Mid-flight Escape does NOT dismiss .confirmstep; duplicate clicks / holds send nothing
    fireEvent.keyDown(step, { key: 'Escape' })
    expect(btn.closest('.actrow')!.querySelector('.confirmstep')).toBeTruthy()
    fireEvent.click(confirmBtn)
    fireEvent.click(cancelBtn)
    fireEvent.pointerDown(btn, { button: 0, pointerId: 1 })
    fireEvent.keyDown(btn, { key: ' ' })
    expect(posts).toHaveLength(1)

    // HTTP 409 refusal clears .confirmstep immediately, shows refusal, and restores focus to trigger
    await act(async () => {
      pending.resolve(jsonResponse({ detail: 'task already resolved by colleague' }, 409))
      await flushMicrotasks()
    })
    await waitFor(() => {
      expect(btn.closest('.actrow')!.querySelector('.confirmstep')).toBeNull()
      expect(btn.getAttribute('data-hold-state')).toBe('refused')
      expect(btn.getAttribute('data-refusal-status')).toBe('409')
      expect(btn.closest('.escact')!.querySelector('.refused[role="status"]')?.textContent)
        .toBe('task already resolved by colleague')
    })
    expect(document.activeElement).toBe(btn)
    expect(posts).toHaveLength(1)
  })

  it('does not hijack focus on 409 refusal if operator already moved focus outside .confirmstep', async () => {
    const pending = deferred<Response>()
    const { container } = await mountActs(allFiveActsHolds(), () => pending.promise)
    const inputId = `hold-task-${TASK_1}`
    const otherInput = container.querySelector<HTMLInputElement>(`#hold-task-${TASK_2}`)!
    typeInReason(container, inputId, 'Checked hall log')
    const btn = holdButtonById(container, inputId)

    fireEvent.click(btn)
    const step = btn.closest('.actrow')!.querySelector<HTMLElement>('.confirmstep')!
    const confirmBtn = within(step).getByRole('button', { name: /Confirm: answer the clock/ })
    fireEvent.click(confirmBtn)

    // Operator moves focus to another row's input while request is pending
    otherInput.focus()
    expect(document.activeElement).toBe(otherInput)

    await act(async () => {
      pending.resolve(jsonResponse({ detail: 'task already resolved' }, 409))
      await flushMicrotasks()
    })
    await waitFor(() => expect(btn.closest('.actrow')!.querySelector('.confirmstep')).toBeNull())
    expect(document.activeElement).toBe(otherInput)
  })

  it('keeps hold-to-sign + action-safety invariants intact with issue 961: completed hold, >4px shift, Enter mid-hold, idle contextmenu', async () => {
    const pending422 = deferred<Response>()
    const { container, posts } = await mountActs(allFiveActsHolds(), () => pending422.promise)
    const inputId = `hold-aud-${CARD}-0`
    typeInReason(container, inputId, 'Verified empty corridor')
    const btn = holdButtonById(container, inputId)

    let rect = makeRect(100, 200)
    vi.spyOn(btn, 'getBoundingClientRect').mockImplementation(() => rect)

    vi.useFakeTimers()

    // 1. Enter pressed mid-hold cancels the hold timer synchronously so HOLD_MS never races to fire POST
    fireEvent.pointerDown(btn, { button: 0, pointerId: 1 })
    act(() => { vi.advanceTimersByTime(HOLD_MS - 1) })
    fireEvent.keyDown(btn, { key: 'Enter' })
    const step = btn.closest('.actrow')!.querySelector<HTMLElement>('.confirmstep')
    expect(step).toBeTruthy()
    await act(async () => { vi.advanceTimersByTime(50); await flushMicrotasks() })
    expect(posts).toEqual([])
    fireEvent.keyDown(step!, { key: 'Escape' })
    expect(btn.closest('.actrow')!.querySelector('.confirmstep')).toBeNull()

    // 2. Stationary touch shifted > 4px cancels with drain AND swallows synthetic click (no accidental .confirmstep)
    act(() => { vi.advanceTimersByTime(DRAIN_MS + 50) })
    rect = makeRect(100, 200)
    fireEvent.pointerDown(btn, { button: 0, pointerId: 2 })
    rect = makeRect(100, 208)
    fireEvent.pointerMove(btn, { pointerId: 2 })
    fireEvent.click(btn)
    expect(btn.getAttribute('data-hold-state')).toBe('draining')
    expect(btn.closest('.actrow')!.querySelector('.confirmstep')).toBeNull()
    act(() => { vi.advanceTimersByTime(DRAIN_MS + 50) })
    expect(btn.getAttribute('data-hold-state')).toBe('idle')

    // 3. Idle contextMenu does not swallow the next deliberate click
    fireEvent.contextMenu(btn)
    fireEvent.click(btn)
    const stepAfterCtx = btn.closest('.actrow')!.querySelector<HTMLElement>('.confirmstep')
    expect(stepAfterCtx).toBeTruthy()
    fireEvent.keyDown(stepAfterCtx!, { key: 'Escape' })

    // 4. Completed 900ms pointer-hold with fast 422 refusal while held does NOT pop open .confirmstep on trailing release+click
    rect = makeRect(100, 200)
    fireEvent.pointerDown(btn, { button: 0, pointerId: 3 })
    await act(async () => { vi.advanceTimersByTime(HOLD_MS); await flushMicrotasks() })
    expect(posts).toHaveLength(1)
    await act(async () => {
      pending422.resolve(jsonResponse({ detail: [{ loc: ['body', 'reason'], msg: 'invalid' }] }, 422))
      await flushMicrotasks()
    })
    expect(btn.getAttribute('data-hold-state')).toBe('refused')
    fireEvent.pointerUp(btn, { button: 0, pointerId: 3 })
    fireEvent.click(btn)
    expect(btn.closest('.actrow')!.querySelector('.confirmstep')).toBeNull()

    // Next deliberate click opens .confirmstep cleanly
    fireEvent.click(btn)
    expect(btn.closest('.actrow')!.querySelector('.confirmstep')).toBeTruthy()
  })

  it('gives distinct row-scoped accessible names across multiple rows with zero duplicate IDs and passes axe-core WCAG 2.2 AA', async () => {
    const { container } = await mountActs(allFiveActsHolds())

    const allInputIds = [
      `hold-attempt-${CARD}`,
      `hold-overlay-${CARD}`,
      `hold-aud-${CARD}-0`,
      `hold-aud-${CARD}-1`,
      `hold-notice-${NOTICE_1}`,
      `hold-notice-${NOTICE_2}`,
      `hold-task-${TASK_1}`,
      `hold-task-${TASK_2}`,
    ]

    for (const id of allInputIds) {
      typeInReason(container, id, 'Fictional verified reason')
    }

    // Check row-scoped accessible names on each sibling pair
    const audienceNames: string[] = []
    for (const idx of [0, 1]) {
      const btn = holdButtonById(container, `hold-aud-${CARD}-${idx}`)
      fireEvent.keyDown(btn, { key: 'Enter' })
      const step = btn.closest('.actrow')!.querySelector<HTMLElement>('.confirmstep')!
      const confirmBtn = within(step).getByRole('button', { name: /Confirm: discharge the obligation/ })
      audienceNames.push(confirmBtn.getAttribute('aria-labelledby') ? screen.getByRole('button', { name: new RegExp(`audience ${idx}.*Confirm: discharge the obligation`) }).id : '')
      expect(screen.getByRole('group', { name: new RegExp(`audience ${idx}.*Confirm: discharge the obligation`) })).toBe(step)
      expect(repeatedIds(container)).toEqual([])
      fireEvent.keyDown(step, { key: 'Escape' })
    }
    expect(new Set(audienceNames).size).toBe(2)

    const noticeConfirmIds: string[] = []
    for (const nid of [NOTICE_1, NOTICE_2]) {
      const btn = holdButtonById(container, `hold-notice-${nid}`)
      fireEvent.keyDown(btn, { key: 'Enter' })
      const step = btn.closest('.actrow')!.querySelector<HTMLElement>('.confirmstep')!
      const confirmBtn = screen.getByRole('button', { name: new RegExp(`${nid}.*Confirm: resolve the notice`) })
      expect(screen.getByRole('group', { name: new RegExp(`${nid}.*Confirm: resolve the notice`) })).toBe(step)
      noticeConfirmIds.push(confirmBtn.id)
      expect(repeatedIds(container)).toEqual([])
      fireEvent.keyDown(step, { key: 'Escape' })
    }
    expect(new Set(noticeConfirmIds).size).toBe(2)

    const taskConfirmIds: string[] = []
    for (const tid of [TASK_1, TASK_2]) {
      const btn = holdButtonById(container, `hold-task-${tid}`)
      fireEvent.keyDown(btn, { key: 'Enter' })
      const step = btn.closest('.actrow')!.querySelector<HTMLElement>('.confirmstep')!
      const confirmBtn = screen.getByRole('button', { name: new RegExp(`${tid}.*Confirm: answer the clock`) })
      expect(screen.getByRole('group', { name: new RegExp(`${tid}.*Confirm: answer the clock`) })).toBe(step)
      taskConfirmIds.push(confirmBtn.id)
      expect(repeatedIds(container)).toEqual([])
      fireEvent.keyDown(step, { key: 'Escape' })
    }
    expect(new Set(taskConfirmIds).size).toBe(2)

    // Leave one overlay confirmstep AND one row confirmstep open and run axe-core WCAG 2.2 AA
    fireEvent.keyDown(holdButtonById(container, `hold-attempt-${CARD}`), { key: 'Enter' })
    expect(screen.getByRole('group', { name: 'Confirm: record your attempt' })).toBeTruthy()
    expect(repeatedIds(container)).toEqual([])
    await expectWcag22AaClean(container)

    fireEvent.keyDown(holdButtonById(container, `hold-aud-${CARD}-0`), { key: 'Enter' })
    expect(screen.getByRole('group', { name: /audience 0.*Confirm: discharge the obligation/ })).toBeTruthy()
    expect(repeatedIds(container)).toEqual([])
    await expectWcag22AaClean(container)
  })

  it('P1-1: prevents default on repeated Space keydown while holding', async () => {
    const { container, posts } = await mountActs()
    const inputId = `hold-task-${TASK_1}`
    typeInReason(container, inputId, 'Escalation owner acknowledged')
    const btn = holdButtonById(container, inputId)

    vi.useFakeTimers()
    try {
      const first = new KeyboardEvent('keydown', { key: ' ', bubbles: true, cancelable: true, repeat: false })
      act(() => { btn.dispatchEvent(first) })
      expect(first.defaultPrevented).toBe(true)
      expect(btn.getAttribute('data-hold-state')).toBe('holding')

      const repeatEv = new KeyboardEvent('keydown', { key: ' ', bubbles: true, cancelable: true, repeat: true })
      act(() => { btn.dispatchEvent(repeatEv) })
      expect(repeatEv.defaultPrevented).toBe(true)
      expect(btn.getAttribute('data-hold-state')).toBe('holding')
      expect(posts).toHaveLength(0)

      fireEvent.keyUp(btn, { key: ' ' })
    } finally {
      vi.useRealTimers()
    }
  })

  it('P1-4: pointerDown -> pointerLeave -> pointerUp -> click suppresses trailing click and never opens confirmstep', async () => {
    const { container, posts } = await mountActs()
    const inputId = `hold-notice-${NOTICE_1}`
    typeInReason(container, inputId, 'Resolved via campus alert board')
    const btn = holdButtonById(container, inputId)

    fireEvent.pointerDown(btn, { button: 0, pointerId: 11 })
    expect(btn.getAttribute('data-hold-state')).toBe('holding')

    fireEvent.pointerLeave(btn, { pointerId: 11 })
    expect(btn.getAttribute('data-hold-state')).toBe('draining')

    fireEvent.pointerUp(btn, { pointerId: 11 })
    fireEvent.click(btn)

    expect(btn.closest('.actrow')!.querySelector('.confirmstep')).toBeNull()
    expect(posts).toHaveLength(0)
  })

  it('P1-5: direct seatA -> seatB switch closes open confirmstep and cancels active hold timer even when reason text stays identical', async () => {
    const SEAT_B: Seat = { handle: 'provost-chen', display_name: 'Provost Chen' }
    const posts: RecordedPost[] = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (init?.method === 'POST') {
        const parsed = init.body ? JSON.parse(String(init.body)) : null
        posts.push({ url, body: parsed })
        return jsonResponse({})
      }
      return jsonResponse(allFiveActsHolds())
    })
    const { container, rerender } = render(
      <SeatMemoryScope>
        <main className="console"><Holds cardId={CARD} seat={SEAT} /></main>
      </SeatMemoryScope>,
    )
    await waitFor(() => expect(container.querySelector('.card.esccard')).toBeTruthy())

    const inputId = `hold-aud-${CARD}-0`
    typeInReason(container, inputId, 'Building confirmed empty')
    const btn = holdButtonById(container, inputId)

    // Case A: open confirmstep under seatA, then switch directly to seatB
    fireEvent.keyDown(btn, { key: 'Enter' })
    expect(btn.closest('.actrow')!.querySelector('.confirmstep')).toBeTruthy()

    rerender(
      <SeatMemoryScope>
        <main className="console"><Holds cardId={CARD} seat={SEAT_B} /></main>
      </SeatMemoryScope>,
    )
    expect(btn.closest('.actrow')!.querySelector('.confirmstep')).toBeNull()

    // Case B: start hold timer under seatB, then switch directly back to seatA before HOLD_MS
    vi.useFakeTimers()
    try {
      fireEvent.pointerDown(btn, { button: 0, pointerId: 12 })
      expect(btn.getAttribute('data-hold-state')).toBe('holding')

      rerender(
        <SeatMemoryScope>
          <main className="console"><Holds cardId={CARD} seat={SEAT} /></main>
        </SeatMemoryScope>,
      )
      await act(async () => {
        vi.advanceTimersByTime(HOLD_MS + 100)
        await flushMicrotasks()
      })
      expect(posts).toHaveLength(0)
    } finally {
      vi.useRealTimers()
    }
  })

  it('P2-1: duplicate ask_id entries in ride_back render without React duplicate-key errors', async () => {
    const errSpy = vi.spyOn(console, 'error').mockImplementation(() => {})
    const duplicateRideBack: RideBackHold[] = [
      { ask_id: ASK_1, state: 'sent', answer: null, why: null, unsent_until: null, window_ends_at: null },
      { ask_id: ASK_1, state: 'answered', answer: 'no', why: 'still_open', unsent_until: null, window_ends_at: null },
    ]
    const { container } = await mountRead(clearHolds({ ride_back: duplicateRideBack }))
    expect(container.querySelectorAll('.card.esccard .esc')).toHaveLength(2)
    const keyErrors = errSpy.mock.calls.filter((args) =>
      args.some((a) => typeof a === 'string' && a.includes('same key')),
    )
    expect(keyErrors).toEqual([])
  })
})
