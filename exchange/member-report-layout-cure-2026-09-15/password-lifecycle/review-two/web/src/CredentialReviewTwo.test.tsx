import { act, cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react'
import { afterEach, expect, it, vi } from 'vitest'
import { MemberReport } from './MemberReport'
import { createMemberReporting } from './memberReporting'

const tenant = '10000000-0000-4000-8000-000000000001'
const member = { tenant_id: tenant, member_id: '20000000-0000-4000-8000-000000000001',
  session_id: '30000000-0000-4000-8000-000000000001', display_name: 'Fictional credential reviewer' }
const label = 'What is happening, and where?'
const owners: ReturnType<typeof createMemberReporting>[] = []
const answer = (value: unknown, status = 200) => new Response(JSON.stringify(value), { status })
const context = () => answer({ tenant_id: tenant, member: null })
afterEach(() => { cleanup(); owners.splice(0).forEach(owner => owner.dispose()); vi.restoreAllMocks() })
async function fixture(transport: typeof fetch) {
  const owner = createMemberReporting(transport); owners.push(owner)
  render(<MemberReport owner={owner} />)
  const report = await screen.findByRole('textbox', { name: label }) as HTMLTextAreaElement
  const summary = screen.getByText('Sign in', { selector: 'summary' })
  fireEvent.click(summary)
  await waitFor(() => expect(summary.closest('details')!.open).toBe(true))
  const password = screen.getByLabelText('Password') as HTMLInputElement
  fireEvent.change(password, { target: { value: 'fictional-prior-credential' } })
  return { owner, report, password, summary }
}

it('clears a rapid pause-refresh cycle without replacing the same-scope report owner', async () => {
  const f = await fixture(vi.fn<typeof fetch>().mockImplementation(async () => context()))
  fireEvent.change(f.report, { target: { value: 'The fictional west ramp requires a handrail.' } })
  const held = f.owner.getSnapshot().submission
  await act(async () => { f.owner.pause(); await f.owner.refresh() })
  expect(f.password.value).toBe('')
  expect(f.owner.getSnapshot().submission).toBe(held)
  expect((screen.getByRole('textbox', { name: label }) as HTMLTextAreaElement).value).toBe('The fictional west ramp requires a handrail.')
})

it('clears credentials during revalidation while keeping deliberately chosen password focus', async () => {
  let finish!: (value: Response) => void
  const transport = vi.fn<typeof fetch>().mockResolvedValueOnce(context()).mockImplementationOnce(() => new Promise(resolve => { finish = resolve }))
  const f = await fixture(transport)
  f.password.focus()
  act(() => { void f.owner.refresh() })
  expect(f.password.value).toBe('')
  expect(document.activeElement).toBe(f.password)
  fireEvent.change(f.password, { target: { value: 'fictional-pending-credential' } })
  await act(async () => { finish(context()) })
  expect(f.password.value).toBe('')
  expect(document.activeElement).toBe(f.password)
  expect(f.summary.closest('details')!.open).toBe(true)
})

it('sends exactly the newly entered credential once on explicit login before clearing its UI value', async () => {
  let finish!: (value: Response) => void
  const transport = vi.fn<typeof fetch>().mockResolvedValueOnce(context())
    .mockImplementationOnce(() => new Promise(resolve => { finish = resolve }))
    .mockResolvedValueOnce(answer({ tenant_id: tenant, member }))
  const f = await fixture(transport)
  fireEvent.change(screen.getByLabelText('Member handle'), { target: { value: 'fictional-current-handle' } })
  fireEvent.change(f.password, { target: { value: 'fictional-fresh-credential' } })
  fireEvent.submit(screen.getByRole('form', { name: 'Member sign-in' }))
  expect(f.password.value).toBe('')
  expect(transport.mock.calls[1][0]).toBe('/api/member/session/login')
  expect(JSON.parse(String(transport.mock.calls[1][1]?.body))).toEqual({ handle: 'fictional-current-handle', password: 'fictional-fresh-credential' })
  expect(transport.mock.calls.filter(([url]) => url === '/api/member/session/login')).toHaveLength(1)
  await act(async () => { finish(answer(member)) })
  await screen.findByText('Signed in as Fictional credential reviewer.')
  expect(screen.queryByLabelText('Password')).toBeNull()
})

it('does not clear ordinary typed credentials merely because the independent report phase changes', async () => {
  const f = await fixture(vi.fn<typeof fetch>().mockResolvedValue(context()))
  fireEvent.change(f.report, { target: { value: 'The fictional lift display is not working.' } })
  f.password.focus()
  const snapshot = f.owner.getSnapshot()
  vi.spyOn(crypto, 'randomUUID').mockImplementation(() => { throw new Error('Fictional identifier unavailable') })
  fireEvent.submit(f.report.closest('form')!)
  await screen.findByText('The report could not be prepared. No request was sent. Try again.')
  expect(f.owner.getSnapshot()).toBe(snapshot)
  expect(f.password.value).toBe('fictional-prior-credential')
  expect(document.activeElement).toBe(f.password)
})
