import { afterEach, expect, it, vi } from 'vitest'
import { cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react'
import { MemberReport } from './MemberReport'
import { createMemberReporting } from './memberReporting'
const tenant = '10000000-0000-4000-8000-000000000001'
const member = { tenant_id: tenant, member_id: '20000000-0000-4000-8000-000000000001',
  session_id: '30000000-0000-4000-8000-000000000001', display_name: 'Fictional Member' }
const answer = (value: unknown, status = 200) => new Response(JSON.stringify(value), { status })
afterEach(cleanup)

it('mounts a verified member report and retains its draft across route remount with fresh verification', async () => {
  const fetcher = vi.fn<typeof fetch>().mockImplementation(async () => answer({ tenant_id: tenant, member }))
  const owner = createMemberReporting(fetcher)
  const first = render(<MemberReport owner={owner} />)
  await screen.findByText('Signed in as Fictional Member.')
  expect(screen.queryByText(/member-demo@example.edu/)).toBeNull()
  const input = screen.getByLabelText('What is happening, and where?')
  fireEvent.change(input, { target: { value: 'Fictional retained report' } })
  first.unmount()
  render(<MemberReport owner={owner} />)
  await waitFor(() => expect((screen.getByLabelText('What is happening, and where?') as HTMLTextAreaElement).value)
    .toBe('Fictional retained report'))
  expect(fetcher).toHaveBeenCalledTimes(2)
  owner.dispose()
})

it('offers unverified reporting without sign-in and clears password input immediately on submission', async () => {
  let finish!: (value: Response) => void
  const fetcher = vi.fn<typeof fetch>().mockResolvedValueOnce(answer({ tenant_id: tenant, member: null }))
    .mockImplementationOnce(() => new Promise((resolve) => { finish = resolve }))
    .mockResolvedValue(answer({ tenant_id: tenant, member }))
  const owner = createMemberReporting(fetcher)
  render(<MemberReport owner={owner} />)
  await screen.findByText('Reporting without a verified member session.')
  expect(screen.getByRole('button', { name: 'Send report' })).toBeTruthy()
  fireEvent.click(screen.getByText('Sign in', { selector: 'summary' }))
  fireEvent.change(screen.getByLabelText('Member handle'), { target: { value: 'fictional-handle' } })
  fireEvent.change(screen.getByLabelText('Password'), { target: { value: 'fictional-password' } })
  fireEvent.click(screen.getByRole('button', { name: 'Sign in' }))
  expect(screen.queryByLabelText('What is happening, and where?')).toBeNull()
  expect((screen.getByLabelText('Password') as HTMLInputElement).value).toBe('')
  finish(answer(member))
  await screen.findByText('Signed in as Fictional Member.')
  owner.dispose()
})

it('keeps failure recovery accessible and never treats a failed context as an unverified report', async () => {
  const fetcher = vi.fn<typeof fetch>().mockResolvedValueOnce(answer({}, 503))
    .mockResolvedValue(answer({ tenant_id: tenant, member: null }))
  const owner = createMemberReporting(fetcher)
  render(<MemberReport owner={owner} />)
  await screen.findByText('Your session could not be checked. Check it again before continuing.')
  expect(screen.queryByLabelText('What is happening, and where?')).toBeNull()
  fireEvent.click(screen.getByRole('button', { name: 'Check session' }))
  await screen.findByText('Reporting without a verified member session.')
  owner.dispose()
})

it('hides a background draft and rechecks before making it available when the tab returns', async () => {
  let visible: DocumentVisibilityState = 'visible'
  const visibility = vi.spyOn(document, 'visibilityState', 'get').mockImplementation(() => visible)
  const fetcher = vi.fn<typeof fetch>().mockImplementation(async () => answer({ tenant_id: tenant, member }))
  const owner = createMemberReporting(fetcher)
  const mounted = render(<MemberReport owner={owner} />)
  await screen.findByText('Signed in as Fictional Member.')
  fireEvent.change(screen.getByLabelText('What is happening, and where?'), { target: { value: 'Fictional hidden draft' } })
  visible = 'hidden'
  fireEvent(document, new Event('visibilitychange'))
  expect(screen.queryByLabelText('What is happening, and where?')).toBeNull()
  visible = 'visible'
  fireEvent(document, new Event('visibilitychange'))
  await waitFor(() => expect((screen.getByLabelText('What is happening, and where?') as HTMLTextAreaElement).value)
    .toBe('Fictional hidden draft'))
  mounted.unmount()
  fireEvent(window, new Event('focus'))
  expect(fetcher).toHaveBeenCalledTimes(2)
  visibility.mockRestore()
  owner.dispose()
})

it('lets a person clear an invalid session and return to verified unverified-reporting mode without signing in', async () => {
  let cookiePresent = true
  const fetcher = vi.fn<typeof fetch>(async (url) => {
    if (url === '/api/member/session/logout') {
      cookiePresent = false
      return answer({ logged_out: true })
    }
    if (url === '/api/member/session/context') {
      return cookiePresent ? answer({}, 401) : answer({ tenant_id: tenant, member: null })
    }
    throw new Error('Unexpected request in fictional invalid-cookie recovery')
  })
  const owner = createMemberReporting(fetcher)
  render(<MemberReport owner={owner} />)
  await screen.findByText('Your session could not be checked. Check it again before continuing.')
  expect(screen.queryByLabelText('What is happening, and where?')).toBeNull()
  fireEvent.click(screen.getByRole('button', { name: 'Sign out' }))
  await screen.findByText('Reporting without a verified member session.')
  expect(fetcher.mock.calls.map(([url]) => url)).toEqual([
    '/api/member/session/context', '/api/member/session/logout', '/api/member/session/context',
  ])
  owner.dispose()
})
