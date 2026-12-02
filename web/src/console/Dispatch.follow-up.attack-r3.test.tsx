/** ATTACK, ISSUE 1041 THIRD ROUND (pull request 1118, head 593e14af): the
 *  lane says "no seat can be named" of a follow-up a seat can be named for.
 *
 *  The dispatch read serves `held_by: null` for every open follow-up nobody
 *  holds NOW, whatever the reason (`console/dispatch_read.py`,
 *  `DispatchFollowUp.held_by`: "None when nobody does: no seat could be
 *  named, or the seat named has left or is a shield seat"). The screen words
 *  every such row as one no seat CAN be named for (`Dispatch.tsx`,
 *  `FollowUpRow`: the kicker "follow-up · no seat can be named" and the meta
 *  "listed here until a seat can be named").
 *
 *  Measured on the merged tree, on the application's role, with no beat run
 *  between the act and the read (the attacker's probe, D1 and A1), the read
 *  serves `held_by: null` while the product's own resolver
 *  (`notify/owed.py::resolve_holder`) names a seat in each of these states:
 *    (a) the holder left (or turned shield) and the roster's backup is
 *        active: served with its holding's id and `held_since`; the resolver
 *        names the backup;
 *    (b) nobody could be named at the opening, then a seat set the roster
 *        through `PUT /api/console/oncall/roster`: served the same way; the
 *        resolver names the new on-call seat;
 *    (c) a follow-up open when 0152 is applied, before the first beat:
 *        served with no holding at all; the resolver names the on-call seat.
 *  In each, the person is owed a human and one can be named, and the lane
 *  tells the reader that none can. The fixtures below are those served
 *  shapes (fictional ids).
 *
 *  Fails until the row's words for `held_by: null` are true of every state
 *  the read serves it for (for example "nobody holds it now" / "listed here
 *  until a seat holds it"), or the read tells the states apart.
 */
import { render, waitFor } from '@testing-library/react'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'

import { Dispatch } from './Dispatch'
import type { DispatchFollowUp, OpenDispatch, Seat } from './Dispatch'

const NOW = new Date('2026-11-30T10:00:00Z')
const SEAT: Seat = { handle: 'own-backup', display_name: 'Own Backup' }
const CARD = 'eeeeeeee-0000-4000-8000-0000000000a1'
const NOTICE = 'ffffffff-0000-4000-8000-0000000000a1'
const ago = (minutes: number) =>
  new Date(NOW.getTime() - minutes * 60000).toISOString()

const SERVED: Record<string, DispatchFollowUp> = {
  // (a) and (b): a live holding whose seat does not hold now, or a `none`
  // holding after a seat became nameable; the read serves both alike
  'the holder left; the backup can be named': {
    task_id: 'aaaaaaaa-0000-4000-8000-0000000000a1', notice_id: NOTICE,
    card_id: CARD, holding_id: 'bbbbbbbb-0000-4000-8000-0000000000a1',
    held_by: null, held_since: ago(20), ack_due: ago(15),
  },
  // (c): no holding written yet
  'open before 0152; the on-call can be named': {
    task_id: 'aaaaaaaa-0000-4000-8000-0000000000a2', notice_id: NOTICE,
    card_id: CARD, holding_id: null,
    held_by: null, held_since: null, ack_due: null,
  },
}

async function mount(follow_ups: DispatchFollowUp[]) {
  const body: OpenDispatch = { pages: [], assignments: [], follow_ups, retired: [] }
  vi.spyOn(globalThis, 'fetch').mockResolvedValue(
    new Response(JSON.stringify(body), {
      status: 200, headers: { 'Content-Type': 'application/json' },
    }))
  const view = render(
    <main className="console"><Dispatch seat={SEAT} /></main>)
  await waitFor(() =>
    expect(view.container.querySelectorAll('.esc').length)
      .toBe(follow_ups.length))
  return view
}

beforeEach(() => {
  vi.useFakeTimers({ toFake: ['Date'] })
  vi.setSystemTime(NOW)
})

afterEach(() => {
  vi.useRealTimers()
  vi.restoreAllMocks()
})

describe('a follow-up nobody holds now is not told as one no seat can hold',
  () => {
    for (const [state, entry] of Object.entries(SERVED)) {
      it(`(R3-D1) ${state}`, async () => {
        const { container } = await mount([entry])
        const [row] = [...container.querySelectorAll('.esc')]
        expect(row.textContent).toContain(entry.task_id)
        expect(row.textContent,
          'the lane says no seat can be named while the product can name one')
          .not.toMatch(/no seat can be named|until a seat can be named/)
      })
    }
  })
