import { act, cleanup, fireEvent, render, screen } from '@testing-library/react'
import { afterEach, expect, it, vi } from 'vitest'
import { MemberReport } from './MemberReport'
import { createMemberReporting } from './memberReporting'

const tenant = '10000000-0000-4000-8000-000000000001'
const member = { tenant_id: tenant, member_id: '20000000-0000-4000-8000-000000000001',
  session_id: '30000000-0000-4000-8000-000000000001', display_name: 'Fictional sign-in reviewer' }
const owners: ReturnType<typeof createMemberReporting>[] = []
const response = (value: unknown, status = 200) => new Response(JSON.stringify(value), { status })
const context = (identity: typeof member | null) => response({ tenant_id: tenant, member: identity })
function deferred() {
  let resolve!: (value: Response) => void
  const promise = new Promise<Response>(done => { resolve = done })
  return { promise, resolve }
}
afterEach(() => { cleanup(); owners.splice(0).forEach(owner => owner.dispose()); vi.restoreAllMocks() })

async function fixture() {
  const login = deferred(), read = deferred()
  const transport = vi.fn<typeof fetch>().mockResolvedValueOnce(context(null))
    .mockReturnValueOnce(login.promise).mockReturnValueOnce(read.promise)
  const owner = createMemberReporting(transport); owners.push(owner)
  render(<><MemberReport owner={owner} /><button type="button">Other action</button></>)
  await screen.findByText('Reporting without a verified member session.')
  const summary = screen.getByText('Sign in', { selector: 'summary' })
  fireEvent.click(summary)
  expect((summary.parentElement as HTMLDetailsElement).open).toBe(true)
  const form = screen.getByRole('form', { name: 'Member sign-in' })
  const password = screen.getByLabelText('Password') as HTMLInputElement
  const button = screen.getByRole('button', { name: 'Sign in' }) as HTMLButtonElement
  fireEvent.change(screen.getByLabelText('Member handle'), { target: { value: 'fictional-handle' } })
  fireEvent.change(password, { target: { value: 'fictional-test-password' } })
  const status = document.getElementById('member-session-status')!
  return { owner, transport, form, button, password, status,
    submit(mode: 'button' | 'form-from-password') {
      if (mode === 'button') { button.focus(); fireEvent.click(button) }
      else {
        password.focus()
        // Exercise the form's submit handler with password focus. This is the
        // Enter-equivalent handler path, not a native keyboard simulation.
        fireEvent.submit(form)
      }
      expect(owner.getSnapshot().action).toBe('login')
      expect(status.textContent).toBe('Checking sign-in…')
      expect(password.value).toBe('')
      expect(transport.mock.calls.map(([url]) => url)).toEqual([
        '/api/member/session/context', '/api/member/session/login',
      ])
      const request = JSON.parse(transport.mock.calls[1][1]?.body as string)
      expect(request).toEqual({ handle: 'fictional-handle', password: 'fictional-test-password' })
    },
    async finishLogin(value = response(member)) {
      await act(async () => { login.resolve(value) })
    },
    async finishRead(value = context(member)) {
      await act(async () => { read.resolve(value) })
    },
  }
}

it.each(['button', 'form-from-password'] as const)('keeps meaningful focus when successful %s sign-in removes the submitting form', async mode => {
  const f = await fixture()
  f.submit(mode)
  await f.finishLogin()
  expect(f.owner.getSnapshot().status).toBe('checking')
  expect(screen.queryByText('Reporting with your member session.')).toBeNull()
  await f.finishRead()
  expect(f.owner.getSnapshot().status).toBe('ready')
  expect(f.owner.getSnapshot().context?.member).toEqual(member)
  expect(f.form.isConnected).toBe(false)
  expect(f.status.textContent).toBe('Signed in as Fictional sign-in reviewer.Reporting with your member session.')
  console.log('SIGNIN_FOCUS_OBSERVATION ' + JSON.stringify({ mode, activeTag: document.activeElement?.tagName,
    activeId: document.activeElement?.id, activeIsBody: document.activeElement === document.body,
    statusConnected: f.status.isConnected, formConnected: f.form.isConnected, status: f.status.textContent,
    requests: f.transport.mock.calls.length }))
  // Deliberately leave the repair target open: BODY after removal is the
  // failure; a later successor can select an appropriate persistent target.
  expect(document.activeElement).not.toBe(document.body)
  expect(document.activeElement?.isConnected).toBe(true)
})

it('keeps an unconfirmed credential response truthful and its sign-in form usable', async () => {
  const f = await fixture()
  f.submit('form-from-password')
  await f.finishLogin(response({ detail: 'Fictional private diagnostic' }, 401))
  expect(f.status.textContent).toBe('Sign-in was not confirmed. Check your session before continuing.')
  expect(f.form.isConnected).toBe(true)
  expect(f.password.disabled).toBe(false)
  expect(f.password.value).toBe('')
  expect(screen.getByRole('button', { name: 'Check session' })).toBeTruthy()
  expect(screen.queryByText('Reporting with your member session.')).toBeNull()
  expect(document.body.textContent).not.toContain('Fictional private diagnostic')
  expect(document.activeElement).not.toBe(document.body)
  expect(f.transport).toHaveBeenCalledTimes(2)
})

it('does not infer a member session from login success when context is unavailable', async () => {
  const f = await fixture()
  f.submit('button')
  await f.finishLogin()
  await f.finishRead(response({ detail: 'Fictional private context diagnostic' }, 503))
  expect(f.owner.getSnapshot().status).toBe('unavailable')
  expect(f.status.textContent).toBe('Your session could not be checked. Check it again before continuing.')
  expect(f.form.isConnected).toBe(true)
  expect(f.password.value).toBe('')
  expect(f.button.disabled).toBe(false)
  expect(screen.queryByText('Reporting with your member session.')).toBeNull()
  expect(document.body.textContent).not.toContain('Fictional private context diagnostic')
  expect(document.activeElement).not.toBe(document.body)
  expect(f.transport).toHaveBeenCalledTimes(3)
})

it.each(['success', 'failure'] as const)('does not steal a later deliberate focus choice when sign-in ends in %s', async outcome => {
  const f = await fixture()
  f.submit('button')
  const other = screen.getByRole('button', { name: 'Other action' }); other.focus()
  if (outcome === 'success') { await f.finishLogin(); await f.finishRead() }
  else await f.finishLogin(response({}, 503))
  expect(document.activeElement).toBe(other)
  expect(f.status.textContent).toBe(outcome === 'success'
    ? 'Signed in as Fictional sign-in reviewer.Reporting with your member session.'
    : 'Sign-in was not confirmed. Check your session before continuing.')
})
