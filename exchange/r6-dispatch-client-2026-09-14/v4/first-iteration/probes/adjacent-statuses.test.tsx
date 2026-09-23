import { act, cleanup, fireEvent, render, waitFor, within } from '@testing-library/react'
import axe from 'axe-core'
import { afterEach, describe, expect, it, vi } from 'vitest'
import { Dispatch } from '../overlays/candidate01/web/src/console/Dispatch'
import type { DispatchAssignment, DispatchPage, OpenDispatch, Seat } from '../overlays/candidate01/web/src/console/Dispatch'
import { isRecordedTime } from '../overlays/candidate01/web/src/console/dispatchReview'

const PAGE = 'cccccccc-0000-4000-8000-000000000001'
const ASSIGNMENT = 'dddddddd-0000-4000-8000-000000000001'
const NEW_ASSIGNMENT = 'dddddddd-0000-4000-8000-000000000002'
const CARD = 'eeeeeeee-0000-4000-8000-000000000001'
const SEAT: Seat = { operator_id: 'aaaaaaaa-0000-4000-8000-000000000001', tenant_id: 'bbbbbbbb-0000-4000-8000-000000000001', handle: 'dean-rivera', display_name: 'Dean Rivera', seat: 'Example Campus · Dean Rivera' }
const TIME = '2026-09-14T09:00:00.123456+05:30'
const COMMITMENT = 'a'.repeat(64)
const page = (over: Partial<DispatchPage> = {}): DispatchPage => ({ page_id: PAGE, subject_kind: 'escalation_task', subject_id: 'ffffffff-0000-4000-8000-000000000001', card_id: CARD, contact_ref: 'oncall-night', channel: 'seam', sent_at: TIME, ack_deadline: '2026-09-14T10:00:00+05:30', stale_sealed_at: null, ...over })
const assignment = (over: Partial<DispatchAssignment> = {}): DispatchAssignment => ({ assignment_id: ASSIGNMENT, card_id: CARD, assignee_ref: 'facilities-day', assigned_at: TIME, ack_deadline: '2026-09-14T10:00:00+05:30', ...over })
const lane = (over: Partial<OpenDispatch> = {}): OpenDispatch => ({ pages: [page()], assignments: [assignment()], ...over })
const card = { card_id: CARD, base: 'active', resolve: 'owner_assigned', protect: 'none', overlay: 'none', prior_terminal: null, stale_pending: false }
type Json = Record<string, any> // Fixtures intentionally mutate malformed wire values.
type Kind = 'page_ack' | 'assignment_ack' | 'on_behalf' | 'assign' | 'reassign'
const names: Record<Kind, [string, string]> = {
  page_ack: ['Review page acknowledgment', 'Acknowledge this page'], assignment_ack: ['Review assignment acknowledgment', 'Acknowledge this assignment'],
  on_behalf: ['Review acknowledgment closure', 'Close acknowledgment on their behalf'], assign: ['Review assignment', 'Assign this case'], reassign: ['Review reassignment', 'Reassign this case'],
}
const path = (kind: Kind) => kind === 'page_ack' ? `/api/console/pages/${PAGE}/acknowledge` : kind === 'assign' ? `/api/console/cards/${CARD}/assign` : `/api/console/assignments/${ASSIGNMENT}/${kind === 'assignment_ack' ? 'acknowledge' : kind === 'on_behalf' ? 'acknowledge-on-behalf' : 'reassign'}`
function review(kind: Kind, proposal: Json = {}, data = lane(), seat = SEAT): Json {
  return { act: kind, actor: { ...seat }, proposal, commitment: COMMITMENT,
    target: { page: kind === 'page_ack' ? { ...data.pages[0], acked_at: null, acked_by: null } : null,
      card: kind === 'page_ack' ? null : { ...card },
      assignment: ['assignment_ack', 'on_behalf', 'reassign'].includes(kind) ? { ...data.assignments[0], state: 'assigned' } : null,
      assignee: ['assign', 'reassign'].includes(kind) ? { handle: proposal.assignee_ref, active: true } : null,
      resolve_after: kind === 'page_ack' ? null : kind === 'assignment_ack' ? 'acknowledged' : 'owner_assigned' } }
}
function receipt(kind: Kind, actor = SEAT): Json {
  if (kind === 'page_ack') return { page_id: PAGE, acknowledged_by: actor.handle }
  if (kind === 'assignment_ack') return { assignment_id: ASSIGNMENT, state: 'assignee_acknowledged', acknowledged_by: actor.handle }
  if (kind === 'on_behalf') return { assignment_id: ASSIGNMENT, state: 'assignee_acknowledged', acknowledged_by: actor.handle, on_behalf_of: 'facilities-day' }
  return { assignment_id: NEW_ASSIGNMENT, [kind === 'assign' ? 'assigned_by' : 'reassigned_by']: actor.handle }
}
const response = (body: unknown, status = 200) => new Response(JSON.stringify(body), { status, headers: { 'Content-Type': 'application/json' } })
function deferred<T>() { let resolve!: (value: T) => void, reject!: (reason?: unknown) => void; const promise = new Promise<T>((yes, no) => { resolve = yes; reject = no }); return { promise, resolve, reject } }
type Options = { data?: OpenDispatch; seat?: Seat; read?: () => Promise<Response>; prepare?: (kind: Kind, body: Json) => Promise<Response>; final?: (kind: Kind, body: Json) => Promise<Response> }
function wire(options: Options = {}) {
  const data = options.data ?? lane(), seat = options.seat ?? SEAT
  return vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
    const url = String(input)
    if (!init?.method) return options.read ? options.read() : response(data)
    const kind = (Object.keys(names) as Kind[]).find(k => url === path(k) || url === `${path(k)}-review`)
    if (!kind) throw new Error(`Unexpected URL ${url}`)
    const body: Json = JSON.parse(String(init.body))
    if (url.endsWith('-review')) return options.prepare ? options.prepare(kind, body) : response(review(kind, body, data, seat))
    return options.final ? options.final(kind, body) : response(receipt(kind, seat))
  })
}
async function mount(options: Options = {}) {
  const fetch = wire(options)
  const ui = render(<main className="console"><Dispatch seat={options.seat ?? SEAT} /></main>)
  await ui.findByRole('button', { name: 'Review assignment' })
  return { ...ui, fetch }
}
function fill(ui: ReturnType<typeof render>, kind: Kind, reason = '  A named handoff reason  ') {
  if (kind === 'assign') fireEvent.change(ui.getByLabelText('The card to assign, by its id'), { target: { value: CARD } })
  if (kind === 'assign' || kind === 'reassign') fireEvent.change(ui.getByLabelText(kind === 'assign' ? 'The seat that takes it' : 'The seat that takes it now'), { target: { value: 'facilities-next' } })
  if (kind === 'on_behalf') fireEvent.change(ui.getByLabelText('Why you are closing this for facilities-day, in your words'), { target: { value: reason } })
  if (kind === 'reassign') fireEvent.change(ui.getByLabelText('Why this passes to another seat, in your words'), { target: { value: reason } })
}
async function open(ui: ReturnType<typeof render>, kind: Kind) {
  fireEvent.click(ui.getByRole('button', { name: names[kind][0] }))
  return await ui.findByRole('button', { name: names[kind][1] })
}
const finalCalls = (spy: ReturnType<typeof wire>) => spy.mock.calls.filter(([url, init]) => (init as RequestInit)?.method === 'POST' && !String(url).endsWith('-review'))
afterEach(() => { cleanup(); vi.restoreAllMocks() })


describe('adjacent status observation; counts are measurements, not acceptance floors', () => {
  it.each(['pending', 'uncertain', 'completed'] as const)('records actual %s DOM after a page attempt', async kind => {
    const pending = deferred<Response>()
    const ui = await mount({ final: () => kind === 'pending' ? pending.promise : kind === 'uncertain' ? Promise.reject(new TypeError('lost transport')) : Promise.resolve(response(receipt('page_ack'))) })
    fireEvent.click(await open(ui, 'page_ack'))
    if (kind === 'completed') await waitFor(() => expect(ui.container.textContent).toContain('The dispatch record was reloaded.'))
    if (kind === 'uncertain') await waitFor(() => expect(ui.container.textContent).not.toContain('Waiting for the action result.'))
    expect(finalCalls(ui.fetch)).toHaveLength(1)
    const statuses = ui.getAllByRole('status').map(node => ({ text: node.textContent, focused: node === document.activeElement }))
    console.log(JSON.stringify({ observation: kind, count: statuses.length, statuses }))
  })
})
