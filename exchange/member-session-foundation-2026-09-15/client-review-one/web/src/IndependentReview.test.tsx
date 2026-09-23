import { afterEach, expect, it, vi } from 'vitest'
import { cleanup, render, screen, waitFor } from '@testing-library/react'
import { createMemberReporting } from './memberReporting'
import { MemberReport } from './MemberReport'

const tenant = '71000000-0000-4000-8000-000000000001'
const member = { tenant_id: tenant, member_id: '72000000-0000-4000-8000-000000000001',
  session_id: '73000000-0000-4000-8000-000000000001', display_name: 'Fictional Review Member' }
const anonymous = { tenant_id: tenant, member: null }
const signedIn = { tenant_id: tenant, member }
const answer = (body: unknown, status = 200) => new Response(JSON.stringify(body), { status })
const pendingReceipt = { receipt_id: '74000000-0000-4000-8000-000000000001',
  receipt_generation: 'r3-intake-receipt/v1', disposition: 'queued', admission_state: 'pending',
  card_id: null, report_id: null, emergency_redirect: false }
afterEach(() => { cleanup(); vi.restoreAllMocks(); vi.useRealTimers() })

it('offers a server logout recovery after a presented invalid cookie prevents context verification', async () => {
  const fetcher = vi.fn<typeof fetch>().mockResolvedValue(answer({ detail: 'Invalid member session' }, 401))
  const owner = createMemberReporting(fetcher)
  try {
    render(<MemberReport owner={owner} />)
    await screen.findByText('Your session could not be checked. Check it again before continuing.')
    expect(screen.queryByLabelText('What is happening, and where?')).toBeNull()
    // A person without valid credentials must be able to explicitly end the
    // invalid cookie before the server can confirm the optional unverified path.
    expect(screen.queryByRole('button', { name: /sign out|clear session|end session/i })).not.toBeNull()
  } finally { owner.dispose() }
})

it('rechecks on return during the context verification that follows an accepted sign-in', async () => {
  let contextStarted!: () => void
  const started = new Promise<void>(resolve => { contextStarted = resolve })
  const fetcher = vi.fn<typeof fetch>()
    .mockResolvedValueOnce(answer(member))
    .mockImplementationOnce(() => { contextStarted(); return new Promise<Response>(() => {}) })
    .mockResolvedValue(answer(signedIn))
  const owner = createMemberReporting(fetcher)
  try {
    const login = owner.login('fictional-review', 'fictional-password')
    await started
    owner.pause()
    const returning = owner.refresh()
    await Promise.all([login, returning])
    expect(owner.getSnapshot()).toMatchObject({ status: 'ready', action: null, context: signedIn })
    expect(fetcher).toHaveBeenCalledTimes(3)
  } finally { owner.dispose() }
})

it('disposes an in-flight old member report and fences its late receipt after a confirmed session change', async () => {
  let completeReport!: (response: Response) => void
  const other = { tenant_id: tenant, member: { ...member, session_id: '73000000-0000-4000-8000-000000000002' } }
  const fetcher = vi.fn<typeof fetch>()
    .mockResolvedValueOnce(answer(signedIn))
    .mockImplementationOnce(() => new Promise(resolve => { completeReport = resolve }))
    .mockResolvedValue(answer(other))
  const owner = createMemberReporting(fetcher)
  try {
    await owner.refresh()
    const old = owner.getSnapshot().submission!
    old.edit('Fictional prior-session confidential draft', true)
    const sending = old.send()
    await owner.refresh()
    await sending
    const current = owner.getSnapshot().submission!
    expect(current).not.toBe(old)
    expect(fetcher.mock.calls[1][1]?.signal?.aborted).toBe(true)
    completeReport(answer(pendingReceipt))
    await Promise.resolve(); await Promise.resolve()
    expect(old.getSnapshot()).toMatchObject({ text: '', request: null, receipt: null })
    expect(current.getSnapshot()).toMatchObject({ text: '', request: null, receipt: null })
  } finally { owner.dispose() }
})

it('rejects an older context completion after a concurrent refresh has confirmed anonymous scope', async () => {
  let first!: (value: Response) => void
  const fetcher = vi.fn<typeof fetch>().mockImplementationOnce(() => new Promise(resolve => { first = resolve }))
    .mockResolvedValueOnce(answer(anonymous))
  const owner = createMemberReporting(fetcher)
  try {
    const stale = owner.refresh()
    await owner.refresh()
    await stale
    const current = owner.getSnapshot().submission!
    current.edit('Fictional current unverified draft', false)
    first(answer(signedIn))
    await Promise.resolve(); await Promise.resolve()
    expect(owner.getSnapshot()).toMatchObject({ status: 'ready', context: anonymous, submission: current })
    expect(current.getSnapshot().text).toBe('Fictional current unverified draft')
  } finally { owner.dispose() }
})

it('bounds a hung context response body without interpreting the successful HTTP status as anonymous', async () => {
  vi.useFakeTimers()
  const fetcher = vi.fn<typeof fetch>().mockResolvedValue({ ok: true, json: () => new Promise(() => {}) } as Response)
  const owner = createMemberReporting(fetcher)
  try {
    const checking = owner.refresh()
    await vi.advanceTimersByTimeAsync(10000)
    await checking
    expect(owner.getSnapshot()).toMatchObject({ status: 'unavailable', context: null, submission: null })
    expect(fetcher.mock.calls[0][1]?.signal?.aborted).toBe(true)
  } finally { owner.dispose() }
})

it('keeps a background logout hidden until return and verifies the cookie before exposing unverified reporting', async () => {
  let finish!: (value: Response) => void
  const fetcher = vi.fn<typeof fetch>().mockResolvedValueOnce(answer(signedIn))
    .mockImplementationOnce(() => new Promise(resolve => { finish = resolve }))
    .mockResolvedValue(answer(anonymous))
  const owner = createMemberReporting(fetcher)
  try {
    await owner.refresh()
    const previous = owner.getSnapshot().submission!
    previous.edit('Fictional private member draft', false)
    const logout = owner.logout()
    owner.pause()
    finish(answer({ logged_out: true }))
    await logout
    expect(owner.getSnapshot()).toMatchObject({ status: 'checking', submission: null, action: null })
    expect(fetcher).toHaveBeenCalledTimes(2)
    await owner.refresh()
    expect(owner.getSnapshot()).toMatchObject({ status: 'ready', context: anonymous })
    expect(previous.getSnapshot().text).toBe('')
  } finally { owner.dispose() }
})

it.each([true, false])('does not transfer draft or retry identity across member/unverified change (starts member=%s)', async startsMember => {
  const fetcher = vi.fn<typeof fetch>().mockResolvedValueOnce(answer(startsMember ? signedIn : anonymous))
    .mockResolvedValueOnce(answer({}, 503))
    .mockResolvedValueOnce(answer(startsMember ? anonymous : signedIn))
  const owner = createMemberReporting(fetcher)
  try {
    await owner.refresh()
    const old = owner.getSnapshot().submission!
    old.edit('Fictional prior intent', false)
    await old.send()
    expect(old.getSnapshot().request).not.toBeNull()
    await owner.refresh()
    expect(old.getSnapshot()).toMatchObject({ text: '', request: null, receipt: null })
    expect(owner.getSnapshot().submission).not.toBe(old)
    expect(owner.getSnapshot().submission!.getSnapshot()).toMatchObject({ text: '', request: null })
  } finally { owner.dispose() }
})

it('renders a display-name markup string as text without creating a new interactive element', async () => {
  const value = { ...member, display_name: '<button>Fictional injected control</button>' }
  const owner = createMemberReporting(vi.fn<typeof fetch>().mockResolvedValue(answer({ tenant_id: tenant, member: value })))
  try {
    render(<MemberReport owner={owner} />)
    await waitFor(() => expect(screen.getByText('Signed in as <button>Fictional injected control</button>.')).toBeTruthy())
    expect(screen.queryByRole('button', { name: 'Fictional injected control' })).toBeNull()
  } finally { owner.dispose() }
})
