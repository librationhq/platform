import { act, cleanup, fireEvent, render, screen } from '@testing-library/react'
import { afterEach, expect, it, vi } from 'vitest'
import { MemberReport } from './MemberReport'
import { createMemberReporting } from './memberReporting'

const tenant = '10000000-0000-4000-8000-000000000001'
const member = { tenant_id: tenant, member_id: '20000000-0000-4000-8000-000000000001',
  session_id: '30000000-0000-4000-8000-000000000001', display_name: 'Fictional retry member' }
const owners: ReturnType<typeof createMemberReporting>[] = []
const answer = (value: unknown, status = 200) => new Response(JSON.stringify(value), { status })
const context = (identity: typeof member | null) => answer({ tenant_id: tenant, member: identity })
function deferred() {
  let resolve!: (value: Response) => void
  const promise = new Promise<Response>(done => { resolve = done })
  return { promise, resolve }
}
function mount(transport: typeof fetch) {
  const owner = createMemberReporting(transport); owners.push(owner)
  render(<><MemberReport owner={owner} /><button type="button">Other action</button></>)
  return { owner, status: document.querySelector<HTMLDivElement>('.member-session [role="status"]')! }
}
afterEach(() => { cleanup(); owners.splice(0).forEach(owner => owner.dispose()); vi.restoreAllMocks() })

it.each(['member', 'unverified'] as const)('recovers an initial context failure into %s reporting without losing deliberate retry focus', async kind => {
  const pending = deferred()
  const transport = vi.fn<typeof fetch>().mockResolvedValueOnce(answer({}, 503)).mockReturnValueOnce(pending.promise)
  const f = mount(transport)
  await screen.findByText('Your session could not be checked. Check it again before continuing.')
  const retry = screen.getByRole('button', { name: 'Check session' })
  expect(retry.tagName).toBe('BUTTON')
  expect(retry.getAttribute('type')).toBe('button')
  retry.focus(); fireEvent.click(retry)
  expect(f.status.textContent).toBe('Checking your session…')
  expect(document.activeElement).toBe(f.status)
  await act(async () => { pending.resolve(context(kind === 'member' ? member : null)) })
  expect(f.owner.getSnapshot().status).toBe('ready')
  expect(retry.isConnected).toBe(false)
  expect(document.activeElement).toBe(f.status)
  expect(f.status.textContent).toContain(kind === 'member'
    ? 'Reporting with your member session.' : 'Reporting without a verified member session.')
  expect(transport.mock.calls.map(([url]) => url)).toEqual(Array(2).fill('/api/member/session/context'))
})

it('recovers a deliberate Check session during the first pending read and ignores its later stale response', async () => {
  const stale = deferred(), latest = deferred()
  const transport = vi.fn<typeof fetch>().mockReturnValueOnce(stale.promise).mockReturnValueOnce(latest.promise)
  const f = mount(transport)
  const retry = screen.getByRole('button', { name: 'Check session' })
  expect(f.owner.getSnapshot().status).toBe('checking')
  // jsdom activation deliberately starts without assigning focus to the button;
  // native pointer/keyboard behavior remains a separate browser check.
  expect(document.activeElement).toBe(document.body)
  fireEvent.click(retry)
  expect(document.activeElement).toBe(f.status)
  await act(async () => { latest.resolve(context(member)) })
  expect(retry.isConnected).toBe(false)
  expect(document.activeElement).toBe(f.status)
  expect(f.status.textContent).toContain('Signed in as Fictional retry member.')
  await act(async () => { stale.resolve(context(null)) })
  expect(f.status.textContent).toContain('Reporting with your member session.')
  expect(document.activeElement).toBe(f.status)
  expect(transport.mock.calls[0][1]?.signal?.aborted).toBe(true)
})

it('keeps a repeated failed context retry truthful and respects a later focus choice', async () => {
  const pending = deferred()
  const transport = vi.fn<typeof fetch>().mockResolvedValueOnce(answer({}, 503)).mockReturnValueOnce(pending.promise)
  const f = mount(transport)
  await screen.findByText('Your session could not be checked. Check it again before continuing.')
  const retry = screen.getByRole('button', { name: 'Check session' })
  retry.focus(); fireEvent.click(retry)
  expect(document.activeElement).toBe(f.status)
  const other = screen.getByRole('button', { name: 'Other action' }); other.focus()
  await act(async () => { pending.resolve(answer({ detail: 'Fictional private diagnostic' }, 503)) })
  expect(f.owner.getSnapshot().status).toBe('unavailable')
  expect(document.activeElement).toBe(other)
  expect(f.status.textContent).toBe('Your session could not be checked. Check it again before continuing.')
  expect(document.body.textContent).not.toContain('Fictional private diagnostic')
  expect(screen.queryByText('Reporting without a verified member session.')).toBeNull()
})

it('does not focus on passive pause or an external context refresh after initial failure', async () => {
  const pending = deferred()
  const transport = vi.fn<typeof fetch>().mockResolvedValueOnce(answer({}, 503)).mockReturnValueOnce(pending.promise)
  const f = mount(transport)
  await screen.findByText('Your session could not be checked. Check it again before continuing.')
  const other = screen.getByRole('button', { name: 'Other action' }); other.focus()
  act(() => { f.owner.pause() })
  expect(document.activeElement).toBe(other)
  act(() => { void f.owner.refresh() })
  expect(document.activeElement).toBe(other)
  await act(async () => { pending.resolve(context(null)) })
  expect(f.status.textContent).toBe('Reporting without a verified member session.')
  expect(document.activeElement).toBe(other)
})
