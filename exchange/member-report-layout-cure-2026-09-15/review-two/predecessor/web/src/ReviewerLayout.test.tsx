import { act, cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react'
import { afterEach, expect, it, vi } from 'vitest'
import { MemberReport } from './MemberReport'
import { createMemberReporting } from './memberReporting'

const tenant = '10000000-0000-4000-8000-000000000001'
const member = { tenant_id: tenant, member_id: '20000000-0000-4000-8000-000000000001',
  session_id: '30000000-0000-4000-8000-000000000001', display_name: 'Fictional second reviewer' }
const label = 'What is happening, and where?'
const owners: ReturnType<typeof createMemberReporting>[] = []
const answer = (value: unknown, status = 200) => new Response(JSON.stringify(value), { status })
const context = (identity: typeof member | null = null) => answer({ tenant_id: tenant, member: identity })
afterEach(() => { cleanup(); owners.splice(0).forEach(owner => owner.dispose()); vi.restoreAllMocks(); document.querySelectorAll('style[data-review-two]').forEach(node => node.remove()) })
function mount(transport: typeof fetch) {
  const owner = createMemberReporting(transport); owners.push(owner); render(<MemberReport owner={owner} />); return owner
}
async function open() {
  const summary = screen.queryByText('Sign in', { selector: 'summary' })
  if (!summary) { expect(screen.getByLabelText('Password')).toBeTruthy(); return }
  fireEvent.click(summary)
  await waitFor(() => expect(summary.closest('details')?.open).toBe(true))
}

it('does not restore a password after context recognition removes and later recreates the disclosure', async () => {
  const transport = vi.fn<typeof fetch>().mockResolvedValueOnce(context()).mockResolvedValueOnce(context(member)).mockResolvedValueOnce(context())
  const owner = mount(transport)
  await screen.findByRole('textbox', { name: label }); await open()
  fireEvent.change(screen.getByLabelText('Password'), { target: { value: 'fictional-private-password' } })
  await act(async () => { await owner.refresh() })
  expect(screen.queryByLabelText('Password')).toBeNull()
  expect(screen.getByText('Signed in as Fictional second reviewer.')).toBeTruthy()
  await act(async () => { await owner.refresh() })
  await screen.findByRole('textbox', { name: label }); await open()
  expect((screen.getByLabelText('Password') as HTMLInputElement).value).toBe('')
  expect(transport.mock.calls.map(([url]) => url)).toEqual(Array(3).fill('/api/member/session/context'))
})

it('clears an entered password immediately when the person chooses sign-out recovery', async () => {
  let finish!: (value: Response) => void
  const transport = vi.fn<typeof fetch>().mockResolvedValueOnce(answer({}, 401)).mockImplementationOnce(() => new Promise(resolve => { finish = resolve })).mockResolvedValueOnce(context())
  mount(transport)
  await screen.findByRole('button', { name: 'Sign out' }); await open()
  fireEvent.change(screen.getByLabelText('Password'), { target: { value: 'fictional-private-password' } })
  fireEvent.click(screen.getByRole('button', { name: 'Sign out' }))
  const immediate = (screen.getByLabelText('Password') as HTMLInputElement).value
  await act(async () => { finish(answer({ logged_out: true })) })
  await screen.findByRole('textbox', { name: label })
  expect(immediate).toBe('')
  expect((screen.getByLabelText('Password') as HTMLInputElement).value).toBe('')
})

