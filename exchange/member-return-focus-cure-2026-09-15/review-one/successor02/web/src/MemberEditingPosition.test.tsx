import { act, cleanup, fireEvent, render, screen } from '@testing-library/react'
import { afterEach, expect, it, vi } from 'vitest'
import { MemberReport } from './MemberReport'
import { createMemberReporting } from './memberReporting'

const tenant = '10000000-0000-4000-8000-000000000001'
const member = { tenant_id: tenant, member_id: '20000000-0000-4000-8000-000000000001',
  session_id: '30000000-0000-4000-8000-000000000001', display_name: 'Fictional Member' }
const owners: ReturnType<typeof createMemberReporting>[] = []
const label = 'What is happening, and where?'
const response = (value: typeof member) => new Response(JSON.stringify({ tenant_id: tenant, member: value }))

afterEach(() => { cleanup(); owners.splice(0).forEach((owner) => owner.dispose()); vi.restoreAllMocks() })

async function editing() {
  let resolve!: (value: Response) => void
  const fetcher = vi.fn<typeof fetch>().mockResolvedValueOnce(response(member))
    .mockImplementationOnce(() => new Promise((done) => { resolve = done }))
  const owner = createMemberReporting(fetcher)
  owners.push(owner)
  render(<><MemberReport owner={owner} /><button type="button">Other action</button></>)
  const input = await screen.findByRole('textbox', { name: label }) as HTMLTextAreaElement
  fireEvent.change(input, { target: { value: 'The fictional access ramp has a broken rail.' } })
  input.focus()
  input.setSelectionRange(14, 25, 'backward')
  return { owner, input, finish: async (value = member) => { await act(async () => { resolve(response(value)) }) } }
}

it('restores the same editing range after a hidden tab returns and verifies its scope', async () => {
  let visible: DocumentVisibilityState = 'visible'
  vi.spyOn(document, 'visibilityState', 'get').mockImplementation(() => visible)
  const f = await editing()
  visible = 'hidden'
  fireEvent(document, new Event('visibilitychange'))
  expect(screen.queryByRole('textbox', { name: label })).toBeNull()
  visible = 'visible'
  fireEvent(document, new Event('visibilitychange'))
  await f.finish()
  const returned = await screen.findByRole('textbox', { name: label }) as HTMLTextAreaElement
  expect(document.activeElement).toBe(returned)
  expect([returned.selectionStart, returned.selectionEnd, returned.selectionDirection]).toEqual([14, 25, 'backward'])
})

it('does not take focus from a control chosen while session verification is pending', async () => {
  const f = await editing()
  fireEvent(window, new Event('focus'))
  const other = screen.getByRole('button', { name: 'Other action' })
  other.focus()
  await f.finish()
  await screen.findByRole('textbox', { name: label })
  expect(document.activeElement).toBe(other)
})

it('does not restore an old editing position into a new session of the same member', async () => {
  const f = await editing()
  const previous = f.owner.getSnapshot().submission
  fireEvent(window, new Event('focus'))
  await f.finish({ ...member, session_id: '30000000-0000-4000-8000-000000000002' })
  const returned = await screen.findByRole('textbox', { name: label }) as HTMLTextAreaElement
  expect(f.owner.getSnapshot().submission).not.toBe(previous)
  expect(returned.value).toBe('')
  expect(document.activeElement).not.toBe(returned)
  expect(document.activeElement).not.toBe(f.input)
})
