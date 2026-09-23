import { act, cleanup, fireEvent, render, screen } from '@testing-library/react'
import { afterEach, expect, it, vi } from 'vitest'
import { MemberReport } from './MemberReport'
import { createMemberReporting } from './memberReporting'

const tenant = '10000000-0000-4000-8000-000000000001'
const member = { tenant_id: tenant, member_id: '20000000-0000-4000-8000-000000000001',
  session_id: '30000000-0000-4000-8000-000000000001', display_name: 'Fictional held-draft member' }
const answer = (value: unknown, status = 200) => new Response(JSON.stringify(value), { status })
const context = () => answer({ tenant_id: tenant, member })
const owners: ReturnType<typeof createMemberReporting>[] = []
function deferred() {
  let resolve!: (value: Response) => void
  const promise = new Promise<Response>(done => { resolve = done })
  return { promise, resolve }
}
afterEach(() => { cleanup(); owners.splice(0).forEach(owner => owner.dispose()); vi.restoreAllMocks() })

it('preserves the held same-session report across failed passive checking and deliberate retry without restoring draft focus', async () => {
  const failed = deferred(), recovered = deferred()
  const transport = vi.fn<typeof fetch>().mockResolvedValueOnce(context())
    .mockReturnValueOnce(failed.promise).mockReturnValueOnce(recovered.promise)
  const owner = createMemberReporting(transport); owners.push(owner)
  render(<MemberReport owner={owner} />)
  await screen.findByText('Signed in as Fictional held-draft member.')
  const held = owner.getSnapshot().submission!
  const input = screen.getByRole('textbox', { name: 'What is happening, and where?' }) as HTMLTextAreaElement
  input.focus()
  fireEvent.change(input, { target: { value: 'Fictional report kept during session verification.' } })
  input.setSelectionRange(10, 17, 'backward')
  fireEvent(window, new Event('focus'))
  expect(owner.getSnapshot().status).toBe('checking')
  expect(input.isConnected).toBe(false)
  await act(async () => { failed.resolve(answer({}, 503)) })
  expect(owner.getSnapshot().status).toBe('unavailable')
  const status = document.querySelector<HTMLDivElement>('#member-session-status')!
  const retry = screen.getByRole('button', { name: 'Check session' })
  retry.focus(); fireEvent.click(retry)
  expect(document.activeElement).toBe(status)
  expect(status.textContent).toBe('Checking your session…')
  held.edit('A suspended owner must not accept this edit.', false)
  await held.send()
  expect(held.getSnapshot()).toMatchObject({ text: 'Fictional report kept during session verification.',
    request: null, receipt: null })
  await act(async () => { recovered.resolve(context()) })
  expect(owner.getSnapshot().submission).toBe(held)
  expect(document.activeElement).toBe(status)
  expect(retry.isConnected).toBe(false)
  expect((screen.getByRole('textbox', { name: 'What is happening, and where?' }) as HTMLTextAreaElement).value)
    .toBe('Fictional report kept during session verification.')
  expect(status.textContent).toContain('Reporting with your member session.')
  expect(transport.mock.calls.map(([url]) => url)).toEqual(Array(3).fill('/api/member/session/context'))
})
