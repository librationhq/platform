import { act, cleanup, fireEvent, render, screen } from '@testing-library/react'
import { afterEach, expect, it, vi } from 'vitest'
import { MemberReport } from './MemberReport'
import { createMemberReporting } from './memberReporting'

const tenant = '10000000-0000-4000-8000-000000000001'
const member = { tenant_id: tenant, member_id: '20000000-0000-4000-8000-000000000001',
  session_id: '30000000-0000-4000-8000-000000000001', display_name: 'Fictional Member' }
const label = 'What is happening, and where?'
const owners: ReturnType<typeof createMemberReporting>[] = []
const response = (value: unknown) => new Response(JSON.stringify(value))
afterEach(() => { cleanup(); owners.splice(0).forEach((owner) => owner.dispose()); vi.restoreAllMocks() })

async function fixture() {
  let finishContext!: (value: Response) => void
  let finishReport!: (value: Response) => void
  let calls = 0
  const transport = vi.fn<typeof fetch>((url) => {
    if (url === '/api/member/session/context') {
      if (++calls === 1) return Promise.resolve(response({ tenant_id: tenant, member }))
      return new Promise((resolve) => { finishContext = resolve })
    }
    if (url === '/api/reports') return new Promise((resolve) => { finishReport = resolve })
    throw new Error('Unexpected fictional request')
  })
  const owner = createMemberReporting(transport)
  owners.push(owner)
  render(<MemberReport owner={owner} />)
  const input = await screen.findByRole('textbox', { name: label }) as HTMLTextAreaElement
  fireEvent.change(input, { target: { value: 'A fictional campus ramp needs repair.' } })
  return { owner, input, transport,
    context: async () => { await act(async () => { finishContext(response({ tenant_id: tenant, member })) }) },
    receipt: async () => { await act(async () => { finishReport(response({
      receipt_id: '40000000-0000-4000-8000-000000000001', receipt_generation: 'r3-intake-receipt/v1',
      disposition: 'queued', admission_state: 'pending', card_id: null, report_id: null,
      emergency_redirect: false,
    })) }) },
  }
}

it('preserves a selected edit after preparation failure when the same session returns', async () => {
  const f = await fixture()
  vi.spyOn(crypto, 'randomUUID').mockImplementationOnce(() => { throw new Error('Fictional ID preparation failure') })
  fireEvent.submit(f.input.closest('form')!)
  await screen.findByText('The report could not be prepared. No request was sent. Try again.')
  expect(f.owner.getSnapshot().submission?.getSnapshot().phase).toBe('preparation_failed')
  expect(f.input.readOnly).toBe(false)
  f.input.focus()
  f.input.setSelectionRange(4, 17, 'backward')
  expect(document.activeElement).toBe(f.input)
  fireEvent(window, new Event('focus'))
  expect(screen.queryByRole('textbox', { name: label })).toBeNull()
  await f.context()
  const returned = await screen.findByRole('textbox', { name: label }) as HTMLTextAreaElement
  console.log('REVIEW_FOCUS preparation-failed ' + JSON.stringify({
    activeTag: document.activeElement?.tagName, activeId: document.activeElement?.id,
    activeIsTextarea: document.activeElement === returned, readOnly: returned.readOnly,
    phase: f.owner.getSnapshot().submission?.getSnapshot().phase,
    selection: [returned.selectionStart, returned.selectionEnd, returned.selectionDirection], text: returned.value,
  }))
  expect(returned.value).toBe('A fictional campus ramp needs repair.')
  expect.soft(document.activeElement === returned, 'An editable report should recover its chosen control').toBe(true)
  expect.soft([returned.selectionStart, returned.selectionEnd, returned.selectionDirection])
    .toEqual([4, 17, 'backward'])
})

it('does not restore editing focus after a chosen temporary session control disappears', async () => {
  const f = await fixture()
  f.input.focus()
  f.input.setSelectionRange(4, 17, 'backward')
  fireEvent(window, new Event('focus'))
  fireEvent.click(screen.getByText('Sign in', { selector: 'summary' }))
  const temporary = screen.getByLabelText('Member handle')
  temporary.focus()
  expect(document.activeElement).toBe(temporary)
  await f.context()
  const returned = await screen.findByRole('textbox', { name: label })
  expect(temporary.isConnected).toBe(false)
  expect(document.activeElement).toBe(document.body)
  expect(document.activeElement).not.toBe(returned)
})

it('returns to the received status rather than restoring a textarea after an in-flight receipt arrives', async () => {
  const f = await fixture()
  f.input.focus()
  fireEvent.submit(f.input.closest('form')!)
  await screen.findByText('Waiting for confirmation. Receipt has not been confirmed on this page.')
  fireEvent(window, new Event('focus'))
  expect(screen.queryByRole('textbox', { name: label })).toBeNull()
  await f.receipt()
  expect(f.owner.getSnapshot().status).toBe('checking')
  expect(screen.queryByText('Received.')).toBeNull()
  await f.context()
  await screen.findByText('Received.')
  expect(screen.queryByRole('textbox', { name: label })).toBeNull()
  expect(document.activeElement?.id).toBe('report-status')
  expect(f.owner.getSnapshot().submission?.getSnapshot().phase).toBe('received')
})
