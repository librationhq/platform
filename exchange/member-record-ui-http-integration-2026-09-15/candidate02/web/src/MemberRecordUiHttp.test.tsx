import { act, cleanup, fireEvent, render, screen, waitFor, within } from '@testing-library/react'
import { createMemoryHistory, createRootRoute, createRoute, createRouter, Link, Outlet, RouterProvider } from '@tanstack/react-router'
import { afterEach, beforeAll, expect, inject, test } from 'vitest'
import { MemberReport } from './MemberReport'
import { MemberRecordRoute } from './MemberRecordRoute'
import { createMemberReporting } from './memberReporting'

declare module 'vitest' {
  export interface ProvidedContext { memberHttpOrigin: string; memberHttpRunId: string; memberHttpFixture: string }
}
type Identity = { tenant_id: string; member_id: string; session_id: string; display_name: string }
const origin = inject('memberHttpOrigin'), runId = inject('memberHttpRunId')
const fixture = JSON.parse(inject('memberHttpFixture')) as {
  tenant: string; password: string
  members: Record<'alpha' | 'beta' | 'session' | 'notice' | 'notice_other', { handle: string; id: string }>
  notices: { shared: string; corrupt: string; other_only: string }
}
const wire = globalThis.fetch.bind(globalThis)
const owners: ReturnType<typeof createMemberReporting>[] = []
const observe = (value: object) => console.log('MEMBER_RECORD_UI_HTTP_OBSERVATION ' + JSON.stringify({ run_id: runId, ...value }))

beforeAll(async () => {
  const url = new URL(origin)
  expect(url.protocol).toBe('http:'); expect(url.hostname).toBe('127.0.0.1'); expect(url.port).not.toBe('')
  expect([url.username, url.password, url.search, url.hash, url.pathname]).toEqual(['', '', '', '', '/'])
  const response = await wire(new URL('/__member_http_identity', origin), { signal: AbortSignal.timeout(8000) })
  expect(response.status).toBe(200)
  expect(await response.json()).toEqual({ run_id: runId })
})
afterEach(() => { cleanup(); owners.splice(0).forEach(owner => owner.dispose()) })

// Test-only Node memory cookie bridge. Server responses issue/revoke the
// actual credential. This does not qualify native browser cookie policy.
function client(label: string) {
  let cookie: string | null = null
  const logins: Identity[] = []
  const reports: { report_id: string; receipt_id: string }[] = []
  const reads: { kind: string; status: number }[] = []
  const contexts: number[] = []
  const transport: typeof fetch = async (input, init = {}) => {
    const path = String(input), method = init.method ?? 'GET', parsed = new URL(path, origin)
    expect(path.startsWith('/')).toBe(true); expect(parsed.origin).toBe(new URL(origin).origin)
    expect(['GET /api/member/session/context', 'POST /api/member/session/login',
      'POST /api/member/session/logout', 'POST /api/reports', 'GET /api/member/record'])
      .toContain(`${method} ${parsed.pathname}`)
    expect(init.credentials).toBe('same-origin'); expect(init.redirect).toBe('error')
    const headers = new Headers(init.headers)
    expect(headers.has('Cookie')).toBe(false)
    if (cookie !== null) headers.set('Cookie', `spine_member_session=${cookie}`)
    if (method === 'POST') headers.set('Origin', new URL(origin).origin)
    if (parsed.pathname === '/api/member/record') {
      expect(init.cache).toBe('no-store'); expect(init.body).toBeUndefined()
      expect([...parsed.searchParams.keys()].every(key => ['kind', 'cursor'].includes(key))).toBe(true)
      expect(headers.has('X-Libration-Report-Scope')).toBe(false)
    }
    const signal = init.signal ? AbortSignal.any([init.signal, AbortSignal.timeout(8000)]) : AbortSignal.timeout(8000)
    const response = await wire(parsed, { ...init, headers, signal })
    const setCookie = response.headers.get('set-cookie')
    if (setCookie !== null) {
      const parts = setCookie.split(';').map(part => part.trim())
      const attributes = parts.slice(1).map(part => part.toLowerCase())
      for (const expected of ['secure', 'httponly', 'samesite=strict', 'path=/']) expect(attributes).toContain(expected)
      expect(attributes.some(part => part.startsWith('domain='))).toBe(false)
      expect(parts[0].startsWith('spine_member_session=')).toBe(true)
      cookie = attributes.includes('max-age=0') ? null : parts[0].slice('spine_member_session='.length)
      if (cookie !== null) expect(cookie).toMatch(/^[A-Za-z0-9_-]{43}$/)
    }
    const value = await response.clone().json()
    observe({ kind: 'request', label, method, path: parsed.pathname, status: response.status })
    if (parsed.pathname === '/api/member/session/context') contexts.push(response.status)
    if (parsed.pathname === '/api/member/session/login' && response.ok) {
      logins.push(value); observe({ kind: 'login', label, identity: value })
    }
    if (parsed.pathname === '/api/member/session/logout' && response.ok) {
      expect(value).toEqual({ logged_out: true }); expect(cookie).toBeNull()
      observe({ kind: 'logout', label, session_id: logins.at(-1)!.session_id })
    }
    if (parsed.pathname === '/api/reports') {
      const body = JSON.parse(init.body as string)
      expect(body.reporter_ref).toBeNull()
      reports.push({ report_id: value.report_id, receipt_id: value.receipt_id })
      observe({ kind: 'report', label, request_id: body.request_id, report_id: value.report_id,
        receipt_id: value.receipt_id, scope: headers.get('X-Libration-Report-Scope'), status: response.status })
    }
    if (parsed.pathname === '/api/member/record') {
      expect(response.headers.get('cache-control')).toBe('no-store')
      reads.push({ kind: parsed.searchParams.get('kind')!, status: response.status })
      observe({ kind: 'record', label, status: response.status,
        ...(response.status === 200 ? { scope: value.scope, view_kind: value.kind,
          object_refs: value.items.map((item: { report_id?: string; notice_id?: string }) =>
            value.kind === 'reports' ? `report:${item.report_id}` : `notice:${item.notice_id}`),
          pagination_cutoff: value.pagination_cutoff, read_started_at: value.read_started_at } : {}) })
    }
    return response
  }
  const owner = createMemberReporting(transport)
  owners.push(owner)
  return { owner, transport, logins, reports, reads, contexts,
    async revokeElsewhere() {
      const retained = cookie
      expect(retained).not.toBeNull()
      try {
        const response = await transport('/api/member/session/logout', {
          method: 'POST', credentials: 'same-origin', redirect: 'error', cache: 'no-store',
        })
        expect(response.status).toBe(200)
      } finally {
        // Keep this tab's old credential to exercise a genuinely revoked
        // cookie on its next context request, without notifying its owner.
        cookie = retained
      }
    },
  }
}

async function mount(http: ReturnType<typeof client>) {
  const root = createRootRoute({ component: () => <>
    <nav aria-label="Rehearsal pages"><Link to="/record">Open retained record</Link></nav><Outlet />
  </> })
  const report = createRoute({ getParentRoute: () => root, path: '/', component: () => <MemberReport owner={http.owner} /> })
  const record = createRoute({ getParentRoute: () => root, path: '/record',
    component: () => <MemberRecordRoute owner={http.owner} transport={http.transport} /> })
  const router = createRouter({ routeTree: root.addChildren([report, record]),
    history: createMemoryHistory({ initialEntries: ['/'] }), defaultPreload: false })
  render(<RouterProvider router={router} />)
  await screen.findByText('Reporting without a verified member session.')
}
async function signIn(http: ReturnType<typeof client>, member: 'alpha' | 'notice') {
  // jsdom activation is not native keyboard qualification. No context,
  // login or API response is replaced by a fixture.
  const summary = screen.getByText('Sign in', { selector: 'summary' })
  fireEvent.click(summary)
  expect((summary.parentElement as HTMLDetailsElement).open).toBe(true)
  fireEvent.change(screen.getByLabelText('Member handle'), { target: { value: fixture.members[member].handle } })
  fireEvent.change(screen.getByLabelText('Password'), { target: { value: fixture.password } })
  fireEvent.submit(screen.getByRole('form', { name: 'Member sign-in' }))
  expect((screen.getByLabelText('Password') as HTMLInputElement).value).toBe('')
  await screen.findByText('Reporting with your member session.')
  expect(http.logins.at(-1)?.member_id).toBe(fixture.members[member].id)
}
async function openRecord() {
  fireEvent.click(screen.getByRole('link', { name: 'Open retained record' }))
  await screen.findByRole('heading', { level: 1, name: 'Your retained record' })
}

test('submitted report is visible in its own record; route visits retain a draft and sign-out clears it', async () => {
  const http = client('alpha')
  await mount(http); await signIn(http, 'alpha')
  fireEvent.change(screen.getByLabelText('What is happening, and where?'), {
    target: { value: 'The fictional west entrance ramp needs repair.' },
  })
  fireEvent.click(screen.getByRole('button', { name: 'Send report' }))
  await screen.findByText('Received.')
  expect(http.reports).toHaveLength(1)
  expect(screen.getByText(http.reports[0].receipt_id)).toBeTruthy()
  fireEvent.click(screen.getByRole('button', { name: 'Start another report' }))
  const draft = 'An unfinished fictional access report remains in this tab.'
  fireEvent.change(screen.getByLabelText('What is happening, and where?'), { target: { value: draft } })
  const held = http.owner.getSnapshot().submission
  await openRecord()
  await screen.findByText('1 report on this page.')
  expect(screen.getByText(http.reports[0].report_id)).toBeTruthy()
  expect(screen.getByRole('heading', { level: 2, name: /^Report received / })).toBeTruthy()
  expect(screen.getByText('No disposition recorded.')).toBeTruthy()
  expect(document.body.textContent).not.toContain(draft)
  fireEvent.click(screen.getByRole('button', { name: 'Notices' }))
  await screen.findByText('No notices on this page.')
  fireEvent.click(screen.getByRole('button', { name: 'Reports' }))
  await screen.findByText('1 report on this page.')
  fireEvent.click(screen.getByRole('link', { name: 'Go to the report form' }))
  const input = await screen.findByLabelText('What is happening, and where?') as HTMLTextAreaElement
  expect(input.value).toBe(draft); expect(http.owner.getSnapshot().submission).toBe(held)
  await openRecord(); await screen.findByText('1 report on this page.')
  const signOut = screen.getByRole('button', { name: 'Sign out' })
  signOut.focus(); fireEvent.click(signOut)
  expect(screen.queryByText(http.reports[0].report_id)).toBeNull()
  // An owner publication does not certify a new record-host visit. Follow
  // the offered explicit host check; never adopt that ready view implicitly.
  await screen.findByText('Check your session before continuing.')
  expect(document.activeElement?.textContent).toBe('Check your session before continuing.')
  expect(http.owner.getSnapshot().context?.member).toBeNull()
  fireEvent.click(screen.getByRole('button', { name: 'Check session' }))
  await screen.findByText('Records require a current member session.')
  expect(document.activeElement?.textContent).toBe('Records require a current member session.')
  expect(http.owner.getSnapshot().context?.member).toBeNull()
  fireEvent.click(screen.getByRole('link', { name: 'Go to the report form' }))
  expect((await screen.findByLabelText('What is happening, and where?') as HTMLTextAreaElement).value).toBe('')
  expect(http.owner.getSnapshot().submission).not.toBe(held)
  expect(http.reads).toEqual(['reports', 'notices', 'reports', 'reports'].map(kind => ({ kind, status: 200 })))
}, 25000)

test('recorded guidance remains recipient-scoped and disappears after actual server revocation is observed', async () => {
  const http = client('notice')
  await mount(http); await signIn(http, 'notice'); await openRecord()
  await screen.findByText('No reports on this page.')
  fireEvent.click(screen.getByRole('button', { name: 'Notices' }))
  await screen.findByText('2 notices on this page.')
  const guidance = screen.getByText('Use the other fictional entrance.')
  expect(guidance.closest('details')).toBeNull()
  expect(screen.getByText('Guidance unavailable.')).toBeTruthy()
  expect(screen.getAllByText('SMS: Delivery suppressed')).toHaveLength(2)
  for (const id of [fixture.notices.shared, fixture.notices.corrupt]) {
    const entry = screen.getByText(id).closest('li')!
    const deliveries = within(entry).getByRole('list')
    expect([...deliveries.children].map(item => item.textContent)).toEqual(['SMS: Delivery suppressed'])
  }
  for (const excluded of [fixture.notices.other_only, fixture.members.notice_other.id,
    '+15550100001', 'fictional-approver', 'private fixture words']) expect(document.body.textContent).not.toContain(excluded)
  await http.revokeElsewhere()
  expect(guidance.isConnected).toBe(true)
  // This is a synthetic focus event exercising the return handler against the
  // real server, not evidence of a native hidden/visible transition.
  act(() => { window.dispatchEvent(new Event('focus')) })
  expect(guidance.isConnected).toBe(false)
  await waitFor(() => expect(http.owner.getSnapshot().status).toBe('unavailable'))
  expect(http.contexts.at(-1)).toBe(401)
  expect(screen.queryByRole('group', { name: 'Record type' })).toBeNull()
  expect(document.body.textContent).not.toContain(fixture.notices.shared)
  expect(http.reads).toEqual(['reports', 'notices'].map(kind => ({ kind, status: 200 })))
}, 25000)
