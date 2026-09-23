import { StrictMode } from 'react'
import { act, cleanup, fireEvent, render, screen } from '@testing-library/react'
import { afterEach, expect, it, vi } from 'vitest'
import { MemberReport } from './MemberReport'
import { createMemberReporting } from './memberReporting'

const tenant = '10000000-0000-4000-8000-000000000001'
const member = { tenant_id: tenant, member_id: '20000000-0000-4000-8000-000000000001',
  session_id: '30000000-0000-4000-8000-000000000001', display_name: 'Fictional strict member' }
const label = 'What is happening, and where?'
const failure = 'The report could not be prepared. No request was sent. Try again.'
const owners: ReturnType<typeof createMemberReporting>[] = []
const response = () => new Response(JSON.stringify({ tenant_id: tenant, member }))
afterEach(() => { cleanup(); owners.splice(0).forEach((owner) => owner.dispose()); vi.restoreAllMocks() })

async function fixture() {
  let hold = false
  let finish!: (value: Response) => void
  const transport = vi.fn<typeof fetch>((url) => {
    if (url !== '/api/member/session/context') throw new Error('A local failure must not submit HTTP')
    return hold ? new Promise((resolve) => { finish = resolve }) : Promise.resolve(response())
  })
  const owner = createMemberReporting(transport)
  owners.push(owner)
  render(<StrictMode><MemberReport owner={owner} /></StrictMode>)
  const input = await screen.findByRole('textbox', { name: label }) as HTMLTextAreaElement
  fireEvent.change(input, { target: { value: 'The fictional access ramp needs repair.' } })
  input.focus()
  vi.spyOn(crypto, 'randomUUID').mockImplementation(() => { throw new Error('Fictional identity preparation failure') })
  fireEvent.submit(input.closest('form')!)
  await screen.findByText(failure)
  expect(document.activeElement?.id).toBe('report-status')
  input.focus()
  input.setSelectionRange(4, 18, 'backward')
  return { owner, input, check: () => { hold = true; fireEvent(window, new Event('focus')) },
    finish: async () => { await act(async () => { finish(response()) }) } }
}

it('StrictMode preserves a restored failure selection while later fresh failure still focuses status', async () => {
  const f = await fixture()
  f.check()
  expect(screen.queryByRole('textbox', { name: label })).toBeNull()
  await f.finish()
  const returned = await screen.findByRole('textbox', { name: label }) as HTMLTextAreaElement
  expect(document.activeElement).toBe(returned)
  expect([returned.selectionStart, returned.selectionEnd, returned.selectionDirection]).toEqual([4, 18, 'backward'])
  expect(screen.getByText(failure)).toBeTruthy()
  const status = document.getElementById('report-status')!
  expect(status.getAttribute('role')).toBe('status')
  expect(status.getAttribute('aria-live')).toBe('polite')
  fireEvent.change(returned, { target: { value: 'An updated fictional access report.' } })
  expect(f.owner.getSnapshot().submission?.getSnapshot().phase).toBe('editing')
  fireEvent.submit(returned.closest('form')!)
  await screen.findByText(failure)
  expect(document.activeElement).toBe(status)
})

it('StrictMode does not refocus an old failure after the chosen temporary control disappears', async () => {
  const f = await fixture()
  f.check()
  const chosen = screen.getByLabelText('Member handle')
  chosen.focus()
  await f.finish()
  const returned = await screen.findByRole('textbox', { name: label }) as HTMLTextAreaElement
  expect(chosen.isConnected).toBe(false)
  expect(returned.value).toBe('The fictional access ramp needs repair.')
  expect(screen.getByText(failure)).toBeTruthy()
  expect(document.activeElement).toBe(document.body)
})
