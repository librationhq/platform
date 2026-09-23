import { act, cleanup, fireEvent, render, screen } from '@testing-library/react'
import { afterEach, expect, it, vi } from 'vitest'
import { MemberReport } from './MemberReport'
import { createMemberReporting } from './memberReporting'

const tenant = '10000000-0000-4000-8000-000000000001'
const member = { tenant_id: tenant, member_id: '20000000-0000-4000-8000-000000000001',
  session_id: '30000000-0000-4000-8000-000000000001', display_name: 'Fictional reviewer member' }
const label = 'What is happening, and where?'
const text = 'The fictional entrance has a loose rail.'
const owners: ReturnType<typeof createMemberReporting>[] = []
const context = () => new Response(JSON.stringify({ tenant_id: tenant, member }))

afterEach(() => { cleanup(); owners.splice(0).forEach((owner) => owner.dispose()); vi.restoreAllMocks() })

function makeOwner() {
  const pending: Array<(value: Response) => void> = []
  const transport = vi.fn<typeof fetch>().mockResolvedValueOnce(context())
    .mockImplementation(() => new Promise((resolve) => { pending.push(resolve) }))
  const owner = createMemberReporting(transport)
  owners.push(owner)
  return { owner, pending, transport }
}

async function edit() {
  const input = await screen.findByRole('textbox', { name: label }) as HTMLTextAreaElement
  fireEvent.change(input, { target: { value: text } })
  input.focus()
  input.setSelectionRange(4, 15, 'backward')
  return input
}

it('remembers a different control was chosen even after that control blurs to body', async () => {
  const f = makeOwner()
  render(<><MemberReport owner={f.owner} /><button>Other action</button></>)
  await edit()
  fireEvent(window, new Event('focus'))
  const other = screen.getByRole('button', { name: 'Other action' })
  other.focus()
  expect(document.activeElement).toBe(other)
  other.blur()
  expect(document.activeElement).toBe(document.body)
  await act(async () => { f.pending[0](context()) })
  const input = await screen.findByRole('textbox', { name: label }) as HTMLTextAreaElement
  expect(input.value).toBe(text)
  expect(document.activeElement).toBe(document.body)
})

it('does not carry selection through an unmount and new host even for the same held submission', async () => {
  const f = makeOwner()
  const first = render(<MemberReport owner={f.owner} />)
  await edit()
  const submission = f.owner.getSnapshot().submission
  fireEvent(window, new Event('focus'))
  first.unmount()
  render(<MemberReport owner={f.owner} />)
  expect(f.pending).toHaveLength(2)
  await act(async () => { f.pending[0](context()); f.pending[1](context()) })
  const input = await screen.findByRole('textbox', { name: label }) as HTMLTextAreaElement
  expect(f.owner.getSnapshot().submission).toBe(submission)
  expect(input.value).toBe(text)
  expect(document.activeElement).toBe(document.body)
})

it('does not transfer the old editing position when the owner prop changes to an identical identity', async () => {
  const first = makeOwner()
  const second = makeOwner()
  const host = render(<MemberReport owner={first.owner} />)
  await edit()
  fireEvent(window, new Event('focus'))
  host.rerender(<MemberReport owner={second.owner} />)
  const next = await screen.findByRole('textbox', { name: label }) as HTMLTextAreaElement
  expect(next.value).toBe('')
  expect(document.activeElement).toBe(document.body)
  await act(async () => { first.pending[0](context()) })
  expect(next.value).toBe('')
  expect(document.activeElement).toBe(document.body)
})

it('keeps the original range across two overlapping return checks and ignores the late stale result', async () => {
  const f = makeOwner()
  render(<MemberReport owner={f.owner} />)
  await edit()
  fireEvent(window, new Event('focus'))
  fireEvent(window, new Event('pageshow'))
  expect(f.pending).toHaveLength(2)
  await act(async () => { f.pending[1](context()) })
  const input = await screen.findByRole('textbox', { name: label }) as HTMLTextAreaElement
  expect(document.activeElement).toBe(input)
  expect([input.selectionStart, input.selectionEnd, input.selectionDirection]).toEqual([4, 15, 'backward'])
  await act(async () => { f.pending[0](context()) })
  expect(document.activeElement).toBe(input)
  expect([input.selectionStart, input.selectionEnd, input.selectionDirection]).toEqual([4, 15, 'backward'])
})

it('clears captured position when logout begins during a pending context check', async () => {
  const pending: Array<(value: Response) => void> = []
  let loggedOut = false
  const transport = vi.fn<typeof fetch>().mockResolvedValueOnce(context()).mockImplementation((url) => {
    if (url === '/api/member/session/logout') {
      loggedOut = true
      return Promise.resolve(new Response(JSON.stringify({ logged_out: true })))
    }
    if (loggedOut) return Promise.resolve(new Response(JSON.stringify({ tenant_id: tenant, member: null })))
    return new Promise((resolve) => pending.push(resolve))
  })
  const owner = createMemberReporting(transport)
  owners.push(owner)
  render(<MemberReport owner={owner} />)
  await edit()
  const oldSubmission = owner.getSnapshot().submission!
  fireEvent(window, new Event('focus'))
  await act(async () => { await owner.logout() })
  const input = await screen.findByRole('textbox', { name: label }) as HTMLTextAreaElement
  expect(oldSubmission.getSnapshot().text).toBe('')
  expect(input.value).toBe('')
  expect(document.activeElement).toBe(document.body)
  await act(async () => { pending[0](context()) })
  expect(input.value).toBe('')
  expect(document.activeElement).toBe(document.body)
})
