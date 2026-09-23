import { afterEach, expect, it, vi } from 'vitest'
import { createMemberReporting } from './memberReporting'
const tenant = '10000000-0000-4000-8000-000000000001'
const member = { tenant_id: tenant, member_id: '20000000-0000-4000-8000-000000000001',
  session_id: '30000000-0000-4000-8000-000000000001', display_name: 'Fictional Member' }
const answer = (value: unknown, status = 200) => new Response(JSON.stringify(value), { status })
afterEach(() => vi.useRealTimers())

it('loads real context endpoint with no caching and sends the fixed member scope without a claimed contact', async () => {
  const fetcher = vi.fn<typeof fetch>().mockResolvedValueOnce(answer({ tenant_id: tenant, member }))
    .mockResolvedValue(answer({}, 503))
  const owner = createMemberReporting(fetcher)
  await owner.refresh()
  expect(fetcher.mock.calls[0]).toEqual(['/api/member/session/context', expect.objectContaining({
    credentials: 'same-origin', cache: 'no-store', redirect: 'error', signal: expect.any(AbortSignal),
  })])
  const report = owner.getSnapshot().submission!
  report.edit('Fictional member report', false)
  await report.send()
  const [url, init] = fetcher.mock.calls[1]
  expect(url).toBe('/api/reports')
  expect(new Headers(init?.headers).get('X-Libration-Report-Scope')).toBe(`${tenant}/${member.session_id}`)
  expect(JSON.parse(init!.body as string).reporter_ref).toBeNull()
  const first = init!.body
  await report.send()
  expect(fetcher.mock.calls[2][1]!.body).toBe(first)
  expect(new Headers(fetcher.mock.calls[2][1]?.headers).get('X-Libration-Report-Scope'))
    .toBe(`${tenant}/${member.session_id}`)
  owner.dispose()
})

it('keeps unverified reporting explicit and refuses HTTP failures as anonymous context', async () => {
  const fetcher = vi.fn<typeof fetch>().mockResolvedValueOnce(answer({}, 401))
    .mockResolvedValueOnce(answer({ tenant_id: tenant, member: null })).mockResolvedValue(answer({}, 503))
  const owner = createMemberReporting(fetcher)
  await owner.refresh()
  expect(owner.getSnapshot()).toMatchObject({ status: 'unavailable', context: null, submission: null })
  await owner.refresh()
  owner.getSnapshot().submission!.edit('Fictional unverified report', false)
  await owner.getSnapshot().submission!.send()
  expect(new Headers(fetcher.mock.calls[2][1]?.headers).get('X-Libration-Report-Scope')).toBe(`${tenant}/unverified`)
  expect(JSON.parse(fetcher.mock.calls[2][1]!.body as string).reporter_ref).toBeNull()
  owner.dispose()
})

it('hides and clears an old report before sign-in, then verifies the returned cookie context', async () => {
  let finish!: (value: Response) => void
  const fetcher = vi.fn<typeof fetch>().mockResolvedValueOnce(answer({ tenant_id: tenant, member: null }))
    .mockImplementationOnce(() => new Promise((resolve) => { finish = resolve }))
    .mockResolvedValue(answer({ tenant_id: tenant, member }))
  const owner = createMemberReporting(fetcher)
  await owner.refresh()
  const previous = owner.getSnapshot().submission!
  previous.edit('Fictional old draft', true)
  const login = owner.login('fictional-handle', 'fictional-password')
  expect(owner.getSnapshot()).toMatchObject({ action: 'login', status: 'checking', submission: null })
  expect(previous.getSnapshot()).toMatchObject({ text: '', receipt: null, request: null })
  await owner.logout()
  expect(fetcher).toHaveBeenCalledTimes(2)
  const [, init] = fetcher.mock.calls[1]
  expect(JSON.parse(init!.body as string)).toEqual({ handle: 'fictional-handle', password: 'fictional-password' })
  finish(answer(member))
  await login
  expect(owner.getSnapshot()).toMatchObject({ action: null, error: null, status: 'ready', context: { member } })
  expect(fetcher.mock.calls[2][0]).toBe('/api/member/session/context')
  owner.dispose()
})

it('does not claim logout or restore the previous draft when durable logout is unavailable', async () => {
  const fetcher = vi.fn<typeof fetch>().mockResolvedValueOnce(answer({ tenant_id: tenant, member }))
    .mockResolvedValueOnce(answer({ detail: 'Fictional internal failure' }, 503))
    .mockResolvedValue(answer({ tenant_id: tenant, member }))
  const owner = createMemberReporting(fetcher)
  await owner.refresh()
  const previous = owner.getSnapshot().submission!
  previous.edit('Fictional private old draft', false)
  await owner.logout()
  expect(owner.getSnapshot()).toMatchObject({ status: 'checking', submission: null,
    error: 'Sign-out was not confirmed. Check your session before continuing.' })
  expect(previous.getSnapshot().text).toBe('')
  await owner.refresh()
  expect(owner.getSnapshot().submission).not.toBe(previous)
  expect(owner.getSnapshot().submission!.getSnapshot().text).toBe('')
  owner.dispose()
})

it('bounds action response parsing and prevents a late action from publishing after disposal', async () => {
  vi.useFakeTimers()
  const fetcher = vi.fn<typeof fetch>().mockResolvedValue({ ok: true, json: () => new Promise(() => {}) } as Response)
  const owner = createMemberReporting(fetcher)
  const logout = owner.logout()
  await vi.advanceTimersByTimeAsync(10000)
  await logout
  expect(owner.getSnapshot().error).toContain('Sign-out was not confirmed')
  expect(fetcher.mock.calls[0][1]!.signal!.aborted).toBe(true)
  const login = owner.login('fictional', 'fictional-password')
  owner.dispose()
  await login
  expect(owner.getSnapshot().status).toBe('closed')
  await owner.refresh()
  expect(fetcher).toHaveBeenCalledTimes(2)
})

it('verifies context when a route returns while sign-in is still pending', async () => {
  let finish!: (value: Response) => void
  const fetcher = vi.fn<typeof fetch>().mockImplementationOnce(() => new Promise((resolve) => { finish = resolve }))
    .mockResolvedValue(answer({ tenant_id: tenant, member }))
  const owner = createMemberReporting(fetcher)
  const login = owner.login('fictional', 'fictional-password')
  owner.pause()
  await owner.refresh()
  finish(answer(member))
  await login
  expect(owner.getSnapshot().status).toBe('ready')
  expect(fetcher.mock.calls[1][0]).toBe('/api/member/session/context')
  owner.dispose()
})

it('rechecks after return interrupts the context request that follows a successful sign-in', async () => {
  const fetcher = vi.fn<typeof fetch>().mockResolvedValueOnce(answer(member))
    .mockImplementationOnce(() => new Promise(() => {}))
    .mockResolvedValue(answer({ tenant_id: tenant, member }))
  const owner = createMemberReporting(fetcher)
  const login = owner.login('fictional', 'fictional-password')
  await vi.waitFor(() => expect(fetcher).toHaveBeenCalledTimes(2))
  owner.pause()
  await owner.refresh()
  await login
  expect(owner.getSnapshot().status).toBe('ready')
  expect(fetcher).toHaveBeenCalledTimes(3)
  owner.dispose()
})
