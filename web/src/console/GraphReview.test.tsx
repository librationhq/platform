import { act, cleanup, fireEvent, render, screen, waitFor, within } from '@testing-library/react'
import axe from 'axe-core'
import { afterEach, beforeEach, expect, test, vi } from 'vitest'
import { GraphReview } from './GraphReview'

const CID = '00000000-0000-4000-8000-000000009006'
const DIGEST = 'a'.repeat(64)
const SECTION = 'facilities:assets:3'
const task = { task_id: '00000000-0000-4000-8000-000000009007', card_id: CID,
  old_release: 'fixture/old', new_release: 'fixture/new', deadline: '2030-01-01T12:00:00Z',
  kind: 'proposed_new_coverage', episode_at: '2030-01-01T10:00:00Z', changes: { reason: 'changed_release' }, can_dispose: true, state: 'awaiting_review', owner_available: true, next_available: true,
  owner_operator: 'campus-desk', next_operator: 'next-desk', escalated: false }
const candidate = {
  candidate_id: CID, digest: DIGEST, base_release: 'fixture/old', run_id: 'run-9006', run_ms: 12,
  sections: [{ id: SECTION, digest: 'b'.repeat(64), page: 3 }], diagnostics: [],
  nodes: [{ id: 'asset-lift', label: 'Lift' }], edges: [], sources: [{ key: 'facilities' }],
  source_documents: [{ body: { kind: 'space_asset_inventory' } }],
  diff: { nodes: [{ id: 'asset-lift', before: { label: 'Earlier name' }, after: { label: 'Lift' } }], edges: [] },
  ratifications: [] as ReturnType<typeof review>[], publication: null as null | { release_id: string },
}
function review(side = 'campus', eligible = true) {
  return { section_id: SECTION, side, principal: 'fixture-principal-' + side, operator_id: side + '-desk', authority_ref: 'Fixture section authority',
    scopes: [SECTION], valid_until: '2030-01-01T00:00:00Z', revoked: !eligible,
    operator_active: true, eligible }
}
const response = (value: unknown, status = 200) => new Response(JSON.stringify(value), {
  status, headers: { 'Content-Type': 'application/json' },
})
function openReview() {
  fireEvent.click(screen.getByRole('button', { name: /Graph review/ }))
}
beforeEach(() => {
  vi.stubGlobal('fetch', vi.fn().mockImplementation(async () => response([])))
})
afterEach(() => { cleanup(); vi.unstubAllGlobals() })

test('the graph review is a fictional draft with an explicit document and authority boundary', async () => {
  render(<GraphReview />)
  expect(screen.getByRole('heading', { name: /Graph review/ })).toBeTruthy()
  expect(screen.getByText(/DRAFT/)).toBeTruthy()
  expect(fetch).not.toHaveBeenCalled()
  openReview()
  expect(screen.getByText(/Publication requires/)).toBeTruthy()
  expect(screen.getByLabelText(/Typed source documents/)).toBeTruthy()
  await waitFor(() => expect(fetch).toHaveBeenCalledTimes(3))
})

test('a source bundle reaches a reviewable diff and scoped review before publication refresh', async () => {
  let current = structuredClone(candidate)
  vi.mocked(fetch).mockImplementation(async (input, init) => {
    const url = String(input)
    if (url.endsWith('/sources')) {
      const body = JSON.parse(String(init?.body))
      expect(body.ontology_release).toBe('synthetic-campus-ontology/v0')
      expect(body.documents).toHaveLength(5)
      expect(body).not.toHaveProperty('nodes')
      return response(current)
    }
    if (url.endsWith('/ratifications')) {
      expect(JSON.parse(String(init?.body))).toEqual({ candidate_digest: DIGEST,
        section_digest: 'b'.repeat(64), reason: 'Reviewed the source page.' })
      current = { ...current, ratifications: [review(), review('libration')] }
      return response(current)
    }
    if (url.endsWith('/publish')) {
      expect(JSON.parse(String(init?.body))).toEqual({ candidate_digest: DIGEST, permit_id: CID })
      current = { ...current, publication: { release_id: 'fixture/new' } }
      return response({ release_id: 'fixture/new', ordinal: 1 })
    }
    if (url.endsWith('/candidates/' + CID)) return response(current)
    return response([])
  })
  render(<GraphReview />); openReview()
  fireEvent.click(screen.getByRole('button', { name: 'Use fictional source example' }))
  fireEvent.click(screen.getByRole('button', { name: 'Extract a candidate' }))
  await screen.findByRole('heading', { name: 'Candidate · not in force' })
  expect(screen.getByText(/Earlier name/)).toBeTruthy()
  fireEvent.change(screen.getByLabelText('Review reason'), { target: { value: 'Reviewed the source page.' } })
  fireEvent.click(screen.getByRole('button', { name: 'Record this seat’s review' }))
  await screen.findByText('Currently eligible sides: campus, libration')
  fireEvent.change(screen.getByLabelText('Provisioned publication permit ID'), { target: { value: CID } })
  await waitFor(() => expect((screen.getByRole('button', { name: 'Publish the reviewed fictional candidate' }) as HTMLButtonElement).disabled).toBe(false))
  fireEvent.click(screen.getByRole('button', { name: 'Publish the reviewed fictional candidate' }))
  await screen.findByRole('heading', { name: 'Published fictional release' })
  expect(screen.getByRole('link', { name: /Export source/ }).getAttribute('href')).toContain(`/candidates/${CID}/export`)
})

test('a refused extraction preserves the complete document draft', async () => {
  vi.mocked(fetch).mockImplementation(async (_input, init) => init?.method === 'POST'
    ? response({ detail: 'unsupported_document_fields' }, 409) : response([]))
  render(<GraphReview />); openReview()
  fireEvent.click(screen.getByRole('button', { name: 'Use fictional source example' }))
  const field = screen.getByLabelText(/Typed source documents/) as HTMLTextAreaElement
  const saved = field.value
  fireEvent.click(screen.getByRole('button', { name: 'Extract a candidate' }))
  await screen.findByText('unsupported_document_fields')
  expect(field.value).toBe(saved)
})

test('revoked or expired authority remains visible history and cannot enable publication', async () => {
  const stale = { ...candidate, ratifications: [review('campus', false),
    { ...review('libration', false), valid_until: '2020-01-01T00:00:00Z', revoked: false }],
  }
  vi.mocked(fetch).mockImplementation(async (input, init) => String(input).endsWith('/sources') && init?.method === 'POST'
    ? response(stale) : response([]))
  render(<GraphReview />); openReview()
  fireEvent.click(screen.getByRole('button', { name: 'Use fictional source example' }))
  fireEvent.click(screen.getByRole('button', { name: 'Extract a candidate' }))
  await screen.findByText('Currently eligible sides: none')
  expect(screen.getAllByText(/historical review; current authority is unavailable/)).toHaveLength(2)
  expect(screen.getByText(/Revoked\./)).toBeTruthy()
  fireEvent.change(screen.getByLabelText('Provisioned publication permit ID'), { target: { value: CID } })
  expect((screen.getByRole('button', { name: 'Publish the reviewed fictional candidate' }) as HTMLButtonElement).disabled).toBe(true)
})

test('an existing coverage task has its own disposition reason without opening a candidate', async () => {
  let pending = [task]
  vi.mocked(fetch).mockImplementation(async (input, init) => {
    if (String(input).endsWith('/disposition')) {
      expect(JSON.parse(String(init?.body))).toEqual({ reason: 'Reviewed unknown coverage with the coordinator.' })
      pending = []
      return response([])
    }
    return response(String(input).endsWith('/coverage-tasks') ? pending : [])
  })
  render(<GraphReview />); openReview()
  await screen.findByText('Card ' + CID)
  expect(screen.queryByText('Review reason')).toBeNull()
  fireEvent.change(screen.getByLabelText('Coverage review disposition reason'), { target: { value: 'Reviewed unknown coverage with the coordinator.' } })
  fireEvent.click(screen.getByRole('button', { name: 'Record review disposition' }))
  await waitFor(() => expect(screen.queryByText('Card ' + CID)).toBeNull())
  expect(vi.mocked(fetch).mock.calls.some(([input]) => String(input).endsWith('/sources'))).toBe(false)
})

test('a task-only owner loads distinct duties and evidence when candidates refuse', async () => {
  const second = { ...task, task_id: '00000000-0000-4000-8000-000000009008', kind: 'expired_source',
    old_release: 'fixture/pinned', new_release: 'fixture/pinned', changes: { reason: 'source_expired', source_refs: [{ page: 6 }] } }
  let pending = [task, second]
  vi.mocked(fetch).mockImplementation(async (input, init) => {
    const url = String(input)
    if (url.endsWith('/coverage-deferrals')) return response([])
    if (url.endsWith('/candidates')) return response({ detail: 'graph_seat_not_authorized' }, 409)
    if (url.endsWith('/context')) return response({ source_documents: [{ page: 6, digest: 'evidence-for-second-duty' }] })
    if (url.endsWith(second.task_id + '/disposition')) { pending = [task]; return response(pending) }
    expect(init?.method).not.toBe('POST')
    return response(pending)
  })
  render(<GraphReview />); openReview()
  await screen.findByText(/Candidate workspace: graph_seat_not_authorized/)
  const headings = await screen.findAllByRole('heading', { name: 'Card ' + CID })
  expect(headings).toHaveLength(2)
  const expiredRow = screen.getByRole('button', { name: 'Review evidence for expired_source · ' + second.task_id }).closest('li')!
  expect(within(expiredRow).getByText('Cause: source_expired')).toBeTruthy()
  expect(within(expiredRow).getByText(/fixture\/pinned/)).toBeTruthy()
  fireEvent.click(within(expiredRow).getByRole('button', { name: /Review evidence/ }))
  await screen.findByText(/evidence-for-second-duty/)
  fireEvent.change(screen.getByLabelText('Coverage review disposition reason'), { target: { value: 'Reviewed this expiry episode only.' } })
  fireEvent.click(within(expiredRow).getByRole('button', { name: 'Record review disposition' }))
  await waitFor(() => expect(screen.getAllByRole('heading', { name: 'Card ' + CID })).toHaveLength(1))
  expect(vi.mocked(fetch).mock.calls.some(([input]) => String(input).includes('/candidates/'))).toBe(false)
})

test('two sides sharing one database principal cannot enable publication', async () => {
  const shared = { ...candidate, ratifications: [review(), { ...review('libration'), principal: review().principal }] }
  vi.mocked(fetch).mockImplementation(async (input, init) => String(input).endsWith('/sources') && init?.method === 'POST' ? response(shared) : response([]))
  render(<GraphReview />); openReview()
  fireEvent.click(screen.getByRole('button', { name: 'Use fictional source example' }))
  fireEvent.click(screen.getByRole('button', { name: 'Extract a candidate' }))
  await screen.findByRole('heading', { name: 'Candidate · not in force' })
  fireEvent.change(screen.getByLabelText('Provisioned publication permit ID'), { target: { value: CID } })
  expect((screen.getByRole('button', { name: 'Publish the reviewed fictional candidate' }) as HTMLButtonElement).disabled).toBe(true)
  expect(screen.getByText(/Structural-only changes/)).toBeTruthy()
  expect(screen.getByText('Source and expiry evidence delta')).toBeTruthy()
})

test('a genuinely hung candidate read cannot delay task evidence or disposition', async () => {
  let rejectOld!: (reason: Error) => void
  const hung = new Promise<Response>((_resolve, reject) => { rejectOld = reject })
  let firstCandidate = true
  let pending = [task]
  vi.mocked(fetch).mockImplementation(async input => {
    const url = String(input)
    if (url.endsWith('/candidates') && firstCandidate) { firstCandidate = false; return hung }
    if (url.endsWith('/coverage-tasks')) return response(pending)
    if (url.endsWith('/context')) return response({ task: { task_id: task.task_id }, source: 'Evidence while candidate remains unresolved' })
    if (url.endsWith('/disposition')) { pending = []; return response([]) }
    return response([])
  })
  const first = render(<GraphReview />); openReview()
  await screen.findByRole('heading', { name: 'Card ' + CID })
  fireEvent.click(screen.getByRole('button', { name: /Review evidence for/ }))
  await screen.findByText(/Evidence while candidate remains unresolved/)
  fireEvent.change(screen.getByLabelText('Coverage review disposition reason'), { target: { value: 'Task-only evidence reviewed while candidate read is unavailable.' } })
  const disposition = screen.getByRole('button', { name: 'Record review disposition' }) as HTMLButtonElement
  await waitFor(() => expect(disposition.disabled).toBe(false))
  fireEvent.click(disposition)
  await waitFor(() => expect(screen.queryByRole('heading', { name: 'Card ' + CID })).toBeNull())
  first.unmount(); render(<GraphReview />); openReview()
  await waitFor(() => expect(vi.mocked(fetch).mock.calls.filter(([input]) => String(input).endsWith('/candidates'))).toHaveLength(2))
  const calls = vi.mocked(fetch).mock.calls.length
  await act(async () => { rejectOld(new Error('retired candidate failure')); await hung.catch(() => undefined) })
  expect(screen.queryByText(/retired candidate failure/)).toBeNull()
  expect(fetch).toHaveBeenCalledTimes(calls)
})

test('the new component keeps the console heading outline contiguous', async () => {
  render(<><GraphReview /><aside><h4>This seat</h4></aside></>)
  expect(screen.getAllByRole('heading').map(h => h.tagName)).toEqual(['H3','H4'])
  openReview()
  await waitFor(() => expect(fetch).toHaveBeenCalledTimes(3))
  expect(screen.getAllByRole('heading').map(h => h.tagName)).toEqual(['H3','H4','H4'])
})

test('late completion after logout/unmount cannot fill the next seat or refresh in its context', async () => {
  let finish!: (value: Response) => void
  const late = new Promise<Response>(resolve => { finish = resolve })
  vi.mocked(fetch).mockImplementation(async (input) => String(input).endsWith('/sources') ? late : response([]))
  const first = render(<GraphReview />); openReview()
  fireEvent.click(screen.getByRole('button', { name: 'Use fictional source example' }))
  fireEvent.click(screen.getByRole('button', { name: 'Extract a candidate' }))
  await waitFor(() => expect(fetch).toHaveBeenCalledTimes(4))
  first.unmount()
  render(<GraphReview />); openReview()
  await waitFor(() => expect(fetch).toHaveBeenCalledTimes(7))
  await act(async () => { finish(response(candidate)); await late })
  expect(screen.queryByText(DIGEST)).toBeNull()
  expect(fetch).toHaveBeenCalledTimes(7)
})

test('the opened workflow has named native controls, keyboard focus and no axe violations', async () => {
  const { container } = render(<GraphReview />)
  const toggle = screen.getByRole('button', { name: /Graph review/ })
  toggle.focus(); expect(document.activeElement).toBe(toggle)
  openReview()
  const source = screen.getByLabelText(/Typed source documents/)
  source.focus(); expect(document.activeElement).toBe(source)
  await waitFor(() => expect(fetch).toHaveBeenCalledTimes(3))
  const result = await axe.run(container, { rules: { 'color-contrast': { enabled: false } } })
  expect(result.violations).toEqual([])
})
