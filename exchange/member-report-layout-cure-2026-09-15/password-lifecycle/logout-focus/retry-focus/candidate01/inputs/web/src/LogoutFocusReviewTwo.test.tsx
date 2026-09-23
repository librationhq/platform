import { act, cleanup, fireEvent, render, screen } from '@testing-library/react'
import { afterEach, expect, it, vi } from 'vitest'
import { MemberReport } from './MemberReport'
import { createMemberReporting } from './memberReporting'

const tenant = '10000000-0000-4000-8000-000000000001'
const member = { tenant_id: tenant, member_id: '20000000-0000-4000-8000-000000000001',
  session_id: '30000000-0000-4000-8000-000000000001', display_name: 'Fictional review member' }
const owners: ReturnType<typeof createMemberReporting>[] = []
const answer = (value: unknown, status = 200) => new Response(JSON.stringify(value), { status })
const context = (identity: typeof member | null) => answer({ tenant_id: tenant, member: identity })
function deferred() {
  let resolve!: (value: Response) => void
  const promise = new Promise<Response>(done => { resolve = done })
  return { promise, resolve }
}
afterEach(() => { cleanup(); owners.splice(0).forEach(owner => owner.dispose()); vi.restoreAllMocks() })
async function mount(transport: typeof fetch) {
  const owner = createMemberReporting(transport); owners.push(owner)
  const ui = render(<><MemberReport owner={owner} /><button type="button">Other control</button></>)
  await screen.findByText('Signed in as Fictional review member.')
  return { owner, ui, status: document.querySelector<HTMLDivElement>('.member-session [role="status"]')! }
}
function logout() {
  const button = screen.getByRole('button', { name: 'Sign out' })
  button.focus(); fireEvent.click(button)
  return button
}

it('recovers a deliberate retry of unconfirmed sign-out and does not restore the discarded report', async () => {
  const retry = deferred()
  const transport = vi.fn<typeof fetch>().mockResolvedValueOnce(context(member))
    .mockResolvedValueOnce(answer({}, 503)).mockReturnValueOnce(retry.promise).mockResolvedValueOnce(context(null))
  const f = await mount(transport)
  const input = screen.getByRole('textbox', { name: 'What is happening, and where?' })
  fireEvent.change(input, { target: { value: 'A fictional draft deliberately cleared by sign-out.' } })
  logout()
  await screen.findByText('Sign-out was not confirmed. Check your session before continuing.')
  const firstStatus = f.status
  logout()
  expect(document.activeElement).toBe(firstStatus)
  expect(firstStatus.textContent).toBe('Checking sign-out…')
  await act(async () => { retry.resolve(answer({ logged_out: true })) })
  expect(firstStatus.textContent).toBe('Reporting without a verified member session.')
  expect(document.activeElement).toBe(firstStatus)
  expect((screen.getByRole('textbox', { name: 'What is happening, and where?' }) as HTMLTextAreaElement).value).toBe('')
  expect(transport.mock.calls.map(([url]) => url)).toEqual([
    '/api/member/session/context', '/api/member/session/logout', '/api/member/session/logout', '/api/member/session/context',
  ])
})

it.each(['unverified', 'member'] as const)('keeps a meaningful focus target after Check session recovers failed sign-out to %s', async kind => {
  const recovery = deferred()
  const transport = vi.fn<typeof fetch>().mockResolvedValueOnce(context(member))
    .mockResolvedValueOnce(answer({}, 503)).mockReturnValueOnce(recovery.promise)
  const f = await mount(transport)
  logout()
  await screen.findByText('Sign-out was not confirmed. Check your session before continuing.')
  const retry = screen.getByRole('button', { name: 'Check session' })
  retry.focus(); fireEvent.click(retry)
  expect(f.status.textContent).toBe('Checking your session…')
  await act(async () => { recovery.resolve(context(kind === 'member' ? member : null)) })
  expect(f.owner.getSnapshot().status).toBe('ready')
  expect(retry.isConnected).toBe(false)
  console.log('REVIEW_TWO_CHECK_SESSION_FOCUS ' + JSON.stringify({ kind,
    activeTag: document.activeElement?.tagName, activeId: document.activeElement?.id,
    activeIsBody: document.activeElement === document.body, status: f.status.textContent }))
  // A particular replacement control is not prescribed. BODY is the native
  // removal fallback, not meaningful recovery of the deliberately chosen task.
  expect(document.activeElement).not.toBe(document.body)
  expect(document.activeElement?.isConnected).toBe(true)
})

it('preserves a later focus choice while Check session resolves an unconfirmed sign-out', async () => {
  const recovery = deferred()
  const transport = vi.fn<typeof fetch>().mockResolvedValueOnce(context(member))
    .mockResolvedValueOnce(answer({}, 503)).mockReturnValueOnce(recovery.promise)
  await mount(transport)
  logout()
  await screen.findByText('Sign-out was not confirmed. Check your session before continuing.')
  const retry = screen.getByRole('button', { name: 'Check session' }); retry.focus(); fireEvent.click(retry)
  const other = screen.getByRole('button', { name: 'Other control' }); other.focus()
  await act(async () => { recovery.resolve(context(null)) })
  expect(document.activeElement).toBe(other)
  expect(screen.getByText('Reporting without a verified member session.')).toBeTruthy()
})

it('ignores superseded post-logout context and preserves later chosen focus', async () => {
  const stale = deferred(), latest = deferred()
  const changed = { ...member, session_id: '30000000-0000-4000-8000-000000000002', display_name: 'Fictional new context' }
  const transport = vi.fn<typeof fetch>().mockResolvedValueOnce(context(member))
    .mockResolvedValueOnce(answer({ logged_out: true })).mockReturnValueOnce(stale.promise).mockReturnValueOnce(latest.promise)
  const f = await mount(transport)
  logout()
  await act(async () => { await Promise.resolve() })
  expect(transport).toHaveBeenCalledTimes(3)
  const other = screen.getByRole('button', { name: 'Other control' }); other.focus()
  act(() => { void f.owner.refresh() })
  await act(async () => { latest.resolve(context(changed)) })
  expect(f.status.textContent).toContain('Signed in as Fictional new context.')
  expect(f.status.textContent).toContain('Reporting with your member session.')
  await act(async () => { stale.resolve(context(null)) })
  expect(f.status.textContent).not.toContain('Reporting without a verified member session.')
  expect(f.owner.getSnapshot().context?.member?.session_id).toBe(changed.session_id)
  expect(document.activeElement).toBe(other)
  expect(transport.mock.calls[2][1]?.signal?.aborted).toBe(true)
})

it('does not focus for an external logout publication', async () => {
  const pending = deferred()
  const transport = vi.fn<typeof fetch>().mockResolvedValueOnce(context(member)).mockReturnValueOnce(pending.promise)
  const f = await mount(transport)
  const other = screen.getByRole('button', { name: 'Other control' }); other.focus()
  act(() => { void f.owner.logout() })
  expect(f.status.textContent).toBe('Checking sign-out…')
  expect(document.activeElement).toBe(other)
  await act(async () => { pending.resolve(answer({}, 503)) })
  expect(document.activeElement).toBe(other)
})

it('does not focus a detached status or start a context read when logout completes after departure', async () => {
  const pending = deferred()
  const transport = vi.fn<typeof fetch>().mockResolvedValueOnce(context(member)).mockReturnValueOnce(pending.promise)
  const f = await mount(transport)
  logout()
  f.ui.unmount()
  const remaining = render(<button type="button">Next route control</button>)
  const next = screen.getByRole('button', { name: 'Next route control' }); next.focus()
  await act(async () => { pending.resolve(answer({ logged_out: true })) })
  expect(f.status.isConnected).toBe(false)
  expect(document.activeElement).toBe(next)
  expect(transport).toHaveBeenCalledTimes(2)
  expect(f.owner.getSnapshot().status).toBe('checking')
  remaining.unmount()
})
