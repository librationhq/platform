import { act, cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react'
import { afterEach, beforeAll, expect, inject, test } from 'vitest'
import { MemberReport } from './MemberReport'
import { createMemberReporting } from './memberReporting'

declare module 'vitest' {
  export interface ProvidedContext { memberHttpOrigin: string; memberHttpRunId: string; memberHttpFixture: string }
}

type Identity = { tenant_id: string; member_id: string; session_id: string; display_name: string }
type ReportWire = { body: string; scope: string; status: number; receiptId: string | null }
const wire = globalThis.fetch.bind(globalThis)
const origin = inject('memberHttpOrigin')
const runId = inject('memberHttpRunId')
const fixture = JSON.parse(inject('memberHttpFixture')) as {
  tenant: string; password: string
  members: { alpha: { handle: string; id: string }; beta: { handle: string; id: string } }
}
const scopeHeader = 'X-Libration-Report-Scope'
const scopeOf = (identity: Identity) => `${identity.tenant_id}/${identity.session_id}`
const owners: ReturnType<typeof createMemberReporting>[] = []
const observe = (value: object) => console.log('MEMBER_HTTP_OBSERVATION ' + JSON.stringify({ run_id: runId, ...value }))

beforeAll(async () => {
  const parsed = new URL(origin)
  expect(parsed.protocol).toBe('http:')
  expect(parsed.hostname).toBe('127.0.0.1')
  expect(parsed.port).not.toBe('')
  expect([parsed.username, parsed.password, parsed.search, parsed.hash]).toEqual(['', '', '', ''])
  expect(parsed.pathname).toBe('/')
  const marker = await wire(new URL('/__member_http_identity', origin), { signal: AbortSignal.timeout(8000) })
  expect(marker.status).toBe(200)
  expect(await marker.json()).toEqual({ run_id: runId })
})

afterEach(() => {
  cleanup()
  owners.splice(0).forEach((owner) => owner.dispose())
})

/** Explicit synthetic bridge: Node sends a test-memory cookie jar over HTTP.
 * It does NOT implement native Secure/HttpOnly/SameSite/browser cookie policy.
 * Only actual server responses set cookies; no identity/session response is mocked.
 */
function bridge(label: string) {
  let bearer: string | null = null
  const reports: ReportWire[] = []
  const logins: Identity[] = []
  const contexts: Array<{ tenant_id: string; member: Identity | null }> = []
  const transport: typeof fetch = async (input, init = {}) => {
    const path = String(input)
    const method = init.method ?? 'GET'
    expect([
      'GET /api/member/session/context', 'POST /api/member/session/login',
      'POST /api/member/session/logout', 'POST /api/reports',
    ]).toContain(`${method} ${path}`)
    expect(init.credentials).toBe('same-origin')
    expect(init.redirect).toBe('error')
    const headers = new Headers(init.headers)
    expect(headers.has('Cookie')).toBe(false)
    const cookiePresent = bearer !== null
    if (bearer !== null) headers.set('Cookie', `spine_member_session=${bearer}`)
    if (method === 'POST') headers.set('Origin', new URL(origin).origin)
    const signal = init.signal
      ? AbortSignal.any([init.signal, AbortSignal.timeout(8000)]) : AbortSignal.timeout(8000)
    const response = await wire(new URL(path, origin), { ...init, headers, signal })
    const cookie = response.headers.get('set-cookie')
    if (cookie !== null) {
      const parts = cookie.split(';').map((part) => part.trim())
      const attributes = parts.slice(1).map((part) => part.toLowerCase())
      expect(attributes).toContain('secure')
      expect(attributes).toContain('httponly')
      expect(attributes).toContain('samesite=strict')
      expect(attributes).toContain('path=/')
      expect(attributes.some((part) => part.startsWith('domain='))).toBe(false)
      expect(parts[0].startsWith('spine_member_session=')).toBe(true)
      if (attributes.includes('max-age=0')) bearer = null
      else {
        const value = parts[0].slice('spine_member_session='.length)
        expect(/^[A-Za-z0-9_-]{43}$/.test(value)).toBe(true)
        bearer = value
      }
    }
    const value = await response.clone().json()
    if (path === '/api/member/session/login' && response.ok) {
      logins.push(value as Identity)
      observe({ kind: 'login', label, identity: value })
    }
    if (path === '/api/member/session/context' && response.ok) {
      contexts.push(value)
      expect(response.headers.get('cache-control')).toBe('no-store')
    }
    if (path === '/api/member/session/logout' && response.ok) {
      expect(value).toEqual({ logged_out: true })
      expect(bearer === null).toBe(true)
      observe({ kind: 'logout', label, session_id: logins.at(-1)?.session_id })
    }
    if (path === '/api/reports') {
      expect(typeof init.body).toBe('string')
      const body = JSON.parse(init.body as string)
      expect(body.reporter_ref).toBeNull()
      expect(Object.keys(body).sort()).toEqual([
        'affirmative_emergency_request', 'content_text', 'reporter_ref', 'request_id',
      ])
      const scope = headers.get(scopeHeader)
      expect(typeof scope).toBe('string')
      reports.push({ body: init.body as string, scope: scope!, status: response.status,
        receiptId: value.receipt_id ?? null })
      observe({ kind: 'report', label, request_id: body.request_id, scope,
        cookie_present: cookiePresent, reporter_ref: body.reporter_ref,
        status: response.status, receipt_id: value.receipt_id ?? null })
    }
    return response
  }
  return {
    transport, reports, logins, contexts,
    copyBearer: () => { if (bearer === null) throw new Error('Missing synthetic bearer'); return bearer },
    async loginElsewhere(member: 'alpha' | 'beta') {
      const response = await transport('/api/member/session/login', {
        method: 'POST', credentials: 'same-origin', redirect: 'error', cache: 'no-store',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ handle: fixture.members[member].handle, password: fixture.password }),
      })
      expect(response.status).toBe(200)
      return logins.at(-1)!
    },
    async replay(old: ReportWire, scope: string, copiedBearer?: string) {
      const current = bearer
      if (copiedBearer !== undefined) bearer = copiedBearer
      try {
        return await transport('/api/reports', { method: 'POST', credentials: 'same-origin', redirect: 'error',
          headers: { 'Content-Type': 'application/json', [scopeHeader]: scope }, body: old.body })
      } finally { bearer = current }
    },
  }
}

async function mount(label: string) {
  const http = bridge(label)
  const owner = createMemberReporting(http.transport)
  owners.push(owner)
  render(<MemberReport owner={owner} />)
  await screen.findByText('Reporting without a verified member session.')
  expect(http.contexts.at(-1)).toEqual({ tenant_id: fixture.tenant, member: null })
  return { http, owner }
}

async function signIn(http: ReturnType<typeof bridge>, member: 'alpha' | 'beta') {
  fireEvent.change(screen.getByLabelText('Member handle'), { target: { value: fixture.members[member].handle } })
  fireEvent.change(screen.getByLabelText('Password'), { target: { value: fixture.password } })
  fireEvent.submit(screen.getByRole('form', { name: 'Member sign-in' }))
  // Password clearing happens before the asynchronous HTTP action finishes.
  expect((screen.getByLabelText('Password') as HTMLInputElement).value).toBe('')
  await screen.findByText('Reporting with your member session.')
  const identity = http.logins.at(-1)!
  expect(identity.member_id).toBe(fixture.members[member].id)
  expect(http.contexts.at(-1)?.member).toEqual(identity)
  return identity
}

function draft(text: string) {
  fireEvent.change(screen.getByLabelText('What is happening, and where?'), { target: { value: text } })
}

async function submit(http: ReturnType<typeof bridge>, text: string) {
  draft(text)
  fireEvent.click(screen.getByRole('button', { name: 'Send report' }))
  await screen.findByText('Received.')
  const report = http.reports.at(-1)!
  expect(report.status).toBe(200)
  expect(screen.getByText(report.receiptId!)).toBeTruthy()
  return report
}

test('confirmed unverified context reaches a real receipt with no contact principal', async () => {
  const { http } = await mount('unverified')
  const report = await submit(http, 'The fictional east ramp needs repair.')
  expect(report.scope).toBe(`${fixture.tenant}/unverified`)
  expect(http.logins).toHaveLength(0)
})

test('member receipt uses the cookie; UI logout clears text and durably revokes the copied bearer', async () => {
  const { http, owner } = await mount('member-logout')
  draft('A fictional pre-login draft that must be cleared.')
  const identity = await signIn(http, 'alpha')
  expect((screen.getByLabelText('What is happening, and where?') as HTMLTextAreaElement).value).toBe('')
  const report = await submit(http, 'The fictional library door needs adjustment.')
  expect(report.scope).toBe(scopeOf(identity))
  const copiedBearer = http.copyBearer()
  fireEvent.click(screen.getByRole('button', { name: 'Start another report' }))
  draft('A fictional private draft before sign-out.')
  const oldSubmission = owner.getSnapshot().submission!
  fireEvent.click(screen.getByRole('button', { name: 'Sign out' }))
  expect(oldSubmission.getSnapshot().text).toBe('')
  expect(screen.queryByLabelText('What is happening, and where?')).toBeNull()
  await screen.findByText('Reporting without a verified member session.')
  expect((screen.getByLabelText('What is happening, and where?') as HTMLTextAreaElement).value).toBe('')
  expect(screen.queryByText(report.receiptId!)).toBeNull()
  expect(http.contexts.at(-1)?.member).toBeNull()
  const refused = await http.replay(report, scopeOf(identity), copiedBearer)
  expect(refused.status).toBe(401)
  expect((await refused.text()).includes(report.receiptId!)).toBe(false)
})

test('a switched member and a new session cannot expose old state or reuse earlier intent', async () => {
  const { http, owner } = await mount('session-switch')
  await signIn(http, 'alpha')
  const alphaReceipt = await submit(http, 'The fictional north entrance needs repair.')
  // A second tab signs in; it shares the test cookie jar but not this owner's state.
  const beta = await http.loginElsewhere('beta')
  fireEvent(window, new Event('focus'))
  expect(screen.queryByText(alphaReceipt.receiptId!)).toBeNull()
  await screen.findByText('Signed in as Fictional Beta.')
  expect((screen.getByLabelText('What is happening, and where?') as HTMLTextAreaElement).value).toBe('')
  const foreignReplay = await http.replay(alphaReceipt, scopeOf(beta))
  expect(foreignReplay.status).toBe(409)
  expect((await foreignReplay.text()).includes(alphaReceipt.receiptId!)).toBe(false)
  const betaReceipt = await submit(http, 'The fictional west path needs repair.')
  fireEvent.click(screen.getByRole('button', { name: 'Start another report' }))
  draft('A fictional draft tied to the earlier beta session.')
  const oldSubmission = owner.getSnapshot().submission!
  const betaAgain = await http.loginElsewhere('beta')
  expect(betaAgain.member_id).toBe(beta.member_id)
  expect(betaAgain.session_id).not.toBe(beta.session_id)
  // Before this tab rechecks context, its old scope goes over real HTTP with
  // the new cookie. The server must refuse instead of relabeling the draft.
  fireEvent.click(screen.getByRole('button', { name: 'Send report' }))
  await screen.findByRole('button', { name: 'Try again' })
  expect(http.reports.at(-1)?.status).toBe(409)
  expect(http.reports.at(-1)?.scope).toBe(scopeOf(beta))
  await act(async () => { fireEvent(window, new Event('focus')) })
  await waitFor(() => expect(owner.getSnapshot().context?.member?.session_id).toBe(betaAgain.session_id))
  expect(oldSubmission.getSnapshot().text).toBe('')
  expect(oldSubmission.getSnapshot().receipt).toBeNull()
  expect((screen.getByLabelText('What is happening, and where?') as HTMLTextAreaElement).value).toBe('')
  expect(screen.queryByText(alphaReceipt.receiptId!)).toBeNull()
  expect(screen.queryByText(betaReceipt.receiptId!)).toBeNull()
  const newSessionReplay = await http.replay(betaReceipt, scopeOf(betaAgain))
  expect(newSessionReplay.status).toBe(409)
  expect((await newSessionReplay.text()).includes(betaReceipt.receiptId!)).toBe(false)
})
