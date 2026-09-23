import { act, cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react'
import { afterEach, expect, it, vi } from 'vitest'
import { MemberReport } from './MemberReport'
import { createMemberReporting } from './memberReporting'

const tenant = '10000000-0000-4000-8000-000000000081'
const member = { tenant_id: tenant, member_id: '20000000-0000-4000-8000-000000000081',
  session_id: '30000000-0000-4000-8000-000000000081', display_name: 'Fictional independent review member' }
const label = 'What is happening, and where?'
const response = (value: unknown, status = 200) => new Response(JSON.stringify(value), { status })
const context = (identity: typeof member | null = null) => response({ tenant_id: tenant, member: identity })
const owners: ReturnType<typeof createMemberReporting>[] = []
afterEach(() => { cleanup(); owners.splice(0).forEach((owner) => owner.dispose()); vi.restoreAllMocks() })
function mount(transport: typeof fetch) {
  const owner = createMemberReporting(transport)
  owners.push(owner)
  render(<MemberReport owner={owner} />)
  return owner
}
async function toggle() {
  const summary = screen.getByText('Sign in', { selector: 'summary' })
  const details = summary.closest('details')!
  const wasOpen = details.open
  fireEvent.click(summary)
  await waitFor(() => expect(details.open).toBe(!wasOpen))
}

it('keeps the exact uncertain request and transport body through opening and closing sign-in', async () => {
  const transport = vi.fn<typeof fetch>().mockResolvedValueOnce(context())
    .mockRejectedValueOnce(new TypeError('Fictional uncertain response'))
    .mockRejectedValueOnce(new TypeError('Fictional repeated uncertainty'))
  const owner = mount(transport)
  fireEvent.change(await screen.findByRole('textbox', { name: label }), { target: { value: 'Fictional lift access issue.' } })
  fireEvent.click(screen.getByRole('button', { name: 'Send report' }))
  await screen.findByRole('button', { name: 'Try again' })
  const submission = owner.getSnapshot().submission!
  const before = submission.getSnapshot()
  const firstBody = transport.mock.calls[1][1]?.body
  await toggle()
  fireEvent.change(screen.getByLabelText('Password'), { target: { value: 'fictional-unsent-secret' } })
  await toggle()
  expect(owner.getSnapshot().submission).toBe(submission)
  expect(submission.getSnapshot()).toBe(before)
  expect(transport).toHaveBeenCalledTimes(2)
  fireEvent.click(screen.getByRole('button', { name: 'Try again' }))
  await waitFor(() => expect(transport).toHaveBeenCalledTimes(3))
  await screen.findByRole('button', { name: 'Try again' })
  expect(transport.mock.calls[2][1]?.body).toBe(firstBody)
  expect(submission.getSnapshot().request).toBe(before.request)
})

it('disposal closes real owner state and removes report, credentials and all recovery actions', async () => {
  const transport = vi.fn<typeof fetch>().mockResolvedValueOnce(context())
  const owner = mount(transport)
  fireEvent.change(await screen.findByRole('textbox', { name: label }), { target: { value: 'Fictional private draft.' } })
  await toggle()
  fireEvent.change(screen.getByLabelText('Password'), { target: { value: 'fictional-unsent-secret' } })
  act(() => owner.dispose())
  expect(owner.getSnapshot().status).toBe('closed')
  expect(screen.queryByRole('textbox', { name: label })).toBeNull()
  expect(screen.queryByLabelText('Password')).toBeNull()
  expect(screen.queryByText('Sign in', { selector: 'summary' })).toBeNull()
  expect(screen.queryByRole('button', { name: 'Check session' })).toBeNull()
  expect(screen.queryByRole('button', { name: 'Sign out' })).toBeNull()
  expect(screen.queryByText('Reporting without a verified member session.')).toBeNull()
  expect(screen.getAllByRole('main')).toHaveLength(1)
  expect(transport).toHaveBeenCalledTimes(1)
})

it('failed logout removes old report and keeps truthful error and recovery outside the new collapsed disclosure', async () => {
  let finish!: (value: Response) => void
  const transport = vi.fn<typeof fetch>().mockResolvedValueOnce(context(member))
    .mockImplementationOnce(() => new Promise((resolve) => { finish = resolve }))
  const owner = mount(transport)
  fireEvent.change(await screen.findByRole('textbox', { name: label }), { target: { value: 'Fictional old member draft.' } })
  const oldSubmission = owner.getSnapshot().submission!
  fireEvent.click(screen.getByRole('button', { name: 'Sign out' }))
  expect(screen.getByText('Checking sign-out…')).toBeTruthy()
  expect(screen.queryByRole('textbox', { name: label })).toBeNull()
  expect((screen.getByLabelText('Password') as HTMLInputElement).disabled).toBe(true)
  await act(async () => { finish(response({}, 503)) })
  const error = await screen.findByText('Sign-out was not confirmed. Check your session before continuing.')
  const details = screen.getByText('Sign in', { selector: 'summary' }).closest('details')!
  expect(details.open).toBe(false)
  expect(details.contains(error)).toBe(false)
  expect(screen.getByRole('button', { name: 'Check session' })).toBeTruthy()
  expect(screen.getByRole('button', { name: 'Sign out' })).toBeTruthy()
  expect(screen.queryByText('Reporting without a verified member session.')).toBeNull()
  expect(oldSubmission.getSnapshot()).toMatchObject({ text: '', request: null, receipt: null })
  oldSubmission.edit('Fictional forbidden revival.', false)
  await oldSubmission.send()
  expect(oldSubmission.getSnapshot().text).toBe('')
  expect(transport).toHaveBeenCalledTimes(2)
})

it('does not revive an unsent password after refreshed member context removes the credential form and later logout restores it', async () => {
  const transport = vi.fn<typeof fetch>().mockResolvedValueOnce(context())
    .mockResolvedValueOnce(context(member)).mockResolvedValueOnce(response({ logged_out: true }))
    .mockResolvedValueOnce(context())
  const owner = mount(transport)
  await screen.findByRole('textbox', { name: label })
  await toggle()
  fireEvent.change(screen.getByLabelText('Member handle'), { target: { value: 'fictional-prior-handle' } })
  fireEvent.change(screen.getByLabelText('Password'), { target: { value: 'fictional-unsent-secret' } })
  await act(async () => { await owner.refresh() })
  expect(screen.getByText('Signed in as Fictional independent review member.')).toBeTruthy()
  expect(screen.queryByLabelText('Password')).toBeNull()
  fireEvent.click(screen.getByRole('button', { name: 'Sign out' }))
  await screen.findByText('Reporting without a verified member session.')
  await toggle()
  expect(transport.mock.calls.map(([url]) => url)).toEqual([
    '/api/member/session/context', '/api/member/session/context', '/api/member/session/logout', '/api/member/session/context',
  ])
  expect((screen.getByLabelText('Password') as HTMLInputElement).value).toBe('')
})
