import { afterEach, expect, it, vi } from 'vitest'
import { act, cleanup, fireEvent, render, screen } from '@testing-library/react'
import { ReportPage } from './src/ReportPage'
import { createReportSubmission } from './src/reportSubmission'

afterEach(() => { cleanup(); vi.restoreAllMocks(); vi.useRealTimers() })
const requestId = '00000000-0000-4000-8000-000000000701'
const receiptId = '00000000-0000-4000-8000-000000000702'
const oldReceiptId = '00000000-0000-4000-8000-000000000703'
function accepted(id = receiptId) {
  return new Response(JSON.stringify({ receipt_id: id, request_id: requestId,
    receipt_generation: 'r3-intake-receipt/v1', admission_state: 'pending',
    disposition: 'queued', report_id: null, card_id: null, emergency_redirect: true }),
    { headers: { 'Content-Type': 'application/json' } })
}

it('keeps one normalized blank body across an unmounted timeout, retry and late old response', async () => {
  vi.useFakeTimers()
  const schedules = vi.spyOn(globalThis, 'setTimeout')
  const clears = vi.spyOn(globalThis, 'clearTimeout')
  let finishOld!: (response: Response) => void
  const transport = vi.fn<typeof fetch>()
    .mockImplementationOnce(() => new Promise(resolve => { finishOld = resolve }))
    .mockResolvedValueOnce(accepted())
  const ids = vi.fn(() => requestId)
  const submission = createReportSubmission(transport, ids)
  const first = render(<ReportPage submission={submission} />)
  fireEvent.change(screen.getByLabelText('What is happening, and where?'), { target: { value: ' \n\t ' } })
  fireEvent.click(screen.getByRole('checkbox'))
  fireEvent.click(screen.getByRole('button', { name: 'Send report' }))
  const frozen = submission.getSnapshot().request
  expect(Object.isFrozen(frozen)).toBe(true)
  expect(frozen?.content_text).toBe('')
  expect(submission.getSnapshot().text).toBe(' \n\t ')
  const firstBody = transport.mock.calls[0][1]?.body
  first.unmount()
  await act(async () => { await vi.advanceTimersByTimeAsync(30000) })
  render(<ReportPage submission={submission} />)
  expect(submission.getSnapshot().phase).toBe('uncertain')
  expect(submission.getSnapshot().request).toBe(frozen)
  await act(async () => { fireEvent.click(screen.getByRole('button', { name: 'Try again' })) })
  expect(transport.mock.calls[1][1]?.body).toBe(firstBody)
  expect(ids).toHaveBeenCalledTimes(1)
  expect(screen.getByText(receiptId)).toBeTruthy()
  await act(async () => { finishOld(accepted(oldReceiptId)); await Promise.resolve() })
  expect(submission.getSnapshot().receipt?.receipt_id).toBe(receiptId)
  expect(transport).toHaveBeenCalledTimes(2)
  const ownTimers = schedules.mock.calls.flatMap((args, index) =>
    args[1] === 30000 ? [schedules.mock.results[index].value] : [])
  const ownCleared = ownTimers.map(id => clears.mock.calls.some(args => args[0] === id))
  console.info('Independent timer attribution', JSON.stringify({
    globalRemaining: vi.getTimerCount(), scheduledDelays: schedules.mock.calls.map(args => args[1]),
    ownTimeouts: ownTimers.length, ownCleared,
  }))
  expect(ownTimers).toHaveLength(2)
  expect(ownCleared).toEqual([true, true])
})

it('normalizes only successful first preparation and preserves all visible request bytes through retry', async () => {
  const ids = vi.fn().mockReturnValueOnce('invalid').mockReturnValueOnce(requestId)
  const transport = vi.fn<typeof fetch>().mockRejectedValueOnce(new Error('Fictional lost response'))
    .mockResolvedValueOnce(accepted())
  const submission = createReportSubmission(transport, ids)
  submission.edit(' \t ', true)
  await submission.send()
  expect(submission.getSnapshot().phase).toBe('preparation_failed')
  expect(submission.getSnapshot().request).toBeNull()
  expect(transport).not.toHaveBeenCalled()
  const visible = '\t\u00a0 Fictional corridor needs repair.\n  '
  submission.edit(visible, true)
  await submission.send()
  expect(submission.getSnapshot().phase).toBe('uncertain')
  expect(JSON.parse(String(transport.mock.calls[0][1]?.body)).content_text).toBe(visible)
  submission.edit(' ', false)
  await submission.send()
  expect(transport.mock.calls[1][1]?.body).toBe(transport.mock.calls[0][1]?.body)
  expect(ids).toHaveBeenCalledTimes(2)
  expect(submission.getSnapshot().phase).toBe('received')
})

it('does not turn nonaffirmative blank or oversize input into a request', async () => {
  const transport = vi.fn<typeof fetch>().mockResolvedValue(accepted())
  const ids = vi.fn(() => requestId)
  const submission = createReportSubmission(transport, ids)
  submission.edit(' \n\t ', false)
  await submission.send()
  submission.edit(' '.repeat(20001), true)
  await submission.send()
  expect(transport).not.toHaveBeenCalled()
  expect(ids).not.toHaveBeenCalled()
  submission.edit('', true)
  await submission.send()
  expect(transport).toHaveBeenCalledTimes(1)
  const body = JSON.parse(String(transport.mock.calls[0][1]?.body))
  expect(body.content_text).toBe('')
  expect(body.affirmative_emergency_request).toBe(true)
})
