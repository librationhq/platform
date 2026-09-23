import { act, cleanup, fireEvent, render, screen } from '@testing-library/react'
import { afterEach, expect, it, vi } from 'vitest'
import { MemberReport } from './MemberReport'
import { createMemberReporting } from './memberReporting'

const tenant = '10000000-0000-4000-8000-000000000001'
const member = { tenant_id: tenant, member_id: '20000000-0000-4000-8000-000000000001',
  session_id: '30000000-0000-4000-8000-000000000001', display_name: 'Fictional reviewer member' }
const answer = (value: unknown, status = 200) => new Response(JSON.stringify(value), { status })
const context = (identity: typeof member | null) => answer({ tenant_id: tenant, member: identity })
const owners: ReturnType<typeof createMemberReporting>[] = []
function deferred<T>() {
  let resolve!: (value: T) => void
  const promise = new Promise<T>(done => { resolve = done })
  return { promise, resolve }
}
afterEach(() => { cleanup(); owners.splice(0).forEach(owner => owner.dispose()); vi.restoreAllMocks() })

async function fixture(immediate = false) {
  const logout = deferred<Response>()
  let reads = 0
  const transport = vi.fn<typeof fetch>(async url => {
    if (url === '/api/member/session/context') return context(++reads === 1 ? member : null)
    if (url === '/api/member/session/logout') return immediate ? answer({ logged_out: true }) : logout.promise
    throw new Error('Unexpected fictional request')
  })
  const owner = createMemberReporting(transport)
  owners.push(owner)
  const view = render(<><MemberReport owner={owner} /><button type="button">Other control</button></>)
  await screen.findByText('Signed in as Fictional reviewer member.')
  const status = document.querySelector<HTMLDivElement>('#member-session-status')!
  return { owner, transport, view, status,
    button: screen.getByRole('button', { name: 'Sign out' }),
    finish: async (result = answer({ logged_out: true })) => {
      await act(async () => { logout.resolve(result) })
    },
  }
}

it('clears the held draft on deliberate logout and never restores its editing focus', async () => {
  const f = await fixture()
  const old = f.owner.getSnapshot().submission!
  const input = screen.getByRole('textbox', { name: 'What is happening, and where?' }) as HTMLTextAreaElement
  input.focus()
  fireEvent.change(input, { target: { value: 'Fictional broken lift in example hall' } })
  input.setSelectionRange(9, 15, 'backward')
  expect(old.getSnapshot().text).toContain('Fictional broken lift')
  fireEvent.click(f.button)
  expect(document.activeElement).toBe(f.status)
  expect(old.getSnapshot()).toMatchObject({ text: '', request: null, receipt: null })
  old.edit('Must not revive a disposed draft', false)
  await old.send()
  expect(old.getSnapshot().text).toBe('')
  await f.finish()
  expect(f.owner.getSnapshot().submission).not.toBe(old)
  expect(document.activeElement).toBe(f.status)
  expect((screen.getByRole('textbox', { name: 'What is happening, and where?' }) as HTMLTextAreaElement).value).toBe('')
  expect(f.transport.mock.calls.map(([url]) => url)).toEqual([
    '/api/member/session/context', '/api/member/session/logout', '/api/member/session/context',
  ])
})

it('retains the same focus target through immediately resolved batched logout and context reads', async () => {
  const f = await fixture(true)
  await act(async () => { fireEvent.click(f.button) })
  expect(f.owner.getSnapshot().status).toBe('ready')
  expect(f.owner.getSnapshot().context?.member).toBeNull()
  expect(document.querySelector('#member-session-status')).toBe(f.status)
  expect(document.activeElement).toBe(f.status)
  expect(f.status.textContent).toBe('Reporting without a verified member session.')
  expect(f.transport).toHaveBeenCalledTimes(3)
})

it('does not move focus merely because an external caller starts and completes logout', async () => {
  const f = await fixture()
  const other = screen.getByRole('button', { name: 'Other control' })
  other.focus()
  let task!: Promise<void>
  act(() => { task = f.owner.logout() })
  expect(document.activeElement).toBe(other)
  expect(f.status.textContent).toBe('Checking sign-out…')
  await f.finish()
  await task
  expect(document.activeElement).toBe(other)
  expect(f.status.textContent).toBe('Reporting without a verified member session.')
})

it('does not reclaim focus or read context when a pending logout finishes after route unmount', async () => {
  const f = await fixture()
  fireEvent.click(f.button)
  f.view.rerender(<button type="button">Replacement control</button>)
  const replacement = screen.getByRole('button', { name: 'Replacement control' })
  replacement.focus()
  await f.finish()
  expect(document.activeElement).toBe(replacement)
  expect(f.status.isConnected).toBe(false)
  expect(f.transport).toHaveBeenCalledTimes(2)
  expect(f.owner.getSnapshot().context).toBeNull()
})

it('keeps a later control focused after owner disposal and ignored late logout completion', async () => {
  const f = await fixture()
  fireEvent.click(f.button)
  const other = screen.getByRole('button', { name: 'Other control' })
  other.focus()
  await act(async () => { f.owner.dispose() })
  await f.finish()
  expect(f.owner.getSnapshot().status).toBe('closed')
  expect(document.activeElement).toBe(other)
  expect(f.status.textContent).toBe('')
  expect(screen.queryByRole('button', { name: 'Sign out' })).toBeNull()
  expect(screen.queryByRole('button', { name: 'Check session' })).toBeNull()
  expect(screen.queryByRole('textbox', { name: 'What is happening, and where?' })).toBeNull()
  expect(f.transport).toHaveBeenCalledTimes(2)
})

it('preserves ordinary credential typing and clears on disclosure close after an unconfirmed logout', async () => {
  const f = await fixture()
  fireEvent.click(f.button)
  await f.finish(answer({ logged_out: false }))
  expect(f.status.textContent).toBe('Sign-out was not confirmed. Check your session before continuing.')
  const summary = document.querySelector('summary')!
  const disclosure = summary.closest('details')!
  fireEvent.click(summary)
  expect(disclosure.open).toBe(true)
  const password = screen.getByLabelText('Password') as HTMLInputElement
  password.focus()
  fireEvent.change(password, { target: { value: 'fictional-only-password' } })
  expect(password.value).toBe('fictional-only-password')
  expect(document.activeElement).toBe(password)
  fireEvent.click(summary)
  fireEvent.click(summary)
  expect(disclosure.open).toBe(true)
  expect(password.value).toBe('')
  expect(f.transport).toHaveBeenCalledTimes(2)
  expect(f.owner.getSnapshot().context).toBeNull()
})
