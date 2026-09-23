import { StrictMode } from 'react'
import { act, cleanup, fireEvent, render, screen } from '@testing-library/react'
import { createMemoryHistory, createRootRoute, createRoute, createRouter, Outlet, RouterProvider } from '@tanstack/react-router'
import { afterEach, expect, it, vi } from 'vitest'
import { MemberRecordRoute } from './MemberRecordRoute'
import { createMemberReporting } from './memberReporting'

const scope = { tenant_id: 'aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa',
  member_id: 'bbbbbbbb-bbbb-bbbb-bbbb-bbbbbbbbbbbb', session_id: 'cccccccc-cccc-cccc-cccc-cccccccccccc' }
const member = { ...scope, display_name: 'Fictional member' }
const otherId = 'eeeeeeee-eeee-eeee-eeee-eeeeeeeeeeee'
const reportId = 'dddddddd-dddd-dddd-dddd-dddddddddddd'
const stamp = '2026-09-15T12:00:00.123456+00:00'
const response = (value: unknown, status = 200) => new Response(JSON.stringify(value), {
  status, headers: { 'Content-Type': 'application/json', 'Cache-Control': 'no-store' },
})
const context = (value: typeof member | null = member) => response({ tenant_id: value?.tenant_id ?? scope.tenant_id, member: value })
const page = (current = scope, id = reportId) => response({ version: 'member-record/v1',
  scope: { tenant_id: current.tenant_id, member_id: current.member_id, session_id: current.session_id },
  pagination_cutoff: stamp, read_started_at: stamp, coverage: 'retained_authorized_records', kind: 'reports',
  items: [{ report_id: id, received_at: stamp, disposition: { state: 'not_recorded', code: null,
    recorded_at: null, reason: { availability: 'unavailable', text: null } } }], next_cursor: null })
function deferred<T>() {
  let resolve!: (value: T) => void
  const promise = new Promise<T>(done => { resolve = done })
  return { promise, resolve }
}
const owners: ReturnType<typeof createMemberReporting>[] = []
function ownerFor(transport: typeof fetch) {
  const owner = createMemberReporting(transport); owners.push(owner); return owner
}
function mount(owner: ReturnType<typeof createMemberReporting>, records: typeof fetch, strict = false) {
  const root = createRootRoute({ component: Outlet })
  const report = createRoute({ getParentRoute: () => root, path: '/', component: () => <p>Fictional report route</p> })
  const record = createRoute({ getParentRoute: () => root, path: '/record',
    component: () => <MemberRecordRoute owner={owner} transport={records} /> })
  const router = createRouter({ routeTree: root.addChildren([report, record]),
    history: createMemoryHistory({ initialEntries: ['/record'] }) })
  const view = <RouterProvider router={router} />
  return { ...render(strict ? <StrictMode>{view}</StrictMode> : view), router }
}
afterEach(() => { cleanup(); owners.splice(0).forEach(owner => owner.dispose()); vi.restoreAllMocks() })

it('requires a route-entry context check even if the shared owner already holds a ready member', async () => {
  const pending = deferred<Response>()
  const transport = vi.fn<typeof fetch>().mockResolvedValueOnce(context()).mockReturnValueOnce(pending.promise)
  const owner = ownerFor(transport); await owner.refresh()
  const records = vi.fn<typeof fetch>().mockResolvedValue(page())
  mount(owner, records)
  await screen.findByText('Checking your session…')
  expect(records).not.toHaveBeenCalled()
  await act(async () => { pending.resolve(context()) })
  await screen.findByText(reportId)
  expect(records).toHaveBeenCalledTimes(1)
  expect(transport).toHaveBeenCalledTimes(2)
})

it('offers the real report route but requests no records for an unverified session', async () => {
  const owner = ownerFor(vi.fn<typeof fetch>().mockResolvedValue(context(null)))
  const records = vi.fn<typeof fetch>()
  const view = mount(owner, records)
  await screen.findByText('Records require a current member session.')
  expect(records).not.toHaveBeenCalled()
  expect(screen.getByRole('link', { name: 'Go to the report form' }).getAttribute('href')).toBe('/')
  await act(async () => { await view.router.navigate({ to: '/' }) })
  await screen.findByText('Fictional report route')
  expect(owner.getSnapshot().status).toBe('checking')
})

it('removes displayed records when an external refresh starts and requires explicit host rechecking afterward', async () => {
  const pending = deferred<Response>()
  const transport = vi.fn<typeof fetch>().mockResolvedValueOnce(context()).mockReturnValueOnce(pending.promise)
    .mockResolvedValueOnce(context())
  const owner = ownerFor(transport)
  const records = vi.fn<typeof fetch>().mockResolvedValueOnce(page()).mockResolvedValueOnce(page(scope, otherId))
  mount(owner, records)
  await screen.findByText(reportId)
  act(() => { void owner.refresh() })
  expect(screen.queryByText(reportId)).toBeNull()
  await act(async () => { pending.resolve(context()) })
  expect(screen.queryByText(reportId)).toBeNull()
  expect(records).toHaveBeenCalledTimes(1)
  expect(screen.getByText('Check your session before continuing.')).toBeTruthy()
  expect(screen.queryByText('Checking your session…')).toBeNull()
  fireEvent.click(screen.getByRole('button', { name: 'Check session' }))
  await screen.findByText(otherId)
  expect(screen.queryByText(reportId)).toBeNull()
})

it('remounts the reader after a fast same-session check and ignores the previous request that did not honor abort', async () => {
  const late = deferred<Response>()
  const owner = ownerFor(vi.fn<typeof fetch>().mockImplementation(async () => context()))
  const records = vi.fn<typeof fetch>().mockReturnValueOnce(late.promise).mockResolvedValueOnce(page(scope, otherId))
  mount(owner, records)
  await screen.findByText('Loading reports…')
  fireEvent.click(screen.getByRole('button', { name: 'Check session' }))
  await screen.findByText(otherId)
  expect(records.mock.calls[0][1]?.signal?.aborted).toBe(true)
  await act(async () => { late.resolve(page()) })
  expect(screen.queryByText(reportId)).toBeNull()
})

it.each(['tenant_id', 'member_id', 'session_id'] as const)('clears the old record when verified %s changes', async field => {
  const next = { ...member, [field]: otherId }
  const transport = vi.fn<typeof fetch>().mockResolvedValueOnce(context()).mockResolvedValueOnce(context(next))
  const owner = ownerFor(transport)
  const records = vi.fn<typeof fetch>().mockResolvedValueOnce(page()).mockResolvedValueOnce(page(next, otherId))
  mount(owner, records)
  await screen.findByText(reportId)
  fireEvent.click(screen.getByRole('button', { name: 'Check session' }))
  expect(screen.queryByText(reportId)).toBeNull()
  await screen.findByText(otherId)
  expect(screen.queryByText(reportId)).toBeNull()
})

it('removes records while hidden and reloads only after a visible return and fresh context', async () => {
  const transport = vi.fn<typeof fetch>().mockImplementation(async () => context())
  const owner = ownerFor(transport)
  const records = vi.fn<typeof fetch>().mockResolvedValueOnce(page()).mockResolvedValueOnce(page(scope, otherId))
  mount(owner, records)
  await screen.findByText(reportId)
  const visibility = vi.spyOn(document, 'visibilityState', 'get').mockReturnValue('hidden')
  act(() => { document.dispatchEvent(new Event('visibilitychange')) })
  expect(screen.queryByText(reportId)).toBeNull()
  expect(owner.getSnapshot().status).toBe('checking')
  expect(transport).toHaveBeenCalledTimes(1)
  expect(records).toHaveBeenCalledTimes(1)
  act(() => { window.dispatchEvent(new Event('focus')) })
  expect(transport).toHaveBeenCalledTimes(1)
  visibility.mockReturnValue('visible')
  act(() => { document.dispatchEvent(new Event('visibilitychange')) })
  await screen.findByText(otherId)
  expect(transport).toHaveBeenCalledTimes(2)
})

it.each(['focus', 'pageshow'])('requires fresh context after a window %s event', async event => {
  const transport = vi.fn<typeof fetch>().mockImplementation(async () => context())
  const owner = ownerFor(transport)
  const records = vi.fn<typeof fetch>().mockResolvedValueOnce(page()).mockResolvedValueOnce(page(scope, otherId))
  mount(owner, records)
  await screen.findByText(reportId)
  act(() => { window.dispatchEvent(new Event(event)) })
  expect(screen.queryByText(reportId)).toBeNull()
  await screen.findByText(otherId)
  expect(transport).toHaveBeenCalledTimes(2)
})

it('removes records at logout initiation and leaves honest recovery after an unconfirmed logout', async () => {
  const pending = deferred<Response>()
  const transport = vi.fn<typeof fetch>().mockResolvedValueOnce(context()).mockReturnValueOnce(pending.promise)
  const owner = ownerFor(transport)
  const records = vi.fn<typeof fetch>().mockResolvedValue(page())
  mount(owner, records)
  await screen.findByText(reportId)
  const signOut = screen.getByRole('button', { name: 'Sign out' })
  signOut.focus(); fireEvent.click(signOut)
  expect(screen.queryByText(reportId)).toBeNull()
  expect(screen.getByText('Checking sign-out…')).toBeTruthy()
  expect.soft(document.activeElement).toBe(screen.getByRole('status'))
  const back = screen.getByRole('link', { name: 'Go to the report form' }); back.focus()
  await act(async () => { pending.resolve(response({}, 503)) })
  await screen.findByText('Sign-out was not confirmed. Check your session before continuing.')
  expect(screen.queryByText(reportId)).toBeNull()
  expect(records).toHaveBeenCalledTimes(1)
  expect(screen.getByRole('button', { name: 'Check session' })).toBeTruthy()
  expect(document.activeElement).toBe(back)
})

it('pauses the shared owner on route departure and cancels a pending record read', async () => {
  const waiting = deferred<Response>()
  const owner = ownerFor(vi.fn<typeof fetch>().mockImplementation(async () => context()))
  const records = vi.fn<typeof fetch>().mockReturnValue(waiting.promise)
  const view = mount(owner, records)
  await screen.findByText('Loading reports…')
  await act(async () => { await view.router.navigate({ to: '/' }) })
  await screen.findByText('Fictional report route')
  expect(owner.getSnapshot().status).toBe('checking')
  expect(records.mock.calls[0][1]?.signal?.aborted).toBe(true)
  await act(async () => { waiting.resolve(page()) })
  expect(screen.queryByText(reportId)).toBeNull()
})

it('survives StrictMode without disposed readers or unverified old results', async () => {
  const owner = ownerFor(vi.fn<typeof fetch>().mockImplementation(async () => context()))
  const records = vi.fn<typeof fetch>().mockImplementation(async () => page())
  mount(owner, records, true)
  await screen.findByText(reportId)
  expect(owner.getSnapshot().status).toBe('ready')
  expect(screen.getAllByRole('main')).toHaveLength(1)
  expect(screen.getAllByRole('heading', { level: 1 })).toHaveLength(1)
})

it('keeps context failure distinct from an empty record and preserves the shared report draft through read-only navigation', async () => {
  const transport = vi.fn<typeof fetch>().mockResolvedValueOnce(context()).mockResolvedValueOnce(response({}, 503))
    .mockResolvedValueOnce(context())
  const owner = ownerFor(transport); await owner.refresh()
  const held = owner.getSnapshot().submission!
  held.edit('Fictional report still being written.', false)
  const records = vi.fn<typeof fetch>().mockResolvedValue(page())
  mount(owner, records)
  await screen.findByText('Your session could not be checked. Check it again before continuing.')
  expect(records).not.toHaveBeenCalled()
  expect(screen.queryByText('No reports on this page.')).toBeNull()
  fireEvent.click(screen.getByRole('button', { name: 'Check session' }))
  await screen.findByText(reportId)
  expect(owner.getSnapshot().submission).toBe(held)
  expect(held.getSnapshot().text).toBe('Fictional report still being written.')
})
