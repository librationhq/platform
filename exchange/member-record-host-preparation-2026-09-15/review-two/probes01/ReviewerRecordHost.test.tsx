import { useState } from 'react'
import { act, cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react'
import { createMemoryHistory, createRootRoute, createRoute, createRouter, Outlet, RouterProvider } from '@tanstack/react-router'
import { afterEach, expect, it, vi } from 'vitest'
import { MemberRecordRoute } from './MemberRecordRoute'
import { createMemberReporting } from './memberReporting'

const scope = { tenant_id: '10000000-0000-4000-8000-000000000091', member_id: '20000000-0000-4000-8000-000000000091', session_id: '30000000-0000-4000-8000-000000000091' }
const nextScope = { tenant_id: '10000000-0000-4000-8000-000000000092', member_id: '20000000-0000-4000-8000-000000000092', session_id: '30000000-0000-4000-8000-000000000092' }
const priorId = '40000000-0000-4000-8000-000000000091', nextId = '40000000-0000-4000-8000-000000000092'
const stamp = '2026-09-15T12:00:00+00:00'
const response = (value: unknown, status = 200) => new Response(JSON.stringify(value), { status,
  headers: { 'Content-Type': 'application/json', 'Cache-Control': 'no-store' } })
const context = (current: typeof scope | null = scope) => response({ tenant_id: current?.tenant_id ?? scope.tenant_id,
  member: current ? { ...current, display_name: 'Fictional independent host member' } : null })
const page = (current = scope, id = priorId) => response({ version: 'member-record/v1', scope: current,
  pagination_cutoff: stamp, read_started_at: stamp, coverage: 'retained_authorized_records', kind: 'reports',
  items: [{ report_id: id, received_at: stamp, disposition: { state: 'not_recorded', code: null,
    recorded_at: null, reason: { availability: 'unavailable', text: null } } }], next_cursor: null })
function deferred<T>() { let resolve!: (value: T) => void; const promise = new Promise<T>(done => { resolve = done }); return { resolve, promise } }
const owners: ReturnType<typeof createMemberReporting>[] = []
function ownerFor(fetcher: typeof fetch) { const owner = createMemberReporting(fetcher); owners.push(owner); return owner }
function mount(owner: ReturnType<typeof createMemberReporting>, records: typeof fetch) {
  let replace!: (next: ReturnType<typeof createMemberReporting>) => void
  function Host() {
    const [selected, select] = useState(owner); replace = select
    return <MemberRecordRoute owner={selected} transport={records} />
  }
  const root = createRootRoute({ component: Outlet })
  const report = createRoute({ getParentRoute: () => root, path: '/', component: () => <p>Fictional destination report form</p> })
  const record = createRoute({ getParentRoute: () => root, path: '/record', component: Host })
  const router = createRouter({ routeTree: root.addChildren([report, record]), history: createMemoryHistory({ initialEntries: ['/record'] }) })
  const rendered = render(<RouterProvider router={router} />)
  return { ...rendered, router, replaceOwner: (next: ReturnType<typeof createMemberReporting>) => replace(next) }
}
afterEach(() => { cleanup(); owners.splice(0).forEach(owner => owner.dispose()); vi.restoreAllMocks() })

it('requires verification of a replacement owner and rejects the old reader even when its response ignores cancellation', async () => {
  const oldLate = deferred<Response>(), newContext = deferred<Response>()
  const oldOwner = ownerFor(vi.fn<typeof fetch>().mockImplementation(async () => context()))
  const nextTransport = vi.fn<typeof fetch>().mockResolvedValueOnce(context(nextScope)).mockReturnValueOnce(newContext.promise)
  const nextOwner = ownerFor(nextTransport); await nextOwner.refresh()
  const records = vi.fn<typeof fetch>().mockReturnValueOnce(oldLate.promise).mockResolvedValueOnce(page(nextScope, nextId))
  const view = mount(oldOwner, records)
  await screen.findByText('Loading reports…')
  act(() => view.replaceOwner(nextOwner))
  expect(screen.queryByText('Loading reports…')).toBeNull()
  expect(screen.getByText('Checking your session…')).toBeTruthy()
  expect(records).toHaveBeenCalledTimes(1)
  expect(records.mock.calls[0][1]?.signal?.aborted).toBe(true)
  await act(async () => { oldLate.resolve(page()) })
  expect(screen.queryByText(priorId)).toBeNull()
  await act(async () => { newContext.resolve(context(nextScope)) })
  await screen.findByText(nextId)
  expect(records).toHaveBeenCalledTimes(2)
  expect(nextTransport).toHaveBeenCalledTimes(2)
  await act(async () => { await oldOwner.refresh() })
  expect(screen.getByText(nextId)).toBeTruthy()
  expect(screen.queryByText(priorId)).toBeNull()
  expect(records).toHaveBeenCalledTimes(2)
})

it('invalidates a displayed page across a batched external pause and same-session refresh without silently remounting it', async () => {
  const transport = vi.fn<typeof fetch>().mockImplementation(async () => context())
  const owner = ownerFor(transport)
  const records = vi.fn<typeof fetch>().mockResolvedValueOnce(page()).mockResolvedValueOnce(page(scope, nextId))
  mount(owner, records)
  await screen.findByText(priorId)
  await act(async () => { owner.pause(); await owner.refresh() })
  expect(owner.getSnapshot().status).toBe('ready')
  expect(screen.queryByText(priorId)).toBeNull()
  expect(screen.getByText('Check your session before continuing.')).toBeTruthy()
  expect(records).toHaveBeenCalledTimes(1)
  fireEvent.click(screen.getByRole('button', { name: 'Check session' }))
  await screen.findByText(nextId)
  expect(records).toHaveBeenCalledTimes(2)
})

it('performs no context or record request on a hidden first visit until a visible host check', async () => {
  const transport = vi.fn<typeof fetch>().mockImplementation(async () => context())
  const owner = ownerFor(transport); await owner.refresh()
  const visibility = vi.spyOn(document, 'visibilityState', 'get').mockReturnValue('hidden')
  const records = vi.fn<typeof fetch>().mockResolvedValue(page())
  mount(owner, records)
  await screen.findByText('Checking your session…')
  expect(transport).toHaveBeenCalledTimes(1)
  expect(records).not.toHaveBeenCalled()
  act(() => { window.dispatchEvent(new Event('pageshow')) })
  expect(transport).toHaveBeenCalledTimes(1)
  visibility.mockReturnValue('visible')
  act(() => { document.dispatchEvent(new Event('visibilitychange')) })
  await screen.findByText(priorId)
  expect(transport).toHaveBeenCalledTimes(2)
  expect(records).toHaveBeenCalledTimes(1)
})

it('accepts only the last of overlapping focus and pageshow context checks', async () => {
  const first = deferred<Response>(), last = deferred<Response>()
  const transport = vi.fn<typeof fetch>().mockResolvedValueOnce(context()).mockReturnValueOnce(first.promise).mockReturnValueOnce(last.promise)
  const owner = ownerFor(transport)
  const records = vi.fn<typeof fetch>().mockResolvedValueOnce(page()).mockResolvedValueOnce(page(scope, nextId))
  mount(owner, records)
  await screen.findByText(priorId)
  act(() => { window.dispatchEvent(new Event('focus')); window.dispatchEvent(new Event('pageshow')) })
  expect(screen.queryByText(priorId)).toBeNull()
  expect(records).toHaveBeenCalledTimes(1)
  expect(transport.mock.calls[1][1]?.signal?.aborted).toBe(true)
  await act(async () => { last.resolve(context()) })
  await screen.findByText(nextId)
  await act(async () => { first.resolve(context(nextScope)) })
  expect(screen.getByText(nextId)).toBeTruthy()
  expect(owner.getSnapshot().context?.member?.session_id).toBe(scope.session_id)
  expect(records).toHaveBeenCalledTimes(2)
})

it('preserves the held report when the actual SPA link is activated', async () => {
  const owner = ownerFor(vi.fn<typeof fetch>().mockImplementation(async () => context())); await owner.refresh()
  const held = owner.getSnapshot().submission!
  held.edit('Fictional report kept across the record route.', true)
  const records = vi.fn<typeof fetch>().mockResolvedValue(page())
  const view = mount(owner, records)
  await screen.findByText(priorId)
  fireEvent.click(screen.getByRole('link', { name: 'Go to the report form' }), { button: 0 })
  await screen.findByText('Fictional destination report form')
  expect(view.router.state.location.pathname).toBe('/')
  expect(owner.getSnapshot().status).toBe('checking')
  expect(held.getSnapshot()).toMatchObject({ text: 'Fictional report kept across the record route.', affirmative: true })
  await act(async () => { await owner.refresh() })
  expect(owner.getSnapshot().submission).toBe(held)
  expect(records).toHaveBeenCalledTimes(1)
})

it('ignores a late record after successful logout and does not treat that response as a new verified session', async () => {
  const late = deferred<Response>()
  const transport = vi.fn<typeof fetch>().mockResolvedValueOnce(context()).mockResolvedValueOnce(response({ logged_out: true })).mockResolvedValueOnce(context(null))
  const owner = ownerFor(transport)
  const records = vi.fn<typeof fetch>().mockReturnValue(late.promise)
  mount(owner, records)
  await screen.findByText('Loading reports…')
  fireEvent.click(screen.getByRole('button', { name: 'Sign out' }))
  await waitFor(() => expect(owner.getSnapshot().status).toBe('ready'))
  expect(owner.getSnapshot().context?.member).toBeNull()
  expect(records.mock.calls[0][1]?.signal?.aborted).toBe(true)
  await act(async () => { late.resolve(page()) })
  expect(screen.queryByText(priorId)).toBeNull()
  expect(screen.queryByRole('button', { name: 'Reports', exact: true })).toBeNull()
  expect(screen.getByText('Check your session before continuing.')).toBeTruthy()
  expect(records).toHaveBeenCalledTimes(1)
})
