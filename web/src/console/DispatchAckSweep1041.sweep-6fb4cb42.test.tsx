/** Single-model panel/UI sweep for journey 1041 on verified main 6fb4cb42
 *  across both operator desks (`Dispatch.tsx` and `Escalations.tsx`) inside
 *  `ConsoleShell.tsx`.
 *
 *  Realistic fictional queue (`example.edu`, dialable `201-555-01xx`) carrying:
 *    - high-need follow-up held by Seat A (`TASK_HIGH`) + provider-accepted
 *      unanswered page (`PAGE_HIGH`) in Dispatch;
 *    - primary ordinary follow-up held by Seat A (`TASK_ORD_A1`, opened after
 *      provider-accepted undelivered notice timed out, with original `ack_due`
 *      22m ahead) + open card assignment on the same card (`ASSIGN_A1`);
 *    - neighboring ordinary follow-up held by Seat A (`TASK_ORD_A2`,
 *      `dispatch_expired`, original `ack_due` already 7m overdue);
 *    - neighboring ordinary follow-up held by Seat B (`TASK_ORD_B1`,
 *      original `ack_due` 40m ahead) + Seat B card assignment (`ASSIGN_B1`).
 *
 *  Controls (C1-C4) PASS on 6fb4cb42.
 *  Product gap witnesses (PG-1, PG-2) and functional failure witnesses
 *  (FF-1..FF-4) FAIL where journey 1041 personal acknowledgement or two-desk
 *  invariants are unmet.
 */
import { act, cleanup, fireEvent, render, waitFor, within } from '@testing-library/react'
import axe from 'axe-core'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'

import { ConsoleShell } from './ConsoleShell'
import { Dispatch, followUpState } from './Dispatch'
import type {
  DispatchAssignment,
  DispatchFollowUp,
  DispatchPage,
  OpenDispatch,
  Seat,
} from './Dispatch'
import { Escalations } from './Escalations'
import type { Escalation, OpenEscalations } from './Escalations'
import { SeatMemoryScope } from './session'

const NOW = new Date('2026-12-29T14:00:00.000Z')
const ago = (minutes: number) => new Date(NOW.getTime() - minutes * 60_000).toISOString()
const ahead = (minutes: number) => new Date(NOW.getTime() + minutes * 60_000).toISOString()

const TENANT_ID = '00000000-0000-4000-8000-000000001001'
const SEAT_A_WHOAMI = {
  operator_id: '00000000-0000-4000-8000-0000000010a1',
  handle: 'seat-a-rivera',
  display_name: 'Dean Rivera',
  tenant_id: TENANT_ID,
  seat: 'Meridian Ridge University (synthetic) · Dean Rivera',
}
const SEAT_A: Seat = {
  handle: SEAT_A_WHOAMI.handle,
  display_name: SEAT_A_WHOAMI.display_name,
}
const SEAT_B_HANDLE = 'seat-b-okafor'

const CARD_HIGH = 'eeeeeeee-0000-4000-8000-000000001041'
const CARD_ORD_A1 = 'eeeeeeee-0000-4000-8000-000000001042'
const CARD_ORD_A2 = 'eeeeeeee-0000-4000-8000-000000001043'
const CARD_ORD_B1 = 'eeeeeeee-0000-4000-8000-000000001044'

const NOTICE_HIGH = 'ffffffff-0000-4000-8000-000000001041'
const NOTICE_ORD_A1 = 'ffffffff-0000-4000-8000-000000001042'
const NOTICE_ORD_A2 = 'ffffffff-0000-4000-8000-000000001043'
const NOTICE_ORD_B1 = 'ffffffff-0000-4000-8000-000000001044'

const TASK_HIGH = 'aaaaaaaa-0000-4000-8000-000000001041'
const TASK_ORD_A1 = 'aaaaaaaa-0000-4000-8000-000000001042'
const TASK_ORD_A2 = 'aaaaaaaa-0000-4000-8000-000000001043'
const TASK_ORD_B1 = 'aaaaaaaa-0000-4000-8000-000000001044'

const HOLDING_HIGH = 'bbbbbbbb-0000-4000-8000-000000001041'
const HOLDING_ORD_A1 = 'bbbbbbbb-0000-4000-8000-000000001042'
const HOLDING_ORD_A2 = 'bbbbbbbb-0000-4000-8000-000000001043'
const HOLDING_ORD_B1 = 'bbbbbbbb-0000-4000-8000-000000001044'

const PAGE_HIGH = 'cccccccc-0000-4000-8000-000000001041'
const ASSIGN_A1 = 'dddddddd-0000-4000-8000-000000001042'
const ASSIGN_B1 = 'dddddddd-0000-4000-8000-000000001044'

const WCAG_22_AA_TAGS = ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa']

function json(body: unknown, status = 200): Response {
  return new Response(JSON.stringify(body), {
    status,
    headers: { 'Content-Type': 'application/json' },
  })
}

type QueueFixture = {
  pages: DispatchPage[]
  assignments: DispatchAssignment[]
  follow_ups: DispatchFollowUp[]
  escalations: Escalation[]
}

function makeQueueFixture(): QueueFixture {
  return {
    pages: [
      {
        page_id: PAGE_HIGH,
        subject_kind: 'restore_reach_high_need',
        subject_id: TASK_HIGH,
        card_id: CARD_HIGH,
        contact_ref: SEAT_A.handle,
        channel: 'seam',
        sent_at: ago(45),
        ack_deadline: ahead(15),
        stale_sealed_at: null,
        manual_required_at: null,
        attempts: [
          {
            slot: 'primary',
            try_no: 1,
            state: 'accepted',
            seat_ref: SEAT_A.handle,
            created_at: ago(44),
            observed_at: ago(43),
          },
        ],
      },
    ],
    assignments: [
      {
        assignment_id: ASSIGN_A1,
        card_id: CARD_ORD_A1,
        assignee_ref: SEAT_A.handle,
        assigned_at: ago(35),
        ack_deadline: ahead(25),
      },
      {
        assignment_id: ASSIGN_B1,
        card_id: CARD_ORD_B1,
        assignee_ref: SEAT_B_HANDLE,
        assigned_at: ago(18),
        ack_deadline: ahead(12),
      },
    ],
    follow_ups: [
      {
        task_id: TASK_HIGH,
        notice_id: NOTICE_HIGH,
        card_id: CARD_HIGH,
        holding_id: HOLDING_HIGH,
        held_by: SEAT_A.handle,
        held_since: ago(45),
        ack_due: ahead(10),
      },
      {
        task_id: TASK_ORD_A1,
        notice_id: NOTICE_ORD_A1,
        card_id: CARD_ORD_A1,
        holding_id: HOLDING_ORD_A1,
        held_by: SEAT_A.handle,
        held_since: ago(38),
        ack_due: ahead(22),
      },
      {
        task_id: TASK_ORD_A2,
        notice_id: NOTICE_ORD_A2,
        card_id: CARD_ORD_A2,
        holding_id: HOLDING_ORD_A2,
        held_by: SEAT_A.handle,
        held_since: ago(32),
        ack_due: ago(7),
      },
      {
        task_id: TASK_ORD_B1,
        notice_id: NOTICE_ORD_B1,
        card_id: CARD_ORD_B1,
        holding_id: HOLDING_ORD_B1,
        held_by: SEAT_B_HANDLE,
        held_since: ago(20),
        ack_due: ahead(40),
      },
    ],
    escalations: [
      {
        task_id: TASK_HIGH,
        member_ref: 'member-chen-high-1041',
        notice_id: NOTICE_HIGH,
        reason: 'unreached_timeout',
        high_need: true,
        opened_at: ago(50),
        notice_owner_ref: 'duty-safety@example.edu',
        notice_urgency: 'critical',
        notice_harm_correction: false,
        notice_state: 'notice_active',
        holding_id: HOLDING_HIGH,
        held_by: SEAT_A.handle,
        holder_basis: 'on_call_contact',
        held_since: ago(45),
        ack_due: ahead(10),
      },
      {
        task_id: TASK_ORD_A1,
        member_ref: 'member-alvarez-ord-a1',
        notice_id: NOTICE_ORD_A1,
        reason: 'unreached_timeout',
        high_need: false,
        opened_at: ago(40),
        notice_owner_ref: 'duty-housing@example.edu',
        notice_urgency: 'elevated',
        notice_harm_correction: false,
        notice_state: 'notice_active',
        holding_id: HOLDING_ORD_A1,
        held_by: SEAT_A.handle,
        holder_basis: 'card_assignee',
        held_since: ago(38),
        ack_due: ahead(22),
      },
      {
        task_id: TASK_ORD_A2,
        member_ref: 'member-brooks-ord-a2',
        notice_id: NOTICE_ORD_A2,
        reason: 'dispatch_expired',
        high_need: false,
        opened_at: ago(35),
        notice_owner_ref: 'duty-housing@example.edu',
        notice_urgency: 'routine',
        notice_harm_correction: false,
        notice_state: 'dispatch_expired',
        holding_id: HOLDING_ORD_A2,
        held_by: SEAT_A.handle,
        holder_basis: 'on_call_contact',
        held_since: ago(32),
        ack_due: ago(7),
      },
      {
        task_id: TASK_ORD_B1,
        member_ref: 'member-patel-ord-b1',
        notice_id: NOTICE_ORD_B1,
        reason: 'unreached_timeout',
        high_need: false,
        opened_at: ago(25),
        notice_owner_ref: 'duty-facilities@example.edu',
        notice_urgency: 'routine',
        notice_harm_correction: false,
        notice_state: 'notice_active',
        holding_id: HOLDING_ORD_B1,
        held_by: SEAT_B_HANDLE,
        holder_basis: 'notice_owner',
        held_since: ago(20),
        ack_due: ahead(40),
      },
    ],
  }
}

function wireShellServer(
  state: QueueFixture,
  opts: { holdDispatchGetAfterPost?: boolean } = {},
) {
  const gets: string[] = []
  const posts: Array<{ url: string; body: unknown }> = []
  let heldDispatchResolve: ((r: Response) => void) | null = null

  vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
    const url = typeof input === 'string'
      ? input
      : input instanceof URL
        ? input.href
        : input.url
    const method = (init?.method ?? 'GET').toUpperCase()

    if (method === 'POST') {
      const parsed = init?.body ? JSON.parse(String(init.body)) : null
      posts.push({ url, body: parsed })

      const pageMatch = url.match(/\/api\/console\/pages\/([^/]+)\/acknowledge$/)
      if (pageMatch) {
        const pid = pageMatch[1]
        state.pages = state.pages.filter((p) => p.page_id !== pid)
        return json({ page_id: pid, acknowledged_by: SEAT_A.handle })
      }
      const assignMatch = url.match(/\/api\/console\/assignments\/([^/]+)\/acknowledge$/)
      if (assignMatch) {
        const aid = assignMatch[1]
        state.assignments = state.assignments.filter((a) => a.assignment_id !== aid)
        return json({ assignment_id: aid, state: 'assignee_acknowledged' })
      }
      const resolveMatch = url.match(/\/api\/console\/escalations\/([^/]+)\/resolve$/)
      if (resolveMatch) {
        const tid = resolveMatch[1]
        state.escalations = state.escalations.filter((e) => e.task_id !== tid)
        state.follow_ups = state.follow_ups.filter((f) => f.task_id !== tid)
        return json({ task_id: tid, resolved_by: SEAT_A.handle })
      }
      return json({ detail: `unexpected POST ${url}` }, 404)
    }

    gets.push(url)
    if (url.includes('/api/console/session/whoami')) return json(SEAT_A_WHOAMI)
    if (url.includes('/api/console/escalations')) {
      return json({ escalations: structuredClone(state.escalations) } satisfies OpenEscalations)
    }
    if (url.includes('/api/console/dispatch')) {
      const payload: OpenDispatch = {
        pages: structuredClone(state.pages),
        assignments: structuredClone(state.assignments),
        follow_ups: structuredClone(state.follow_ups),
      }
      if (opts.holdDispatchGetAfterPost && posts.length > 0) {
        return new Promise<Response>((resolve) => {
          heldDispatchResolve = resolve
        })
      }
      return json(payload)
    }
    if (url.includes('/api/console/quarantine')) return json({ quarantined: [] })
    if (url.includes('/api/console/queue')) {
      return json({
        rows: [],
        total: 0,
        assist_banner: null,
        backlog: {
          waiting: 0,
          waiting_tripwire: 0,
          oldest_enqueued_at: null,
          waiting_deferred: 0,
        },
      })
    }
    if (url.includes('/api/console/beat-alarm')) {
      return json({
        page_id: null,
        raised_at: null,
        delivery: null,
        seat_ref: null,
        hold_scope: null,
        acknowledged_by: null,
        acknowledged_at: null,
        observer_looked_at: null,
      })
    }
    if (url.endsWith('/api/console/send-posture/serious-event')) {
      return json({
        active: false,
        campus_wide_active: false,
        automation_suspended: false,
        episodes: [],
        this_seat: {
          posture_scope: 'campus_wide',
          may_activate_campus_wide: true,
          allowed_zones: [],
        },
      })
    }
    if (url.endsWith('/api/console/send-posture')) {
      return json({
        sends_open: true,
        frozen_globally: false,
        frozen_for_campus: false,
        scope: null,
        thrown_by: null,
        reason: null,
        at: null,
        last_beat_at: ago(2),
        campus_episode: null,
      })
    }
    if (url.includes('/api/console/oncall/roster')) {
      return json({
        revision: 1,
        primary: { seat_ref: SEAT_A.handle, endpoint_tail: '0140' },
        backup: { seat_ref: SEAT_B_HANDLE, endpoint_tail: '0149' },
      })
    }
    if (url.includes('/api/console/pages/manual-required')) return json({ pages: [], prompt: '' })
    if (url.includes('/api/console/record-requests')) return json({ detail: 'shield seat only' }, 403)
    if (url.includes('/api/console/appeals')) return json({ appeals: [] })
    if (url.includes('/api/console/retention')) return json({ detail: 'not allowed' }, 403)
    if (url.includes('/api/console/emergency-handoffs')) return json({ items: [], next_cursor: null })
    if (url.includes('/api/console/health')) {
      return json({
        db_reachable: true,
        last_beat_at: ago(2),
        last_beat_age_seconds: 120,
        provider_breaker_open: false,
        spend_ceiling_reached: false,
        spend_this_month_usd: 0,
        mind: 'unconfigured',
      })
    }
    if (url.includes('/api/console/stale')) return json({ tasks: [] })
    return json({ detail: `unhandled GET ${url}` }, 404)
  })

  return {
    gets,
    posts,
    releaseDispatchGet: () => {
      if (!heldDispatchResolve) return false
      const res = heldDispatchResolve
      heldDispatchResolve = null
      res(json({
        pages: structuredClone(state.pages),
        assignments: structuredClone(state.assignments),
        follow_ups: structuredClone(state.follow_ups),
      } satisfies OpenDispatch))
      return true
    },
  }
}

async function mountConsoleShell(
  state: QueueFixture,
  opts: { holdDispatchGetAfterPost?: boolean } = {},
) {
  const wire = wireShellServer(state, opts)
  const view = render(
    <SeatMemoryScope>
      <ConsoleShell />
    </SeatMemoryScope>,
  )
  await waitFor(() => {
    expect(view.container.querySelector('section.escalations .esccard')).toBeTruthy()
    expect(view.container.querySelector('section.dispatch .esccard')).toBeTruthy()
  })
  const escalationsSection = view.container.querySelector('section.escalations') as HTMLElement
  const dispatchSection = view.container.querySelector('section.dispatch') as HTMLElement
  return { ...view, wire, escalationsSection, dispatchSection }
}

function getDispatchFollowUpRows(dispatchSection: HTMLElement): HTMLElement[] {
  return [...dispatchSection.querySelectorAll('.esc')].filter((el) =>
    (el.querySelector('.esckick')?.textContent ?? '').startsWith('follow-up'),
  ) as HTMLElement[]
}

beforeEach(() => {
  vi.useFakeTimers({ toFake: ['Date'] })
  vi.setSystemTime(NOW)
})

afterEach(() => {
  cleanup()
  vi.useRealTimers()
  vi.restoreAllMocks()
})

describe('CONTROLS (PASS on 6fb4cb42) · Three-way distinction & two-desk honesty', () => {
  it('C1: provider-accepted page attempt and provider-accepted undelivered follow-up never present as reached or human-acknowledged', async () => {
    const state = makeQueueFixture()
    const { escalationsSection, dispatchSection } = await mountConsoleShell(state)

    // (a) Page delivery attempt state='accepted' in Dispatch explicitly denies human acknowledgment
    const attemptsBlock = dispatchSection.querySelector(`[data-page-attempts="${PAGE_HIGH}"]`)
    expect(attemptsBlock).toBeTruthy()
    expect(attemptsBlock?.textContent).toContain('primary try 1')
    expect(attemptsBlock?.textContent).toContain(SEAT_A.handle)
    expect(attemptsBlock?.textContent).toContain('accepted')
    expect(attemptsBlock?.textContent).toContain('provider took the message — not human acknowledgment')

    const pageRow = attemptsBlock!.closest('.esc') as HTMLElement
    expect(pageRow.querySelector('.esckick')?.textContent).toBe('unanswered')
    const ackPageBtn = pageRow.querySelector(`#ack-page-${PAGE_HIGH}`) as HTMLButtonElement
    expect(ackPageBtn).toBeTruthy()
    expect(ackPageBtn.disabled).toBe(false)

    // (b) Ordinary follow-up opened after provider-accepted undelivered SMS timeout (TASK_ORD_A1)
    const escRows = [...escalationsSection.querySelectorAll('.esc')] as HTMLElement[]
    expect(escRows).toHaveLength(4)
    const ordA1Row = escRows.find((r) => r.querySelector('.escwho')?.textContent === 'member-alvarez-ord-a1')!
    expect(ordA1Row.classList.contains('high')).toBe(false)
    expect(ordA1Row.querySelector('.esckick')?.textContent).toBe('unreached')
    expect(ordA1Row.querySelector('.escwhy')?.textContent).toContain('could not confirm reaching them')
    expect(ordA1Row.querySelector('.escholder')?.textContent).toBe(
      `follow-up held by you · ${SEAT_A.handle} · basis card_assignee · held 38m · ack due in 22m`,
    )
    expect(ordA1Row.querySelector('.escholder')?.textContent).not.toMatch(/\b(told|paged|notified|acknowledged|reached)\b/i)

    // Dispatch lists the same ordinary follow-up with zero ack/reached claims
    const fuRows = getDispatchFollowUpRows(dispatchSection)
    expect(fuRows).toHaveLength(4)
    const dispOrdA1 = fuRows.find((r) => r.textContent?.includes(TASK_ORD_A1))!
    expect(dispOrdA1.querySelector('.esckick')?.textContent).toBe('follow-up · held by you')
    expect(dispOrdA1.textContent).toContain(`→ ${SEAT_A.handle} · held 38m · closed from the escalations list`)
    expect(dispOrdA1.textContent).not.toMatch(/\b(told|paged|notified|acknowledged|reached)\b/i)
  })

  it('C2: Seat A answering a page and acknowledging a card assignment in Dispatch fires only page/assignment POSTs and preserves all neighboring follow-ups, original ack_due deadlines, Seat B isolation, and Escalations drafts', async () => {
    const state = makeQueueFixture()
    const { container, wire } = await mountConsoleShell(state)

    // Start an in-progress draft on neighboring Escalations row TASK_ORD_A2
    const draftInputA2 = container.querySelector(`#walk-${TASK_ORD_A2}`) as HTMLInputElement
    fireEvent.change(draftInputA2, { target: { value: 'Checking Brooks at 201-555-0142' } })
    expect(draftInputA2.value).toBe('Checking Brooks at 201-555-0142')

    // 1. Answer PAGE_HIGH via ruling 961 confirm step (Enter -> Confirm)
    const ackPageBtn = container.querySelector(`#ack-page-${PAGE_HIGH}`) as HTMLButtonElement
    ackPageBtn.focus()
    fireEvent.keyDown(ackPageBtn, { key: 'Enter' })
    const pageConfirm = container.querySelector(`#ack-page-${PAGE_HIGH}-confirm`) as HTMLButtonElement
    expect(pageConfirm).toBeTruthy()
    expect(wire.posts).toHaveLength(0)

    // Advance past 450ms confirm settle guard
    vi.setSystemTime(new Date(NOW.getTime() + 500))
    fireEvent.click(pageConfirm)
    await waitFor(() => expect(wire.posts).toHaveLength(1))
    expect(wire.posts[0]).toEqual({
      url: `/api/console/pages/${PAGE_HIGH}/acknowledge`,
      body: {},
    })
    await waitFor(() => {
      expect(container.querySelector(`#ack-page-${PAGE_HIGH}`)).toBeNull()
      expect(container.querySelector(`#ack-assignment-${ASSIGN_A1}`)).toBeTruthy()
    })

    // 2. Acknowledge card assignment ASSIGN_A1 (same card as ordinary follow-up TASK_ORD_A1)
    const ackAssignBtn = container.querySelector(`#ack-assignment-${ASSIGN_A1}`) as HTMLButtonElement
    ackAssignBtn.focus()
    fireEvent.keyDown(ackAssignBtn, { key: 'Enter' })
    const assignConfirm = container.querySelector(`#ack-assignment-${ASSIGN_A1}-confirm`) as HTMLButtonElement
    expect(assignConfirm).toBeTruthy()
    vi.setSystemTime(new Date(NOW.getTime() + 1000))
    fireEvent.click(assignConfirm)
    await waitFor(() => expect(wire.posts).toHaveLength(2))
    expect(wire.posts[1]).toEqual({
      url: `/api/console/assignments/${ASSIGN_A1}/acknowledge`,
      body: {},
    })
    await waitFor(() => {
      expect(container.querySelector(`#ack-assignment-${ASSIGN_A1}`)).toBeNull()
      expect(container.querySelector('section.dispatch .esccard')).toBeTruthy()
    })

    // ZERO escalation resolve POSTs fired; ZERO follow-up ack POSTs exist
    expect(wire.posts.filter((p) => p.url.includes('/escalations/'))).toHaveLength(0)

    // Both desks preserve ALL FOUR follow-ups in exact server order
    const dispNow = container.querySelector('section.dispatch') as HTMLElement
    const escNow = container.querySelector('section.escalations') as HTMLElement
    expect(getDispatchFollowUpRows(dispNow)).toHaveLength(4)
    expect(dispNow.textContent).toContain('4 follow-ups open')
    // Seat B assignment remains untouched with OnBehalfAct + ReassignAct (not plain ack)
    expect(dispNow.querySelector(`#behalf-hold-${ASSIGN_B1}`)).toBeTruthy()
    expect(dispNow.querySelector(`#ack-assignment-${ASSIGN_B1}`)).toBeNull()

    // Every Escalations row preserves holder, basis, and exact original ack_due deadline
    // (Escalations is never unmounted or disturbed by Dispatch page/assignment acks)
    const holdersAfter = [...escNow.querySelectorAll('.esc')].map((r) => ({
      who: r.querySelector('.escwho')?.textContent,
      high: r.classList.contains('high'),
      holder: r.querySelector('.escholder')?.textContent,
    }))
    expect(holdersAfter).toEqual([
      {
        who: 'member-chen-high-1041',
        high: true,
        holder: `follow-up held by you · ${SEAT_A.handle} · basis on_call_contact · held 45m · ack due in 10m`,
      },
      {
        who: 'member-alvarez-ord-a1',
        high: false,
        holder: `follow-up held by you · ${SEAT_A.handle} · basis card_assignee · held 38m · ack due in 22m`,
      },
      {
        who: 'member-brooks-ord-a2',
        high: false,
        holder: `follow-up held by you · ${SEAT_A.handle} · basis on_call_contact · held 32m · ack overdue by 7m`,
      },
      {
        who: 'member-patel-ord-b1',
        high: false,
        holder: `follow-up held by ${SEAT_B_HANDLE} · basis notice_owner · held 20m · ack due in 40m`,
      },
    ])
    // Escalations draft on neighboring row survived Dispatch acts undisturbed
    expect((container.querySelector(`#walk-${TASK_ORD_A2}`) as HTMLInputElement).value)
      .toBe('Checking Brooks at 201-555-0142')
  })

  it('C3: two-desk wording honesty, visual register discipline, and WCAG 2.2 AA axe-core compliance', async () => {
    const state = makeQueueFixture()
    const { container, escalationsSection, dispatchSection } = await mountConsoleShell(state)

    // Ordinary overdue follow-up (TASK_ORD_A2, ack overdue by 7m) NEVER earns .high loud styling
    const escRows = [...escalationsSection.querySelectorAll('.esc')] as HTMLElement[]
    const ordA2 = escRows.find((r) => r.querySelector('.escwho')?.textContent === 'member-brooks-ord-a2')!
    expect(ordA2.querySelector('.escholder')?.textContent).toContain('ack overdue by 7m')
    expect(ordA2.classList.contains('high')).toBe(false)

    // Only the high-need row earns .high
    expect(escRows.filter((r) => r.classList.contains('high'))).toHaveLength(1)

    // Seat B's row is never marked "held by you" on either desk
    const escB1 = escRows.find((r) => r.querySelector('.escwho')?.textContent === 'member-patel-ord-b1')!
    expect(escB1.querySelector('.escholder')?.textContent).toContain(`follow-up held by ${SEAT_B_HANDLE}`)
    expect(escB1.querySelector('.escholder')?.textContent).not.toContain('held by you')
    const dispB1 = getDispatchFollowUpRows(dispatchSection).find((r) => r.textContent?.includes(TASK_ORD_B1))!
    expect(dispB1.querySelector('.esckick')?.textContent).toBe('follow-up')

    // Weight-notes refuse conflation across page ack, assignment ack, on-behalf, and escalation close
    expect(dispatchSection.querySelector(`#weight-p-${PAGE_HIGH}`)?.textContent)
      .toContain('an answer by name — never the breach beneath it closed')
    expect(dispatchSection.querySelector(`#weight-a-${ASSIGN_A1}`)?.textContent)
      .toContain('The work clock starts.')
    expect(dispatchSection.querySelector(`#weight-b-${ASSIGN_B1}`)?.textContent)
      .toContain('never dressed as their statement')
    expect(escalationsSection.querySelector(`#weight-${TASK_ORD_A1}`)?.textContent)
      .toContain('your claim to have reached them — never a delivery the wire proved')

    // Zero duplicate IDs and zero axe WCAG 2.2 AA violations across both mounted desks
    const ids = [...container.querySelectorAll('[id]')].map((el) => el.id)
    expect(new Set(ids).size).toBe(ids.length)

    const axeRes = await axe.run(container, {
      runOnly: { type: 'tag', values: WCAG_22_AA_TAGS },
      resultTypes: ['violations', 'passes'],
    })
    expect(axeRes.passes.length).toBeGreaterThan(0)
    expect(axeRes.violations.map((v) => `${v.id}: ${v.help}`)).toEqual([])
  })

  it('C4: Escalations close control requires a reach reason, removes the person from the standing queue, and cannot act as an acknowledgement-only control', async () => {
    const state = makeQueueFixture()
    const { escalationsSection, wire } = await mountConsoleShell(state)

    const closeBtn = escalationsSection.querySelector(`#close-${TASK_ORD_A1}`) as HTMLButtonElement
    const reasonInput = escalationsSection.querySelector(`#walk-${TASK_ORD_A1}`) as HTMLInputElement
    expect(closeBtn.disabled).toBe(true)

    // Whitespace-only input keeps close disarmed
    fireEvent.change(reasonInput, { target: { value: '   ' } })
    expect(closeBtn.disabled).toBe(true)

    // Typing a real reach account arms close; confirming POSTs /resolve and removes the row
    fireEvent.change(reasonInput, { target: { value: 'Spoke with Alvarez at 201-555-0141' } })
    expect(closeBtn.disabled).toBe(false)
    fireEvent.keyDown(closeBtn, { key: 'Enter' })
    const confirmBtn = escalationsSection.querySelector(`#close-${TASK_ORD_A1}-confirm`) as HTMLButtonElement
    fireEvent.click(confirmBtn)

    await waitFor(() => expect(wire.posts).toHaveLength(1))
    expect(wire.posts[0]).toEqual({
      url: `/api/console/escalations/${TASK_ORD_A1}/resolve`,
      body: { reason: 'Spoke with Alvarez at 201-555-0141' },
    })
    await waitFor(() => {
      expect(escalationsSection.textContent).toContain('3 unreached · a named human is owed')
      expect(escalationsSection.textContent).not.toContain('member-alvarez-ord-a1')
    })
  })
})

describe('PRODUCT GAP WITNESSES (FAIL on 6fb4cb42) · Deliberate DD-001 slice 1 omissions', () => {
  it('PG-1 (product gap): Seat A can personally acknowledge ONE ordinary follow-up (TASK_ORD_A1) WITHOUT closing it on Dispatch or Escalations', async () => {
    const state = makeQueueFixture()
    const { dispatchSection, escalationsSection } = await mountConsoleShell(state)

    const dispOrdA1 = getDispatchFollowUpRows(dispatchSection).find((r) =>
      r.textContent?.includes(TASK_ORD_A1),
    )!
    const dispAckButtons = [...dispOrdA1.querySelectorAll('button')]

    const escOrdA1 = [...escalationsSection.querySelectorAll('.esc')].find((r) =>
      r.querySelector('.escwho')?.textContent === 'member-alvarez-ord-a1',
    )!
    const escNonCloseAckButtons = [...escOrdA1.querySelectorAll('button')].filter(
      (b) => !/close the last inch/i.test(b.textContent ?? ''),
    )

    expect(
      dispAckButtons.length + escNonCloseAckButtons.length,
      'PRODUCT GAP (DD-001 slice 1): neither Dispatch FollowUpRow (0 buttons) nor Escalations EscRow (only ResolveAct close control) exposes a personal acknowledgement control that acknowledges TASK_ORD_A1 without closing it',
    ).toBeGreaterThan(0)
  })

  it('PG-2 (product gap / two-desk asymmetry): Dispatch FollowUpRow displays the wire-served ack_due deadline matching Escalations HolderLine', async () => {
    const state = makeQueueFixture()
    const { dispatchSection, escalationsSection } = await mountConsoleShell(state)

    // Control half: Escalations DOES show ack_due honestly on all ordinary follow-ups
    const escText = escalationsSection.textContent ?? ''
    expect(escText).toContain('ack due in 22m')
    expect(escText).toContain('ack overdue by 7m')
    expect(escText).toContain('ack due in 40m')

    // Gap half: Dispatch validates ack_due on the wire yet omits ack_due from every FollowUpRow
    const fuRows = getDispatchFollowUpRows(dispatchSection)
    const dispOrdA1 = fuRows.find((r) => r.textContent?.includes(TASK_ORD_A1))!
    const dispOrdA2 = fuRows.find((r) => r.textContent?.includes(TASK_ORD_A2))!
    expect(
      dispOrdA1.textContent,
      'PRODUCT GAP (DD-001 slice 1 / L5 two-desk asymmetry): Dispatch FollowUpRow validates f.ack_due on the wire but renders no ack_due deadline for TASK_ORD_A1',
    ).toMatch(/ack (due|overdue)/i)
    expect(
      dispOrdA2.textContent,
      'PRODUCT GAP (DD-001 slice 1 / L5 two-desk asymmetry): Dispatch FollowUpRow omits the overdue ack_due deadline for TASK_ORD_A2',
    ).toMatch(/ack overdue/i)
  })
})

describe('FUNCTIONAL FAILURE WITNESSES (FAIL on 6fb4cb42) · Cross-desk, keyboard, a11y, and validation defects', () => {
  it('FF-1 (functional failure): closing TASK_ORD_A1 in Escalations refreshes sibling Dispatch inside ConsoleShell so the closed follow-up does not stay listed as open', async () => {
    const state = makeQueueFixture()
    const { container, wire } = await mountConsoleShell(state)

    const dispatchGetsBefore = wire.gets.filter((u) => u.includes('/api/console/dispatch')).length
    const reasonInput = container.querySelector(`#walk-${TASK_ORD_A1}`) as HTMLInputElement
    const closeBtn = container.querySelector(`#close-${TASK_ORD_A1}`) as HTMLButtonElement
    fireEvent.change(reasonInput, { target: { value: 'Reached Alvarez at 201-555-0141' } })
    fireEvent.keyDown(closeBtn, { key: 'Enter' })
    fireEvent.click(container.querySelector(`#close-${TASK_ORD_A1}-confirm`) as HTMLButtonElement)

    await waitFor(() => {
      expect(container.querySelector('section.escalations')?.textContent)
        .toContain('3 unreached · a named human is owed')
    })

    // Flush microtasks to verify Dispatch never subscribed to useActed('escalations')
    await act(async () => { await Promise.resolve() })
    const dispatchGetsAfter = wire.gets.filter((u) => u.includes('/api/console/dispatch')).length
    const dispNow = container.querySelector('section.dispatch') as HTMLElement

    expect(
      dispatchGetsAfter,
      'FUNCTIONAL FAILURE: Dispatch.tsx only subscribes to useActed("dispatch") and ignores useActed("escalations"), so closing a task on Escalations never re-reads /api/console/dispatch inside ConsoleShell',
    ).toBeGreaterThan(dispatchGetsBefore)
    expect(
      dispNow.textContent,
      'FUNCTIONAL FAILURE: Dispatch still renders the already-closed TASK_ORD_A1 as open alongside Escalations showing 3 unreached',
    ).not.toContain(TASK_ORD_A1)
  })

  it('FF-2 (functional failure): answering a page in Dispatch preserves keyboard focus inside Dispatch and preserves neighboring Reassign/Assign minutes inputs', async () => {
    const state = makeQueueFixture()
    const { container, wire } = await mountConsoleShell(state, { holdDispatchGetAfterPost: true })

    const neighborRemins = container.querySelector(`#remins-${ASSIGN_B1}`) as HTMLInputElement
    const assignMins = container.querySelector('#assign-mins') as HTMLInputElement
    fireEvent.change(neighborRemins, { target: { value: '45' } })
    fireEvent.change(assignMins, { target: { value: '60' } })
    expect(neighborRemins.value).toBe('45')
    expect(assignMins.value).toBe('60')

    const ackPageBtn = container.querySelector(`#ack-page-${PAGE_HIGH}`) as HTMLButtonElement
    ackPageBtn.focus()
    fireEvent.keyDown(ackPageBtn, { key: 'Enter' })
    const pageConfirm = container.querySelector(`#ack-page-${PAGE_HIGH}-confirm`) as HTMLButtonElement
    pageConfirm.focus()
    vi.setSystemTime(new Date(NOW.getTime() + 500))
    fireEvent.click(pageConfirm)

    await waitFor(() => expect(wire.posts).toHaveLength(1))
    // While the post-act GET /api/console/dispatch is in flight (realistic network round-trip),
    // Dispatch sets data=null and unmounts <section class="dispatch"> completely.
    await waitFor(() => expect(container.querySelector('section.dispatch')).toBeNull())
    act(() => { expect(wire.releaseDispatchGet()).toBe(true) })
    await waitFor(() => {
      expect(container.querySelector(`#ack-page-${PAGE_HIGH}`)).toBeNull()
      expect(container.querySelector('section.dispatch .esccard')).toBeTruthy()
    })

    const dispNow = container.querySelector('section.dispatch') as HTMLElement
    expect(
      {
        focusInsideDispatch: dispNow.contains(document.activeElement),
        activeTag: document.activeElement?.tagName.toLowerCase() ?? null,
        neighborRemins: (container.querySelector(`#remins-${ASSIGN_B1}`) as HTMLInputElement).value,
        assignMins: (container.querySelector('#assign-mins') as HTMLInputElement).value,
      },
      'FUNCTIONAL FAILURE: Dispatch setData(null) unmounts <section class="dispatch"> on re-read, stranding keyboard focus on <body> and resetting neighboring ReassignAct/AssignAct minutes inputs back to "30"',
    ).toEqual({
      focusInsideDispatch: true,
      activeTag: expect.not.stringMatching(/^body$/),
      neighborRemins: '45',
      assignMins: '60',
    })
  })

  it('FF-3 (functional failure): Escalations form controls expose follow-up holder and original ack_due in accessible description (aria-describedby)', async () => {
    const state = makeQueueFixture()
    const { escalationsSection } = await mountConsoleShell(state)

    const escRows = [...escalationsSection.querySelectorAll('.esc')] as HTMLElement[]
    const ordA1Row = escRows.find((r) => r.querySelector('.escwho')?.textContent === 'member-alvarez-ord-a1')!

    let textboxDesc = ''
    within(ordA1Row).getByRole('textbox', {
      description: (d) => { textboxDesc = d; return true },
    })
    let buttonDesc = ''
    within(ordA1Row).getByRole('button', {
      description: (d) => { buttonDesc = d; return true },
    })

    // Controls currently describe notice_owner_ref only and omit .escholder (held_by + ack_due)
    expect(textboxDesc).toContain('duty-housing@example.edu')
    expect(
      textboxDesc,
      'FUNCTIONAL FAILURE: Escalations <HolderLine> (.escholder) has no id and is omitted from textbox aria-describedby, hiding follow-up holder and ack_due during form-control navigation',
    ).toContain(`follow-up held by you · ${SEAT_A.handle}`)
    expect(
      buttonDesc,
      'FUNCTIONAL FAILURE: Escalations close button aria-describedby omits ack_due deadline ("ack due in 22m") from accessible description',
    ).toContain('ack due in 22m')
  })

  it('FF-4 (functional failure): Dispatch followUpState fails closed on blank/invisible held_by and unwritten holding_id with non-null ack_due, matching Escalations validEscalation', async () => {
    const blankHolderFollowUp: DispatchFollowUp = {
      task_id: TASK_ORD_A1,
      notice_id: NOTICE_ORD_A1,
      card_id: CARD_ORD_A1,
      holding_id: HOLDING_ORD_A1,
      held_by: '   ',
      held_since: ago(20),
      ack_due: ahead(10),
    }
    const zwspHolderFollowUp: DispatchFollowUp = {
      ...blankHolderFollowUp,
      held_by: '\u200b',
    }
    const unwrittenWithAckDue: DispatchFollowUp = {
      task_id: TASK_ORD_A2,
      notice_id: NOTICE_ORD_A2,
      card_id: CARD_ORD_A2,
      holding_id: null,
      held_by: null,
      held_since: null,
      ack_due: ahead(10),
    }

    // Confirm Escalations fails closed on the same invalid contract shapes
    vi.spyOn(globalThis, 'fetch').mockResolvedValueOnce(json({
      escalations: [{
        ...makeQueueFixture().escalations[1],
        held_by: '   ',
      }],
    }))
    const escView = render(<main className="console"><Escalations seat={SEAT_A} /></main>)
    await waitFor(() => expect(escView.container.querySelector('.escrefused')).toBeTruthy())
    escView.unmount()

    // Now verify Dispatch.tsx accepts these malformed rows instead of failing closed
    vi.spyOn(globalThis, 'fetch').mockResolvedValueOnce(json({
      pages: [],
      assignments: [],
      follow_ups: [blankHolderFollowUp, unwrittenWithAckDue],
    } satisfies OpenDispatch))
    const dispView = render(<main className="console"><Dispatch seat={SEAT_A} /></main>)
    await waitFor(() => expect(dispView.container.querySelector('section.dispatch')).toBeTruthy())

    expect(
      {
        blankHeldBy: followUpState(blankHolderFollowUp),
        zwspHeldBy: followUpState(zwspHolderFollowUp),
        unwrittenWithAckDue: followUpState(unwrittenWithAckDue),
        dispatchRefused: Boolean(dispView.container.querySelector('.escrefused')),
      },
      'FUNCTIONAL FAILURE: Dispatch.followUpState accepts whitespace/ZWSP held_by and unwritten holding_id with non-null ack_due instead of failing closed like Escalations.validEscalation',
    ).toEqual({
      blankHeldBy: null,
      zwspHeldBy: null,
      unwrittenWithAckDue: null,
      dispatchRefused: true,
    })
  })
})
