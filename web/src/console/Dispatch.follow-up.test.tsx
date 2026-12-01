/** THE LANE SAYS WHO HOLDS EACH FOLLOW-UP (issues 1041 and 560, DD-001's
 *  first slice), from the holder's side of the screen.
 *
 *  Ways it can fail, named before the code:
 *    (L1) the lane says nothing waits while follow-ups wait (the calm line
 *         keyed on pages and assignments alone), or the follow-ups are
 *         hidden while a page or an assignment waits;
 *    (L2) "held by you" lands on a row another seat holds;
 *    (L3) a follow-up nobody holds now renders as if it were held;
 *    (L4) a 200 without the follow-up list is rendered as a calm lane;
 *    (L5) the row claims an acknowledgement state no act can yet change;
 *    (L6) the lane re-sorts what the read ordered, names a row's holder
 *         wrongly, or counts only the held rows.
 *  The read is stubbed with the wire's own shape; the clock is fixed.
 */
import { render, waitFor } from '@testing-library/react'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'

import { Dispatch } from './Dispatch'
import type { DispatchFollowUp, OpenDispatch, Seat } from './Dispatch'

const NOW = new Date('2026-11-30T10:00:00Z')
const SEAT: Seat = { handle: 'dean-rivera', display_name: 'Dean Rivera' }
const OTHER = 'r-okafor'
const CARD = 'eeeeeeee-0000-4000-8000-000000000001'
const NOTICE = 'ffffffff-0000-4000-8000-000000000001'

function followUp(n: number,
                  over: Partial<DispatchFollowUp> = {}): DispatchFollowUp {
  return {
    task_id: `aaaaaaaa-0000-4000-8000-00000000000${n}`,
    notice_id: NOTICE,
    card_id: CARD,
    holding_id: `bbbbbbbb-0000-4000-8000-00000000000${n}`,
    held_by: SEAT.handle,
    held_since: new Date(NOW.getTime() - 2 * 3600000).toISOString(),
    ack_due: new Date(NOW.getTime() - 2 * 3600000 + 300000).toISOString(),
    ...over,
  }
}

function only(follow_ups: DispatchFollowUp[]): OpenDispatch {
  return { pages: [], assignments: [], follow_ups, retired: [] }
}

async function mount(body: unknown, seat: Seat | null = SEAT) {
  vi.spyOn(globalThis, 'fetch').mockResolvedValue(
    new Response(JSON.stringify(body), {
      status: 200, headers: { 'Content-Type': 'application/json' },
    }))
  const view = render(
    <main className="console"><Dispatch seat={seat} /></main>)
  await waitFor(() =>
    expect(view.container.querySelector('section.dispatch')).toBeTruthy())
  return view
}

const rows = (c: HTMLElement) =>
  [...c.querySelectorAll('.esc')].filter((r) =>
    (r.querySelector('.esckick')?.textContent || '').startsWith('follow-up'))

beforeEach(() => {
  vi.useFakeTimers({ toFake: ['Date'] })
  vi.setSystemTime(NOW)
})

afterEach(() => {
  vi.useRealTimers()
  vi.restoreAllMocks()
})

describe('the lane lists the follow-ups and who holds each', () => {
  it('(L1) does not say nothing waits while only follow-ups wait', async () => {
    const { container } = await mount(only([followUp(1), followUp(2)]))
    expect(container.querySelector('.esccalm')).toBeNull()
    expect(rows(container)).toHaveLength(2)
    expect(container.textContent).toContain('2 follow-ups open')
    expect(container.querySelector('section.dispatch')
      ?.getAttribute('aria-label'))
      .toBe('Dispatch — pages, assignments and follow-ups')
  })

  it('(L1) lists the follow-ups beside a page and an assignment', async () => {
    const { container } = await mount({
      pages: [{
        page_id: 'cccccccc-0000-4000-8000-000000000001',
        subject_kind: 'last_inch_task',
        subject_id: 'aaaaaaaa-0000-4000-8000-000000000009',
        card_id: CARD,
        contact_ref: OTHER,
        channel: 'sms',
        sent_at: new Date(NOW.getTime() - 600000).toISOString(),
        ack_deadline: new Date(NOW.getTime() + 300000).toISOString(),
        stale_sealed_at: null,
        manual_required_at: null,
      }],
      assignments: [{
        assignment_id: 'dddddddd-0000-4000-8000-000000000001',
        card_id: CARD,
        assignee_ref: OTHER,
        assigned_at: new Date(NOW.getTime() - 600000).toISOString(),
        ack_deadline: new Date(NOW.getTime() + 300000).toISOString(),
      }],
      follow_ups: [followUp(1), followUp(2, { held_by: OTHER })],
      retired: [],
    })
    expect(container.textContent).toContain('1 page unanswered')
    expect(container.textContent).toContain('1 assigned')
    expect(rows(container)).toHaveLength(2)
    expect(container.textContent).toContain('2 follow-ups open')
    expect(container.querySelector('.esccalm')).toBeNull()
  })

  it('(L1) keeps the calm line for a lane with nothing at all', async () => {
    const { container } = await mount(only([]))
    expect(container.querySelector('.esccalm')).toBeTruthy()
    expect(rows(container)).toHaveLength(0)
  })

  it('(L2) marks "held by you" only on the signed-in seat\'s rows',
     async () => {
    const { container } = await mount(only([
      followUp(1), followUp(2, { held_by: OTHER })]))
    const [mine, theirs] = rows(container)
    expect(mine.querySelector('.esckick')?.textContent)
      .toBe('follow-up · held by you')
    expect(theirs.querySelector('.esckick')?.textContent).toBe('follow-up')
    expect(theirs.textContent).toContain(`→ ${OTHER}`)
    expect(mine.textContent).toContain('held 2h')
    expect(mine.querySelector('.escwho')?.textContent).toBe(CARD)
    expect(mine.textContent).toContain('closed from the escalations list')
  })

  it('(L2) marks nobody\'s row as theirs when no seat is signed in',
     async () => {
    const { container } = await mount(only([followUp(1)]), null)
    expect(rows(container)[0].querySelector('.esckick')?.textContent)
      .toBe('follow-up')
  })

  it('(L3) says plainly when nobody holds it now', async () => {
    const { container } = await mount(only([
      followUp(1, { held_by: null, held_since: null })]))
    const [row] = rows(container)
    expect(row.querySelector('.esckick')?.textContent)
      .toBe('follow-up · nobody holds it now')
    expect(row.textContent).toContain('listed here until a seat holds it')
    expect(row.textContent).not.toContain('→')
  })

  it('(L4) refuses a 200 that carries no follow-up list', async () => {
    const { container } = await mount(
      { pages: [], assignments: [], retired: [] })
    expect(container.textContent)
      .toContain('the dispatch lane could not be read')
    expect(container.querySelector('.esccalm')).toBeNull()
  })

  it('(L6) keeps the order the lane serves and names each row\'s holder',
     async () => {
    // the read's order (high need first, then the longest open), which the
    // screen cannot recompute: it is neither the task ids' order nor the
    // holdings' ages, and one row has no holder
    const hours = (h: number) => new Date(NOW.getTime() - h * 3600000)
      .toISOString()
    const served = [
      followUp(5, { held_by: OTHER, held_since: hours(1) }),
      followUp(2, { held_by: null, held_since: null }),
      followUp(7, { held_since: hours(3) }),
      followUp(1, { held_by: OTHER, held_since: hours(2) }),
    ]
    const { container } = await mount(only(served))
    expect(container.textContent).toContain('4 follow-ups open')
    const listed = rows(container)
    expect(listed.map((r) =>
      r.querySelectorAll('.escmeta .mono')[1]?.textContent))
      .toEqual(served.map((f) => f.task_id))
    expect(listed.map((r) => r.querySelector('.esckick')?.textContent))
      .toEqual(['follow-up', 'follow-up · nobody holds it now',
                'follow-up · held by you', 'follow-up'])
    expect(listed.map((r) => (r.textContent?.match(/→ (\S+)/) || [])[1]
                             ?? null))
      .toEqual([OTHER, null, SEAT.handle, OTHER])
  })

  it('(L5) shows no acknowledgement state and no act on a follow-up',
     async () => {
    const { container } = await mount(only([followUp(1)]))
    const [row] = rows(container)
    expect(row.textContent).not.toMatch(/ack|acknowledg|overdue/i)
    expect(row.querySelector('button')).toBeNull()
  })
})
