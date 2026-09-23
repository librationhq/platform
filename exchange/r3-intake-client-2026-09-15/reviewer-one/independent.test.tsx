import { afterEach, expect, it, vi } from 'vitest'
import { act, cleanup, fireEvent, render, screen } from '@testing-library/react'
import { ReportPage } from './src/ReportPage'
import { createReportSubmission } from './src/reportSubmission'

afterEach(() => { cleanup(); vi.restoreAllMocks() })
const requestId = '00000000-0000-4000-8000-000000004301'
const receiptId = '00000000-0000-4000-8000-000000004302'
const payload = (changes: Record<string, unknown> = {}) => ({
  receipt_id: receiptId, receipt_generation: 'r3-intake-receipt/v1',
  request_id: requestId, disposition: 'queued', admission_state: 'pending',
  card_id: null, report_id: null, emergency_redirect: false, ...changes,
})
const json = (value: unknown) => new Response(JSON.stringify(value), {
  headers: { 'Content-Type': 'application/json' },
})

it('refuses array-valued admission state instead of confirming and discarding retry input', async () => {
  // A real JSON-compatible malformed shape: no exotic object or transport trick.
  const transport = vi.fn<typeof fetch>().mockResolvedValue(json(payload({ admission_state: ['pending'] })))
  const submission = createReportSubmission(transport, () => requestId)
  render(<ReportPage submission={submission} />)
  fireEvent.change(screen.getByLabelText('What is happening, and where?'), {
    target: { value: 'Fictional blocked accessible entrance at example.edu.' },
  })
  await act(async () => { await submission.send() })
  expect.soft(submission.getSnapshot().phase).toBe('uncertain')
  expect.soft(submission.getSnapshot().request?.request_id).toBe(requestId)
  expect.soft(submission.getSnapshot().text).toBe('Fictional blocked accessible entrance at example.edu.')
  expect.soft(submission.getSnapshot().receipt).toBeNull()
  expect.soft(screen.queryByText('Received.')).toBeNull()
})

it('keeps ownership while headers arrived but the response body is unresolved across remount', async () => {
  let finish!: (value: unknown) => void
  const response = { ok: true, json: () => new Promise((resolve) => { finish = resolve }) } as Response
  const transport = vi.fn<typeof fetch>().mockResolvedValue(response)
  const ids = vi.fn(() => requestId)
  const submission = createReportSubmission(transport, ids)
  const first = render(<ReportPage submission={submission} />)
  submission.edit('Fictional delayed response body.', false)
  let sending!: Promise<void>
  await act(async () => { sending = submission.send(); await Promise.resolve() })
  first.unmount()
  submission.edit('Replacement must not take ownership.', true)
  submission.startAnother()
  await submission.send()
  expect(submission.getSnapshot().phase).toBe('sending')
  expect(submission.getSnapshot().text).toBe('Fictional delayed response body.')
  render(<ReportPage submission={submission} />)
  expect(transport).toHaveBeenCalledTimes(1)
  await act(async () => { finish(payload()); await sending })
  expect(screen.getByText(receiptId)).toBeTruthy()
  expect(ids).toHaveBeenCalledTimes(1)
  expect(submission.getSnapshot().request).toBeNull()
})

it('preserves affirmative guidance when a valid acceptance has emergency_redirect false', async () => {
  const transport = vi.fn<typeof fetch>().mockResolvedValue(json(payload()))
  const submission = createReportSubmission(transport, () => requestId)
  render(<ReportPage submission={submission} />)
  fireEvent.click(screen.getByRole('checkbox'))
  await act(async () => { await submission.send() })
  expect(screen.getByRole('heading', { name: 'If someone may be in danger, call 911 now' })).toBeTruthy()
  expect(screen.getByText(receiptId)).toBeTruthy()
  expect(submission.getSnapshot().text).toBe('')
  expect(submission.getSnapshot().request).toBeNull()
  expect(transport.mock.calls.map(([url]) => url)).toEqual(['/api/reports'])
})

it('enforces the narrative bound even for an affirmative request through the owner API', async () => {
  const transport = vi.fn<typeof fetch>().mockResolvedValue(json(payload()))
  const ids = vi.fn(() => requestId)
  const submission = createReportSubmission(transport, ids)
  submission.edit('x'.repeat(20001), true)
  await submission.send()
  expect(transport).not.toHaveBeenCalled()
  expect(ids).not.toHaveBeenCalled()
  submission.edit('x'.repeat(20000), true)
  await submission.send()
  expect(submission.getSnapshot().phase).toBe('received')
  expect(transport).toHaveBeenCalledTimes(1)
})
