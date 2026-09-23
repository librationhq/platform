import { afterEach, expect, it, vi } from 'vitest'
import { act, cleanup, fireEvent, render, screen } from '@testing-library/react'
import { ReportPage } from './ReportPage'
import { createReportSubmission } from './reportSubmission'

afterEach(() => { cleanup(); vi.restoreAllMocks() })
const requestId = '00000000-0000-4000-8000-000000000701'
const receiptId = '00000000-0000-4000-8000-000000000702'
const valid = (changes: Record<string, unknown> = {}) => ({
  request_id: requestId, receipt_id: receiptId,
  receipt_generation: 'r3-intake-receipt/v1', admission_state: 'pending',
  disposition: 'queued', card_id: null, report_id: null,
  emergency_redirect: false, ...changes,
})
const response = (data: unknown) => new Response(JSON.stringify(data), {
  status: 200, headers: { 'Content-Type': 'application/json' },
})
function enter(text = 'Fictional entry ramp obstruction.') {
  fireEvent.change(screen.getByLabelText('What is happening, and where?'), { target: { value: text } })
}

it('refuses a JSON array in admission_state rather than publishing a saved receipt', async () => {
  const transport = vi.fn<typeof fetch>().mockResolvedValue(response(valid({ admission_state: ['pending'] })))
  const owner = createReportSubmission(transport, () => requestId)
  render(<ReportPage submission={owner} />)
  enter()
  fireEvent.click(screen.getByRole('button', { name: 'Send report' }))
  await act(async () => { await Promise.resolve(); await Promise.resolve() })
  expect(owner.getSnapshot().phase).toBe('uncertain')
  expect(owner.getSnapshot().receipt).toBeNull()
  expect(screen.queryByText('Received.')).toBeNull()
})

it('moves focus to the new report input when the received-result button disappears', async () => {
  const owner = createReportSubmission(vi.fn<typeof fetch>().mockResolvedValue(response(valid())), () => requestId)
  render(<ReportPage submission={owner} />)
  enter()
  fireEvent.click(screen.getByRole('button', { name: 'Send report' }))
  const restart = await screen.findByRole('button', { name: 'Start another report' })
  restart.focus()
  expect(document.activeElement).toBe(restart)
  fireEvent.click(restart)
  expect(owner.getSnapshot().phase).toBe('editing')
  expect(document.activeElement).toBe(screen.getByLabelText('What is happening, and where?'))
})

it('moves focus to the new input after explicit separate-report intent under uncertainty', async () => {
  const owner = createReportSubmission(vi.fn<typeof fetch>().mockRejectedValue(new Error('Fictional lost response')), () => requestId)
  render(<ReportPage submission={owner} />)
  enter()
  fireEvent.click(screen.getByRole('button', { name: 'Send report' }))
  const restart = await screen.findByRole('button', { name: 'Start a separate report' })
  restart.focus()
  fireEvent.click(restart)
  expect(owner.getSnapshot().earlierUnconfirmed).toBe(true)
  expect(document.activeElement).toBe(screen.getByLabelText('What is happening, and where?'))
})

it('retains usable status focus while a retry is pending instead of dropping its removed control to BODY', async () => {
  let finish!: (result: Response) => void
  const transport = vi.fn<typeof fetch>().mockRejectedValueOnce(new Error('Fictional lost response'))
    .mockImplementationOnce(() => new Promise((resolve) => { finish = resolve }))
  const owner = createReportSubmission(transport, () => requestId)
  render(<ReportPage submission={owner} />)
  enter()
  fireEvent.click(screen.getByRole('button', { name: 'Send report' }))
  const retry = await screen.findByRole('button', { name: 'Try again' })
  retry.focus()
  fireEvent.click(retry)
  const active = document.activeElement
  // Settle before asserting so no deliberately pending test transport remains.
  await act(async () => { finish(response(valid())); await Promise.resolve() })
  expect(active).toBe(screen.getByRole('status'))
  expect(transport).toHaveBeenCalledTimes(2)
})

it('suppresses same-tick retries and keeps emergency guidance without inventing contact calls', async () => {
  let finish!: (result: Response) => void
  const transport = vi.fn<typeof fetch>().mockRejectedValueOnce(new Error('Fictional lost response'))
    .mockImplementationOnce(() => new Promise((resolve) => { finish = resolve }))
  const owner = createReportSubmission(transport, () => requestId)
  render(<ReportPage submission={owner} />)
  fireEvent.click(screen.getByRole('checkbox', { name: 'I am asking for emergency help with this report.' }))
  fireEvent.click(screen.getByRole('button', { name: 'Send report' }))
  await screen.findByRole('button', { name: 'Try again' })
  const firstBody = transport.mock.calls[0][1]?.body
  act(() => { void owner.send(); void owner.send(); owner.startAnother(); owner.edit('Different', false) })
  expect(transport).toHaveBeenCalledTimes(2)
  expect(transport.mock.calls[1][1]?.body).toBe(firstBody)
  expect(owner.getSnapshot().affirmative).toBe(true)
  expect(screen.getByRole('heading', { name: 'If someone may be in danger, call 911 now' })).toBeTruthy()
  await act(async () => { finish(response(valid({ emergency_redirect: true }))); await Promise.resolve() })
  expect(owner.getSnapshot().phase).toBe('received')
  expect(transport.mock.calls.map(([url]) => url)).toEqual(['/api/reports', '/api/reports'])
})
