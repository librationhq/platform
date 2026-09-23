import { act, cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react'
import { afterEach, expect, it, vi } from 'vitest'
import { MemberReport } from './MemberReport'
import { createMemberReporting } from './memberReporting'

const tenant = '10000000-0000-4000-8000-000000000001'
const member = { tenant_id: tenant, member_id: '20000000-0000-4000-8000-000000000001',
  session_id: '30000000-0000-4000-8000-000000000001', display_name: 'Fictional logout member' }
const owners: ReturnType<typeof createMemberReporting>[] = []
const answer = (value: unknown, status = 200) => new Response(JSON.stringify(value), { status })
const context = (identity: typeof member | null) => answer({ tenant_id: tenant, member: identity })
function deferred<T>() {
  let resolve!: (value: T) => void
  const promise = new Promise<T>(done => { resolve = done })
  return { promise, resolve }
}
afterEach(() => { cleanup(); owners.splice(0).forEach(owner => owner.dispose()); vi.restoreAllMocks() })

async function fixture() {
  const logout = deferred<Response>(), nextContext = deferred<Response>()
  let reads = 0
  const transport = vi.fn<typeof fetch>(async url => {
    if (url === '/api/member/session/context') return ++reads === 1 ? context(member) : nextContext.promise
    if (url === '/api/member/session/logout') return logout.promise
    throw new Error('Unexpected fictional request')
  })
  const owner = createMemberReporting(transport)
  owners.push(owner)
  render(<><MemberReport owner={owner} /><button type="button">Other control</button></>)
  await screen.findByText('Signed in as Fictional logout member.')
  const status = document.querySelector<HTMLDivElement>('.member-session [role="status"]')!
  const button = screen.getByRole('button', { name: 'Sign out' })
  return { owner, transport, status, button,
    resolveLogout: async (result = answer({ logged_out: true })) => {
      await act(async () => { logout.resolve(result) })
    },
    resolveContext: async (result = context(null)) => {
      await waitFor(() => expect(reads).toBe(2))
      await act(async () => { nextContext.resolve(result) })
    },
  }
}

it('moves a focused sign-out control to the persistent pending session status before it disappears', async () => {
  const f = await fixture()
  f.button.focus()
  fireEvent.click(f.button)
  expect(f.button.isConnected).toBe(false)
  expect(f.status.isConnected).toBe(true)
  expect(f.status.textContent).toBe('Checking sign-out…')
  expect(document.activeElement).toBe(f.status)
  expect(f.status.tabIndex).toBe(-1)
  expect(f.status.getAttribute('aria-live')).toBe('polite')
  expect(f.status.getAttribute('aria-atomic')).toBe('true')
  expect(f.transport.mock.calls.map(([url]) => url)).toEqual([
    '/api/member/session/context', '/api/member/session/logout',
  ])
})

it('keeps focus and the final verified unverified-reporting description in that same status after logout', async () => {
  const f = await fixture()
  f.button.focus(); fireEvent.click(f.button)
  await f.resolveLogout()
  await f.resolveContext()
  expect(f.owner.getSnapshot().status).toBe('ready')
  expect(f.owner.getSnapshot().context?.member).toBeNull()
  expect(document.activeElement).toBe(f.status)
  expect(f.status.textContent).toBe('Reporting without a verified member session.')
  expect(screen.getByText('Reporting without a verified member session.').closest('[role="status"]')).toBe(f.status)
  expect(screen.getAllByText('Reporting without a verified member session.')).toHaveLength(1)
  expect(screen.queryByRole('button', { name: 'Sign out' })).toBeNull()
  expect(f.status.textContent).not.toMatch(/signed out|success|revoked/i)
})

it('keeps focus on an honest failure when logout was not confirmed', async () => {
  const f = await fixture()
  f.button.focus(); fireEvent.click(f.button)
  await f.resolveLogout(answer({ detail: 'Fictional private failure detail' }, 503))
  expect(f.status.textContent).toBe('Sign-out was not confirmed. Check your session before continuing.')
  expect(document.activeElement).toBe(f.status)
  expect(screen.getByRole('button', { name: 'Check session' })).toBeTruthy()
  expect(screen.getByRole('button', { name: 'Sign out' })).toBeTruthy()
  expect(screen.queryByText('Reporting without a verified member session.')).toBeNull()
  expect(document.body.textContent).not.toContain('Fictional private failure detail')
  expect(f.transport).toHaveBeenCalledTimes(2)
})

it('reports the observed member context after logout instead of inferring an unverified session', async () => {
  const f = await fixture()
  f.button.focus(); fireEvent.click(f.button)
  await f.resolveLogout()
  await f.resolveContext(context(member))
  expect(f.owner.getSnapshot().context?.member).toEqual(member)
  expect(f.status.textContent).toContain('Signed in as Fictional logout member.')
  expect(f.status.textContent).toContain('Reporting with your member session.')
  expect(f.status.textContent).not.toContain('Reporting without a verified member session.')
  expect(document.activeElement).toBe(f.status)
})

it('does not substitute unverified reporting when the post-logout context read fails', async () => {
  const f = await fixture()
  f.button.focus(); fireEvent.click(f.button)
  await f.resolveLogout()
  await f.resolveContext(answer({}, 503))
  expect(f.owner.getSnapshot().status).toBe('unavailable')
  expect(f.status.textContent).toBe('Your session could not be checked. Check it again before continuing.')
  expect(document.activeElement).toBe(f.status)
  expect(screen.queryByText('Reporting without a verified member session.')).toBeNull()
  expect(screen.queryByRole('textbox', { name: 'What is happening, and where?' })).toBeNull()
})

it.each(['success', 'failure'])('does not take a later focus choice when logout ends in %s', async outcome => {
  const f = await fixture()
  f.button.focus(); fireEvent.click(f.button)
  const other = screen.getByRole('button', { name: 'Other control' })
  other.focus()
  if (outcome === 'success') {
    await f.resolveLogout()
    await f.resolveContext()
    expect(f.status.textContent).toBe('Reporting without a verified member session.')
  } else {
    await f.resolveLogout(answer({}, 503))
    expect(f.status.textContent).toBe('Sign-out was not confirmed. Check your session before continuing.')
  }
  expect(document.activeElement).toBe(other)
})

it('recovers deliberate sign-out activation when clicking has not assigned focus to the button', async () => {
  const f = await fixture()
  expect(document.activeElement).toBe(document.body)
  fireEvent.click(f.button)
  expect(f.status.textContent).toBe('Checking sign-out…')
  expect(document.activeElement).toBe(f.status)
})
