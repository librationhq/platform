import { afterEach, expect, it, vi } from 'vitest'
import { act, cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react'
import { ReportPage } from './ReportPage'
import { createReportSubmission } from './reportSubmission'

afterEach(() => { cleanup(); vi.restoreAllMocks(); vi.useRealTimers() })
const firstId = '00000000-0000-4000-8000-000000000101'
const nextId = '00000000-0000-4000-8000-000000000102'
const receiptId = '00000000-0000-4000-8000-000000000201'
const cardId = '00000000-0000-4000-8000-000000000301'
const reportId = '00000000-0000-4000-8000-000000000401'
const json = (body: unknown, status = 200) => new Response(JSON.stringify(body), {
  status, headers: { 'Content-Type': 'application/json' },
})
function receipt(state = 'pending', changes: Record<string, unknown> = {}) {
  return { receipt_id: receiptId, receipt_generation: 'r3-intake-receipt/v1',
    admission_state: state, disposition: state === 'admitted' ? 'admitted' : 'queued',
    card_id: state === 'admitted' ? cardId : null,
    report_id: state === 'admitted' ? reportId : null,
    emergency_redirect: false, ...changes }
}
function enter(text = 'Fictional accessible entrance report.') {
  fireEvent.change(screen.getByLabelText('What is happening, and where?'), { target: { value: text } })
}

it('retains one in-flight request through remount and prevents double submission', async () => {
  let finish!: (response: Response) => void
  const transport = vi.fn<typeof fetch>().mockImplementation(() => new Promise((resolve) => { finish = resolve }))
  const ids = vi.fn(() => firstId)
  const submission = createReportSubmission(transport, ids)
  const initial = render(<ReportPage submission={submission} />)
  enter()
  fireEvent.click(screen.getByRole('button', { name: 'Send report' }))
  void submission.send()
  expect(transport).toHaveBeenCalledTimes(1)
  initial.unmount()
  render(<ReportPage submission={submission} />)
  expect(screen.getByRole<HTMLButtonElement>('button', { name: 'Sending…' }).disabled).toBe(true)
  expect(screen.getByLabelText<HTMLTextAreaElement>('What is happening, and where?').value)
    .toBe('Fictional accessible entrance report.')
  await act(async () => { finish(json(receipt('pending'))); await Promise.resolve() })
  await screen.findByText(receiptId)
  expect(document.activeElement).toBe(screen.getByRole('status'))
  expect(transport).toHaveBeenCalledTimes(1)
  expect(ids).toHaveBeenCalledTimes(1)
  expect(submission.getSnapshot().request).toBeNull()
  expect(submission.getSnapshot().text).toBe('')
})

it('retries the exact immutable body after uncertainty and displays durable acceptance separately', async () => {
  const transport = vi.fn<typeof fetch>()
    .mockRejectedValueOnce(new TypeError('Fictional lost response'))
    .mockResolvedValueOnce(json(receipt('unavailable', { request_id: firstId })))
  const submission = createReportSubmission(transport, () => firstId)
  render(<ReportPage submission={submission} />)
  enter()
  fireEvent.click(screen.getByRole('button', { name: 'Send report' }))
  await screen.findByRole('button', { name: 'Try again' })
  expect(screen.getByRole('status').textContent).toContain('may already have been received')
  expect(screen.getByRole('status').textContent).not.toContain('Not received')
  fireEvent.change(screen.getByLabelText('What is happening, and where?'), { target: { value: 'Different report.' } })
  expect(submission.getSnapshot().text).toBe('Fictional accessible entrance report.')
  fireEvent.click(screen.getByRole('button', { name: 'Try again' }))
  await screen.findByText(receiptId)
  expect(transport.mock.calls[0][1]?.body).toBe(transport.mock.calls[1][1]?.body)
  expect(screen.getByRole('status').textContent).toContain('admission status is unavailable')
  expect(screen.getByRole('status').textContent).toContain('does not confirm that a person has read')
  expect(transport.mock.calls.every(([url]) => url === '/api/reports')).toBe(true)
})

it('requires explicit separate-report intent before issuing another identity after uncertainty', async () => {
  const ids = vi.fn().mockReturnValueOnce(firstId).mockReturnValueOnce(nextId)
  const transport = vi.fn<typeof fetch>().mockRejectedValue(new TypeError('Fictional network failure'))
  const submission = createReportSubmission(transport, ids)
  render(<ReportPage submission={submission} />)
  enter()
  fireEvent.click(screen.getByRole('button', { name: 'Send report' }))
  await screen.findByRole('button', { name: 'Try again' })
  expect(ids).toHaveBeenCalledTimes(1)
  fireEvent.click(screen.getByRole('button', { name: 'Start a separate report' }))
  expect(screen.getByText(/An earlier submission remains unconfirmed/)).toBeTruthy()
  expect(ids).toHaveBeenCalledTimes(1)
  enter('A separate fictional report.')
  fireEvent.click(screen.getByRole('button', { name: 'Send report' }))
  await screen.findByRole('button', { name: 'Try again' })
  expect(transport).toHaveBeenCalledTimes(2)
  expect(JSON.parse(String(transport.mock.calls[0][1]?.body)).request_id).toBe(firstId)
  expect(JSON.parse(String(transport.mock.calls[1][1]?.body)).request_id).toBe(nextId)
})

it('accepts an affirmative-only request without fabricated narrative and keeps help independent of receipt', async () => {
  let finish!: (response: Response) => void
  const transport = vi.fn<typeof fetch>().mockImplementation(() => new Promise((resolve) => { finish = resolve }))
  const submission = createReportSubmission(transport, () => firstId)
  render(<ReportPage submission={submission} />)
  fireEvent.click(screen.getByRole('checkbox'))
  expect(screen.getByRole('heading', { name: 'If someone may be in danger, call 911 now' })).toBeTruthy()
  expect(transport).not.toHaveBeenCalled()
  expect(screen.getByLabelText<HTMLTextAreaElement>('What is happening, and where?').required).toBe(false)
  fireEvent.click(screen.getByRole('button', { name: 'Send report' }))
  expect(JSON.parse(String(transport.mock.calls[0][1]?.body))).toEqual({
    request_id: firstId, reporter_ref: 'member-demo@example.edu', content_text: '',
    affirmative_emergency_request: true,
  })
  expect(screen.getByRole('heading', { name: 'If someone may be in danger, call 911 now' })).toBeTruthy()
  await act(async () => { finish(json(receipt('overflowed', { emergency_redirect: true }))); await Promise.resolve() })
  await screen.findByText(receiptId)
  expect(screen.getByRole('status').textContent).toContain('saved and waiting for admission')
  expect(transport).toHaveBeenCalledTimes(1) // No legacy render/contact callback.
})

it('does not infer acceptance from malformed, mismatched or legacy success responses', async () => {
  const bad = [
    {}, receipt('pending', { receipt_id: 'not-an-id' }),
    receipt('pending', { request_id: nextId }),
    receipt('pending', { receipt_generation: 'legacy' }),
    receipt('admitted', { card_id: null }),
    receipt('pending', { card_id: cardId }),
    receipt('pending', { emergency_redirect: 'true' }),
  ]
  for (const response of bad) {
    const transport = vi.fn<typeof fetch>().mockResolvedValue(json(response))
    const submission = createReportSubmission(transport, () => firstId)
    submission.edit('Fictional receipt validation report.', false)
    await submission.send()
    expect(submission.getSnapshot().phase).toBe('uncertain')
    expect(submission.getSnapshot().receipt).toBeNull()
    expect(submission.getSnapshot().request?.request_id).toBe(firstId)
  }
})

it('keeps server failure details out of the reporter surface and retains retry identity', async () => {
  const transport = vi.fn<typeof fetch>().mockResolvedValue(json({ detail: 'FICTIONAL_INTERNAL_ERROR' }, 500))
  const submission = createReportSubmission(transport, () => firstId)
  render(<ReportPage submission={submission} />)
  enter()
  fireEvent.click(screen.getByRole('button', { name: 'Send report' }))
  await screen.findByRole('button', { name: 'Try again' })
  expect(document.body.textContent).not.toContain('FICTIONAL_INTERNAL_ERROR')
  expect(submission.getSnapshot().request?.request_id).toBe(firstId)
})

it('has no browser persistence and makes the reload limit explicit', async () => {
  const local = vi.spyOn(Storage.prototype, 'setItem')
  const transport = vi.fn<typeof fetch>().mockRejectedValue(new TypeError('Fictional lost response'))
  const submission = createReportSubmission(transport, () => firstId)
  render(<ReportPage submission={submission} />)
  enter()
  fireEvent.click(screen.getByRole('button', { name: 'Send report' }))
  await screen.findByRole('button', { name: 'Try again' })
  expect(screen.getByText(/Reloading or closing it loses/)).toBeTruthy()
  expect(local).not.toHaveBeenCalled()
  const cold = createReportSubmission(transport, () => nextId)
  expect(cold.getSnapshot().text).toBe('')
  expect(cold.getSnapshot().request).toBeNull()
})

it('separates a local preparation failure from an attempted submission', async () => {
  const transport = vi.fn<typeof fetch>()
  const ids = vi.fn().mockImplementationOnce(() => { throw new Error('Fictional unavailable crypto') })
    .mockReturnValueOnce(firstId)
  transport.mockResolvedValue(json(receipt('admitted')))
  const submission = createReportSubmission(transport, ids)
  render(<ReportPage submission={submission} />)
  enter()
  fireEvent.click(screen.getByRole('button', { name: 'Send report' }))
  await screen.findByText(/No request was sent/)
  expect(transport).not.toHaveBeenCalled()
  fireEvent.click(screen.getByRole('button', { name: 'Send report' }))
  await screen.findByText(receiptId)
  expect(screen.getByRole('status').textContent).toContain('admitted for processing')
  expect(screen.getByRole('status').textContent).not.toContain('named person owns')
})

it('refuses an empty ordinary submission and allows a distinct new report after a receipt', async () => {
  const transport = vi.fn<typeof fetch>().mockResolvedValue(json(receipt()))
  const ids = vi.fn().mockReturnValueOnce(firstId).mockReturnValueOnce(nextId)
  const submission = createReportSubmission(transport, ids)
  render(<ReportPage submission={submission} />)
  expect(screen.getByRole<HTMLButtonElement>('button', { name: 'Send report' }).disabled).toBe(true)
  await submission.send()
  expect(transport).not.toHaveBeenCalled()
  enter()
  fireEvent.click(screen.getByRole('button', { name: 'Send report' }))
  await screen.findByText(receiptId)
  fireEvent.click(screen.getByRole('button', { name: 'Start another report' }))
  enter('The next fictional report.')
  fireEvent.click(screen.getByRole('button', { name: 'Send report' }))
  await waitFor(() => expect(transport).toHaveBeenCalledTimes(2))
  expect(JSON.parse(String(transport.mock.calls[1][1]?.body)).request_id).toBe(nextId)
  expect(screen.queryByText(/earlier submission remains unconfirmed/)).toBeNull()
})

it('requires a primitive admission-state string before releasing retry information', async () => {
  for (const value of [['pending'], ['admitted'], [['unavailable']]]) {
    const transport = vi.fn<typeof fetch>().mockResolvedValue(json(receipt('pending', { admission_state: value })))
    const submission = createReportSubmission(transport, () => firstId)
    submission.edit('Fictional malformed-state receipt.', false)
    await submission.send()
    expect(submission.getSnapshot().phase).toBe('uncertain')
    expect(submission.getSnapshot().request?.request_id).toBe(firstId)
    expect(submission.getSnapshot().text).toBe('Fictional malformed-state receipt.')
    expect(submission.getSnapshot().receipt).toBeNull()
  }
})

it('moves focus to the new report field after a received report is left deliberately', async () => {
  const submission = createReportSubmission(vi.fn<typeof fetch>().mockResolvedValue(json(receipt())), () => firstId)
  submission.edit('Fictional completed receipt.', false)
  await submission.send()
  render(<ReportPage submission={submission} />)
  const button = screen.getByRole('button', { name: 'Start another report' })
  button.focus()
  fireEvent.click(button)
  expect(document.activeElement).toBe(screen.getByLabelText('What is happening, and where?'))
})

it('moves focus to the new report field after uncertainty is explicitly left behind', async () => {
  const submission = createReportSubmission(vi.fn<typeof fetch>().mockRejectedValue(new Error('Fictional lost response')), () => firstId)
  submission.edit('Fictional uncertain receipt.', false)
  await submission.send()
  render(<ReportPage submission={submission} />)
  const button = screen.getByRole('button', { name: 'Start a separate report' })
  button.focus()
  fireEvent.click(button)
  expect(document.activeElement).toBe(screen.getByLabelText('What is happening, and where?'))
  expect(screen.getByText(/An earlier submission remains unconfirmed/)).toBeTruthy()
})

it('keeps focus on the status while a focused retry is pending', async () => {
  let finish!: (response: Response) => void
  const transport = vi.fn<typeof fetch>().mockRejectedValueOnce(new Error('Fictional lost response'))
    .mockImplementationOnce(() => new Promise((resolve) => { finish = resolve }))
  const submission = createReportSubmission(transport, () => firstId)
  submission.edit('Fictional retry focus.', false)
  await submission.send()
  render(<ReportPage submission={submission} />)
  const button = screen.getByRole('button', { name: 'Try again' })
  button.focus()
  fireEvent.click(button)
  try {
    expect(document.activeElement).toBe(screen.getByRole('status'))
    expect(screen.getByRole('status').textContent).toContain('Waiting for confirmation')
  } finally {
    await act(async () => { finish(json(receipt())); await Promise.resolve() })
  }
})

it('does not steal focus from another control when a pending receipt completes', async () => {
  let finish!: (response: Response) => void
  const transport = vi.fn<typeof fetch>().mockImplementation(() => new Promise((resolve) => { finish = resolve }))
  const submission = createReportSubmission(transport, () => firstId)
  render(<><button>Unrelated navigation</button><ReportPage submission={submission} /></>)
  enter()
  fireEvent.click(screen.getByRole('button', { name: 'Send report' }))
  const navigation = screen.getByRole('button', { name: 'Unrelated navigation' })
  navigation.focus()
  await act(async () => { finish(json(receipt())); await Promise.resolve() })
  await screen.findByText(receiptId)
  expect(document.activeElement).toBe(navigation)
})

it('bounds a missing response without losing the request and ignores a late older attempt', async () => {
  vi.useFakeTimers()
  const finishes: ((response: Response) => void)[] = []
  const transport = vi.fn<typeof fetch>().mockImplementation(() => new Promise((resolve) => { finishes.push(resolve) }))
  const ids = vi.fn(() => firstId)
  const submission = createReportSubmission(transport, ids)
  submission.edit('Fictional stalled response.', false)
  const first = submission.send()
  expect(submission.getSnapshot().phase).toBe('sending')
  await vi.advanceTimersByTimeAsync(30000)
  expect(submission.getSnapshot().phase).toBe('uncertain')
  await first
  expect(submission.getSnapshot().request?.request_id).toBe(firstId)
  expect(submission.getSnapshot().text).toBe('Fictional stalled response.')
  expect(transport.mock.calls[0][1]?.signal?.aborted).toBe(true)
  const retry = submission.send()
  expect(transport.mock.calls[1][1]?.body).toBe(transport.mock.calls[0][1]?.body)
  expect(transport.mock.calls[1][1]?.signal?.aborted).toBe(false)
  finishes[0](json(receipt('admitted')))
  await Promise.resolve()
  await Promise.resolve()
  expect(submission.getSnapshot().phase).toBe('sending')
  expect(submission.getSnapshot().receipt).toBeNull()
  finishes[1](json(receipt('pending')))
  await retry
  expect(submission.getSnapshot().receipt?.admission_state).toBe('pending')
  expect(ids).toHaveBeenCalledTimes(1)
  expect(vi.getTimerCount()).toBe(0)
})

it('bounds stalled response parsing and clears the timer after successful receipt', async () => {
  vi.useFakeTimers()
  let finishBody!: (value: unknown) => void
  const stalled = { ok: true, json: () => new Promise((resolve) => { finishBody = resolve }) } as Response
  const transport = vi.fn<typeof fetch>().mockResolvedValueOnce(stalled)
    .mockResolvedValueOnce(json(receipt('overflowed')))
  const submission = createReportSubmission(transport, () => firstId)
  submission.edit('Fictional stalled receipt body.', false)
  const first = submission.send()
  await Promise.resolve()
  await vi.advanceTimersByTimeAsync(30000)
  expect(submission.getSnapshot().phase).toBe('uncertain')
  await first
  expect(submission.getSnapshot().request?.request_id).toBe(firstId)
  await submission.send()
  expect(submission.getSnapshot().receipt?.admission_state).toBe('overflowed')
  expect(vi.getTimerCount()).toBe(0)
  finishBody(receipt('admitted'))
  await Promise.resolve()
  await Promise.resolve()
  expect(submission.getSnapshot().receipt?.admission_state).toBe('overflowed')
  await vi.advanceTimersByTimeAsync(60000)
  expect(submission.getSnapshot().phase).toBe('received')
})


it('represents affirmative whitespace as empty before the first immutable attempt', async () => {
  for (const text of [' ', '\n', '\t', '\u00a0', '\u3000']) {
    const transport = vi.fn<typeof fetch>().mockResolvedValue(json(receipt()))
    const submission = createReportSubmission(transport, () => firstId)
    submission.edit(text, true)
    await submission.send()
    expect(transport).toHaveBeenCalledTimes(1)
    expect(JSON.parse(String(transport.mock.calls[0][1]?.body))).toEqual({
      request_id: firstId, reporter_ref: 'member-demo@example.edu',
      content_text: '', affirmative_emergency_request: true,
    })
    expect(submission.getSnapshot().phase).toBe('received')
  }
})

it('preserves visible text and reuses the initially prepared affirmative body on retry', async () => {
  for (const text of ['  Fictional help needed.\n', ' \n']) {
    const transport = vi.fn<typeof fetch>().mockRejectedValueOnce(new Error('Fictional response loss'))
      .mockResolvedValueOnce(json(receipt()))
    const ids = vi.fn(() => firstId)
    const submission = createReportSubmission(transport, ids)
    submission.edit(text, true)
    await submission.send()
    const request = submission.getSnapshot().request
    expect(request?.content_text).toBe(text.trim() ? text : '')
    expect(submission.getSnapshot().text).toBe(text)
    submission.edit('Replacement must not enter the same intent.', false)
    await submission.send()
    expect(transport.mock.calls[1][1]?.body).toBe(transport.mock.calls[0][1]?.body)
    expect(ids).toHaveBeenCalledTimes(1)
    expect(submission.getSnapshot().phase).toBe('received')
  }
})

it('accepts the API length limit in Unicode code points without changing the text', async () => {
  for (const text of ['🙂'.repeat(10001), 'A'.repeat(19999) + '🙂', '🙂'.repeat(20000)]) {
    const transport = vi.fn<typeof fetch>().mockResolvedValue(json(receipt()))
    const submission = createReportSubmission(transport, () => firstId)
    render(<ReportPage submission={submission} />)
    enter(text)
    fireEvent.click(screen.getByRole('button', { name: 'Send report' }))
    await screen.findByText(receiptId)
    expect(JSON.parse(String(transport.mock.calls[0][1]?.body)).content_text).toBe(text)
    cleanup()
  }
})

it('explains an overlength draft without truncating it or allocating a request', async () => {
  for (const text of ['A'.repeat(20001), '🙂'.repeat(20001)]) {
    const transport = vi.fn<typeof fetch>()
    const ids = vi.fn(() => firstId)
    const submission = createReportSubmission(transport, ids)
    render(<ReportPage submission={submission} />)
    enter(text)
    const field = screen.getByLabelText<HTMLTextAreaElement>('What is happening, and where?')
    expect(field.value).toBe(text)
    expect(field.getAttribute('aria-invalid')).toBe('true')
    const description = document.getElementById(field.getAttribute('aria-describedby') ?? '')
    expect(description?.textContent).toContain('too long')
    expect(screen.getByRole<HTMLButtonElement>('button', { name: 'Send report' }).disabled).toBe(true)
    await submission.send()
    expect(transport).not.toHaveBeenCalled()
    expect(ids).not.toHaveBeenCalled()
    enter('A corrected fictional report.')
    expect(field.getAttribute('aria-invalid')).not.toBe('true')
    expect(screen.getByRole<HTMLButtonElement>('button', { name: 'Send report' }).disabled).toBe(false)
    cleanup()
  }
})

it('keeps a validation-rejected draft only after explicit separate-report intent', async () => {
  const transport = vi.fn<typeof fetch>().mockResolvedValueOnce(json({ detail: 'FICTIONAL_RAW_VALIDATION_DETAIL' }, 422))
    .mockResolvedValueOnce(json(receipt('pending', { request_id: nextId })))
  const ids = vi.fn().mockReturnValueOnce(firstId).mockReturnValueOnce(nextId)
  const submission = createReportSubmission(transport, ids)
  render(<ReportPage submission={submission} />)
  enter('\u200b')
  fireEvent.click(screen.getByRole('checkbox'))
  fireEvent.click(screen.getByRole('button', { name: 'Send report' }))
  await screen.findByText(/server could not validate/)
  expect(document.body.textContent).not.toContain('FICTIONAL_RAW_VALIDATION_DETAIL')
  expect(submission.getSnapshot().request?.request_id).toBe(firstId)
  expect(submission.getSnapshot().receipt).toBeNull()
  const separate = screen.getByRole('button', { name: 'Start a separate report' })
  separate.focus()
  fireEvent.click(separate)
  const field = screen.getByLabelText<HTMLTextAreaElement>('What is happening, and where?')
  expect(document.activeElement).toBe(field)
  expect(field.value).toBe('\u200b')
  expect(field.readOnly).toBe(false)
  expect(screen.getByRole<HTMLInputElement>('checkbox').checked).toBe(true)
  expect(screen.getByText(/An earlier submission remains unconfirmed/)).toBeTruthy()
  expect(ids).toHaveBeenCalledTimes(1)
  enter('Fictional corrected report.')
  fireEvent.click(screen.getByRole('button', { name: 'Send report' }))
  await screen.findByText(receiptId)
  expect(ids).toHaveBeenCalledTimes(2)
  expect(JSON.parse(String(transport.mock.calls[1][1]?.body))).toMatchObject({
    request_id: nextId, content_text: 'Fictional corrected report.', affirmative_emergency_request: true,
  })
})

it('does not reinterpret a retry validation error as proof that the first attempt was not accepted', async () => {
  const transport = vi.fn<typeof fetch>().mockRejectedValueOnce(new TypeError('Fictional lost response'))
    .mockResolvedValueOnce(json({ detail: 'Fictional validation error' }, 422))
  const ids = vi.fn(() => firstId)
  const submission = createReportSubmission(transport, ids)
  const text = 'Fictional original narrative with\u200b formatting.'
  submission.edit(text, true)
  await submission.send()
  const frozen = submission.getSnapshot().request
  await submission.send()
  expect(submission.getSnapshot().phase).toBe('uncertain')
  expect(submission.getSnapshot().request).toBe(frozen)
  expect(transport.mock.calls[1][1]?.body).toBe(transport.mock.calls[0][1]?.body)
  expect(ids).toHaveBeenCalledTimes(1)
  render(<ReportPage submission={submission} />)
  expect(screen.getByRole('status').textContent).toContain('may already have been received')
  expect(screen.getByText(/server could not validate/)).toBeTruthy()
  submission.edit('Must not replace the frozen request.', false)
  expect(submission.getSnapshot().text).toBe(text)
  fireEvent.click(screen.getByRole('button', { name: 'Start a separate report' }))
  expect(submission.getSnapshot().text).toBe(text)
  expect(submission.getSnapshot().earlierUnconfirmed).toBe(true)
})

it('retains a known validation problem through a later unknown failure without changing retry identity', async () => {
  const transport = vi.fn<typeof fetch>().mockResolvedValueOnce(json({}, 422))
    .mockRejectedValueOnce(new TypeError('Fictional later connection failure'))
  const submission = createReportSubmission(transport, () => firstId)
  submission.edit('Fictional draft to correct.', false)
  await submission.send()
  await submission.send()
  expect(transport.mock.calls[1][1]?.body).toBe(transport.mock.calls[0][1]?.body)
  render(<ReportPage submission={submission} />)
  expect(screen.getByText(/server could not validate/)).toBeTruthy()
  fireEvent.click(screen.getByRole('button', { name: 'Start a separate report' }))
  expect(submission.getSnapshot().text).toBe('Fictional draft to correct.')
  expect(screen.queryByText(/server could not validate/)).toBeNull()
})

it('starts an empty separate draft after an ordinary unknown failure', async () => {
  const submission = createReportSubmission(vi.fn<typeof fetch>().mockRejectedValue(new TypeError('Fictional outage')), () => firstId)
  submission.edit('Fictional older narrative.', true)
  await submission.send()
  submission.startAnother()
  expect(submission.getSnapshot().text).toBe('')
  expect(submission.getSnapshot().affirmative).toBe(false)
  expect(submission.getSnapshot().earlierUnconfirmed).toBe(true)
})

it('does not let an old late validation response alter a newer accepted receipt', async () => {
  vi.useFakeTimers()
  let late!: (response: Response) => void
  const transport = vi.fn<typeof fetch>().mockImplementationOnce(() => new Promise(resolve => { late = resolve }))
    .mockResolvedValueOnce(json(receipt()))
  const submission = createReportSubmission(transport, () => firstId)
  submission.edit('Fictional late response case.', true)
  const first = submission.send()
  await vi.advanceTimersByTimeAsync(30000)
  await first
  await submission.send()
  late(json({}, 422))
  await Promise.resolve()
  await Promise.resolve()
  expect(submission.getSnapshot().phase).toBe('received')
  expect(submission.getSnapshot().receipt?.receipt_id).toBe(receiptId)
  submission.startAnother()
  expect(submission.getSnapshot().text).toBe('')
  expect(submission.getSnapshot().affirmative).toBe(false)
})
