import { afterEach, expect, it, vi } from 'vitest'
import { act, cleanup, fireEvent, render, screen } from '@testing-library/react'
import { MemberReport } from './MemberReport'
import { createMemberReporting } from './memberReporting'
const tenant = '10000000-0000-4000-8000-000000000001'
const member = { tenant_id: tenant, member_id: '20000000-0000-4000-8000-000000000001',
  session_id: '30000000-0000-4000-8000-000000000001', display_name: 'Fictional Member' }
const response = (body: unknown, status = 200) => new Response(JSON.stringify(body), { status })
const receipt = {receipt_id:'40000000-0000-4000-8000-000000000001',receipt_generation:'r3-intake-receipt/v1',
  disposition:'queued',admission_state:'pending',card_id:null,report_id:null,emergency_redirect:false}
afterEach(() => { cleanup(); vi.restoreAllMocks(); vi.useRealTimers() })

it('offers explicit sign-out after a formerly valid cookie becomes invalid, so unverified reporting remains reachable', async () => {
  let valid = true
  let loggedOut = false
  const transport = vi.fn<typeof fetch>().mockImplementation(async (url) => {
    if (url === '/api/member/session/logout') { loggedOut = true; return response({ logged_out: true }) }
    if (url === '/api/member/session/context') return loggedOut ? response({ tenant_id: tenant, member: null })
      : valid ? response({ tenant_id: tenant, member }) : response({}, 401)
    throw new Error('Unexpected fictional route')
  })
  const owner = createMemberReporting(transport)
  render(<MemberReport owner={owner} />)
  try {
    await screen.findByText('Signed in as Fictional Member.')
    valid = false
    fireEvent(window, new Event('focus'))
    await screen.findByText('Your session could not be checked. Check it again before continuing.')
    expect(screen.queryByLabelText('What is happening, and where?')).toBeNull()
    fireEvent.click(screen.getByRole('button', { name: 'Check session' }))
    await screen.findByText('Your session could not be checked. Check it again before continuing.')
    const signOut = screen.queryByRole('button', { name: 'Sign out' })
    expect(signOut, 'An invalid cookie cannot be repaired by repeating context GET; explicit durable logout must remain reachable.').not.toBeNull()
    fireEvent.click(signOut!)
    await screen.findByText('Reporting without a verified member session.')
    expect(loggedOut).toBe(true)
  } finally { owner.dispose() }
})

it('cannot restore an old pending receipt after a confirmed session replacement', async () => {
  let finish!: (value: Response) => void
  let current = member
  const transport = vi.fn<typeof fetch>().mockImplementation((url) => url === '/api/member/session/context'
    ? Promise.resolve(response({ tenant_id: tenant, member: current }))
    : new Promise(resolve => { finish = resolve }))
  const owner = createMemberReporting(transport)
  await owner.refresh()
  const old = owner.getSnapshot().submission!
  old.edit('Fictional private pending report', true)
  const pending = old.send()
  current = { ...member, session_id: '30000000-0000-4000-8000-000000000002' }
  await owner.refresh()
  await pending
  const replacement = owner.getSnapshot().submission!
  expect(replacement).not.toBe(old)
  finish(response(receipt))
  await Promise.resolve(); await Promise.resolve()
  expect(old.getSnapshot()).toMatchObject({ text: '', receipt: null, request: null })
  expect(replacement.getSnapshot()).toMatchObject({ text: '', receipt: null, request: null })
  expect(transport.mock.calls[1][1]?.signal?.aborted).toBe(true)
  owner.dispose()
})

it('retains same-session acceptance that arrives during a hidden pause without exposing it until recheck', async () => {
  let finish!: (value: Response) => void
  const transport = vi.fn<typeof fetch>().mockImplementation((url) => url === '/api/member/session/context'
    ? Promise.resolve(response({ tenant_id: tenant, member }))
    : new Promise(resolve => { finish = resolve }))
  const owner = createMemberReporting(transport)
  await owner.refresh()
  const report = owner.getSnapshot().submission!
  report.edit('Fictional pending report', false)
  const pending = report.send()
  owner.pause()
  finish(response(receipt)); await pending
  expect(owner.getSnapshot()).toMatchObject({status:'checking',submission:null})
  await owner.refresh()
  expect(owner.getSnapshot().submission).toBe(report)
  expect(report.getSnapshot().receipt?.receipt_id).toBe(receipt.receipt_id)
  owner.dispose()
})

it('does not apply a late older context after a later check confirms unverified reporting', async () => {
  let old!: (value: Response) => void
  const transport = vi.fn<typeof fetch>().mockImplementationOnce(() => new Promise(resolve => { old = resolve }))
    .mockResolvedValue(response({tenant_id:tenant,member:null}))
  const owner = createMemberReporting(transport)
  const first=owner.refresh()
  await owner.refresh(); await first
  old(response({tenant_id:tenant,member})); await Promise.resolve(); await Promise.resolve()
  expect(owner.getSnapshot()).toMatchObject({status:'ready',context:{member:null}})
  expect(transport.mock.calls[0][1]?.signal?.aborted).toBe(true)
  owner.dispose()
})

it('keeps a malformed successful login response unconfirmed rather than using it as authority', async () => {
  const transport=vi.fn<typeof fetch>().mockResolvedValue(response({ ...member, tenant_id:'not-a-tenant' }))
  const owner=createMemberReporting(transport)
  await owner.login('fictional','fictional-password')
  expect(owner.getSnapshot()).toMatchObject({status:'checking',submission:null,
    error:'Sign-in was not confirmed. Check your session before continuing.'})
  expect(transport).toHaveBeenCalledTimes(1)
  owner.dispose()
})

it('uses neutral signed-in text for a backend-valid non-space whitespace display name', async () => {
  const transport=vi.fn<typeof fetch>().mockResolvedValue(response({tenant_id:tenant,member:{...member,display_name:'\t\n'}}))
  const owner=createMemberReporting(transport)
  render(<MemberReport owner={owner}/>)
  await screen.findByText('Signed in with your member session.')
  expect(screen.getByLabelText('What is happening, and where?')).toBeTruthy()
  await act(async()=>owner.dispose())
})
