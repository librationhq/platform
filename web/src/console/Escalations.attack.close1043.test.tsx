// THE ATTACKER'S CASE AGAINST issue 1043, ROUND ONE: each close control on the
// last-inch screen says whose follow-up it closes.
//
// It drives the rendered screen with `fetch` answered by hand and reads the
// accessibility tree through testing library's own computation of each
// control's name and description, as the change's own test does. The clock is
// passed in (vitest's system time), so the two rows' waiting ages are equal by
// construction, never by the machine's speed. Refs and ids are fictional.
//
// An OPEN defect is `it.fails` (vitest's own expected-failure form: the case
// passes only while its assertion fails, and itself fails the day the defect
// is cured), with the tree's two mark lines in the comment above it.
import { cleanup, render, waitFor, within } from '@testing-library/react'
import { afterEach, describe, expect, it, vi } from 'vitest'

import { Escalations } from './Escalations'
import type { Escalation, Seat } from './Escalations'

const FIRST = 'dddddddd-0000-4000-8000-0000000000ba'
const SECOND = 'dddddddd-0000-4000-8000-0000000000bb'
const NOW = new Date('2026-11-30T14:00:00.000Z')
const SEAT: Seat = { handle: 'dean-rivera', display_name: 'Dean Rivera' }

/** One follow-up as `GET /api/console/escalations` answers it. */
function owed(n: number, over: Partial<Escalation>): Escalation {
  return {
    task_id: `dddddddd-2222-4000-8000-00000000000${n}`,
    member_ref: 'row-c-accepted',
    notice_id: FIRST,
    reason: 'dispatch_expired',
    high_need: false,
    opened_at: '2026-11-30T08:47:51.000Z',
    notice_owner_ref: 'seat-access-coordinator',
    notice_urgency: 'elevated',
    notice_harm_correction: false,
    notice_state: 'dispatch_expired',
    ...over,
  }
}

// One person owed on two notices that one seat owns, at one urgency, opened in
// the same minute (one open task per person and notice, migration 0091, so
// these are two tasks the server can hold at once). The notice lines read
// alike; what differs is why each is owed, and the row shows it.
const ROWS: Escalation[] = [
  owed(1, { notice_id: FIRST, reason: 'dispatch_expired' }),
  owed(2, { notice_id: SECOND, reason: 'unreached_timeout',
            notice_state: 'notice_active' }),
]

async function lastInch() {
  vi.useFakeTimers({ toFake: ['Date'] })
  vi.setSystemTime(NOW)
  vi.spyOn(globalThis, 'fetch').mockImplementation((() => Promise.resolve(
    new Response(JSON.stringify({ escalations: ROWS }), {
      status: 200, headers: { 'Content-Type': 'application/json' } }))
  ) as typeof fetch)
  const view = render(
    <main className="console"><Escalations seat={SEAT} /></main>)
  await waitFor(() =>
    expect(view.container.querySelectorAll('.esc')).toHaveLength(ROWS.length))
  return Array.from(view.container.querySelectorAll('.esc')) as HTMLElement[]
}

const flat = (s: string | null | undefined) => (s ?? '').replace(/\s+/g, ' ').trim()

/** What a sighted operator reads on the row, above its act. */
function eye(row: HTMLElement) {
  return ['.esckick', '.escwho', '.escwhy', '.escmeta']
    .map((s) => flat(row.querySelector(s)?.textContent)).join(' | ')
}

/** What a screen-reader operator hears on reaching one control: its name and
 *  its description, as testing library computes them. */
function ear(row: HTMLElement, role: 'textbox' | 'button') {
  let name = ''
  let description = ''
  within(row).getByRole(role, {
    name: (n) => { name = n; return true },
    description: (d) => { description = d; return true },
  })
  return `${name} | ${description}`
}

afterEach(() => {
  cleanup()
  vi.useRealTimers()
  vi.restoreAllMocks()
})

describe('issue 1043 attack r1: two follow-ups of one person', () => {
  // FINDING OPEN (web/src/console/Escalations.tsx, ResolveAct: the field's
  // aria-describedby names only the row's notice line, and the button's the
  // notice line and the weight note; neither reaches the row's why line,
  // `escwhy`). When one person is owed on two notices whose lines read alike
  // (one owner, one urgency, one waiting age), a sighted operator tells the
  // two rows apart by why each is owed, but each row's field and button are
  // heard with the same name and the same description, so a screen-reader
  // operator can close the follow-up she did not walk: that notice's task is
  // then recorded as followed up and is not. OPEN, not blocking: on main
  // every control on the screen read alike, so nobody is worse off than
  // there; the change's own limits name the equal-notice-line case, but give
  // as its reason that only the notice id, which the row does not show, could
  // tell the two apart, while the row does show its why line.
  // EXPECTED_FAILURE: issue 1043 (each reason field and close button carries, in its name or description, the row's shown words that tell one follow-up of a person from another, the why line included)
  // EXPECTED_FAILURE_PATH: web/src/console/Escalations.tsx
  it.fails('two follow-ups of one person that the rows tell apart by why each is owed are told apart by their controls too',
           async () => {
    const [a, b] = await lastInch()
    const told = (x: string, y: string) => x !== y
    expect({
      field: told(ear(a, 'textbox'), ear(b, 'textbox')),
      button: told(ear(a, 'button'), ear(b, 'button')),
    }).toEqual({ field: told(eye(a), eye(b)), button: told(eye(a), eye(b)) })
  })
})
