import { StrictMode } from 'react'
import { readFileSync } from 'node:fs'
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
  const summary = screen.getByText('Sign in', { selector: 'summary' })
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

it('keeps a deliberately focused summary through same-scope verification of an existing preparation failure', async () => {
  const transport = vi.fn<typeof fetch>().mockImplementation(async () => context())
  const owner = mount(transport)
  const input = await screen.findByRole('textbox', { name: label }) as HTMLTextAreaElement
  fireEvent.change(input, { target: { value: 'The fictional ramp needs a rail.' } })
  input.focus(); vi.spyOn(crypto, 'randomUUID').mockImplementation(() => { throw new Error('Fictional unavailable identifier') })
  fireEvent.submit(input.closest('form')!)
  await screen.findByText('The report could not be prepared. No request was sent. Try again.')
  const summary = screen.getByText('Sign in', { selector: 'summary' }); summary.focus()
  await act(async () => { await owner.refresh() })
  expect(document.activeElement).toBe(summary)
  expect(owner.getSnapshot().submission?.getSnapshot().phase).toBe('preparation_failed')
  expect((screen.getByRole('textbox', { name: label }) as HTMLTextAreaElement).value).toBe('The fictional ramp needs a rail.')
})

it('applies separate checkbox geometry and the grouped-label minimum height in jsdom computed styles', async () => {
  const style = document.createElement('style'); style.dataset.reviewTwo = ''; style.textContent = readFileSync(new URL('./tokens.css', import.meta.url), 'utf8'); document.head.append(style)
  mount(vi.fn<typeof fetch>().mockResolvedValue(context()))
  const textarea = await screen.findByRole('textbox', { name: label })
  const checkbox = screen.getByRole('checkbox')
  expect(getComputedStyle(textarea).width).toBe('100%')
  expect(getComputedStyle(checkbox).width).toBe('1.125rem')
  expect(getComputedStyle(checkbox).height).toBe('1.125rem')
  expect(getComputedStyle(checkbox.closest('label')!).display).toBe('flex')
  expect(getComputedStyle(checkbox.closest('label')!).minHeight).toBe('44px')
})

it('preserves the report owner through strict-mode disclosure close and reopen without any auth request', async () => {
  const transport = vi.fn<typeof fetch>().mockImplementation(async () => context())
  const owner = createMemberReporting(transport); owners.push(owner)
  render(<StrictMode><MemberReport owner={owner} /></StrictMode>)
  const input = await screen.findByRole('textbox', { name: label }) as HTMLTextAreaElement
  fireEvent.change(input, { target: { value: 'A fictional untouched report.' } })
  const held = owner.getSnapshot().submission
  await open(); const summary = screen.getByText('Sign in', { selector: 'summary' }); fireEvent.click(summary); await open()
  expect(owner.getSnapshot().submission).toBe(held)
  expect(input.value).toBe('A fictional untouched report.')
  expect(transport.mock.calls.every(([url]) => url === '/api/member/session/context')).toBe(true)
})
