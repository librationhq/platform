import { StrictMode } from 'react'
import { act, cleanup, fireEvent, render, screen } from '@testing-library/react'
import { afterEach, expect, it, vi } from 'vitest'
import { MemberReport } from './MemberReport'
import { createMemberReporting } from './memberReporting'

const tenant = '10000000-0000-4000-8000-000000000001'
const member = { tenant_id: tenant, member_id: '20000000-0000-4000-8000-000000000001',
  session_id: '30000000-0000-4000-8000-000000000001', display_name: 'Fictional Member' }
const label = 'What is happening, and where?'
const failure = 'The report could not be prepared. No request was sent. Try again.'
const owners: ReturnType<typeof createMemberReporting>[] = []
const response = (value = member) => new Response(JSON.stringify({ tenant_id: tenant, member: value }))
afterEach(() => { cleanup(); owners.splice(0).forEach((owner) => owner.dispose()); vi.restoreAllMocks() })

async function fixture() {
  let hold = false
  let finish!: (value: Response) => void
  const transport = vi.fn<typeof fetch>((url) => {
    if (url !== '/api/member/session/context') throw new Error('Unexpected fictional request')
    // StrictMode may replay initial effects. Resolve all initial checks, then
    // deliberately hold the return check once the person has an actual field.
    return hold ? new Promise((resolve) => { finish = resolve }) : Promise.resolve(response())
  })
  const owner = createMemberReporting(transport)
  owners.push(owner)
  render(<StrictMode><MemberReport owner={owner} /></StrictMode>)
  const input = await screen.findByRole('textbox', { name: label }) as HTMLTextAreaElement
  fireEvent.change(input, { target: { value: 'A fictional access ramp has a broken rail.' } })
  return { owner, input, transport,
    recheck() { hold = true; fireEvent(window, new Event('focus')) },
    async confirm(value = member) { await act(async () => { finish(response(value)) }) },
  }
}

it('preserves failure-state editing through StrictMode remount effects while a fresh failure still receives focus', async () => {
  const f = await fixture()
  vi.spyOn(crypto, 'randomUUID').mockImplementation(() => { throw new Error('Fictional preparation failure') })
  fireEvent.submit(f.input.closest('form')!)
  await screen.findByText(failure)
  expect(document.activeElement?.id).toBe('report-status')
  f.input.focus()
  f.input.setSelectionRange(4, 19, 'backward')
  const held = f.owner.getSnapshot().submission
  f.recheck()
  expect(screen.queryByRole('textbox', { name: label })).toBeNull()
  await f.confirm()
  const returned = await screen.findByRole('textbox', { name: label }) as HTMLTextAreaElement
  console.log('STRICT_FOCUS same-scope-failure ' + JSON.stringify({
    activeId: document.activeElement?.id, activeIsTextarea: document.activeElement === returned,
    phase: f.owner.getSnapshot().submission?.getSnapshot().phase,
    selection: [returned.selectionStart, returned.selectionEnd, returned.selectionDirection],
  }))
  expect(f.owner.getSnapshot().submission).toBe(held)
  expect(document.activeElement).toBe(returned)
  expect([returned.selectionStart, returned.selectionEnd, returned.selectionDirection]).toEqual([4, 19, 'backward'])
  fireEvent.change(returned, { target: { value: 'The fictional east ramp has a broken rail.' } })
  expect(f.owner.getSnapshot().submission?.getSnapshot().phase).toBe('editing')
  fireEvent.submit(returned.closest('form')!)
  await screen.findByText(failure)
  expect(f.owner.getSnapshot().submission?.getSnapshot().phase).toBe('preparation_failed')
  expect(document.activeElement?.id).toBe('report-status')
  expect(f.transport.mock.calls.every(([url]) => url === '/api/member/session/context')).toBe(true)
})

it('discards failure-state position for a new session under StrictMode', async () => {
  const f = await fixture()
  vi.spyOn(crypto, 'randomUUID').mockImplementationOnce(() => { throw new Error('Fictional preparation failure') })
  fireEvent.submit(f.input.closest('form')!)
  await screen.findByText(failure)
  f.input.focus()
  f.input.setSelectionRange(4, 19, 'backward')
  const oldOwner = f.owner.getSnapshot().submission!
  f.recheck()
  await f.confirm({ ...member, session_id: '30000000-0000-4000-8000-000000000002' })
  const returned = await screen.findByRole('textbox', { name: label }) as HTMLTextAreaElement
  console.log('STRICT_FOCUS changed-session ' + JSON.stringify({
    activeTag: document.activeElement?.tagName, activeIsTextarea: document.activeElement === returned,
    text: returned.value, phase: f.owner.getSnapshot().submission?.getSnapshot().phase,
  }))
  expect(f.owner.getSnapshot().submission).not.toBe(oldOwner)
  expect(returned.value).toBe('')
  expect(document.activeElement).not.toBe(returned)
  expect(document.activeElement).not.toBe(f.input)
  oldOwner.edit('A previous owner must remain discarded.', false)
  expect(oldOwner.getSnapshot().text).toBe('')
  expect(returned.value).toBe('')
})
