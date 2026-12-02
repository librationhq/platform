// Review of issue 1090, confirm round: WITNESS GAPS (not findings). Fictional data only.
// (The confirm reviewer's witness for its break 5, page ids keyed by list
// position counted from the end; committed from its clone by the reviewer seat.)
//
// The change's remount test drops the FIRST row of every list and checks that
// each standing control keeps its ids. An id keyed by list position counted
// from the END keeps its value when the first row leaves, so that test cannot
// see it. Here the LAST row of every list leaves instead: the first row stands
// in both readings, and each of its controls must keep its id and the ids it
// references (React's own useId ids, which a fresh mount draws anew, are read
// as one class).
import { cleanup, render, waitFor } from '@testing-library/react'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'

import { Dispatch } from './Dispatch'
import { Holds } from './Holds'
import { Quarantine } from './Quarantine'
import { RecordRequests } from './RecordRequests'

const NOW = new Date('2026-11-30T12:00:00.000Z')
const AT = '2026-11-30T11:00:00.000Z'
const DUE = '2026-11-30T11:30:00.000Z'
const SEAT = {
  operator_id: '00000000-0000-4000-8000-0000000000cc', handle: 'shield-officer',
  display_name: 'Shield Officer', tenant_id: '00000000-0000-4000-8000-000000000001',
  seat: 'Meridian Ridge University (synthetic) · Shield Officer',
}
const CARD = 'eeeeeeee-0000-4000-8000-0000000000a1'

const json = (body: unknown, status = 200) => new Response(JSON.stringify(body),
  { status, headers: { 'Content-Type': 'application/json' } })

const page = (page_id: string, subject_id: string) => ({
  page_id, subject_kind: 'escalation_task', subject_id, card_id: CARD, contact_ref: 'oncall-night',
  channel: 'seam', sent_at: AT, ack_deadline: DUE, stale_sealed_at: null, manual_required_at: DUE })
const assignment = (assignment_id: string, card_id: string) => ({
  assignment_id, card_id, assignee_ref: 'facilities-day', assigned_at: AT, ack_deadline: DUE })
const destroyed = (quarantine_id: string, reason: string) => ({
  quarantine_id, reason, quarantined_at: AT, source: 'spine.intake_overflow', readmittable: true,
  claimed_channel: 'member_sms', claimed_tier: 'unverified', claimed_lane: 'normal' })
const request = (request_id: string, reference: string) => ({
  request_id, reference, created_at: AT, age_minutes: 60, state: 'waiting',
  routed_to: 'shield_officer', escalated: false, passed_by: null, pass_reason: null,
  interim_class: null, interim_by: null, final_class: null, final_by: null,
  words: 'A fictional question about a fictional hall.', words_removed: false, tripwire: false,
  flood: null, folded_count: 0, folded: [] })
const flood = (flood_id: string, reference: string) => ({
  flood_id, reference, opened_at: AT, marked: 2, unanswered: 2 })

/** Each list, three rows. */
const LISTS = {
  pages: [page('cccccccc-0000-4000-8000-0000000000a1', '9b9b9b9b-0000-4000-8000-0000000000a1'),
          page('cccccccc-0000-4000-8000-0000000000a2', '9b9b9b9b-0000-4000-8000-0000000000a2'),
          page('cccccccc-0000-4000-8000-0000000000a3', '9b9b9b9b-0000-4000-8000-0000000000a3')],
  assignments: [assignment('dddddddd-0000-4000-8000-0000000000a1', 'eeeeeeee-0000-4000-8000-0000000000b1'),
                assignment('dddddddd-0000-4000-8000-0000000000a2', 'eeeeeeee-0000-4000-8000-0000000000b2'),
                assignment('dddddddd-0000-4000-8000-0000000000a3', 'eeeeeeee-0000-4000-8000-0000000000b3')],
  quarantined: [destroyed('c0c0c0c0-0000-4000-8000-0000000000a1', 'undrainable row: ValueError'),
                destroyed('c0c0c0c0-0000-4000-8000-0000000000a2', 'undrainable row: KeyError'),
                destroyed('c0c0c0c0-0000-4000-8000-0000000000a3', 'undrainable row: TypeError')],
  requests: [request('a1a1a1a1-0000-4000-8000-0000000000a1', 'a1a1a1a1'),
             request('a2a2a2a2-0000-4000-8000-0000000000a2', 'a2a2a2a2'),
             request('a3a3a3a3-0000-4000-8000-0000000000a3', 'a3a3a3a3')],
  floods: [flood('f1f1f1f1-0000-4000-8000-0000000000a1', 'f1f1f1f1'),
           flood('f2f2f2f2-0000-4000-8000-0000000000a2', 'f2f2f2f2'),
           flood('f3f3f3f3-0000-4000-8000-0000000000a3', 'f3f3f3f3')],
  unserved: [{ audience_idx: 0, status: 'unserved' }, { audience_idx: 1, status: 'unserved' },
             { audience_idx: 2, status: 'unserved' }],
  in_flight: [{ notice_id: 'aaaaaaaa-0000-4000-8000-0000000000a1', audience_idx: 5, state: 'notice_active' },
              { notice_id: 'aaaaaaaa-0000-4000-8000-0000000000a2', audience_idx: 6, state: 'notice_active' },
              { notice_id: 'aaaaaaaa-0000-4000-8000-0000000000a3', audience_idx: 7, state: 'notice_active' }],
  open_tasks: [{ task_id: 'bbbbbbbb-0000-4000-8000-0000000000a1', kind: 'waiting_card', opened_at: AT },
               { task_id: 'bbbbbbbb-0000-4000-8000-0000000000a2', kind: 'waiting_card', opened_at: AT },
               { task_id: 'bbbbbbbb-0000-4000-8000-0000000000a3', kind: 'waiting_card', opened_at: AT }],
}
type Lists = typeof LISTS
const withoutLast = (l: Lists): Lists => Object.fromEntries(
  Object.entries(l).map(([k, v]) => [k, (v as unknown[]).slice(0, -1)])) as Lists

function serve(l: Lists) {
  vi.spyOn(globalThis, 'fetch').mockImplementation((input) => {
    const url = String(input)
    if (url.endsWith('/dispatch')) {
      return Promise.resolve(json({ pages: l.pages, assignments: l.assignments, follow_ups: [], retired: [] }))
    }
    if (url.endsWith('/quarantine')) return Promise.resolve(json({ quarantined: l.quarantined }))
    if (url.endsWith('/record-requests')) {
      return Promise.resolve(json({ requests: l.requests, floods: l.floods, second_seat: true,
        reference_is: 'a reference for finding the request, never proof of identity' }))
    }
    if (url.endsWith(`/cards/${CARD}/holds`)) {
      return Promise.resolve(json({ card_id: CARD, overlay: 'none', live_overlays: [],
        unserved: l.unserved, in_flight: l.in_flight, open_tasks: l.open_tasks,
        correction_holds: [], rest_holds: [] }))
    }
    return Promise.resolve(json({ detail: `no ${url}` }, 404))
  })
}

/** The first row of each list, found by the identity it shows. */
const FIRSTS: Array<[string, (l: Lists) => string]> = [
  ['page', (l) => l.pages[0].subject_id],
  ['assignment', (l) => l.assignments[0].card_id],
  ['destroyed row', (l) => l.quarantined[0].reason],
  ['request', (l) => `Reference ${l.requests[0].reference}`],
  ['flood', (l) => `Flood ${l.floods[0].reference}:`],
  ['audience', () => 'audience 0'],
  ['notice', (l) => l.in_flight[0].notice_id],
  ['clock', (l) => l.open_tasks[0].task_id],
]

function firstRow(shows: string): Element {
  const rows = [...document.querySelectorAll('.esc, article, div.card.esccard')]
    .filter((r) => r.querySelector('button, input, select') !== null)
    .filter((r) => [...r.children].some((c) => (c.textContent || '').includes(shows)))
  // the innermost such row
  const inner = rows.filter((r) => !rows.some((o) => o !== r && r.contains(o)))
  expect(inner, shows).toHaveLength(1)
  return inner[0]
}

const useId = (v: string | null) => (v || '').split(/\s+/).map((t) => (/^_r_/.test(t) ? '<useId>' : t)).join(' ')
function wiring(row: Element): string[] {
  return [...row.querySelectorAll('button, input, select')].map((el) =>
    ['id', 'aria-labelledby', 'aria-describedby'].map((a) => `${a}=${useId(el.getAttribute(a))}`).join(' '))
}

async function mount(l: Lists) {
  serve(l)
  render(<main className="console">
    <Dispatch seat={SEAT} /><Quarantine seat={SEAT} /><RecordRequests seat={SEAT} />
    <Holds cardId={CARD} seat={SEAT} />
  </main>)
  await waitFor(() => {
    for (const [, shows] of FIRSTS) firstRow(shows(l))
  }, { timeout: 10000 })
  return Object.fromEntries(FIRSTS.map(([k, shows]) => [k, wiring(firstRow(shows(l)))]))
}

beforeEach(() => { vi.setSystemTime(NOW) })
afterEach(() => { cleanup(); vi.useRealTimers(); vi.restoreAllMocks() })

describe('issue 1090 review, confirm round: witness gaps', () => {
  it('the last row of every list leaves: the first row keeps every id it has and references', async () => {
    const before = await mount(LISTS)
    cleanup()
    vi.restoreAllMocks()
    const after = await mount(withoutLast(LISTS))
    for (const [k] of FIRSTS) expect(before[k].length, k).toBeGreaterThan(0)
    expect(after).toEqual(before)
  }, 60000)
})
