import { act, cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react'
import { afterEach, expect, it, vi } from 'vitest'
import { MemberReport } from './MemberReport'
import { createMemberReporting } from './memberReporting'
const tenant = '10000000-0000-4000-8000-000000000082'
const label = 'What is happening, and where?'
const answer = (value: unknown, status = 200) => new Response(JSON.stringify(value), { status })
const context = () => answer({ tenant_id: tenant, member: null })
const owners: ReturnType<typeof createMemberReporting>[] = []
afterEach(() => { cleanup(); owners.splice(0).forEach(owner => owner.dispose()); vi.restoreAllMocks() })
async function mount(transport: typeof fetch) {
  const owner = createMemberReporting(transport)
  owners.push(owner)
  render(<MemberReport owner={owner} />)
  const report = await screen.findByRole('textbox', { name: label }) as HTMLTextAreaElement
  const summary = screen.getByText('Sign in', { selector: 'summary' })
  fireEvent.click(summary)
  await waitFor(() => expect(summary.closest('details')!.open).toBe(true))
  return { owner, report, password: screen.getByLabelText('Password') as HTMLInputElement,
    handle: screen.getByLabelText('Member handle') as HTMLInputElement }
}

it('keeps ordinary focus and incremental typing, then submits that exact credential without retaining it', async () => {
  let finish!: (value: Response) => void
  const transport = vi.fn<typeof fetch>().mockResolvedValueOnce(context())
    .mockImplementationOnce(() => new Promise(resolve => { finish = resolve }))
  const { owner, report, password, handle } = await mount(transport)
  const snapshot = owner.getSnapshot()
  password.focus()
  fireEvent.change(password, { target: { value: 'fictional-' } })
  fireEvent.change(password, { target: { value: 'fictional-focus-password' } })
  handle.focus()
  fireEvent.change(handle, { target: { value: 'fictional-focus-handle' } })
  report.focus()
  fireEvent.change(report, { target: { value: 'Fictional report draft.' } })
  password.focus()
  password.setSelectionRange(3, 8, 'backward')
  expect(owner.getSnapshot()).toBe(snapshot)
  expect(document.activeElement).toBe(password)
  expect(password.value).toBe('fictional-focus-password')
  expect([password.selectionStart, password.selectionEnd, password.selectionDirection]).toEqual([3, 8, 'backward'])
  expect(transport).toHaveBeenCalledTimes(1)
  fireEvent.submit(password.closest('form')!)
  expect(password.value).toBe('')
  expect(password.disabled).toBe(true)
  expect(JSON.parse(String(transport.mock.calls[1][1]?.body))).toEqual({
    handle: 'fictional-focus-handle', password: 'fictional-focus-password',
  })
  await act(async () => { finish(answer({}, 503)) })
  await screen.findByText('Sign-in was not confirmed. Check your session before continuing.')
  expect(password.value).toBe('')
  expect(transport).toHaveBeenCalledTimes(2)
})

it('clears on window return and completed context without taking focus from a deliberately focused credential control', async () => {
  let finish!: (value: Response) => void
  const transport = vi.fn<typeof fetch>().mockResolvedValueOnce(context())
    .mockImplementationOnce(() => new Promise(resolve => { finish = resolve }))
  const { owner, report, password } = await mount(transport)
  const submission = owner.getSnapshot().submission
  fireEvent.change(report, { target: { value: 'Fictional retained report text.' } })
  password.focus()
  fireEvent.change(password, { target: { value: 'fictional-before-return' } })
  fireEvent(window, new Event('focus'))
  expect(owner.getSnapshot().status).toBe('checking')
  expect(password.value).toBe('')
  expect(document.activeElement).toBe(password)
  fireEvent.change(password, { target: { value: 'fictional-during-return' } })
  expect(password.value).toBe('fictional-during-return')
  await act(async () => { finish(context()) })
  expect(owner.getSnapshot().status).toBe('ready')
  expect(owner.getSnapshot().submission).toBe(submission)
  expect((screen.getByRole('textbox', { name: label }) as HTMLTextAreaElement).value).toBe('Fictional retained report text.')
  expect(screen.getByLabelText('Password')).toBe(password)
  expect(document.activeElement).toBe(password)
  expect(password.value).toBe('')
  expect(transport).toHaveBeenCalledTimes(2)
})
