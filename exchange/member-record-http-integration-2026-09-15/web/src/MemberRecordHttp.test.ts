import { afterEach, beforeAll, expect, inject, test } from 'vitest'
import { createMemberReporting } from './memberReporting'
import { createMemberRecordReader, type MemberRecordScope } from './memberRecord'

declare module 'vitest' {
  export interface ProvidedContext { memberHttpOrigin: string; memberHttpRunId: string; memberHttpFixture: string }
}
type Identity = MemberRecordScope & { display_name: string }
type MemberName = 'alpha' | 'beta' | 'session' | 'notice' | 'notice_other'
const origin = inject('memberHttpOrigin'), runId = inject('memberHttpRunId')
const fixture = JSON.parse(inject('memberHttpFixture')) as {
  tenant: string; password: string
  members: Record<MemberName, { handle: string; id: string }>
  notices: { shared: string; corrupt: string; other_only: string }
}
const wire = globalThis.fetch.bind(globalThis)
const cleanups: (() => void)[] = []
const observe = (value: object) => console.log('MEMBER_RECORD_HTTP_OBSERVATION ' + JSON.stringify({ run_id: runId, ...value }))
const scopeOf = (identity: MemberRecordScope): MemberRecordScope => ({ tenant_id: identity.tenant_id,
  member_id: identity.member_id, session_id: identity.session_id })

beforeAll(async () => {
  const url = new URL(origin)
  expect(url.protocol).toBe('http:'); expect(url.hostname).toBe('127.0.0.1'); expect(url.port).not.toBe('')
  expect([url.username, url.password, url.search, url.hash, url.pathname]).toEqual(['', '', '', '', '/'])
  const response = await wire(new URL('/__member_http_identity', origin), { signal: AbortSignal.timeout(8000) })
  expect(response.status).toBe(200)
  expect(await response.json()).toEqual({ run_id: runId })
})
afterEach(() => { cleanups.splice(0).forEach(cleanup => cleanup()) })

/** Test-only Node memory cookie bridge. Actual HTTP sets/revokes the token;
 * this is not native Secure/HttpOnly/SameSite cookie enforcement. */
function client(label: string) {
  let cookie: string | null = null
  const transport: typeof fetch = async (input, init = {}) => {
    const path = String(input), method = init.method ?? 'GET'
    const parsed = new URL(path, origin)
    expect(parsed.origin).toBe(new URL(origin).origin)
    expect(path.startsWith('/')).toBe(true)
    expect([
      'GET /api/member/session/context', 'POST /api/member/session/login',
      'POST /api/member/session/logout', 'POST /api/reports', 'GET /api/member/record',
    ]).toContain(`${method} ${parsed.pathname}`)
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
    if (parsed.pathname === '/api/member/session/login' && response.ok) observe({ kind: 'login', label, identity: value })
    if (parsed.pathname === '/api/member/session/logout' && response.ok) {
      expect(value).toEqual({ logged_out: true }); expect(cookie).toBeNull()
      observe({ kind: 'logout', label })
    }
    if (parsed.pathname === '/api/reports') {
      const body = JSON.parse(init.body as string)
      expect(body.reporter_ref).toBeNull()
      observe({ kind: 'report', label, request_id: body.request_id, report_id: value.report_id,
        receipt_id: value.receipt_id, scope: headers.get('X-Libration-Report-Scope'), status: response.status })
    }
    if (parsed.pathname === '/api/member/record') {
      expect(response.headers.get('cache-control')).toBe('no-store')
      // Only fictional reference metadata is logged, never guidance, report
      // narrative, credentials, error text, or raw response bodies.
      observe({ kind: 'record', label, status: response.status,
        ...(response.status === 200 ? { scope: value.scope, view_kind: value.kind,
          object_refs: value.items.map((item: { report_id?: string; notice_id?: string }) =>
            value.kind === 'reports' ? `report:${item.report_id}` : `notice:${item.notice_id}`),
          pagination_cutoff: value.pagination_cutoff, read_started_at: value.read_started_at } : {}) })
    }
    return response
  }
  const owner = createMemberReporting(transport), reader = createMemberRecordReader(transport)
  cleanups.push(() => { reader.dispose(); owner.dispose() })
  return { owner, reader,
    async signIn(member: MemberName) {
      reader.cancel()
      await owner.login(fixture.members[member].handle, fixture.password)
      expect(owner.getSnapshot().status).toBe('ready')
      const identity = owner.getSnapshot().context?.member
      expect(identity?.member_id).toBe(fixture.members[member].id)
      return identity as Identity
    },
    async signOut() {
      const identity = owner.getSnapshot().context?.member
      expect(identity).toBeTruthy()
      reader.cancel()
      await owner.logout()
      expect(owner.getSnapshot().context?.member).toBeNull()
      observe({ kind: 'revoked', label, session_id: identity!.session_id })
    },
    copyCookie() { if (cookie === null) throw new Error('Missing fictional cookie'); return cookie },
    async usingCopiedCookie<T>(copied: string, action: () => Promise<T>) {
      const current = cookie; cookie = copied
      try { return await action() } finally { cookie = current }
    },
    async submit(index: number) {
      const submission = owner.getSnapshot().submission
      expect(submission).not.toBeNull()
      submission!.startAnother()
      submission!.edit(`The fictional access ramp needs repair. Fixture report ${index}.`, false)
      await submission!.send()
      expect(submission!.getSnapshot().phase).toBe('received')
      const receipt = submission!.getSnapshot().receipt!
      expect(receipt.admission_state).toBe('admitted')
      expect(receipt.report_id).not.toBeNull()
      return receipt.report_id!
    },
  }
}

test('actual report history crosses HTTP pagination and survives a new session without broadening ownership', async () => {
  const alpha = client('alpha'), beta = client('beta')
  const firstIdentity = await alpha.signIn('alpha'), betaIdentity = await beta.signIn('beta')
  const reports: string[] = []
  for (let index = 0; index < 21; index++) reports.push(await alpha.submit(index))
  const betaReport = await beta.submit(99)
  const first = await alpha.reader.readPage(scopeOf(firstIdentity))
  expect(first.kind).toBe('reports'); expect(first.items).toHaveLength(20); expect(first.next_cursor).not.toBeNull()
  const second = await alpha.reader.readPage(scopeOf(firstIdentity), { cursor: first.next_cursor! })
  expect(second.kind).toBe('reports'); expect(second.items).toHaveLength(1); expect(second.next_cursor).toBeNull()
  if (first.kind !== 'reports' || second.kind !== 'reports') throw new Error('Wrong record kind')
  expect(new Set([...first.items, ...second.items].map(item => item.report_id))).toEqual(new Set(reports))
  expect(second.pagination_cutoff).toBe(first.pagination_cutoff)
  expect([...first.items, ...second.items].every(item => item.disposition.state === 'not_recorded')).toBe(true)
  expect(JSON.stringify([first, second])).not.toContain(betaReport)
  const ownBeta = await beta.reader.readPage(scopeOf(betaIdentity))
  expect(ownBeta.kind === 'reports' && ownBeta.items.map(item => item.report_id)).toEqual([betaReport])
  await expect(beta.reader.readPage(scopeOf(betaIdentity), { cursor: first.next_cursor! })).rejects.toMatchObject({ code: 'cursor_rejected' })
  await alpha.signOut()
  const nextIdentity = await alpha.signIn('alpha')
  expect(nextIdentity.member_id).toBe(firstIdentity.member_id)
  expect(nextIdentity.session_id).not.toBe(firstIdentity.session_id)
  const later = await alpha.reader.readPage(scopeOf(nextIdentity))
  const laterTail = await alpha.reader.readPage(scopeOf(nextIdentity), { cursor: later.next_cursor! })
  if (later.kind !== 'reports' || laterTail.kind !== 'reports') throw new Error('Wrong record kind')
  expect(new Set([...later.items, ...laterTail.items].map(item => item.report_id))).toEqual(new Set(reports))
  await expect(alpha.reader.readPage(scopeOf(firstIdentity))).rejects.toMatchObject({ code: 'invalid_response' })
  await expect(alpha.reader.readPage(scopeOf(betaIdentity))).rejects.toMatchObject({ code: 'invalid_response' })
  await expect(alpha.reader.readPage(scopeOf(nextIdentity), { cursor: first.next_cursor! })).rejects.toMatchObject({ code: 'cursor_rejected' })
}, 35000)

test('anonymous and copied revoked cookies refuse; an authenticated empty read is still audited', async () => {
  const session = client('session')
  const expected = { tenant_id: fixture.tenant, member_id: fixture.members.session.id,
    session_id: '00000000-0000-0000-0000-000000000001' }
  await expect(session.reader.readPage(expected)).rejects.toMatchObject({ code: 'session_required' })
  const identity = await session.signIn('session')
  expect((await session.reader.readPage(scopeOf(identity))).items).toEqual([])
  const copied = session.copyCookie()
  await session.signOut()
  await expect(session.usingCopiedCookie(copied, () => session.reader.readPage(scopeOf(identity))))
    .rejects.toMatchObject({ code: 'session_required' })
})

test('direct synthetic notice fixtures cross the real adapter with recipient-specific projection and unavailable guidance', async () => {
  const own = client('notice'), other = client('notice-other')
  const ownIdentity = await own.signIn('notice'), otherIdentity = await other.signIn('notice_other')
  const page = await own.reader.readPage(scopeOf(ownIdentity), { kind: 'notices' })
  if (page.kind !== 'notices') throw new Error('Wrong record kind')
  expect(new Set(page.items.map(item => item.notice_id))).toEqual(new Set([fixture.notices.shared, fixture.notices.corrupt]))
  expect(page.items.find(item => item.notice_id === fixture.notices.shared)).toMatchObject({
    lifecycle: 'dispatching', guidance: { availability: 'available', text: 'Use the other fictional entrance.' },
    deliveries: [{ channel: 'sms', state: 'endpoint_suppressed' }],
  })
  expect(page.items.find(item => item.notice_id === fixture.notices.corrupt)?.guidance)
    .toEqual({ availability: 'unavailable', text: null })
  for (const excluded of [fixture.notices.other_only, fixture.members.notice_other.id, '+15550100001',
    'fictional-approver', 'reason_refs', 'private fixture words']) expect(JSON.stringify(page)).not.toContain(excluded)
  const theirPage = await other.reader.readPage(scopeOf(otherIdentity), { kind: 'notices' })
  if (theirPage.kind !== 'notices') throw new Error('Wrong record kind')
  expect(new Set(theirPage.items.map(item => item.notice_id))).toEqual(new Set([fixture.notices.shared, fixture.notices.other_only]))
  expect(theirPage.items.find(item => item.notice_id === fixture.notices.shared)?.deliveries)
    .toEqual([{ channel: 'email', state: 'gateway_accepted' }])
})
