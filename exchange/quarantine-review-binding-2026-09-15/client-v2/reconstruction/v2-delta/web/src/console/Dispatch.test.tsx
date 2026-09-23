import { act, cleanup, fireEvent, render, waitFor, within } from '@testing-library/react'
import axe from 'axe-core'
import { afterEach, describe, expect, it, vi } from 'vitest'
import { Dispatch } from './Dispatch'
import type { DispatchAssignment, DispatchPage, OpenDispatch, Seat } from './Dispatch'
import { isRecordedTime } from './dispatchReview'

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

describe('baseline behavioral regressions', () => {
  it('hides a cached campus lane immediately on logout', async () => {
    const pending = deferred<Response>(); let reads = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation(async () => ++reads === 1 ? response(lane()) : pending.promise)
    const ui = render(<Dispatch seat={SEAT} />); await ui.findByText('oncall-night')
    ui.rerender(<Dispatch seat={null} />)
    expect(ui.queryByText('oncall-night')).toBeNull()
    await act(async () => pending.resolve(response({ detail: 'signed out' }, 401)))
  })
  it('rejects fractional minutes before any review or act', async () => {
    const fetch = wire(); const ui = render(<Dispatch seat={SEAT} />)
    const cardInput = await ui.findByLabelText('The card to assign, by its id')
    fireEvent.change(cardInput, { target: { value: CARD } })
    fireEvent.change(ui.getByLabelText('The seat that takes it'), { target: { value: 'facilities-next' } })
    const form = cardInput.closest<HTMLElement>('.escact')!
    fireEvent.change(within(form).getByLabelText('Minutes allowed to acknowledge'), { target: { value: '1.9' } })
    const button = ui.getByRole('button', { name: /^(Hold to assign the case|Review assignment)/ })
    expect((button as HTMLButtonElement).disabled).toBe(true)
    expect(finalCalls(fetch)).toHaveLength(0)
  })
  it('pointer down without release never performs a final act', async () => {
    const fetch = wire(); const ui = render(<Dispatch seat={SEAT} />)
    await ui.findByText('escalation_task')
    const button = ui.getByRole('button', { name: /^(Hold to acknowledge the page|Review page acknowledgment)/ })
    fireEvent.pointerDown(button)
    await act(async () => { await new Promise(resolve => setTimeout(resolve, 950)) })
    expect(finalCalls(fetch)).toHaveLength(0)
  })
})

describe('Dispatch read truths retained', () => {
  it('paints no loading fiction', () => { vi.spyOn(globalThis, 'fetch').mockReturnValue(new Promise(() => {})); const ui = render(<Dispatch seat={SEAT} />); expect(ui.container.innerHTML).toBe('') })
  it.each([null, {}, { pages: [] }, { assignments: [] }, false])('refuses incomplete successful reads: %j', async body => {
    vi.spyOn(globalThis, 'fetch').mockResolvedValue(response(body)); const ui = render(<Dispatch seat={SEAT} />)
    expect((await ui.findByRole('status')).textContent).toContain('the response could not be verified')
    expect(ui.queryByText(/Nothing waits/)).toBeNull()
  })
  it.each([401, 503])('keeps failed read %s out of calm', async status => {
    vi.spyOn(globalThis, 'fetch').mockResolvedValue(response({ detail: 'unavailable' }, status)); const ui = render(<Dispatch seat={SEAT} />)
    await ui.findByText('the dispatch lane could not be read'); expect(ui.queryByText(/Nothing waits/)).toBeNull()
  })
  it('shows calm only for both empty arrays and no unknown act', async () => {
    vi.spyOn(globalThis, 'fetch').mockResolvedValue(response(lane({ pages: [], assignments: [] })))
    const ui = render(<Dispatch seat={SEAT} />); await ui.findByText(/Nothing waits/)
  })
  it('renders complete rows and marks stale only from the server record for a witnessed seat', async () => {
    vi.spyOn(globalThis, 'fetch').mockResolvedValue(response(lane({ pages: [page({ stale_sealed_at: TIME })] })))
    const ui = render(<Dispatch seat={SEAT} />); await ui.findByText('escalation_task')
    expect(ui.container.querySelectorAll('.esc.high')).toHaveLength(1)
    expect(ui.getByText('oncall-night')).toBeTruthy(); expect(ui.getAllByText('facilities-day').length).toBeGreaterThan(0)
    expect(ui.getByRole('button', {name:'Review page acknowledgment'})).toBeTruthy()
  })
})

describe('five native untimed adapters', () => {
  it.each(Object.keys(names) as Kind[])('%s opens a distinct review, then sends its exact reviewed body once', async kind => {
    const data = kind === 'assignment_ack' ? lane({ assignments: [assignment({ assignee_ref: SEAT.handle })] }) : lane()
    const ui = await mount({ data }); fill(ui, kind)
    const final = await open(ui, kind)
    expect(finalCalls(ui.fetch)).toHaveLength(0)
    await waitFor(() => expect(document.activeElement?.textContent).toBe(names[kind][0]))
    const section = final.closest('section')!
    expect(within(section).getByText(`${SEAT.display_name} (${SEAT.handle}) · ${SEAT.seat}`)).toBeTruthy()
    if (kind === 'assignment_ack') { expect(within(section).getByText('Resulting resolve state')).toBeTruthy(); expect(within(section).getByText('acknowledged', { exact: true })).toBeTruthy() }
    if (kind === 'on_behalf' || kind === 'reassign') expect(section.textContent).toContain('  A named handoff reason  ')
    if (kind === 'assign' || kind === 'reassign') expect(section.textContent).toContain('Within 30 minutes of assignment')
    act(() => { final.click(); final.click() })
    await waitFor(() => expect(finalCalls(ui.fetch)).toHaveLength(1))
    const proposal = kind === 'on_behalf' ? { reason: '  A named handoff reason  ' } : kind === 'assign' ? { assignee_ref: 'facilities-next', ack_minutes: 30 } : kind === 'reassign' ? { assignee_ref: 'facilities-next', ack_minutes: 30, reason: '  A named handoff reason  ' } : {}
    expect(finalCalls(ui.fetch)[0][0]).toBe(path(kind))
    expect(JSON.parse(String((finalCalls(ui.fetch)[0][1] as RequestInit).body))).toEqual({ ...proposal, review_commitment: COMMITMENT })
    await waitFor(() => expect(ui.container.textContent).toContain('The dispatch record was reloaded.'))
    expect((document.activeElement as HTMLElement).getAttribute('role')).toBe('status')
    expect(document.activeElement?.textContent).toContain(SEAT.handle)
  })
  it('pointer down, waiting, and Enter in an input cannot commit', async () => {
    const ui = await mount(); fill(ui, 'assign')
    fireEvent.keyDown(ui.getByLabelText('The card to assign, by its id'), { key: 'Enter' })
    fireEvent.pointerDown(ui.getByRole('button', { name: 'Review assignment' }))
    await new Promise(resolve => setTimeout(resolve, 950))
    expect(ui.fetch.mock.calls.filter(([, init]) => init?.method === 'POST')).toHaveLength(0)
  })
  it.each(['0', '-1', '1.9', '30tail', '1e3', '525601', '9007199254740993', '', ' 30 '])('does not truncate or reinterpret minutes %j', async value => {
    const ui = await mount(); fill(ui, 'assign')
    const cardForm = ui.getByLabelText('The card to assign, by its id').closest<HTMLElement>('.escact')!
    fireEvent.change(within(cardForm).getByLabelText('Minutes allowed to acknowledge'), { target: { value } })
    expect((ui.getByRole('button', { name: 'Review assignment' }) as HTMLButtonElement).disabled).toBe(true)
    expect(finalCalls(ui.fetch)).toHaveLength(0)
  })
  it.each(['1', '525600'])('reviews exact valid minutes %s', async value => {
    const ui = await mount(); fill(ui, 'reassign')
    const form = ui.getByLabelText('The seat that takes it now').closest<HTMLElement>('.escact')!
    fireEvent.change(within(form).getByLabelText('Minutes allowed to acknowledge'), { target: { value } })
    await open(ui, 'reassign'); expect(ui.getByText(`Within ${value} minutes of assignment`)).toBeTruthy()
  })
  it.each(['on_behalf', 'reassign'] as Kind[])('%s requires visible reason while other acts have none', async kind => {
    const ui = await mount(); fill(ui, kind, '\u200B\u200D')
    expect((ui.getByRole('button', { name: names[kind][0] }) as HTMLButtonElement).disabled).toBe(true)
    expect(ui.queryAllByLabelText(/Why /)).toHaveLength(2)
  })
  it.each(['Back to edit', 'Cancel review'])('%s sends no final act; back preserves and cancel clears reason', async label => {
    const ui = await mount(); fill(ui, 'on_behalf'); const final = await open(ui, 'on_behalf')
    fireEvent.click(within(final.closest('section')!).getByRole('button', { name: label }))
    expect(finalCalls(ui.fetch)).toHaveLength(0)
    expect((ui.getByLabelText('Why you are closing this for facilities-day, in your words') as HTMLInputElement).value).toBe(label === 'Back to edit' ? '  A named handoff reason  ' : '')
  })
  it('invalidates a reviewed proposal even when text changes back', async () => {
    const ui = await mount(); fill(ui, 'reassign'); const final = await open(ui, 'reassign')
    const input = ui.getByLabelText('Why this passes to another seat, in your words')
    fireEvent.change(input, { target: { value: 'another reason' } }); fireEvent.change(input, { target: { value: '  A named handoff reason  ' } })
    expect((final as HTMLButtonElement).disabled).toBe(true); fireEvent.click(final); expect(finalCalls(ui.fetch)).toHaveLength(0)
  })
  it.each(['operator_id', 'handle', 'display_name', 'tenant_id', 'seat'])('invalidates after acting identity %s changes', async field => {
    const ui = await mount(); const final = await open(ui, 'page_ack')
    ui.rerender(<main className="console"><Dispatch seat={{ ...SEAT, [field]: field.endsWith('_id') ? NEW_ASSIGNMENT : 'changed-seat' }} /></main>)
    expect(ui.queryByRole('button', { name: names.page_ack[1] })).toBeNull(); fireEvent.click(final); expect(finalCalls(ui.fetch)).toHaveLength(0)
  })
  it('focuses preparation status with Cancel next and ignores its late response after cancellation', async () => {
    const waiting = deferred<Response>(); const ui = await mount({ prepare: () => waiting.promise })
    fill(ui, 'on_behalf'); fireEvent.click(ui.getByRole('button', { name: names.on_behalf[0] }))
    expect(document.activeElement?.textContent).toBe('Reading the current record for review.')
    fireEvent.click(ui.getByRole('button', { name: 'Cancel review' }))
    await act(async () => waiting.resolve(response(review('on_behalf', { reason: '  A named handoff reason  ' }))))
    expect(ui.queryByRole('button', { name: names.on_behalf[1] })).toBeNull(); expect(finalCalls(ui.fetch)).toHaveLength(0)
  })
})

describe('wire truth and preserved outcomes', () => {
  it.each(['pending', 'uncertain'] as const)('presents one named %s result in the original reviewed row', async state => {
    const pending = deferred<Response>()
    const ui = await mount({ final: () => state === 'pending' ? pending.promise : Promise.reject(new Error('lost transport')) })
    const final = await open(ui, 'page_ack'); fireEvent.click(final)
    if (state === 'uncertain') await waitFor(() => expect(ui.container.textContent).toContain('could not be verified'))
    const statuses = ui.getAllByRole('status')
    expect(statuses).toHaveLength(1); expect(document.activeElement).toBe(statuses[0])
    expect(statuses[0].textContent).toContain(PAGE); expect(statuses[0].textContent).toContain(`${SEAT.display_name} (${SEAT.handle})`)
    expect(final.closest('section')!.contains(statuses[0])).toBe(true)
    expect(ui.getAllByText(state === 'pending' ? /Waiting for / : /could not be verified/)).toHaveLength(1)
    fireEvent.click(final); expect(finalCalls(ui.fetch)).toHaveLength(1)
  })
  it.each(['Back to edit', 'Cancel review'])('keeps its one named unknown result and lock after %s', async control => {
    const ui = await mount({ final: async () => { throw new Error('lost transport') } })
    fireEvent.click(await open(ui, 'page_ack')); await waitFor(() => expect(ui.container.textContent).toContain('could not be verified'))
    fireEvent.click(ui.getByRole('button', { name: control }))
    const statuses = ui.getAllByRole('status')
    expect(statuses).toHaveLength(1); expect(statuses[0].textContent).toContain(PAGE)
    expect(document.activeElement).toBe(statuses[0])
    expect(statuses[0].textContent).toContain(`${SEAT.display_name} (${SEAT.handle})`)
    expect(ui.getAllByText(/could not be verified/)).toHaveLength(1)
    const opener = ui.getByRole('button', { name: names.page_ack[0] }) as HTMLButtonElement
    expect(opener.disabled).toBe(true); fireEvent.click(opener); expect(finalCalls(ui.fetch)).toHaveLength(1)
  })
  it.each([['pending', 'absent'], ['pending', 'remounted'], ['uncertain', 'absent'], ['uncertain', 'remounted']] as const)('retains one named %s result with its row %s after sibling success', async (state, row) => {
    const pending = deferred<Response>(), reread = deferred<Response>(); let reads = 0
    const ui = await mount({ read: () => ++reads === 1 ? Promise.resolve(response(lane())) : reread.promise,
      final: kind => kind === 'page_ack' ? state === 'pending' ? pending.promise : Promise.reject(new Error('lost transport')) : Promise.resolve(response(receipt(kind))) })
    fireEvent.click(await open(ui, 'page_ack'))
    if (state === 'uncertain') await waitFor(() => expect(ui.container.textContent).toContain('could not be verified'))
    fill(ui, 'reassign'); fireEvent.click(await open(ui, 'reassign'))
    await waitFor(() => expect(ui.queryByRole('button', { name: names.page_ack[1] })).toBeNull())
    await act(async () => reread.resolve(response(row === 'absent' ? lane({ pages: [], assignments: [] }) : lane())))
    const matcher = state === 'pending' ? /Waiting for / : /could not be verified/
    const statuses = ui.getAllByRole('status').filter(node => matcher.test(node.textContent ?? ''))
    expect(statuses).toHaveLength(1); expect(statuses[0].textContent).toContain(PAGE)
    expect(statuses[0].textContent).toContain(`${SEAT.display_name} (${SEAT.handle})`)
    expect(ui.getAllByText(matcher)).toHaveLength(1)
    expect(document.activeElement?.textContent).toContain(`Case ${CARD} reassigned by`)
    expect(ui.queryByText(/Nothing waits/)).toBeNull()
    if (row === 'remounted') {
      const opener = ui.getByRole('button', { name: names.page_ack[0] }) as HTMLButtonElement
      expect(opener.disabled).toBe(true); fireEvent.click(opener)
    }
    expect(finalCalls(ui.fetch)).toHaveLength(2)
  })
  it('releasing an old identity refusal preserves focus and text in an independent new draft', async () => {
    const nextRead = deferred<Response>(); let reads = 0
    const fetch = wire({ read: () => ++reads === 1 ? Promise.resolve(response(lane())) : nextRead.promise,
      final: async () => response({ detail: 'The reviewed record changed.' }, 409) })
    const view = (seat: Seat) => <main><label>New draft<input /></label><Dispatch seat={seat} /></main>
    const ui = render(view(SEAT)); await ui.findByRole('button', { name: names.page_ack[0] })
    fireEvent.click(await open(ui, 'page_ack'))
    await waitFor(() => expect(ui.container.textContent).toContain('This attempt was refused.'))
    const draft = ui.getByLabelText('New draft') as HTMLInputElement
    fireEvent.change(draft, { target: { value: 'Unfinished independent note' } }); draft.focus()
    ui.rerender(view({ ...SEAT, handle: 'new-operator', display_name: 'New Operator', seat: 'Example Campus · New Operator' }))
    expect(document.activeElement).toBe(draft); expect(draft.value).toBe('Unfinished independent note')
    expect(ui.queryByText(/This attempt was refused\./)).toBeNull()
    await act(async () => nextRead.resolve(response(lane())))
    expect(document.activeElement).toBe(draft); expect(draft.value).toBe('Unfinished independent note')
    expect(ui.queryByText(/This attempt was refused\./)).toBeNull(); expect(finalCalls(fetch)).toHaveLength(1)
  })
  it('presents one visible accessible refusal in the remaining reviewed row, with focus and reviewed context', async () => {
    const ui = await mount({ final: async () => response({ detail: 'The reviewed record changed.' }, 409) })
    const final = await open(ui, 'page_ack'); fireEvent.click(final)
    await waitFor(() => expect(ui.container.textContent).toContain('This attempt was refused.'))
    const statuses = ui.getAllByRole('status').filter(node => node.textContent?.includes('This attempt was refused.'))
    expect(statuses).toHaveLength(1)
    expect(ui.getAllByText(/This attempt was refused\./)).toHaveLength(1)
    expect(document.activeElement).toBe(statuses[0])
    const reviewSection = final.closest('section')!
    expect(reviewSection.textContent).toContain(PAGE); expect(reviewSection.textContent).toContain(`${SEAT.display_name} (${SEAT.handle})`)
    expect(reviewSection.contains(statuses[0])).toBe(true)
    fireEvent.click(final); expect(finalCalls(ui.fetch)).toHaveLength(1)
    fireEvent.click(ui.getByRole('button', { name: 'Back to edit' }))
    const reopened = await open(ui, 'page_ack')
    expect((reopened as HTMLButtonElement).disabled).toBe(false); expect(finalCalls(ui.fetch)).toHaveLength(1)
  })
  it('a refusal arriving after row disappearance has one focused retained status with reviewed target and actor', async () => {
    const pending = deferred<Response>(); let reads = 0
    const ui = await mount({ read: async () => response(++reads === 1 ? lane() : lane({ pages: [], assignments: [] })),
      final: kind => kind === 'page_ack' ? pending.promise : Promise.resolve(response(receipt(kind))) })
    fireEvent.click(await open(ui, 'page_ack')); fill(ui, 'reassign'); fireEvent.click(await open(ui, 'reassign'))
    await waitFor(() => expect(ui.queryByRole('button', { name: names.page_ack[1] })).toBeNull())
    await act(async () => pending.resolve(response({ detail: 'The reviewed record changed.' }, 409)))
    const statuses = ui.getAllByRole('status').filter(node => node.textContent?.includes('This attempt was refused.'))
    expect(statuses).toHaveLength(1); expect(document.activeElement).toBe(statuses[0])
    expect(statuses[0].textContent).toContain(PAGE); expect(statuses[0].textContent).toContain(`${SEAT.display_name} (${SEAT.handle})`)
    expect(ui.container.textContent).not.toContain(`Page ${PAGE} acknowledged by`)
    expect(finalCalls(ui.fetch).filter(([url]) => url === path('page_ack'))).toHaveLength(1)
  })
  it.each(['absent', 'remounted'])('a retained refusal survives a sibling reread with its row %s without duplication or focus theft', async presence => {
    const reread = deferred<Response>(); let reads = 0
    const ui = await mount({ read: async () => ++reads === 1 ? response(lane()) : reread.promise,
      final: async kind => kind === 'page_ack' ? response({ detail: 'The reviewed record changed.' }, 409) : response(receipt(kind)) })
    fireEvent.click(await open(ui, 'page_ack')); await waitFor(() => expect(ui.container.textContent).toContain('This attempt was refused.'))
    fill(ui, 'reassign'); fireEvent.click(await open(ui, 'reassign'))
    await waitFor(() => expect(ui.queryByRole('button', { name: names.page_ack[1] })).toBeNull())
    await act(async () => reread.resolve(response(presence === 'absent' ? lane({ pages: [], assignments: [] }) : lane())))
    const statuses = ui.getAllByRole('status').filter(node => node.textContent?.includes('This attempt was refused.'))
    expect(statuses).toHaveLength(1); expect(statuses[0].textContent).toContain(PAGE)
    expect(statuses[0].textContent).toContain(`${SEAT.display_name} (${SEAT.handle})`)
    expect(document.activeElement?.textContent).toContain(`Case ${CARD} reassigned by`)
    expect(finalCalls(ui.fetch)).toHaveLength(2)
    if (presence === 'remounted') expect((ui.getByRole('button', { name: names.page_ack[0] }) as HTMLButtonElement).disabled).toBe(false)
  })
  it.each(['completed', 'refused', 'uncertain'])('a late %s record after revocation cannot steal focus from session recovery', async outcome => {
    const pending = deferred<Response>(); let reads = 0
    const fetch = wire({ read: async () => { reads++; return response(lane()) },
      prepare: async (kind, body) => kind === 'assign' ? response({ detail: 'signed out' }, 401) : response(review(kind, body)),
      final: () => pending.promise })
    const ui = render(<><input aria-label="Fictional sign-in recovery" /><Dispatch seat={SEAT} /></>)
    await ui.findByRole('button', { name: names.page_ack[0] })
    fireEvent.click(await open(ui, 'page_ack'))
    fill(ui, 'assign'); fireEvent.click(ui.getByRole('button', { name: names.assign[0] }))
    await ui.findByText('the dispatch lane could not be read')
    expect(document.activeElement?.textContent).toContain('no operator is signed in')
    const recovery = ui.getByLabelText('Fictional sign-in recovery') as HTMLInputElement
    fireEvent.change(recovery, { target: { value: 'fictional-recovery-draft' } }); recovery.focus()
    await act(async () => {
      if (outcome === 'uncertain') pending.reject(new Error('lost response'))
      else pending.resolve(outcome === 'refused' ? response({ detail: 'refused' }, 409) : response(receipt('page_ack')))
    })
    expect(document.activeElement).toBe(recovery); expect(recovery.value).toBe('fictional-recovery-draft')
    expect(recovery.isConnected).toBe(true); expect(reads).toBe(1)
    expect(ui.container.textContent).not.toContain('oncall-night'); expect(ui.container.textContent).not.toContain('Dean Rivera')
    expect(ui.queryAllByRole('button')).toHaveLength(0); expect(finalCalls(fetch)).toHaveLength(1)
  })
  it.each(['prepare', 'confirm'])('current %s 401 removes an already-open sibling final and prevents its request', async stage => {
    const data = lane({ assignments: [assignment({ assignee_ref: SEAT.handle })] })
    const ui = await mount({ data, prepare: async (kind, body) => kind === 'page_ack' && stage === 'prepare' ? response({ detail: 'Session has expired.' }, 401) : response(review(kind, body, data)),
      final: async kind => kind === 'page_ack' ? response({ detail: 'Session has expired.' }, 401) : response(receipt(kind)) })
    const sibling = await open(ui, 'assignment_ack') as HTMLButtonElement
    fireEvent.click(ui.getByRole('button', { name: names.page_ack[0] }))
    if (stage === 'confirm') fireEvent.click(await ui.findByRole('button', { name: names.page_ack[1] }))
    await ui.findByText('the dispatch lane could not be read')
    expect(ui.queryByRole('button', { name: names.assignment_ack[1] })).toBeNull()
    expect(sibling.isConnected).toBe(false)
    fireEvent.click(sibling)
    expect(finalCalls(ui.fetch).filter(([url]) => url === path('assignment_ack'))).toHaveLength(0)
    expect(ui.container.textContent).not.toContain('oncall-night')
  })
  it('a current 401 also invalidates an in-flight sibling preparation response', async () => {
    const pending = deferred<Response>(), data = lane({ assignments: [assignment({ assignee_ref: SEAT.handle })] })
    const ui = await mount({ data, prepare: async kind => kind === 'assignment_ack' ? pending.promise : response({ detail: 'Session has expired.' }, 401) })
    fireEvent.click(ui.getByRole('button', { name: names.assignment_ack[0] }))
    fireEvent.click(ui.getByRole('button', { name: names.page_ack[0] }))
    await ui.findByText('the dispatch lane could not be read')
    await act(async () => pending.resolve(response(review('assignment_ack', {}, data))))
    expect(ui.queryAllByRole('button')).toHaveLength(0); expect(finalCalls(ui.fetch)).toHaveLength(0)
    expect(ui.container.textContent).not.toContain('Dean Rivera')
  })
  it.each(['prepare', 'confirm'])('current %s 401 revokes every cached/review control and focuses the existing admission', async stage => {
    const ui = await mount({ prepare: async (kind, body) => stage === 'prepare' ? response({ detail: 'signed out' }, 401) : response(review(kind, body)), final: async () => response({ detail: 'signed out' }, 401) })
    fireEvent.click(ui.getByRole('button', { name: names.page_ack[0] }))
    if (stage === 'confirm') fireEvent.click(await ui.findByRole('button', { name: names.page_ack[1] }))
    await waitFor(() => expect(ui.container.textContent).toMatch(/no operator is signed in|signed out/))
    expect(ui.container.textContent).not.toContain('oncall-night'); expect(ui.container.textContent).not.toContain('Dean Rivera')
    expect(ui.container.textContent).toContain('no operator is signed in')
    expect(ui.queryAllByRole('button')).toHaveLength(0)
    expect(document.activeElement?.textContent).toContain('no operator is signed in')
    expect(ui.fetch.mock.calls.filter(([, init]) => !init?.method)).toHaveLength(1)
  })
  it.each(['prepare', 'confirm'])('an old-visit %s 401 cannot revoke the current visit', async stage => {
    const pending = deferred<Response>(); let reads = 0
    const ui = await mount({ read: async () => { reads++; return response(lane()) }, prepare: async (kind, body) => stage === 'prepare' ? pending.promise : response(review(kind, body)), final: () => pending.promise })
    fireEvent.click(ui.getByRole('button', { name: names.page_ack[0] }))
    if (stage === 'confirm') fireEvent.click(await ui.findByRole('button', { name: names.page_ack[1] }))
    ui.rerender(<main className="console"><Dispatch seat={{ ...SEAT, operator_id: NEW_ASSIGNMENT, handle: 'relief', display_name: 'Fictional Relief' }} /></main>)
    const input = await ui.findByLabelText('The card to assign, by its id') as HTMLInputElement
    fireEvent.change(input, { target: { value: CARD } }); input.focus()
    await act(async () => pending.resolve(response({ detail: 'signed out' }, 401)))
    expect(input.isConnected).toBe(true); expect(input.value).toBe(CARD); expect(document.activeElement).toBe(input)
    expect(ui.queryByText('the dispatch lane could not be read')).toBeNull(); expect(reads).toBe(2)
  })
  it('A to B to A is a fresh visit that an older successful callback cannot refresh or focus', async () => {
    const pending = deferred<Response>(); let reads = 0
    const ui = await mount({ read: async () => { reads++; return response(lane()) }, final: () => pending.promise })
    fireEvent.click(await open(ui, 'page_ack'))
    ui.rerender(<main className="console"><Dispatch seat={{ ...SEAT, handle: 'relief', display_name: 'Relief' }} /></main>)
    await ui.findByLabelText('The card to assign, by its id')
    ui.rerender(<main className="console"><Dispatch seat={SEAT} /></main>)
    const input = await ui.findByLabelText('The card to assign, by its id') as HTMLInputElement
    fireEvent.change(input, { target: { value: CARD } }); input.focus()
    await act(async () => pending.resolve(response(receipt('page_ack'))))
    expect(reads).toBe(3); expect(input.isConnected).toBe(true); expect(input.value).toBe(CARD); expect(document.activeElement).toBe(input)
    expect(ui.container.textContent).not.toContain(`Page ${PAGE} acknowledged by`)
    expect((ui.getByRole('button', { name: names.page_ack[0] }) as HTMLButtonElement).disabled).toBe(true)
  })
  it('A to B to A does not let the first A visit revoke the later A visit', async () => {
    const pending = deferred<Response>(); let reads = 0
    const ui = await mount({ read: async () => { reads++; return response(lane()) }, prepare: () => pending.promise })
    fireEvent.click(ui.getByRole('button', { name: names.page_ack[0] }))
    ui.rerender(<main className="console"><Dispatch seat={{ ...SEAT, handle: 'relief' }} /></main>)
    await ui.findByLabelText('The card to assign, by its id')
    ui.rerender(<main className="console"><Dispatch seat={SEAT} /></main>)
    const input = await ui.findByLabelText('The card to assign, by its id') as HTMLInputElement
    fireEvent.change(input, { target: { value: CARD } }); input.focus()
    await act(async () => pending.resolve(response({ detail: 'signed out' }, 401)))
    expect(reads).toBe(3); expect(input.isConnected).toBe(true); expect(document.activeElement).toBe(input)
    expect(ui.queryByText('the dispatch lane could not be read')).toBeNull()
  })
  it.each(['prepare', 'confirm'])('current %s 401 prevents an older pending GET from restoring private data', async stage => {
    const unauthorized = deferred<Response>(), reread = deferred<Response>(); let reads = 0
    const ui = await mount({ read: async () => ++reads === 1 ? response(lane()) : reread.promise,
      prepare: async (kind, body) => kind === 'page_ack' && stage === 'prepare' ? unauthorized.promise : response(review(kind, body)),
      final: kind => kind === 'page_ack' ? unauthorized.promise : Promise.resolve(response(receipt(kind))) })
    fireEvent.click(ui.getByRole('button', { name: names.page_ack[0] }))
    if (stage === 'confirm') fireEvent.click(await ui.findByRole('button', { name: names.page_ack[1] }))
    fill(ui, 'reassign'); fireEvent.click(await open(ui, 'reassign'))
    await waitFor(() => expect(reads).toBe(2))
    await act(async () => unauthorized.resolve(response({ detail: 'signed out' }, 401)))
    await waitFor(() => expect(ui.container.textContent).toMatch(/no operator is signed in|signed out/))
    await act(async () => reread.resolve(response(lane())))
    expect(ui.container.textContent).not.toContain('oncall-night'); expect(ui.queryAllByRole('button')).toHaveLength(0)
    expect(reads).toBe(2)
  })
  it('a successful late sibling after a current 401 cannot refetch or clear revocation', async () => {
    const unauthorized = deferred<Response>(), sibling = deferred<Response>(); let reads = 0
    const ui = await mount({ read: async () => { reads++; return response(lane()) }, final: kind => kind === 'page_ack' ? unauthorized.promise : sibling.promise })
    fireEvent.click(await open(ui, 'page_ack')); fill(ui, 'reassign'); fireEvent.click(await open(ui, 'reassign'))
    await act(async () => unauthorized.resolve(response({ detail: 'signed out' }, 401)))
    await waitFor(() => expect(ui.container.textContent).toMatch(/no operator is signed in|signed out/))
    await act(async () => sibling.resolve(response(receipt('reassign'))))
    expect(reads).toBe(1); expect(ui.queryAllByRole('button')).toHaveLength(0)
    expect(document.activeElement?.textContent).toContain('no operator is signed in')
    ui.rerender(<main className="console"><Dispatch seat={{ ...SEAT }} /></main>)
    expect(reads).toBe(1); expect(ui.queryAllByRole('button')).toHaveLength(0)
  })
  it.each(['page_ack', 'assignment_ack'] as Kind[])('cancelling a pending %s review returns focus to its enabled native opener without a final POST', async kind => {
    const pending = deferred<Response>()
    const data = kind === 'assignment_ack' ? lane({ assignments: [assignment({ assignee_ref: SEAT.handle })] }) : lane()
    const ui = await mount({ data, prepare: () => pending.promise })
    const opener = ui.getByRole('button', { name: names[kind][0] }) as HTMLButtonElement
    opener.focus(); fireEvent.click(opener)
    const cancel = ui.getByRole('button', { name: 'Cancel review' }); cancel.focus(); fireEvent.click(cancel)
    await waitFor(() => expect(document.activeElement).toBe(opener))
    expect(opener.disabled).toBe(false); expect(opener.tagName).toBe('BUTTON'); expect(opener.tabIndex).toBe(0)
    await act(async () => pending.resolve(response(review(kind, {}, data))))
    expect(ui.queryByRole('button', { name: names[kind][1] })).toBeNull(); expect(finalCalls(ui.fetch)).toHaveLength(0)
  })
  it('preserves the application refusal explanation without displaying parser internals', async () => {
    const ui = await mount({ prepare: async () => response({ detail: 'The proposed seat is not active.' }, 409) })
    fill(ui, 'assign'); fireEvent.click(ui.getByRole('button', { name: names.assign[0] }))
    await ui.findByText('The review is unavailable. The proposed seat is not active.')
    expect(finalCalls(ui.fetch)).toHaveLength(0)
  })
  it('keeps unknown status and its no-retry latch through a sibling reread failure', async () => {
    let reads = 0
    const ui = await mount({ read: async () => ++reads === 1 ? response(lane()) : response({ detail: 'temporarily offline' }, 503), final: async kind => {
      if (kind === 'page_ack') throw new Error('lost'); return response(receipt(kind))
    } })
    fireEvent.click(await open(ui, 'page_ack')); await waitFor(() => expect(ui.container.textContent).toContain('could not be verified'))
    fill(ui, 'reassign'); fireEvent.click(await open(ui, 'reassign'))
    await ui.findByText('the dispatch lane could not be read')
    expect(ui.container.textContent).toContain('could not be verified')
    expect(ui.container.textContent).toContain('The dispatch record could not be reloaded.')
    expect(ui.queryByText(/Nothing waits/)).toBeNull()
    expect(finalCalls(ui.fetch)).toHaveLength(2)
  })
  it('waits to read until a full signed-in seat arrives', async () => {
    let reads = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation(async () => (reads++, response(lane())))
    const ui = render(<Dispatch seat={null} />); await ui.findByText('the dispatch lane could not be read')
    ui.rerender(<Dispatch seat={SEAT} />)
    await ui.findByRole('button', { name: names.page_ack[0] }); expect(reads).toBe(1)
  })
  it('logout immediately hides cached rows and a late successful act under the old seat', async () => {
    const pending = deferred<Response>(); let reads = 0
    const ui = await mount({ read: async () => ++reads === 1 ? response(lane()) : response({ detail: 'signed out' }, 401), final: () => pending.promise })
    fireEvent.click(await open(ui, 'page_ack'))
    ui.rerender(<main className="console"><Dispatch seat={null} /></main>)
    expect(ui.container.textContent).not.toContain('oncall-night'); expect(ui.container.textContent).not.toContain('Dean Rivera')
    await act(async () => pending.resolve(response(receipt('page_ack'))))
    await ui.findByText('the dispatch lane could not be read')
    expect(ui.container.textContent).not.toContain('Dean Rivera'); expect(ui.queryByRole('button', { name: names.page_ack[0] })).toBeNull()
  })
  it('ignores an old-campus read that answers after a new-campus read', async () => {
    const old = deferred<Response>(); let reads = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation(async () => ++reads === 1 ? old.promise : response(lane({ pages: [page({ contact_ref: 'new-campus-contact' })] })))
    const ui = render(<Dispatch seat={SEAT} />)
    ui.rerender(<Dispatch seat={{ ...SEAT, tenant_id: NEW_ASSIGNMENT, seat: 'Another Fictional Campus' }} />)
    await ui.findByText('new-campus-contact')
    await act(async () => old.resolve(response(lane())))
    expect(ui.queryByText('oncall-night')).toBeNull(); expect(ui.getByText('new-campus-contact')).toBeTruthy()
  })
  it('retains the same-campus unknown lock for another operator while redacting the original actor', async () => {
    const ui = await mount({ final: async () => { throw new Error('lost response') } })
    fireEvent.click(await open(ui, 'page_ack'))
    await waitFor(() => expect(ui.container.textContent).toContain('could not be verified'))
    const other = { ...SEAT, operator_id: NEW_ASSIGNMENT, handle: 'another-operator', display_name: 'Another Operator', seat: 'Example Campus · Another Operator' }
    ui.rerender(<main className="console"><Dispatch seat={other} /></main>)
    const opener = await ui.findByRole('button', { name: names.page_ack[0] })
    expect((opener as HTMLButtonElement).disabled).toBe(true)
    expect(ui.container.textContent).not.toContain('Dean Rivera')
    expect(ui.getByText('This action has an earlier attempt in this view. It cannot be repeated here.')).toBeTruthy()
    ui.rerender(<main className="console"><Dispatch seat={SEAT} /></main>)
    await ui.findByRole('button', { name: names.page_ack[0] })
    expect((ui.getByRole('button', { name: names.page_ack[0] }) as HTMLButtonElement).disabled).toBe(true)
    expect(ui.getByText('This action has an earlier attempt in this view. It cannot be repeated here.')).toBeTruthy()
    expect(finalCalls(ui.fetch)).toHaveLength(1)
  })
  it('redacts retained statuses when the current lane read actually returns 401', async () => {
    let reads = 0
    const ui = await mount({ read: async () => ++reads === 1 ? response(lane()) : response({ detail: 'expired' }, 401), final: async kind => {
      if (kind === 'page_ack') throw new Error('lost'); return response(receipt(kind))
    } })
    fireEvent.click(await open(ui, 'page_ack')); await waitFor(() => expect(ui.container.textContent).toContain('could not be verified'))
    fill(ui, 'reassign'); fireEvent.click(await open(ui, 'reassign'))
    await ui.findByText('the dispatch lane could not be read')
    expect(ui.container.textContent).not.toContain('Dean Rivera'); expect(ui.container.textContent).not.toContain('could not be verified')
  })
  it.each([
    ['assignment_ack', { assignment_id: ASSIGNMENT, state: 'assignee_acknowledged' }],
    ['on_behalf', { assignment_id: ASSIGNMENT, state: 'assignee_acknowledged', acknowledged_by: SEAT.handle, on_behalf_of: 'another-person' }],
    ['assign', { assignment_id: NEW_ASSIGNMENT, assigned_by: 'another-person' }],
    ['reassign', { assignment_id: ASSIGNMENT, reassigned_by: SEAT.handle }],
  ] as [Kind, Json][])('%s refuses to infer completion from a mismatched receipt', async (kind, result) => {
    const data = kind === 'assignment_ack' ? lane({ assignments: [assignment({ assignee_ref: SEAT.handle })] }) : lane()
    const ui = await mount({ data, final: async () => response(result) }); fill(ui, kind)
    fireEvent.click(await open(ui, kind))
    await waitFor(() => expect(ui.container.textContent).toContain('could not be verified'))
    expect(ui.fetch.mock.calls.filter(([, init]) => !init?.method)).toHaveLength(1)
  })
  it('reviews an existing unassigned placeholder and requires its exact resulting assignment id', async () => {
    const ui = await mount({ prepare: async (kind, proposal) => {
      const r = review(kind, proposal); r.target.assignment = { assignment_id: ASSIGNMENT, card_id: CARD, assignee_ref: null, assigned_at: null, ack_deadline: null, state: 'unassigned' }; return response(r)
    }, final: async () => response({ assignment_id: ASSIGNMENT, assigned_by: SEAT.handle }) })
    fill(ui, 'assign'); fireEvent.click(await open(ui, 'assign'))
    await waitFor(() => expect(ui.container.textContent).toContain(`Assignment ${ASSIGNMENT} recorded by`))
  })
  it('rejects a changed relative-minute proposal before final confirmation', async () => {
    const ui = await mount({ prepare: async (kind, proposal) => response(review(kind, { ...proposal, ack_minutes: 31 })) })
    fill(ui, 'reassign'); fireEvent.click(ui.getByRole('button', { name: names.reassign[0] }))
    await ui.findByText('The review could not be verified. Reload it before approving.')
    expect(finalCalls(ui.fetch)).toHaveLength(0)
  })
  it('accepts equivalent UTC spellings without discarding microseconds', async () => {
    const data = lane({ pages: [page({ sent_at: '2026-09-14T00:00:00.123456Z' })] })
    const ui = await mount({ data, prepare: async (kind, proposal) => {
      const r = review(kind, proposal, data); r.target.page.sent_at = '2026-09-14T00:00:00.123456+00:00'; return response(r)
    } })
    expect(await open(ui, 'page_ack')).toBeTruthy()
  })
  it('rejects a one-microsecond change that Date parsing would collapse', async () => {
    const data = lane({ pages: [page({ sent_at: '2026-09-14T00:00:00.123456Z' })] })
    const ui = await mount({ data, prepare: async (kind, proposal) => {
      const r = review(kind, proposal, data); r.target.page.sent_at = '2026-09-14T00:00:00.123457+00:00'; return response(r)
    } })
    fireEvent.click(ui.getByRole('button', { name: names.page_ack[0] }))
    await ui.findByText('The review could not be verified. Reload it before approving.')
    expect(ui.queryByRole('button', { name: names.page_ack[1] })).toBeNull()
  })
  it.each([
    ['actor', (r: Json) => { r.actor.handle = 'somebody-else' }],
    ['target', (r: Json) => { r.target.page.contact_ref = 'another-contact' }],
    ['reason', (r: Json) => { r.proposal.extra = true }],
    ['impossible sent date', (r: Json) => { r.target.page.sent_at = '2026-02-30T00:00:00Z' }],
    ['impossible deadline', (r: Json) => { r.target.page.ack_deadline = '2026-02-29T00:00:00Z' }],
    ['impossible stale mark', (r: Json) => { r.target.page.stale_sealed_at = '2026-09-31T00:00:00Z' }],
    ['commitment', (r: Json) => { r.commitment = 'not-a-commitment' }],
  ])('refuses an unverified review: %s', async (_label, mutate) => {
    const ui = await mount({ prepare: async (kind, proposal) => { const r = review(kind, proposal); (mutate as (r: Json) => void)(r); return response(r) } })
    fireEvent.click(ui.getByRole('button', { name: names.page_ack[0] }))
    await ui.findByText('The review could not be verified. Reload it before approving.')
    expect(ui.queryByRole('button', { name: names.page_ack[1] })).toBeNull(); expect(finalCalls(ui.fetch)).toHaveLength(0)
  })
  it.each(['assigned_at', 'ack_deadline'])('rejects impossible reviewed assignment %s', async field => {
    const ui = await mount({ prepare: async (kind, proposal) => { const r = review(kind, proposal); r.target.assignment[field] = '2026-02-30T12:00:00Z'; return response(r) } })
    fill(ui, 'reassign'); fireEvent.click(ui.getByRole('button', { name: names.reassign[0] }))
    await ui.findByText('The review could not be verified. Reload it before approving.'); expect(finalCalls(ui.fetch)).toHaveLength(0)
  })
  it.each([null, {}, { page_id: PAGE, acknowledged_by: 'someone-else' }, { page_id: NEW_ASSIGNMENT, acknowledged_by: SEAT.handle }])('does not call malformed 200 success: %j', async body => {
    const ui = await mount({ final: async () => response(body) }); fireEvent.click(await open(ui, 'page_ack'))
    await waitFor(() => expect(ui.container.textContent).toContain('The action result could not be verified.'))
    expect(ui.fetch.mock.calls.filter(([, init]) => !init?.method)).toHaveLength(1)
    expect(document.activeElement?.textContent).toContain('could not be verified')
    fireEvent.click(ui.getByRole('button', { name: 'Back to edit' })); fireEvent.click(ui.getByRole('button', { name: names.page_ack[0] }))
    expect(finalCalls(ui.fetch)).toHaveLength(1)
  })
  it.each([403, 404, 409, 422])('reports application refusal %s without replay', async status => {
    const ui = await mount({ final: async () => response({ detail: 'refused' }, status) }); fireEvent.click(await open(ui, 'page_ack'))
    await waitFor(() => expect(ui.container.textContent).toContain('This attempt was refused.'))
    expect(document.activeElement?.textContent).toContain('This attempt was refused.')
    expect((ui.getByRole('button', { name: names.page_ack[1] }) as HTMLButtonElement).disabled).toBe(true)
    expect(finalCalls(ui.fetch)).toHaveLength(1)
  })
  it('focuses persistent exact completion even when reread fails', async () => {
    let reads = 0; const ui = await mount({ read: async () => ++reads === 1 ? response(lane()) : response({ detail: 'offline' }, 503) })
    fireEvent.click(await open(ui, 'page_ack'))
    await waitFor(() => expect(document.activeElement?.textContent).toContain('The dispatch record could not be reloaded.'))
    expect(document.activeElement?.textContent).toContain(`Page ${PAGE} acknowledged by Dean Rivera (dean-rivera).`)
    expect(ui.queryByText(/Nothing waits/)).toBeNull()
  })
  // The predecessor expected old-identity completion focus here. That test
  // contradicted its five-field reset claim; these assertions preserve the
  // current visit's draft/focus while the old attempt settles internally.
  it.each(['operator_id', 'handle', 'display_name', 'tenant_id', 'seat'])('a late result after %s changes cannot disturb or disclose into the new visit', async field => {
    const result = deferred<Response>(); let reads = 0
    const ui = await mount({ read: async () => { reads++; return response(lane()) }, final: () => result.promise })
    fireEvent.click(await open(ui, 'page_ack'))
    const value = field.endsWith('_id') ? NEW_ASSIGNMENT : 'Another Fictional Seat'
    ui.rerender(<main className="console"><Dispatch seat={{ ...SEAT, [field]: value }} /></main>)
    const input = await ui.findByLabelText('The card to assign, by its id') as HTMLInputElement
    fireEvent.change(input, { target: { value: CARD } }); input.focus()
    await act(async () => result.resolve(response(receipt('page_ack'))))
    expect(input.isConnected).toBe(true); expect(input.value).toBe(CARD)
    expect(document.activeElement).toBe(input); expect(reads).toBe(2)
    expect(ui.container.textContent).not.toContain(`Page ${PAGE} acknowledged by`)
    expect(finalCalls(ui.fetch)).toHaveLength(1)
  })
  it.each(['pending', 'uncertain'])('sibling success/reread cannot erase a %s page attempt or allow retry', async state => {
    const pending = deferred<Response>(), reread = deferred<Response>(); let reads = 0
    const ui = await mount({ read: async () => ++reads === 2 ? reread.promise : response(lane()), final: async kind => kind === 'page_ack' ? state === 'uncertain' ? Promise.reject(new Error('lost')) : pending.promise : response(receipt(kind)) })
    fireEvent.click(await open(ui, 'page_ack'))
    if (state === 'uncertain') await waitFor(() => expect(ui.container.textContent).toContain('could not be verified'))
    fill(ui, 'reassign'); fireEvent.click(await open(ui, 'reassign'))
    await waitFor(() => expect(reads).toBe(2));
    await waitFor(() => expect(ui.queryByRole('button', { name: names.page_ack[1] })).toBeNull())
    await act(async () => reread.resolve(response(lane())))
    const opener = await ui.findByRole('button', { name: names.page_ack[0] })
    expect((opener as HTMLButtonElement).disabled).toBe(true); fireEvent.click(opener)
    expect(finalCalls(ui.fetch).filter(([url]) => url === path('page_ack'))).toHaveLength(1)
    if (state === 'pending') {
      await act(async () => pending.resolve(response(receipt('page_ack'))))
      await waitFor(() => expect(document.activeElement?.textContent).toContain(`Page ${PAGE} acknowledged by Dean Rivera`))
      expect(finalCalls(ui.fetch).filter(([url]) => url === path('page_ack'))).toHaveLength(1)
    }
  })
  it('retains a late unknown result after a sibling removes its row, without calling disappearance success', async () => {
    const pending = deferred<Response>(); let reads = 0
    const ui = await mount({ read: async () => response(++reads === 1 ? lane() : lane({ pages: [], assignments: [] })), final: kind => kind === 'page_ack' ? pending.promise : Promise.resolve(response(receipt(kind))) })
    fireEvent.click(await open(ui, 'page_ack')); fill(ui, 'reassign'); fireEvent.click(await open(ui, 'reassign'))
    await waitFor(() => expect(reads).toBe(2)); await act(async () => pending.reject(new Error('lost')))
    await waitFor(() => expect(document.activeElement?.textContent).toContain('could not be verified'))
    expect(ui.queryByText(/Nothing waits/)).toBeNull()
    expect(ui.container.textContent).not.toContain(`Page ${PAGE} acknowledged by`)
  })
  it('keeps the normal review free from automatic accessibility violations', async () => {
    const ui = await mount(); fill(ui, 'reassign'); await open(ui, 'reassign')
    const result = await axe.run(ui.container, { rules: { 'color-contrast': { enabled: false } } })
    expect(result.violations).toEqual([])
  })
})

describe('Gregorian timestamp boundary retained from the frozen shared dependency', () => {
  it.each(['2024-02-29T23:59:59.123456+05:30', '2000-02-29T00:00:00Z', '2026-09-14T00:00:00-23:59'])('accepts valid Python wire %s', value => expect(isRecordedTime(value)).toBe(true))
  it.each(['2026-02-29T00:00:00Z', '2024-02-30T00:00:00Z', '1900-02-29T00:00:00Z', '2026-01-01T24:00:00Z', '2026-01-01T00:00:60Z', '2026-01-01T00:00:00+24:00'])('refuses normalized impostor %s', value => expect(isRecordedTime(value)).toBe(false))
})

it.each(Object.keys(names) as Kind[])('malformed error body never permits a second %s Dispatch final', async kind => {
  const data=kind==='assignment_ack'?lane({assignments:[assignment({assignee_ref:SEAT.handle})]}):lane()
  const ui=await mount({data,final:async()=>response({detail:[{}]},422)})
  fill(ui,kind);fireEvent.click(await open(ui,kind))
  await act(async()=>{await Promise.resolve()})
  fireEvent.click(ui.getByRole('button',{name:'Back to edit'}))
  const opener=ui.getByRole('button',{name:names[kind][0]}) as HTMLButtonElement
  if(!opener.disabled) fireEvent.click(await open(ui,kind))
  await act(async()=>{await Promise.resolve()})
  expect(finalCalls(ui.fetch)).toHaveLength(1)
})

it('a structurally valid 422 permits a fresh Dispatch review but never shows raw validation inputs', async () => {
  const body={detail:[{loc:['body','review_commitment'],msg:'Field required',type:'missing',input:'DO NOT RENDER RAW INPUT'}]}
  const ui=await mount({final:async()=>response(body,422)})
  fireEvent.click(await open(ui,'page_ack'));await act(async()=>{await Promise.resolve()})
  expect(ui.container.textContent).toContain('This attempt was refused.')
  expect(ui.container.textContent).not.toContain('DO NOT RENDER RAW INPUT')
  fireEvent.click(ui.getByRole('button',{name:'Back to edit'}));fireEvent.click(await open(ui,'page_ack'))
  expect(finalCalls(ui.fetch)).toHaveLength(2)
})
it('a malformed Dispatch 401 revokes before the unreadable body can settle', async () => {
  const body=deferred<unknown>()
  const ui=await mount({final:async()=>({status:401,ok:false,json:()=>body.promise}) as Response})
  fireEvent.click(await open(ui,'page_ack'))
  await ui.findByText(/no operator is signed in/)
  expect(ui.queryAllByRole('button')).toHaveLength(0);expect(ui.container.textContent).not.toContain('oncall-night')
  await act(async()=>body.resolve({detail:[]}))
  expect(ui.queryAllByRole('button')).toHaveLength(0);expect(finalCalls(ui.fetch)).toHaveLength(1)
})
