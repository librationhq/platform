import { afterEach, expect, it, vi } from 'vitest'
import { act, cleanup, fireEvent, render, screen } from '@testing-library/react'
import { ReportPage } from './src/ReportPage'
import { createReportSubmission } from './src/reportSubmission'

afterEach(() => { cleanup(); vi.restoreAllMocks() })
const requestId = '00000000-0000-4000-8000-000000004311'
const receiptId = '00000000-0000-4000-8000-000000004312'
const receipt = (changes: Record<string, unknown> = {}) => ({
  receipt_id: receiptId, receipt_generation: 'r3-intake-receipt/v1', request_id: requestId,
  disposition: 'queued', admission_state: 'pending', card_id: null, report_id: null,
  emergency_redirect: false, ...changes,
})
const json = (body: unknown) => new Response(JSON.stringify(body), {
  headers: { 'Content-Type': 'application/json' },
})

it('retains exact identity through a transport failure and malformed retry without stealing outside focus', async () => {
  let finish!: (value: Response) => void
  const transport = vi.fn<typeof fetch>()
    .mockRejectedValueOnce(new Error('Fictional uncertain transport'))
    .mockImplementationOnce(() => new Promise((resolve) => { finish = resolve }))
    .mockResolvedValueOnce(json(receipt()))
  const ids = vi.fn(() => requestId)
  const submission = createReportSubmission(transport, ids)
  render(<><button>External campus navigation</button><ReportPage submission={submission} /></>)
  await act(async () => { submission.edit('Fictional retry at example.edu.', false); await submission.send() })
  const frozen = submission.getSnapshot().request
  const firstRetry = screen.getByRole('button', { name: 'Try again' })
  firstRetry.focus()
  fireEvent.click(firstRetry)
  expect(document.activeElement).toBe(screen.getByRole('status'))
  await submission.send() // A second call while unresolved does not duplicate.
  const navigation = screen.getByRole('button', { name: 'External campus navigation' })
  navigation.focus()
  await act(async () => { finish(json(receipt({ admission_state: null }))); await Promise.resolve() })
  expect(submission.getSnapshot().phase).toBe('uncertain')
  expect(submission.getSnapshot().request).toBe(frozen)
  expect(submission.getSnapshot().text).toBe('Fictional retry at example.edu.')
  expect(document.activeElement).toBe(navigation)
  const nextRetry = screen.getByRole('button', { name: 'Try again' })
  nextRetry.focus()
  await act(async () => { fireEvent.click(nextRetry); await Promise.resolve() })
  expect(screen.getByText(receiptId)).toBeTruthy()
  expect(document.activeElement).toBe(screen.getByRole('status'))
  expect(ids).toHaveBeenCalledTimes(1)
  expect(transport).toHaveBeenCalledTimes(3)
  expect(new Set(transport.mock.calls.map(([, options]) => options?.body)).size).toBe(1)
  expect(submission.getSnapshot().request).toBeNull()
})

it('keeps navigation focus when a receipt arrives while the report page is unmounted', async () => {
  let finish!: (value: Response) => void
  const transport = vi.fn<typeof fetch>().mockImplementation(() => new Promise((resolve) => { finish = resolve }))
  const submission = createReportSubmission(transport, () => requestId)
  const view = (show: boolean) => <><button>Retained navigation</button>{show && <ReportPage submission={submission} />}</>
  const rendered = render(view(true))
  expect(document.activeElement).toBe(document.body) // Editing did not autofocus.
  let sending!: Promise<void>
  await act(async () => { submission.edit('Fictional report before navigation.', false); sending = submission.send(); await Promise.resolve() })
  rendered.rerender(view(false))
  const navigation = screen.getByRole('button', { name: 'Retained navigation' })
  navigation.focus()
  await act(async () => { finish(json(receipt())); await sending })
  rendered.rerender(view(true))
  expect(screen.getByText(receiptId)).toBeTruthy()
  expect(document.activeElement).toBe(navigation)
  expect(transport).toHaveBeenCalledTimes(1)
  const another = screen.getByRole('button', { name: 'Start another report' })
  another.focus()
  fireEvent.click(another)
  expect(document.activeElement).toBe(screen.getByLabelText('What is happening, and where?'))
})

it('moves focus to retained status when acceptance removes the focused read-only narrative', async () => {
  let finish!: (value: Response) => void
  const transport = vi.fn<typeof fetch>().mockImplementation(() => new Promise((resolve) => { finish = resolve }))
  const submission = createReportSubmission(transport, () => requestId)
  render(<ReportPage submission={submission} />)
  let sending!: Promise<void>
  await act(async () => { submission.edit('Fictional report text being reviewed.', false); sending = submission.send(); await Promise.resolve() })
  const field = screen.getByLabelText<HTMLTextAreaElement>('What is happening, and where?')
  expect(field.readOnly).toBe(true)
  field.focus()
  await act(async () => { finish(json(receipt())); await sending })
  expect(document.activeElement).toBe(screen.getByRole('status'))
  expect(screen.queryByLabelText('What is happening, and where?')).toBeNull()
  expect(screen.getByText(receiptId)).toBeTruthy()
})
