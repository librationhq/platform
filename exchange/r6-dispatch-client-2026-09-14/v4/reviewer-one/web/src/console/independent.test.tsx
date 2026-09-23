import { act, cleanup, fireEvent, render, waitFor } from '@testing-library/react'
import { afterEach, expect, it, vi } from 'vitest'
import { Dispatch } from './Dispatch'
import { completion, parseReview } from './dispatchReview'
import type { Intent, Review, Seat } from './dispatchReview'

const actor: Seat = { operator_id: '11111111-1111-4111-8111-111111111111', tenant_id: '22222222-2222-4222-8222-222222222222', handle: 'fictional-operator', display_name: 'Fictional Operator', seat: 'Example Campus · Fictional Operator' }
const time = '2026-09-14T12:00:00.123456Z'
const page = { page_id: '33333333-3333-4333-8333-333333333333', subject_kind: 'escalation_task', subject_id: '44444444-4444-4444-8444-444444444444', card_id: null, contact_ref: 'fictional-oncall', channel: 'seam', sent_at: time, ack_deadline: time, stale_sealed_at: null }
const assignment = { assignment_id: '55555555-5555-4555-8555-555555555555', card_id: '66666666-6666-4666-8666-666666666666', assignee_ref: actor.handle, assigned_at: time, ack_deadline: time }
const intent: Intent = { act: 'page_ack', id: page.page_id, actor, page, assignment: null, proposal: {} }
const reviewed: Review = { act: 'page_ack', actor, proposal: {}, commitment: 'a'.repeat(64), target: { page: { ...page, acked_at: null, acked_by: null }, card: null, assignment: null, assignee: null, resolve_after: null } }
const assignmentReview = { act: 'assignment_ack', actor, proposal: {}, commitment: 'b'.repeat(64), target: { page: null, assignment: { ...assignment, state: 'assigned' }, card: { card_id: assignment.card_id, base: 'active', resolve: 'owner_assigned', protect: 'none', overlay: 'none', prior_terminal: null, stale_pending: false }, assignee: null, resolve_after: 'acknowledged' } }
const response = (body: unknown, status = 200) => new Response(JSON.stringify(body), { status })
function deferred<T>() { let resolve!: (v: T) => void; const promise = new Promise<T>(yes => { resolve = yes }); return { resolve, promise } }
afterEach(() => { cleanup(); vi.restoreAllMocks() })

it.each(['prepare', 'final'])('redacts cached rows and cancels sibling review after a %s 401', async phase => {
  const calls: string[] = []
  vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
    const path = String(input); calls.push(path)
    if (!init?.method) return response({ pages: [page], assignments: [assignment] })
    if (path.includes('/assignments/')) return response(assignmentReview)
    if (path.endsWith('-review') && phase === 'final') return response(reviewed)
    return response({ detail: 'Session has expired.' }, 401)
  })
  const ui = render(<Dispatch seat={actor} />)
  fireEvent.click(await ui.findByRole('button', { name: 'Review assignment acknowledgment' }))
  const sibling = await ui.findByRole('button', { name: 'Acknowledge this assignment' })
  fireEvent.click(ui.getByRole('button', { name: 'Review page acknowledgment' }))
  if (phase === 'final') fireEvent.click(await ui.findByRole('button', { name: 'Acknowledge this page' }))
  await waitFor(() => expect(ui.container.textContent).toContain('no operator is signed in'))
  // No auth props change is required: the actual observed 401 is the invalidator.
  expect.soft(ui.container.textContent).not.toContain('fictional-oncall')
  expect.soft(ui.queryByRole('button', { name: 'Acknowledge this assignment' })).toBeNull()
  expect.soft(sibling.isConnected).toBe(false)
  fireEvent.click(sibling)
  expect(calls.filter(path => path === `/api/console/assignments/${assignment.assignment_id}/acknowledge`)).toHaveLength(0)
})

it('restores page-opener focus after cancelling pending preparation', async () => {
  let resolve!: (r: Response) => void
  const pending = new Promise<Response>(yes => { resolve = yes })
  vi.spyOn(globalThis, 'fetch').mockImplementation(async (_input, init) => init?.method ? pending : response({ pages: [page], assignments: [] }))
  const ui = render(<Dispatch seat={actor} />)
  const opener = await ui.findByRole('button', { name: 'Review page acknowledgment' })
  fireEvent.click(opener)
  const cancel = ui.getByRole('button', { name: 'Cancel review' })
  cancel.focus(); fireEvent.click(cancel)
  const afterCancellation = document.activeElement
  await act(async () => resolve(response(reviewed)))
  expect(ui.queryByRole('button', { name: 'Acknowledge this page' })).toBeNull()
  expect(afterCancellation).toBe(opener)
})

it('retains exact microsecond identity across nonzero UTC offsets and rejects one-microsecond drift', () => {
  const r = structuredClone(reviewed)
  r.target.page!.sent_at = '2026-09-14T17:30:00.123456+05:30'
  expect(parseReview(r, intent)).toEqual(r)
  r.target.page!.sent_at = '2026-09-14T17:30:00.123457+05:30'
  expect(() => parseReview(r, intent)).toThrow()
})

it('requires a reviewed placeholder identity and rejects reuse of the old reassignment identity', () => {
  const r = structuredClone(assignmentReview) as Review
  r.act = 'assign'; r.target.assignment = { ...assignment, state: 'unassigned', assignee_ref: null, assigned_at: null, ack_deadline: null }
  expect(completion({ assignment_id: page.page_id, assigned_by: actor.handle }, r)).toBeNull()
  expect(completion({ assignment_id: assignment.assignment_id, assigned_by: actor.handle }, r)).toContain('recorded')
  r.act = 'reassign'
  expect(completion({ assignment_id: assignment.assignment_id, reassigned_by: actor.handle }, r)).toBeNull()
})

it.each(['read', 'prepare', 'final'])('a current %s 401 revokes before waiting for its unreadable body', async stage => {
  let reads = 0
  const body = deferred<unknown>()
  const unauthorized = { status: 401, ok: false, json: () => body.promise } as Response
  vi.spyOn(globalThis, 'fetch').mockImplementation(async (_input, init) => {
    if (!init?.method) return ++reads === 1 ? response({ pages: [page], assignments: [] }) : unauthorized
    if (String(_input).endsWith('-review')) return stage === 'prepare' ? unauthorized : response(reviewed)
    return stage === 'final' ? unauthorized : response({ page_id: page.page_id, acknowledged_by: actor.handle })
  })
  const ui = render(<Dispatch seat={actor} />)
  fireEvent.click(await ui.findByRole('button', { name: 'Review page acknowledgment' }))
  if (stage !== 'prepare') fireEvent.click(await ui.findByRole('button', { name: 'Acknowledge this page' }))
  await waitFor(() => expect(ui.container.textContent).toContain('no operator is signed in'))
  expect(ui.container.textContent).not.toContain('fictional-oncall')
  expect(ui.queryAllByRole('button')).toHaveLength(0)
  expect(document.activeElement?.textContent).toContain('no operator is signed in')
  await act(async () => body.resolve({ detail: 'Body finally completed.' }))
  expect(ui.queryAllByRole('button')).toHaveLength(0)
})

it('late first-A GET body cannot replace a later A visit or its focused draft', async () => {
  const oldBody = deferred<unknown>(); let reads = 0
  vi.spyOn(globalThis, 'fetch').mockImplementation(async () => ++reads === 1
    ? { status: 200, ok: true, json: () => oldBody.promise } as Response
    : response({ pages: [{ ...page, contact_ref: 'current-visit-contact' }], assignments: [] }))
  const ui = render(<Dispatch seat={actor} />)
  await act(async () => { await Promise.resolve() })
  ui.rerender(<Dispatch seat={{ ...actor, handle: 'relief-operator' }} />)
  await ui.findByText('current-visit-contact')
  ui.rerender(<Dispatch seat={actor} />)
  const input = await ui.findByLabelText('The card to assign, by its id') as HTMLInputElement
  fireEvent.change(input, { target: { value: assignment.card_id } }); input.focus()
  await act(async () => oldBody.resolve({ pages: [page], assignments: [] }))
  expect(reads).toBe(3)
  expect(ui.queryByText('fictional-oncall')).toBeNull()
  expect(input.isConnected).toBe(true); expect(input.value).toBe(assignment.card_id); expect(document.activeElement).toBe(input)
})

it('GET-401 revocation survives a late completed action and a same-value seat rerender', async () => {
  const pending = deferred<Response>(); let reads = 0
  const spy = vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
    const path = String(input)
    if (!init?.method) return ++reads === 1 ? response({ pages: [page], assignments: [assignment] }) : response({ detail: 'expired' }, 401)
    if (path.includes('/pages/')) return path.endsWith('-review') ? response(reviewed) : pending.promise
    return path.endsWith('-review') ? response(assignmentReview) : response({ assignment_id: assignment.assignment_id, state: 'assignee_acknowledged', acknowledged_by: actor.handle })
  })
  const ui = render(<Dispatch seat={actor} />)
  fireEvent.click(await ui.findByRole('button', { name: 'Review page acknowledgment' }))
  fireEvent.click(await ui.findByRole('button', { name: 'Acknowledge this page' }))
  fireEvent.click(ui.getByRole('button', { name: 'Review assignment acknowledgment' }))
  fireEvent.click(await ui.findByRole('button', { name: 'Acknowledge this assignment' }))
  await waitFor(() => expect(ui.container.textContent).toContain('no operator is signed in'))
  await act(async () => pending.resolve(response({ page_id: page.page_id, acknowledged_by: actor.handle })))
  ui.rerender(<Dispatch seat={{ ...actor }} />)
  expect(reads).toBe(2); expect(ui.queryAllByRole('button')).toHaveLength(0)
  expect(ui.container.textContent).not.toContain('acknowledged by')
  expect(document.activeElement?.textContent).toContain('no operator is signed in')
  expect(spy.mock.calls.filter(([path, init]) => init?.method && !String(path).endsWith('-review'))).toHaveLength(2)
})

it('cancelling pending reassignment clears the draft and focuses its editable assignee field', async () => {
  const pending = deferred<Response>()
  const spy = vi.spyOn(globalThis, 'fetch').mockImplementation(async (_input, init) => init?.method ? pending.promise : response({ pages: [], assignments: [assignment] }))
  const ui = render(<Dispatch seat={actor} />)
  const input = await ui.findByLabelText('The seat that takes it now') as HTMLInputElement
  fireEvent.change(input, { target: { value: 'fictional-next' } })
  fireEvent.change(ui.getByLabelText('Why this passes to another seat, in your words'), { target: { value: 'Fictional reason' } })
  fireEvent.click(ui.getByRole('button', { name: 'Review reassignment' }))
  const cancel = ui.getByRole('button', { name: 'Cancel review' }); cancel.focus(); fireEvent.click(cancel)
  expect(document.activeElement).toBe(input); expect(input.value).toBe('')
  expect((ui.getByRole('button', { name: 'Review reassignment' }) as HTMLButtonElement).disabled).toBe(true)
  await act(async () => pending.resolve(response({})))
  expect(ui.queryByRole('button', { name: 'Reassign this case' })).toBeNull()
  expect(spy.mock.calls.filter(([path, init]) => init?.method && !String(path).endsWith('-review'))).toHaveLength(0)
})

it('settling an old action after revocation preserves focus moved to another console control', async () => {
  const pending = deferred<Response>(); let reads = 0
  vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
    const path = String(input)
    if (!init?.method) return ++reads === 1 ? response({ pages: [page], assignments: [assignment] }) : response({ detail: 'expired' }, 401)
    if (path.includes('/pages/')) return path.endsWith('-review') ? response(reviewed) : pending.promise
    return path.endsWith('-review') ? response(assignmentReview) : response({ assignment_id: assignment.assignment_id, state: 'assignee_acknowledged', acknowledged_by: actor.handle })
  })
  const ui = render(<><input aria-label="Unrelated console draft" /><Dispatch seat={actor} /></>)
  fireEvent.click(await ui.findByRole('button', { name: 'Review page acknowledgment' }))
  fireEvent.click(await ui.findByRole('button', { name: 'Acknowledge this page' }))
  fireEvent.click(ui.getByRole('button', { name: 'Review assignment acknowledgment' }))
  fireEvent.click(await ui.findByRole('button', { name: 'Acknowledge this assignment' }))
  await waitFor(() => expect(ui.container.textContent).toContain('no operator is signed in'))
  const elsewhere = ui.getByLabelText('Unrelated console draft') as HTMLInputElement
  fireEvent.change(elsewhere, { target: { value: 'Fictional continuing draft' } }); elsewhere.focus()
  expect(document.activeElement).toBe(elsewhere)
  await act(async () => pending.resolve(response({ page_id: page.page_id, acknowledged_by: actor.handle })))
  expect(elsewhere.value).toBe('Fictional continuing draft')
  expect(document.activeElement).toBe(elsewhere)
})

it.each([
  ['pending', false], ['pending', true], ['uncertain', false], ['uncertain', true], ['refused', false], ['refused', true],
] as const)('one %s page status survives sibling unmount with row return=%s without duplicate request or focus theft', async (kind, returns) => {
  const pending = deferred<Response>(); let reads = 0
  const finalPage = `/api/console/pages/${page.page_id}/acknowledge`
  const spy = vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
    const path = String(input)
    if (!init?.method) return response(++reads === 1 ? { pages: [page], assignments: [assignment] } : { pages: returns ? [page] : [], assignments: [] })
    if (path.includes('/pages/')) {
      if (path.endsWith('-review')) return response(reviewed)
      if (kind === 'pending') return pending.promise
      if (kind === 'uncertain') throw new Error('Fictional lost response')
      return response({ detail: 'Fictional current-record refusal' }, 409)
    }
    return path.endsWith('-review') ? response(assignmentReview) : response({ assignment_id: assignment.assignment_id, state: 'assignee_acknowledged', acknowledged_by: actor.handle })
  })
  const ui = render(<Dispatch seat={actor} />)
  fireEvent.click(await ui.findByRole('button', { name: 'Review page acknowledgment' }))
  fireEvent.click(await ui.findByRole('button', { name: 'Acknowledge this page' }))
  const text = kind === 'pending' ? 'Waiting for the action result.' : kind === 'uncertain' ? 'could not be verified' : 'This attempt was refused.'
  const namedStatuses = () => ui.queryAllByRole('status').filter(node => node.textContent?.includes(text))
  await waitFor(() => expect(namedStatuses()).toHaveLength(1))
  expect(namedStatuses()[0].closest('section')?.textContent).toContain(page.page_id)
  expect(document.activeElement).toBe(namedStatuses()[0])
  fireEvent.click(ui.getByRole('button', { name: 'Review assignment acknowledgment' }))
  fireEvent.click(await ui.findByRole('button', { name: 'Acknowledge this assignment' }))
  await waitFor(() => expect(reads).toBe(2))
  await waitFor(() => expect(ui.container.textContent).toContain('The dispatch record was reloaded.'))
  expect(namedStatuses()).toHaveLength(1)
  expect(namedStatuses()[0].textContent).toContain(page.page_id)
  expect(namedStatuses()[0].textContent).toContain(actor.display_name)
  expect(namedStatuses()[0].textContent).toContain(actor.seat)
  expect(document.activeElement?.textContent).toContain(`Assignment ${assignment.assignment_id} acknowledged by`)
  if (returns) expect((ui.getByRole('button', { name: 'Review page acknowledgment' }) as HTMLButtonElement).disabled).toBe(kind !== 'refused')
  expect(spy.mock.calls.filter(([url]) => url === finalPage)).toHaveLength(1)
  if (kind === 'pending') {
    await act(async () => pending.resolve(response({ detail: 'Fictional late refusal' }, 409)))
    const statuses = ui.queryAllByRole('status').filter(node => node.textContent?.includes('This attempt was refused.'))
    expect(statuses).toHaveLength(1); expect(statuses[0].textContent).toContain(page.page_id)
    expect(document.activeElement).toBe(statuses[0])
    expect(spy.mock.calls.filter(([url]) => url === finalPage)).toHaveLength(1)
  }
})

it.each(['Back to edit', 'Cancel review'])('unknown %s retains exactly one named focused status and does not reopen permission', async leave => {
  const spy = vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
    if (!init?.method) return response({ pages: [page], assignments: [] })
    if (String(input).endsWith('-review')) return response(reviewed)
    throw new Error('Fictional uncertain transport')
  })
  const ui = render(<Dispatch seat={actor} />)
  fireEvent.click(await ui.findByRole('button', { name: 'Review page acknowledgment' }))
  fireEvent.click(await ui.findByRole('button', { name: 'Acknowledge this page' }))
  await waitFor(() => expect(ui.container.textContent).toContain('could not be verified'))
  const button = ui.getByRole('button', { name: leave }); button.focus(); fireEvent.click(button)
  const statuses = ui.getAllByRole('status')
  expect(statuses).toHaveLength(1); expect(document.activeElement).toBe(statuses[0])
  expect(statuses[0].textContent).toContain(page.page_id); expect(statuses[0].textContent).toContain(actor.display_name)
  const opener = ui.getByRole('button', { name: 'Review page acknowledgment' }) as HTMLButtonElement
  expect(opener.disabled).toBe(true); fireEvent.click(opener)
  expect(spy.mock.calls.filter(([path, init]) => init?.method && !String(path).endsWith('-review'))).toHaveLength(1)
})

it('old inline ownership release and a late result cannot disclose context into another visit or steal its focus', async () => {
  const pending = deferred<Response>(); let reads = 0
  vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
    if (!init?.method) { reads++; return response({ pages: [page], assignments: [] }) }
    return String(input).endsWith('-review') ? response(reviewed) : pending.promise
  })
  const view = (seat: Seat) => <><input aria-label="Independent current draft" /><Dispatch seat={seat} /></>
  const ui = render(view(actor))
  fireEvent.click(await ui.findByRole('button', { name: 'Review page acknowledgment' }))
  fireEvent.click(await ui.findByRole('button', { name: 'Acknowledge this page' }))
  ui.rerender(view({ ...actor, handle: 'fictional-relief', display_name: 'Fictional Relief', seat: 'Example Campus · Fictional Relief' }))
  await ui.findByRole('button', { name: 'Review page acknowledgment' })
  const draft = ui.getByLabelText('Independent current draft') as HTMLInputElement
  fireEvent.change(draft, { target: { value: 'Fictional current work' } }); draft.focus()
  await act(async () => pending.resolve(response({ detail: 'Fictional refusal' }, 409)))
  expect(reads).toBe(2); expect(document.activeElement).toBe(draft); expect(draft.value).toBe('Fictional current work')
  expect(ui.container.textContent).not.toContain(actor.display_name)
  expect(ui.queryAllByRole('status').filter(node => node.textContent?.includes('This attempt was refused.'))).toHaveLength(0)
})
