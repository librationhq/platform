import { act, cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react'
import { afterEach, expect, it, vi } from 'vitest'
import { MemberReport } from './MemberReport'
import { createMemberReporting } from './memberReporting'

const tenant = '10000000-0000-4000-8000-000000000001'
const member = { tenant_id: tenant, member_id: '20000000-0000-4000-8000-000000000001',
  session_id: '30000000-0000-4000-8000-000000000001', display_name: 'Fictional lifetime member' }
const reportLabel = 'What is happening, and where?'
const answer = (value: unknown, status = 200) => new Response(JSON.stringify(value), { status })
const context = (identity: typeof member | null = null) => answer({ tenant_id: tenant, member: identity })
const owners: ReturnType<typeof createMemberReporting>[] = []
afterEach(() => { cleanup(); owners.splice(0).forEach(owner => owner.dispose()); vi.restoreAllMocks() })

function newOwner(transport: typeof fetch) {
  const owner = createMemberReporting(transport)
  owners.push(owner)
  return owner
}
async function openAndType(value = 'fictional-entered-password') {
  const summary = screen.getByText('Sign in', { selector: 'summary' })
  if (!summary.closest('details')!.open) fireEvent.click(summary)
  await waitFor(() => expect(summary.closest('details')!.open).toBe(true))
  fireEvent.change(screen.getByLabelText('Password'), { target: { value } })
  return screen.getByLabelText('Password') as HTMLInputElement
}

it('keeps ordinary credential typing while the same opened form and owner snapshot remain usable', async () => {
  const transport = vi.fn<typeof fetch>().mockResolvedValue(context())
  const owner = newOwner(transport)
  const view = render(<MemberReport owner={owner} />)
  const report = await screen.findByRole('textbox', { name: reportLabel }) as HTMLTextAreaElement
  const snapshot = owner.getSnapshot()
  const password = await openAndType()
  fireEvent.change(password, { target: { value: 'fictional-edited-password' } })
  fireEvent.change(screen.getByLabelText('Member handle'), { target: { value: 'fictional-handle' } })
  fireEvent.change(report, { target: { value: 'A fictional unchanged-scope draft.' } })
  view.rerender(<MemberReport owner={owner} />)
  expect(owner.getSnapshot()).toBe(snapshot)
  expect(password.value).toBe('fictional-edited-password')
  expect(report.value).toBe('A fictional unchanged-scope draft.')
  expect(transport).toHaveBeenCalledTimes(1)
})

it('clears on direct refresh before its context response while preserving the held report owner', async () => {
  let finish!: (response: Response) => void
  const transport = vi.fn<typeof fetch>().mockResolvedValueOnce(context())
    .mockImplementationOnce(() => new Promise(resolve => { finish = resolve }))
  const owner = newOwner(transport)
  render(<MemberReport owner={owner} />)
  const report = await screen.findByRole('textbox', { name: reportLabel }) as HTMLTextAreaElement
  fireEvent.change(report, { target: { value: 'A fictional report kept through verification.' } })
  const held = owner.getSnapshot().submission
  const password = await openAndType()
  act(() => { void owner.refresh() })
  expect(owner.getSnapshot().status).toBe('checking')
  expect.soft(password.value).toBe('')
  expect(screen.queryByRole('textbox', { name: reportLabel })).toBeNull()
  await act(async () => { finish(context()) })
  expect(owner.getSnapshot().submission).toBe(held)
  expect((screen.getByRole('textbox', { name: reportLabel }) as HTMLTextAreaElement).value)
    .toBe('A fictional report kept through verification.')
  expect(password.value).toBe('')
})

it('clears on direct pause and on later verification, including text entered during a usable pending form', async () => {
  let finish!: (response: Response) => void
  const transport = vi.fn<typeof fetch>().mockResolvedValueOnce(context())
    .mockImplementationOnce(() => new Promise(resolve => { finish = resolve }))
  const owner = newOwner(transport)
  render(<MemberReport owner={owner} />)
  await screen.findByRole('textbox', { name: reportLabel })
  const password = await openAndType()
  act(() => { owner.pause() })
  expect.soft(password.value).toBe('')
  expect(owner.getSnapshot().status).toBe('checking')
  expect(password.disabled).toBe(false)
  fireEvent.change(password, { target: { value: 'fictional-new-pending-entry' } })
  expect(password.value).toBe('fictional-new-pending-entry')
  act(() => { void owner.refresh() })
  expect.soft(password.value).toBe('')
  fireEvent.change(password, { target: { value: 'fictional-entry-during-request' } })
  await act(async () => { finish(context()) })
  expect(owner.getSnapshot().status).toBe('ready')
  expect(password.value).toBe('')
})

it('clears on external logout immediately and retains no password after a failed auth response', async () => {
  let finish!: (response: Response) => void
  const transport = vi.fn<typeof fetch>().mockResolvedValueOnce(context())
    .mockImplementationOnce(() => new Promise(resolve => { finish = resolve }))
  const owner = newOwner(transport)
  render(<MemberReport owner={owner} />)
  await screen.findByRole('textbox', { name: reportLabel })
  const password = await openAndType()
  act(() => { void owner.logout() })
  expect(owner.getSnapshot().action).toBe('logout')
  expect.soft(password.value).toBe('')
  expect(password.disabled).toBe(true)
  await act(async () => { finish(answer({}, 503)) })
  await screen.findByText('Sign-out was not confirmed. Check your session before continuing.')
  expect(password.value).toBe('')
  expect(password.disabled).toBe(false)
  expect(transport.mock.calls.map(([url]) => url)).toEqual(['/api/member/session/context', '/api/member/session/logout'])
})

it('leaves no password after a direct logout completes and confirms unverified context', async () => {
  const transport = vi.fn<typeof fetch>().mockResolvedValueOnce(context())
    .mockResolvedValueOnce(answer({ logged_out: true })).mockResolvedValueOnce(context())
  const owner = newOwner(transport)
  render(<MemberReport owner={owner} />)
  await screen.findByRole('textbox', { name: reportLabel })
  await openAndType()
  // This completed-state assertion is independent of any pending-value check.
  await act(async () => { await owner.logout() })
  expect(owner.getSnapshot().status).toBe('ready')
  expect(owner.getSnapshot().context?.member).toBeNull()
  expect((screen.getByLabelText('Password') as HTMLInputElement).value).toBe('')
  expect(transport.mock.calls.map(([url]) => url)).toEqual([
    '/api/member/session/context', '/api/member/session/logout', '/api/member/session/context',
  ])
})

it('clears at unavailable-state entry and recovery while allowing fresh stable failure-state typing', async () => {
  const transport = vi.fn<typeof fetch>().mockResolvedValueOnce(context())
    .mockResolvedValueOnce(answer({}, 503)).mockResolvedValueOnce(context())
  const owner = newOwner(transport)
  render(<MemberReport owner={owner} />)
  await screen.findByRole('textbox', { name: reportLabel })
  const password = await openAndType()
  await act(async () => { await owner.refresh() })
  expect(owner.getSnapshot().status).toBe('unavailable')
  expect.soft(password.value).toBe('')
  fireEvent.change(password, { target: { value: 'fictional-fresh-failure-entry' } })
  expect(password.value).toBe('fictional-fresh-failure-entry')
  expect(screen.getByRole('button', { name: 'Sign in' })).toBeTruthy()
  await act(async () => { await owner.refresh() })
  expect(owner.getSnapshot().status).toBe('ready')
  expect(password.value).toBe('')
})

it('does not revive credentials after closed-owner removal and replacement by another usable owner', async () => {
  const owner = newOwner(vi.fn<typeof fetch>().mockResolvedValue(context()))
  const view = render(<MemberReport owner={owner} />)
  await screen.findByRole('textbox', { name: reportLabel })
  await openAndType()
  act(() => { owner.dispose() })
  expect(owner.getSnapshot().status).toBe('closed')
  expect(screen.queryByLabelText('Password')).toBeNull()
  const next = newOwner(vi.fn<typeof fetch>().mockResolvedValue(context()))
  view.rerender(<MemberReport owner={next} />)
  await screen.findByRole('textbox', { name: reportLabel })
  const summary = screen.getByText('Sign in', { selector: 'summary' })
  fireEvent.click(summary)
  expect((screen.getByLabelText('Password') as HTMLInputElement).value).toBe('')
})

it('clears through batched recognized-member and unverified transitions even if intermediate UI never commits', async () => {
  const transport = vi.fn<typeof fetch>().mockResolvedValueOnce(context())
    .mockResolvedValueOnce(context(member)).mockResolvedValueOnce(context())
  const owner = newOwner(transport)
  render(<MemberReport owner={owner} />)
  await screen.findByRole('textbox', { name: reportLabel })
  await openAndType()
  const seen: string[] = []
  const unsubscribe = owner.subscribe(() => {
    const current = owner.getSnapshot()
    if (current.context?.member) seen.push(current.context.member.member_id)
  })
  await act(async () => { await owner.refresh(); await owner.refresh() })
  unsubscribe()
  expect(seen).toContain(member.member_id)
  expect(owner.getSnapshot().context?.member).toBeNull()
  const summary = screen.getByText('Sign in', { selector: 'summary' })
  if (!summary.closest('details')!.open) fireEvent.click(summary)
  expect((screen.getByLabelText('Password') as HTMLInputElement).value).toBe('')
  expect(transport.mock.calls.map(([url]) => url)).toEqual(Array(3).fill('/api/member/session/context'))
})
