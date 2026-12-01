/** THE LANE AS ON MAIN, UNDER THE READS THAT NOW NAME A HOLDER (issues 1041
 *  and 560, first slice, server half; DD-001).
 *
 *  The server half adds `follow_ups` to `GET /api/console/dispatch` and five
 *  holder fields (`holding_id`, `held_by`, `holder_basis`, `held_since`,
 *  `ack_due`) to each row of `GET /api/console/escalations`. The lane's
 *  rendering of follow-ups is NOT in this change: it returns as its own
 *  change, with its own words, after this one lands. Until then a dispatcher
 *  must read the lane exactly as before.
 *
 *  The failure named: a screen that is handed the wider read shows something
 *  it did not show before (a follow-up, a holder's handle, a changed count or
 *  calm), shows something untrue, or breaks (the shape gate refusing the
 *  wider 200 as "no record"). Each case renders the same read twice, once in
 *  main's shape and once in the server half's, and asserts the two renders
 *  are the same markup, for a follow-up held (by the signed-in seat), one
 *  with no holder (no holding at all, and a holding whose seat left), and
 *  none; beside pages and assignments, and with both lists empty.
 *
 *  Every handle and id is fictional.
 */
import { cleanup, render, waitFor } from '@testing-library/react'
import type { ReactElement } from 'react'
import { afterEach, describe, expect, it, vi } from 'vitest'

import { Dispatch } from './Dispatch'
import type { DispatchAssignment, DispatchPage, OpenDispatch, Seat }
  from './Dispatch'
import { Escalations } from './Escalations'
import type { Escalation } from './Escalations'

/** One entry of the server half's `follow_ups`, as `dispatch_read.py`'s
 *  `DispatchFollowUp` serves it (seven fields, `extra="forbid"`). Declared
 *  here, not in `Dispatch.tsx`: the lane as on main declares no such type. */
type ServedFollowUp = {
  task_id: string
  notice_id: string
  card_id: string | null
  holding_id: string | null
  held_by: string | null
  held_since: string | null
  ack_due: string | null
}

/** The five fields the server half adds to each escalations row. */
type ServedHolder = {
  holding_id: string | null
  held_by: string | null
  holder_basis: string | null
  held_since: string | null
  ack_due: string | null
}

// A holder handle that appears nowhere else in the fixtures, so its absence
// from the screen is a real absence.
const HOLDER = 'own1041-holder'
const SEAT: Seat = { handle: HOLDER, display_name: 'Rowan Example' }
const CARD = 'eeeeeeee-0000-4000-8000-000000001041'
const NOW = Date.now()
const iso = (offsetMs: number) => new Date(NOW + offsetMs).toISOString()

const PAGE: DispatchPage = {
  page_id: 'cccccccc-0000-4000-8000-000000001041',
  subject_kind: 'escalation_task',
  subject_id: 'ffffffff-0000-4000-8000-000000001041',
  card_id: CARD,
  contact_ref: 'oncall-night',
  channel: 'seam',
  sent_at: iso(-3 * 3600000),
  ack_deadline: iso(1800000),
  stale_sealed_at: null,
  manual_required_at: null,
}
const ASSIGNMENT: DispatchAssignment = {
  assignment_id: 'dddddddd-0000-4000-8000-000000001041',
  card_id: CARD,
  assignee_ref: 'facilities-day',
  assigned_at: iso(-3600000),
  ack_deadline: iso(1800000),
}

const HELD: ServedFollowUp = {
  task_id: 'bbbbbbbb-0000-4000-8000-000000001041',
  notice_id: 'aaaaaaaa-0000-4000-8000-000000001041',
  card_id: CARD,
  holding_id: '99999999-0000-4000-8000-000000001041',
  held_by: HOLDER,
  held_since: iso(-20 * 60000),
  ack_due: iso(-15 * 60000),
}
// No holding was ever written (a follow-up open before the migration).
const NO_HOLDING: ServedFollowUp = {
  ...HELD,
  task_id: 'bbbbbbbb-0000-4000-8000-000000001042',
  holding_id: null, held_by: null, held_since: null, ack_due: null,
}
// A live holding whose seat left, or basis `none`: the read serves the
// holding's instants and no holder.
const HOLDER_LEFT: ServedFollowUp = {
  ...HELD,
  task_id: 'bbbbbbbb-0000-4000-8000-000000001043',
  holding_id: '99999999-0000-4000-8000-000000001043',
  held_by: null,
}

const FOLLOW_UPS: Record<string, ServedFollowUp[]> = {
  'a follow-up held by the signed-in seat': [HELD],
  'a follow-up with no holder': [NO_HOLDING, HOLDER_LEFT],
  'held and unheld together': [HELD, NO_HOLDING, HOLDER_LEFT],
  'no follow-up': [],
}
const BASES: Record<string, OpenDispatch> = {
  'beside a page and an assignment': {
    pages: [PAGE], assignments: [ASSIGNMENT] },
  'with pages and assignments empty': { pages: [], assignments: [] },
}

function serve(body: unknown) {
  // A fresh Response per call: a body may be consumed only once.
  vi.spyOn(globalThis, 'fetch').mockImplementation((() =>
    Promise.resolve(new Response(JSON.stringify(body), {
      status: 200, headers: { 'Content-Type': 'application/json' },
    }))) as typeof fetch)
}

/** The markup the surface settles on for `body`, rendered alone. */
async function settled(surface: ReactElement, body: unknown,
                       ready: string): Promise<string> {
  vi.restoreAllMocks()
  serve(body)
  const view = render(<main className="console">{surface}</main>)
  await waitFor(() =>
    expect(view.container.querySelector(ready)).toBeTruthy())
  const html = view.container.innerHTML
  view.unmount()
  return html
}

afterEach(() => {
  cleanup()
  vi.restoreAllMocks()
})

describe('the dispatch lane as on main, handed the read with follow_ups', () => {
  for (const [baseName, base] of Object.entries(BASES)) {
    for (const [name, followUps] of Object.entries(FOLLOW_UPS)) {
      it(`${name}, ${baseName}: the same markup as main's read`, async () => {
        const ready = base.pages.length ? '.esccard' : '.esccalm'
        const asOnMain = await settled(<Dispatch seat={SEAT} />, base, ready)
        const served = await settled(
          <Dispatch seat={SEAT} />, { ...base, follow_ups: followUps },
          ready)
        expect(served).toBe(asOnMain)
        // Read, never refused as a wrong shape.
        expect(served).not.toContain('escrefused')
        // Nothing of the follow-up reaches the screen: not the word, not a
        // holder's handle, not a task, notice or holding id.
        const text = new DOMParser().parseFromString(served, 'text/html')
          .body.textContent ?? ''
        expect(text).not.toMatch(/follow-up/i)
        for (const f of followUps) {
          for (const v of [f.task_id, f.notice_id, f.holding_id]) {
            if (v) expect(served).not.toContain(v)
          }
        }
        expect(text).not.toContain('own1041-holder')
        if (!base.pages.length) {
          // As on main: the calm speaks of pages and assignments only.
          expect(text).toContain('Nothing waits on this lane')
        }
      })
    }
  }
})

describe('the escalations list as on main, handed rows that name a holder', () => {
  const row: Escalation = {
    task_id: HELD.task_id,
    member_ref: 'esc-plain',
    notice_id: HELD.notice_id,
    reason: 'unreached_timeout',
    high_need: false,
    opened_at: iso(-25 * 60000),
    notice_owner_ref: 'ops-lead',
    notice_urgency: 'urgent',
    notice_harm_correction: false,
    notice_state: 'notice_active',
  }
  const holders: Record<string, ServedHolder> = {
    'held by a seat': {
      holding_id: HELD.holding_id, held_by: HOLDER,
      holder_basis: 'on_call_contact', held_since: HELD.held_since,
      ack_due: HELD.ack_due },
    'no holding': {
      holding_id: null, held_by: null, holder_basis: null,
      held_since: null, ack_due: null },
    'its holder left': {
      holding_id: HOLDER_LEFT.holding_id, held_by: null,
      holder_basis: null, held_since: HOLDER_LEFT.held_since,
      ack_due: HOLDER_LEFT.ack_due },
  }
  for (const [name, holder] of Object.entries(holders)) {
    it(`${name}: the same markup as main's read`, async () => {
      const asOnMain = await settled(
        <Escalations seat={SEAT} />, { escalations: [row] }, '.esccard')
      const served = await settled(
        <Escalations seat={SEAT} />,
        { escalations: [{ ...row, ...holder }] }, '.esccard')
      expect(served).toBe(asOnMain)
      expect(served).not.toContain('own1041-holder')
      if (holder.holding_id) expect(served).not.toContain(holder.holding_id)
    })
  }
})
