import { useState } from 'react'
import { act, cleanup, fireEvent, render, screen } from '@testing-library/react'
import { createMemoryHistory, createRootRoute, createRoute, createRouter, Outlet, RouterProvider } from '@tanstack/react-router'
import { afterEach, expect, it, vi } from 'vitest'
import { MemberRecordRoute } from './MemberRecordRoute'
import { createMemberReporting } from './memberReporting'
import type { MemberReporting } from './memberReporting'

const scope = { tenant_id: 'aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa', member_id: 'bbbbbbbb-bbbb-bbbb-bbbb-bbbbbbbbbbbb', session_id: 'cccccccc-cccc-cccc-cccc-cccccccccccc' }
const member = { ...scope, display_name: 'Fictional host reviewer' }
const other = { ...member, member_id: 'eeeeeeee-eeee-eeee-eeee-eeeeeeeeeeee' }
const reportId = 'dddddddd-dddd-dddd-dddd-dddddddddddd'
const stamp = '2026-09-15T12:00:00.123456+00:00'
const response = (value: unknown) => new Response(JSON.stringify(value), { headers: { 'Content-Type': 'application/json', 'Cache-Control': 'no-store' } })
const context = (value = member) => response({ tenant_id: value.tenant_id, member: value })
const page = (current = scope) => response({ version: 'member-record/v1', scope: { tenant_id: current.tenant_id, member_id: current.member_id, session_id: current.session_id }, pagination_cutoff: stamp, read_started_at: stamp, coverage: 'retained_authorized_records', kind: 'reports', items: [{ report_id: reportId, received_at: stamp, disposition: { state: 'not_recorded', code: null, recorded_at: null, reason: { availability: 'unavailable', text: null } } }], next_cursor: null })
function deferred<T>() { let resolve!: (value: T) => void; const promise = new Promise<T>(done => { resolve = done }); return { promise, resolve } }
const owners: MemberReporting[] = []
function owned(transport: typeof fetch) { const owner = createMemberReporting(transport); owners.push(owner); return owner }
function mount(owner: MemberReporting, records: typeof fetch) {
  let replace!: (next: MemberReporting) => void
  function Host() { const [current, setCurrent] = useState(owner); replace = next => setCurrent(next); return <MemberRecordRoute owner={current} transport={records} /> }
  const root = createRootRoute({ component: Outlet })
  const report = createRoute({ getParentRoute: () => root, path: '/', component: () => <p>Fictional reporting destination</p> })
  const record = createRoute({ getParentRoute: () => root, path: '/record', component: Host })
  const router = createRouter({ routeTree: root.addChildren([report, record]), history: createMemoryHistory({ initialEntries: ['/record'] }) })
  const view = render(<RouterProvider router={router} />)
  return { ...view, replace: (next: MemberReporting) => replace(next), router }
}
afterEach(() => { cleanup(); owners.splice(0).forEach(owner => owner.dispose()); vi.restoreAllMocks() })

it('does not borrow an overlapping external verification after its own pending check is superseded', async () => {
  const old = deferred<Response>()
  const fast = context(); vi.spyOn(fast, 'json').mockResolvedValue({ tenant_id: scope.tenant_id, member })
  const transport = vi.fn<typeof fetch>().mockReturnValueOnce(old.promise).mockResolvedValueOnce(fast).mockResolvedValueOnce(context())
  const owner = owned(transport); const records = vi.fn<typeof fetch>().mockResolvedValue(page())
  mount(owner, records)
  await screen.findByText('Checking your session…')
  await act(async () => { await owner.refresh() })
  expect(owner.getSnapshot().status).toBe('ready')
  expect(records).not.toHaveBeenCalled()
  expect(screen.getByText('Check your session before continuing.')).toBeTruthy()
  fireEvent.click(screen.getByRole('button', { name: 'Check session' }))
  await screen.findByText(reportId)
  await act(async () => { old.resolve(context()) })
  expect(records).toHaveBeenCalledTimes(1)
})

it('invalidates a displayed page after a fully batched external pause and same-session refresh', async () => {
  const owner = owned(vi.fn<typeof fetch>().mockImplementation(async () => context()))
  const records = vi.fn<typeof fetch>().mockImplementation(async () => page())
  mount(owner, records); await screen.findByText(reportId)
  await act(async () => { owner.pause(); await owner.refresh() })
  expect(screen.queryByText(reportId)).toBeNull()
  expect(records).toHaveBeenCalledTimes(1)
  expect(screen.getByText('Check your session before continuing.')).toBeTruthy()
  fireEvent.click(screen.getByRole('button', { name: 'Check session' }))
  await screen.findByText(reportId)
  expect(records).toHaveBeenCalledTimes(2)
})

it('does not let an old owner check authorize its replacement or dispose either retained report draft', async () => {
  const firstPending = deferred<Response>(), secondPending = deferred<Response>()
  const first = owned(vi.fn<typeof fetch>().mockResolvedValueOnce(context()).mockReturnValueOnce(firstPending.promise))
  const second = owned(vi.fn<typeof fetch>().mockResolvedValueOnce(context(other)).mockReturnValueOnce(secondPending.promise))
  await first.refresh(); await second.refresh()
  const firstDraft = first.getSnapshot().submission!, secondDraft = second.getSnapshot().submission!
  firstDraft.edit('Fictional first report draft.', false); secondDraft.edit('Fictional second report draft.', false)
  const records = vi.fn<typeof fetch>().mockResolvedValue(page(other))
  const view = mount(first, records); await screen.findByText('Checking your session…')
  act(() => { view.replace(second) })
  await act(async () => { firstPending.resolve(context()) })
  expect(records).not.toHaveBeenCalled()
  await act(async () => { secondPending.resolve(context(other)) })
  await screen.findByText(reportId)
  expect(firstDraft.getSnapshot().text).toBe('Fictional first report draft.')
  expect(secondDraft.getSnapshot().text).toBe('Fictional second report draft.')
  expect(second.getSnapshot().submission).toBe(secondDraft)
})

it('does not perform context or record reads on hidden route entry and ignores a late check after departure', async () => {
  const visibility = vi.spyOn(document, 'visibilityState', 'get').mockReturnValue('hidden')
  const pending = deferred<Response>(), transport = vi.fn<typeof fetch>().mockReturnValue(pending.promise)
  const owner = owned(transport), records = vi.fn<typeof fetch>().mockResolvedValue(page())
  const view = mount(owner, records); await screen.findByText('Checking your session…')
  expect(transport).not.toHaveBeenCalled(); expect(records).not.toHaveBeenCalled()
  visibility.mockReturnValue('visible')
  act(() => { document.dispatchEvent(new Event('visibilitychange')) })
  expect(transport).toHaveBeenCalledTimes(1)
  await act(async () => { await view.router.navigate({ to: '/' }) })
  await screen.findByText('Fictional reporting destination')
  await act(async () => { pending.resolve(context()) })
  expect(records).not.toHaveBeenCalled()
  expect(owner.getSnapshot().status).toBe('checking')
})

it('uses the actual SPA report link while retaining the existing report draft through departure', async () => {
  const owner = owned(vi.fn<typeof fetch>().mockImplementation(async () => context()))
  await owner.refresh(); const draft = owner.getSnapshot().submission!
  draft.edit('Fictional draft survives record navigation.', false)
  mount(owner, vi.fn<typeof fetch>().mockResolvedValue(page()))
  await screen.findByText(reportId)
  fireEvent.click(screen.getByRole('link', { name: 'Go to the report form' }), { button: 0 })
  await screen.findByText('Fictional reporting destination')
  expect(owner.getSnapshot().status).toBe('checking')
  expect(draft.getSnapshot().text).toBe('Fictional draft survives record navigation.')
})
