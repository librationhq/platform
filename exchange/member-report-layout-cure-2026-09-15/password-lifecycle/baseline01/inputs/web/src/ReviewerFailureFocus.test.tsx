import { act, cleanup, fireEvent, render, screen } from '@testing-library/react'
import { afterEach, expect, it, vi } from 'vitest'
import { MemberReport } from './MemberReport'
import { createMemberReporting } from './memberReporting'

const tenant = '10000000-0000-4000-8000-000000000001'
const member = { tenant_id: tenant, member_id: '20000000-0000-4000-8000-000000000001',
  session_id: '30000000-0000-4000-8000-000000000001', display_name: 'Fictional reviewer member' }
const label = 'What is happening, and where?'
const message = 'The report could not be prepared. No request was sent. Try again.'
const owners: ReturnType<typeof createMemberReporting>[] = []
const context = (identity = member) => new Response(JSON.stringify({ tenant_id: tenant, member: identity }))
afterEach(() => { cleanup(); owners.splice(0).forEach((owner) => owner.dispose()); vi.restoreAllMocks() })

async function failedReport() {
  let finish!: (value: Response) => void
  const transport = vi.fn<typeof fetch>().mockResolvedValueOnce(context())
    .mockImplementation(() => new Promise((resolve) => { finish = resolve }))
  const owner = createMemberReporting(transport)
  owners.push(owner)
  render(<MemberReport owner={owner} />)
  const input = await screen.findByRole('textbox', { name: label }) as HTMLTextAreaElement
  fireEvent.change(input, { target: { value: 'A fictional ramp needs a new rail.' } })
  input.focus()
  vi.spyOn(crypto, 'randomUUID').mockImplementation(() => { throw new Error('Fictional unavailable request identity') })
  fireEvent.submit(input.closest('form')!)
  await screen.findByText(message)
  expect(owner.getSnapshot().submission?.getSnapshot().phase).toBe('preparation_failed')
  return { owner, input, transport, finish: async (identity = member) => {
    await act(async () => { finish(context(identity)) })
  } }
}

it('focuses a newly occurring failure status, preserves restored editing, and focuses a later fresh failure', async () => {
  const f = await failedReport()
  const status = document.getElementById('report-status')!
  expect(document.activeElement).toBe(status)
  expect(status.getAttribute('role')).toBe('status')
  expect(status.getAttribute('aria-live')).toBe('polite')
  f.input.focus()
  f.input.setSelectionRange(2, 14, 'backward')
  fireEvent(window, new Event('focus'))
  await f.finish()
  const returned = await screen.findByRole('textbox', { name: label }) as HTMLTextAreaElement
  expect(document.activeElement).toBe(returned)
  expect([returned.selectionStart, returned.selectionEnd, returned.selectionDirection]).toEqual([2, 14, 'backward'])
  expect(screen.getByText(message)).toBeTruthy()
  fireEvent.change(returned, { target: { value: 'An updated fictional ramp report.' } })
  expect(f.owner.getSnapshot().submission?.getSnapshot().phase).toBe('editing')
  fireEvent.submit(returned.closest('form')!)
  await screen.findByText(message)
  expect(document.activeElement).toBe(document.getElementById('report-status'))
  expect(f.transport).toHaveBeenCalledTimes(2) // Only context; neither local preparation sent a report.
})

it('does not take focus for an old failure after a chosen session control disappears during return', async () => {
  const f = await failedReport()
  f.input.focus()
  f.input.setSelectionRange(2, 14, 'backward')
  fireEvent(window, new Event('focus'))
  fireEvent.click(screen.getByText('Sign in', { selector: 'summary' }))
  const chosen = screen.getByLabelText('Member handle')
  chosen.focus()
  expect(document.activeElement).toBe(chosen)
  await f.finish()
  const returned = await screen.findByRole('textbox', { name: label }) as HTMLTextAreaElement
  expect(chosen.isConnected).toBe(false)
  expect(returned.readOnly).toBe(false)
  expect(screen.getByText(message)).toBeTruthy()
  console.log('REVIEWER_FAILURE_FOCUS ' + JSON.stringify({ activeId: document.activeElement?.id,
    activeTag: document.activeElement?.tagName, activeIsBody: document.activeElement === document.body }))
  expect(document.activeElement).toBe(document.body)
})

it('does not restore the prior failure or selected range into a new session', async () => {
  const f = await failedReport()
  const oldSubmission = f.owner.getSnapshot().submission!
  f.input.focus()
  f.input.setSelectionRange(2, 14, 'backward')
  fireEvent(window, new Event('focus'))
  await f.finish({ ...member, session_id: '30000000-0000-4000-8000-000000000002' })
  const returned = await screen.findByRole('textbox', { name: label }) as HTMLTextAreaElement
  expect(returned.value).toBe('')
  expect(screen.queryByText(message)).toBeNull()
  expect(f.owner.getSnapshot().submission).not.toBe(oldSubmission)
  expect(oldSubmission.getSnapshot().text).toBe('')
  expect(document.activeElement).toBe(document.body)
})
